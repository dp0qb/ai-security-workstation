// Formal CISA publication over the existing GitHub connector; no locks or downloads.
async function publishKevState({tools,branch,expectedBase,approvedCode,approvedTree,manifest:m,checkpoint,report,sha256}) {
 const repo="dp0qb/ai-security-workstation";
 const src="https://raw.githubusercontent.com/cisagov/kev-data/develop/known_exploited_vulnerabilities.json";
 const hex40=x=>typeof x==="string"&&/^[0-9a-f]{40}$/.test(x);
 const hex64=x=>typeof x==="string"&&/^[0-9a-f]{64}$/.test(x);
 const day=x=>typeof x==="string"&&/^\d{4}-\d{2}-\d{2}$/.test(x)&&Number.isFinite(Date.parse(x))&&new Date(x).toISOString().slice(0,10)===x;
 const taipei=x=>Number.isFinite(Date.parse(x))&&new Date(Date.parse(x)+28800000).toISOString().slice(0,10);
 const steps=["restore","enqueue","run","status","checkpoint","report","restore2","report2","checkpoint2"];
 const finiteNonnegative=x=>typeof x==="number"&&Number.isFinite(x)&&x>=0;
 const goodStep=k=>{const d=m.commands?.[k];return d?.exit===0&&finiteNonnegative(d.seconds)&&Number.isSafeInteger(d.stderr_bytes)&&d.stderr_bytes>=0&&hex64(d.stdout_sha256)&&hex64(d.stderr_sha256);};
 async function fetch(path) {
   const r=await tools.mcp__codex_apps__github_fetch({url:"https://api.github.com/repos/"+repo+"/"+path});
   if(r.isError||typeof r.structuredContent?.content!=="string") throw Error("github_read");
   return JSON.parse(r.structuredContent.content);
 }
 async function file(ref,path) {
   const r=await tools.mcp__codex_apps__github_fetch_file({repository_full_name:repo,ref,path});
   if(r.isError||typeof r.structuredContent?.content!=="string") throw Error("github_read");
   return r.structuredContent.content;
 }
 if(!["ops-state","staging/kev-simple-publication-20261201"].includes(branch)||
   ![expectedBase,approvedCode,approvedTree].every(hex40)||typeof sha256!=="function") return {status:"invalid_run_scope"};
 let p;
 try { p=JSON.parse(checkpoint); } catch { return {status:"invalid_bundle"}; }
 const c=p?.provenance, run=p?.run;
 if (!m||m.status!=="success"||m.source!==src||!day(m.local_date_utc8)||
  m.run_id!=="kev-"+m.local_date_utc8||taipei(m.at_utc)!==m.local_date_utc8||
  (branch==="ops-state"&&(m.acceptance_fixture===true||m.local_date_utc8!==taipei(new Date().toISOString())))||
  m.state_base!==expectedBase||m.code_sha!==approvedCode||m.code_tree!==approvedTree||
  !hex64(m.raw_sha256)||!hex64(m.snapshot_sha256)||m.attempt!==1||m.error_code!==null||
  m.local_restore_byte_verified!==true||!steps.every(goodStep)||!finiteNonnegative(m.seconds_total)||
  (m.git_blob!==undefined&&!hex40(m.git_blob))||
  !c||!run||c.source!==src||run.source!==src||m.job_id!==run.queue_id||run.attempt!==1||
  !Number.isSafeInteger(m.job_id)||m.job_id<1||!["imported","unchanged"].includes(run.outcome)||m.collection_outcome!==run.outcome||
  c.snapshot!==m.snapshot_sha256||run.snapshot!==m.snapshot_sha256||c.raw_sha256!==m.raw_sha256||
  c.catalog_version!==m.release?.version||c.released_utc!==m.release?.released_utc||
  c.fetched_utc!==m.at_utc||c.source_count!==m.counts?.total||
  !["new","changed","removed"].every(k=>Array.isArray(run.changes?.[k])&&run.changes[k].length===m.counts?.[k])||
  typeof report!=="string"||!report.length) return {status:"invalid_bundle"};
 try {
   if(await sha256(checkpoint)!==m.checkpoint_sha256||await sha256(report)!==m.report_sha256) return {status:"invalid_bundle"};
 } catch { return {status:"hash_unavailable"}; }
 const files={"ops/checkpoint.json":checkpoint,"ops/latest.zh-TW.md":report,"ops/manifest.json":JSON.stringify(m,null,2)+"\n"};
 let attempted=false,candidate=null;
 try {
   const head=()=>fetch("git/ref/heads/"+branch).then(x=>x.object.sha);
   const tip=await head(), oldManifest=await file(tip,"ops/manifest.json"), old=JSON.parse(oldManifest);
   if(!day(old.local_date_utc8)||old.status!=="success"||old.run_id!=="kev-"+old.local_date_utc8) return {status:"invalid_existing_state"};
   if(m.local_date_utc8===old.local_date_utc8) {
     if(oldManifest!==files["ops/manifest.json"]) return {status:"same_day_conflict"};
     const [savedCheckpoint,savedReport]=await Promise.all([file(tip,"ops/checkpoint.json"),file(tip,"ops/latest.zh-TW.md")]);
     if(savedCheckpoint!==checkpoint||savedReport!==report) return {status:"same_day_conflict"};
     return {status:"already_published",commit:tip};
   }
   if(m.local_date_utc8<old.local_date_utc8) return {status:"older_than_published"};
   if(tip!==expectedBase) return {status:"state_changed"};
   if(run.previous!==old.snapshot_sha256||m.job_id<=old.job_id||
    !Number.isFinite(Date.parse(c.released_utc))||!Number.isFinite(Date.parse(old.release?.released_utc))||
    Date.parse(c.released_utc)<Date.parse(old.release.released_utc)) return {status:"not_based_on_last_good"};
   const baseTree=(await fetch("git/commits/"+expectedBase)).tree.sha;
   const tree=await tools.mcp__codex_apps__github_create_tree({repository_full_name:repo,base_tree_sha:baseTree,
    tree_elements:Object.entries(files).map(([path,content])=>({path,content,type:"blob",mode:"100644"}))});
   if(tree.isError||!hex40(tree.structuredContent?.sha)) return {status:"staging_failed"};
   const commit=await tools.mcp__codex_apps__github_create_commit({repository_full_name:repo,parent_sha:expectedBase,
    tree_sha:tree.structuredContent.sha,message:"Publish CISA KEV "+m.local_date_utc8+" ("+branch+")"});
   candidate=commit.structuredContent?.sha;
   if(commit.isError||!hex40(candidate)) return {status:"staging_failed"};
   // Two competing children of expectedBase cannot fast-forward over one another.
   attempted=true;
   let changed=null;
   try { changed=await tools.mcp__codex_apps__github_update_ref({repository_full_name:repo,branch_name:branch,
    expected_sha:expectedBase,sha:candidate,force:false}); } catch { /* reconcile by read only */ }
   const after=await head();
   if(after!==candidate) return {status:after===expectedBase?"publish_unconfirmed":"state_changed",candidate};
   const exact=(await Promise.all(Object.entries(files).map(async ([path,content])=>(await file(candidate,path))===content))).every(Boolean);
   return {status:exact?"published":"publish_unconfirmed",candidate,acknowledged:changed?.structuredContent?.success===true};
 } catch { return {status:attempted?"publish_unconfirmed":"staging_failed",candidate}; }
}
if(typeof module!=="undefined") module.exports={publishKevState};
