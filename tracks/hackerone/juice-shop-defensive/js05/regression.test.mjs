import assert from 'node:assert/strict'
import { registerHooks } from 'node:module'
import { test } from 'node:test'
import { fixture } from './adapters.mjs'

const route = new URL('./patched-route.ts', import.meta.url).href
const adapter = new URL('./adapters.mjs', import.meta.url).href
const fixedDeps = new Set(['../lib/challengeUtils','../data/datacache','../lib/insecurity','../data/mongodb'])
const hooks = registerHooks({
  resolve(specifier, context, next) {
    if (context.parentURL === route && fixedDeps.has(specifier)) return { url: adapter, shortCircuit: true }
    if (context.parentURL === route) throw new Error('unexpected real runtime dependency')
    return next(specifier, context)
  }
})
let update
try {
  update = (await import(route)).updateProductReviews()
} finally {
  hooks.deregister()
}

const identities = { owner: 'owner@example.invalid', peer: 'peer@example.invalid' }
const record = 'synthetic-review-one'
const before = 'Initial fictional text'
const after = 'Edited fictional text'

async function invoke(identity, selected=record) {
  const context = {
    identity: identity ? { data: { email: identity } } : undefined,
    rows: [{ _id: record, author: identities.owner, message: before }],
    storeCalls: [],
    instrumentation: []
  }
  fixture(context)
  const response = await new Promise((resolve,reject) => {
    const guard = setTimeout(() => reject(new Error('handler did not respond')),1000)
    const res = {
      code: 200,
      status(code) { this.code = code; return this },
      json(body) { clearTimeout(guard); resolve({code:this.code, body}); return this }
    }
    update({body:{id:selected,message:after}},res,reject)
  })
  return {response, ...context}
}

test('authorized owner keeps the ordinary single-record edit', async () => {
  const r = await invoke(identities.owner)
  assert.equal(r.response.code,200)
  assert.equal(r.response.body.modified,1)
  assert.equal(r.rows[0].message,after)
  assert.deepEqual(r.storeCalls,[{
    filter:{_id:record,author:identities.owner},update:{$set:{message:after}},options:{multi:false}
  }])
  assert.deepEqual(r.instrumentation,[false,false])
})

test('a different authenticated reviewer cannot modify the owned row', async () => {
  const r = await invoke(identities.peer)
  assert.equal(r.response.code,404)
  assert.equal(r.rows[0].message,before)
  assert.deepEqual(r.storeCalls.map(v => v.filter.author),[identities.peer])
  assert.deepEqual(r.instrumentation,[false,false])
})

test('no identity is denied before any storage call', async () => {
  const r = await invoke(undefined)
  assert.equal(r.response.code,401)
  assert.deepEqual(r.storeCalls,[])
  assert.equal(r.rows[0].message,before)
})

test('an ordinary unavailable review has the same client result as nonownership', async () => {
  const miss = await invoke(identities.owner,'synthetic-absent-review')
  const peer = await invoke(identities.peer)
  assert.equal(miss.response.code,404)
  assert.deepEqual(miss.response,peer.response)
  assert.equal(miss.rows[0].message,before)
})
