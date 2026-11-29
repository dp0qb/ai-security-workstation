import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import http from 'node:http'
import { createRequire, registerHooks } from 'node:module'
import path from 'node:path'
import { test } from 'node:test'
import { attach, tracked } from './bridge.mjs'

const effective = readFileSync('/proc/self/status','utf8')
const ifaces = readFileSync('/proc/net/dev','utf8').split('\n').slice(2).filter(line=>line.trim()).map(line=>line.split(':')[0].trim())
const ipv4 = readFileSync('/proc/net/route','utf8').split('\n').filter(line=>line.trim()&&!line.startsWith('Iface'))
const ipv6 = readFileSync('/proc/net/ipv6_route','utf8').split('\n').filter(line=>line.trim()&&line.trim().split(/\s+/).at(-1)!=='lo')
assert.deepEqual(ifaces,['lo'])
assert.equal(ipv4.length,0)
assert.equal(ipv6.length,0)
assert.notEqual(process.getuid(),0)
assert.match(effective,/^CapEff:\s+0+$/m)

const provisioned = process.env.JS05_VERIFIED_DEPS
assert.match(provisioned,/^\/tmp\/js05-deps\.[A-Za-z0-9]+$/)
const requireFrom = createRequire(path.join(provisioned, 'runner.cjs'))
assert.equal(requireFrom('express/package.json').version,'4.22.2')
assert.equal(requireFrom('marsdb/package.json').version,'0.6.11')
const express = requireFrom('express')
const { Collection } = requireFrom('marsdb')
const route = new URL('./patched-route.ts', import.meta.url).href
const bridge = new URL('./bridge.mjs', import.meta.url).href
const accepted = new Set(['../lib/challengeUtils','../data/datacache','../lib/insecurity','../data/mongodb'])
const hook = registerHooks({resolve(name,c,next){
  if(c.parentURL===route){
    assert(accepted.has(name),'new or unreviewed dependency')
    return {url:bridge,shortCircuit:true}
  }
  return next(name,c)
}})
let handler
try { handler=(await import(route)).updateProductReviews() } finally { hook.deregister() }

const primary='fictional-a@example.invalid'
const secondary='fictional-b@example.invalid'
const fixtureKey='owned-synthetic-review'
const initial='First ordinary fictional message'
const revised='Revision of fictional message'

function request(port, role, id, message) {
  const payload=Buffer.from(JSON.stringify({id,message}))
  return new Promise((resolve,reject)=>{
    const req=http.request({host:'127.0.0.1',port,path:'/fixture',method:'POST',agent:false,timeout:1500,
      headers:{'Content-Type':'application/json','Content-Length':payload.length,'X-Fixture-Role':role}},res=>{
      const chunks=[]
      res.on('data',buf=>chunks.push(buf))
      res.on('end',()=>{try{resolve({status:res.statusCode,body:JSON.parse(Buffer.concat(chunks))})}catch(err){reject(err)}})
      res.on('error',reject)
    })
    req.on('timeout',()=>req.destroy(new Error('local HTTP timeout')))
    req.on('error',reject)
    req.end(payload)
  })
}

test('patched policy on real Express loopback and MarsDB in-memory', async t=>{
  const collection=new Collection('owned-synthetic-review-fixture')
  attach(collection)
  await collection.insert({_id:fixtureKey,author:primary,message:initial})
  const get=async()=>await collection.findOne({_id:fixtureKey})
  assert.equal((await get()).message,initial)
  const app=express()
  app.disable('x-powered-by')
  app.post('/fixture',express.json({limit:'1kb'}),(req,res,next)=>{
    const role=req.get('X-Fixture-Role')
    assert(['owner','other','anonymous'].includes(role))
    req.fixtureIdentity=role==='anonymous'?undefined:{data:{email:role==='owner'?primary:secondary}}
    handler(req,res,next)
  })
  const server=await new Promise((ok,fail)=>{
    const s=app.listen(0,'127.0.0.1',()=>ok(s))
    s.once('error',fail)
  })
  const port=server.address().port
  assert.equal(server.address().address,'127.0.0.1')
  try {
    await t.test('ordinary owner edit changes one row',async()=>{
      const r=await request(port,'owner',fixtureKey,revised)
      assert.equal(r.status,200); assert.equal((await get()).message,revised)
      assert.deepEqual(tracked.at(-1),{modified:1,matched:1})
    })
    await t.test('owner repeats current string, measure real no-op outcome',async()=>{
      const r=await request(port,'owner',fixtureKey,revised)
      assert.equal((await get()).message,revised)
      const counts=tracked.at(-1)
      console.log('measured_same_message '+JSON.stringify({status:r.status,...counts}))
      assert.equal(counts.matched,1)
      assert.equal(counts.modified,1)
      assert.equal(r.status,200)
    })
    await t.test('other role denied with unavailable parity; row not mutated',async()=>{
      const p=await request(port,'other',fixtureKey,'Ordinary fictional alternative')
      const m=await request(port,'owner','fictional-absent-review',revised)
      assert.equal(p.status,404); assert.deepEqual(p,m)
      assert.equal((await get()).message,revised)
      assert.deepEqual(tracked.slice(-2),[{modified:0,matched:0},{modified:0,matched:0}])
    })
    await t.test('missing identity denied before storage',async()=>{
      const n=tracked.length
      const r=await request(port,'anonymous',fixtureKey,revised)
      assert.equal(r.status,401); assert.equal(tracked.length,n); assert.equal((await get()).message,revised)
    })
  } finally {
    await new Promise((ok,fail)=>server.close(err=>err?fail(err):ok()))
    assert.equal(server.listening,false)
  }
})
