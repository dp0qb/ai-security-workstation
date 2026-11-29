"""Patch a pinned upstream copy; stage only two fixed code paths for offline replay."""
from pathlib import Path
import subprocess, re, sys
from difflib import unified_diff

root, out = map(Path,sys.argv[1:3])
pin="ab1f9935be5aaaaab0e9f9cfe5daf6f237764f23"
if subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],text=True).strip()!=pin:
    raise ValueError("unexpected source revision")
out.mkdir(exist_ok=True,parents=True)
patch=[]
def save(path, old, new):
    # Match the pinned originals as Git objects, not arbitrary files from a mounted checkout.
    actual=subprocess.check_output(["git","-C",str(root),"show",f"{pin}:{path}"],text=True)
    if actual!=old: raise ValueError("source check mismatch: "+path)
    p=out/"fixed"/path
    p.parent.mkdir(exist_ok=True,parents=True)
    p.write_text(new)
    patch.extend(unified_diff(old.splitlines(keepends=True),new.splitlines(keepends=True),
                   fromfile="a/"+path,tofile="b/"+path,n=0))

policy_path="lib/insecurity.ts"
old=(root/policy_path).read_text()
pattern=r"export const isRedirectAllowed = \(url: string\) => \{\n[\s\S]*?\n\}"
fixed="export const isRedirectAllowed = (url: unknown) => typeof url === 'string' && redirectAllowlist.has(url)"
new,c=re.subn(pattern,lambda _:fixed,old)
if c!=1: raise ValueError("unexpected policy shape")
save(policy_path,old,new)
policy=re.search(r"export const redirectAllowlist = new Set\(\[[\s\S]+?\n\]\)\n\n"+re.escape(fixed),new).group(0)
policy="\n".join(re.sub(r"\s*// vuln-code-snippet.*$","",line) for line in policy.splitlines())
(out/"policy.ts").write_text(policy+"\n")

controller_path="routes/redirect.ts"
old=(root/controller_path).read_text()
new="\n".join(line for line in old.split("\n") if not any(item in line for item in (
    "import * as challengeUtils","import { challenges }","challengeUtils.solveIf("
))).split("\nfunction isUnintendedRedirect",1)[0].rstrip()+"\n"
new=new.replace("const toUrl: string = query.to as string","const toUrl = query.to")
new=new.replace("if (security.isRedirectAllowed(toUrl))", "if (typeof toUrl === 'string' && security.isRedirectAllowed(toUrl))")
new=new.replace("new Error('Unrecognized target URL for redirect: ' + toUrl)","new Error('Unrecognized redirect destination')")
save(controller_path,old,new)
controller=new.replace("'../lib/insecurity'","'./policy.ts'").replace("import { type Request, type Response, type NextFunction } from 'express'","import type { Request, Response, NextFunction } from 'express'")
(out/"controller.ts").write_text(controller)
(out/"defensive.patch").write_text("".join(patch))
