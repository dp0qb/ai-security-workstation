import assert from 'node:assert/strict'
import fs from 'node:fs'
import { stripTypeScriptTypes } from 'node:module'
import { createContext, SourceTextModule, SyntheticModule } from 'node:vm'
import { test } from 'node:test'

const source = fs.readFileSync(new URL('patched.ts', import.meta.url), 'utf8')
const code = stripTypeScriptTypes(source)
const local = 'training.invalid'
function setup (mode) {
  const events = []
  const record = { credentialID: 'sample-id', publicKey: 'stub-only', counter: 3, transports: '', UserId: 42, async save () { events.push('counter-save') } }
  const user = { id: 42, email: 'operator@training.invalid' }
  const fixture = Object.freeze({ id: 'sample-id' }) // Opaque routing fixture; no WebAuthn material.
  const req = { body: { assertion: fixture, authToken: 'mock-token-label' }, get: (key) => key === 'host' ? local : undefined, hostname: local, protocol: 'https' }
  const res = { code: 200, body: undefined, status (code) { this.code = code; return this }, send (body) { this.body = body }, json (body) { this.body = body }, __ (message) { return message } }
  const context = createContext({})
  const imports = {
    express: {},
    'node:crypto': { default: { randomBytes: () => ({ toString: () => 'mock-process-key' }) } },
    config: { default: { get: () => 'Example' } },
    jsonwebtoken: { default: { verify: (_label, _key, cb) => cb(null, { type: 'passkey_auth', challenge: 'opaque-artifact-label' }) } },
    jws: { default: { decode: () => ({ header: { alg: 'HS256' } }) } },
    '@simplewebauthn/server': {
      generateRegistrationOptions: undefined, verifyRegistrationResponse: undefined, generateAuthenticationOptions: undefined,
      async verifyAuthenticationResponse ({ response, expectedRPID, expectedOrigin, credential }) {
        events.push('verify')
        assert.equal(response, fixture); assert.equal(expectedRPID, local); assert.equal(expectedOrigin, 'https://' + local); assert.equal(credential.counter, 3)
        if (mode === 'error') throw new Error('verifier unavailable fixture')
        return mode === 'denied' ? { verified: false } : { verified: true, authenticationInfo: { newCounter: 4 } }
      }
    },
    '@simplewebauthn/server/helpers': { COSEALG: {}, isoBase64URL: { toBuffer: () => Buffer.alloc(0) }, isoUint8Array: undefined },
    '../models/passkey': { PasskeyModel: { async findOne ({ where }) { assert.equal(where.credentialID, fixture.id); events.push('credential-lookup'); return record } } },
    '../models/basket': { BasketModel: { async findOrCreate () { events.push('basket-write'); return [{ id: 7 }] } } },
    '../models/user': { UserModel: { async findByPk (id) { assert.equal(id, 42); events.push('account-lookup'); return mode === 'no-user' ? null : user } } },
    '../lib/challengeUtils': { notSolved: () => false },
    '../data/datacache': { challenges: {}, users: { passkeyUser: { id: 999 } } },
    '../data/staticData': { loadStaticUserData: undefined },
    '../lib/insecurity': { authorize: () => { events.push('session-mint'); return 'mock-session-label' }, authenticatedUsers: { put: () => events.push('session-store') } },
    '../lib/utils': { queryResultToJson: (data) => ({ data }) }
  }
  const module = new SourceTextModule(code, { context, identifier: 'patched.ts' })
  return { record, res, events, async run () {
    await module.link((spec) => {
      assert.ok(Object.hasOwn(imports, spec), `Unexpected import: ${spec}`)
      const ex = imports[spec]
      return new SyntheticModule(Object.keys(ex), function () {
        for (const [key, value] of Object.entries(ex)) this.setExport(key, value)
      }, { context })
    })
    await module.evaluate()
    return module.namespace.loginVerify(req, res)
  } }
}

test('negative verifier decision: unauthorized without touching account/session/counter state', async () => {
  const t = setup('denied')
  await t.run()
  assert.equal(t.res.code, 401)
  assert.equal(t.res.body, undefined)
  assert.equal(t.record.counter, 3)
  assert.deepEqual(t.events, ['credential-lookup', 'verify'])
})

test('normal verifier decision: account lookup, saving the counter and issuing a session in order', async () => {
  const t = setup('accepted')
  await t.run()
  assert.equal(t.res.code, 200)
  assert.equal(t.record.counter, 4)
  assert.equal(t.res.body.authentication.token, 'mock-session-label')
  assert.equal(t.res.body.authentication.bid, 7)
  assert.equal(t.res.body.authentication.umail, 'operator@training.invalid')
  assert.deepEqual(t.events, ['credential-lookup', 'verify', 'account-lookup', 'counter-save', 'basket-write', 'session-mint', 'session-store'])
})

test('verifier exception: route rejects promise and does not write state or mint session', async () => {
  const t = setup('error')
  await assert.rejects(t.run(), /verifier unavailable fixture/)
  assert.equal(t.record.counter, 3)
  assert.deepEqual(t.events, ['credential-lookup', 'verify'])
})

test('normal verifier decision but missing local account: unauthorized with no writes', async () => {
  const t = setup('no-user')
  await t.run()
  assert.equal(t.res.code, 401)
  assert.equal(t.record.counter, 3)
  assert.deepEqual(t.events, ['credential-lookup', 'verify', 'account-lookup'])
})
