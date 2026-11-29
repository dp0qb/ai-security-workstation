let active
export function fixture(scope) {
  active = scope
}
export const authenticatedUsers = { from: () => active.identity }
export const challenges = { noSqlReviewsChallenge: 'first', forgedReviewChallenge: 'second' }
export const solveIf = (_name, predicate) => { active.instrumentation.push(Boolean(predicate())) }
export const reviewsCollection = {
  async update(filter, update, options) {
    active.storeCalls.push({ filter, update, options })
    const row = active.rows.find(x => x._id === filter._id && x.author === filter.author)
    if (!row) return { modified: 0, original: [] }
    const old = { ...row }
    row.message = update.$set.message
    return { modified: 1, original: [old] }
  }
}
