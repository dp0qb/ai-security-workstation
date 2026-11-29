/*
 * Copyright (c) 2014-2026 Bjoern Kimminich & the OWASP Juice Shop contributors.
 * SPDX-License-Identifier: MIT
 */

import type { Request, Response, NextFunction } from 'express'

import * as challengeUtils from '../lib/challengeUtils'
import { challenges } from '../data/datacache'
import * as security from '../lib/insecurity'
import * as db from '../data/mongodb'

// vuln-code-snippet start noSqlReviewsChallenge forgedReviewChallenge
export function updateProductReviews () {
  return (req: Request, res: Response, next: NextFunction) => {
    const owner = security.authenticatedUsers.from(req)?.data?.email
    if (typeof owner !== 'string' || owner.length === 0) {
      res.status(401).json({ error: 'Authentication required' })
      return
    }
    const reviewId = req.body?.id
    const message = req.body?.message
    if (typeof reviewId !== 'string' || reviewId.length === 0 || typeof message !== 'string') {
      res.status(400).json({ error: 'Invalid review edit' })
      return
    }
    db.reviewsCollection.update(
      { _id: reviewId, author: owner },
      { $set: { message } },
      { multi: false }
    ).then(
      (result: { modified: number, original: Array<{ author: any }> }) => {
        challengeUtils.solveIf(challenges.noSqlReviewsChallenge, () => { return result.modified > 1 })
        challengeUtils.solveIf(challenges.forgedReviewChallenge, () => { return result.original[0] && result.original[0].author !== owner && result.modified === 1 })
        if (result.modified === 0) {
          res.status(404).json({ error: 'Review unavailable' })
          return
        }
        res.json(result)
      }, (err: unknown) => {
        res.status(500).json(err)
      })
  }
}
// vuln-code-snippet end noSqlReviewsChallenge forgedReviewChallenge
