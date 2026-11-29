/** Test-owned fixtures, with storage delegated to the verified real collection. */
let store
export const tracked = []
export const challenges = { noSqlReviewsChallenge: 'first', forgedReviewChallenge: 'second' }
export const solveIf = () => {}
export const authenticatedUsers = { from: (req) => req.fixtureIdentity }
export function attach(collection) { store = collection }
export const reviewsCollection = {
  async update(...args) {
    const result = await store.update(...args)
    tracked.push({ modified:result.modified, matched:result.original.length })
    return result
  }
}
