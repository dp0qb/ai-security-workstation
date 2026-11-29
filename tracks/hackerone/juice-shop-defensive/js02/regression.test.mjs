import test from 'node:test'
import assert from 'node:assert/strict'
import { redirectAllowlist, isRedirectAllowed } from './policy.ts'
import { performRedirect } from './controller.ts'

const recognized = Array.from(redirectAllowlist)
function invoke (value) {
  const answer = {}
  const res = {redirect: u => { answer.redirect = u }, status: s => { answer.status = s; return res }}
  performRedirect()({ query: {to: value} }, res, error => { answer.denied = error instanceof Error })
  return answer
}

test('normal: every configured destination keeps its exact original response', () => {
  assert.equal(recognized.length, 8)
  for (const destination of recognized) {
    assert.equal(isRedirectAllowed(destination), true)
    assert.deepEqual(invoke(destination), {redirect: destination})
  }
})

test('deny: unrelated reserved destination is not selected', () => {
  assert.deepEqual(invoke('https://example.invalid/not-in-policy'), {status: 406, denied: true})
})

test('deny: absent and non-string framework input fail closed without redirect', () => {
  for (const value of [undefined, ['https://example.invalid/'], true]) {
    assert.deepEqual(invoke(value), {status: 406, denied: true})
  }
})

test('property: a removed allowlist record is no longer authorized', t => {
  const first = recognized[0]
  redirectAllowlist.delete(first)
  t.after(() => redirectAllowlist.add(first))
  assert.equal(isRedirectAllowed(first), false)
})
