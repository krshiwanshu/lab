---
date: 2026-12-06
summary: "Product Email Service grew out of a MongoDB migration with an explicit gate: 100% before-and-after merchant-review parity before cutover."
tags: [Migrations, Observability, Data integrity]
kind: Decision note
status: published
---

# Making review parity a cutover condition

## Context

I built **PES — Product Email Service** to store merchant reviews and notify downstream systems when those reviews change. The service grew out of a MongoDB migration using an experimental model.

The migration needed more than confidence that the new service could accept requests. It needed evidence that merchant reviews matched before and after the change.

## The decision

Strict telemetry had to demonstrate **100% before-and-after review parity before the final switch**. That requirement made matching review data a cutover condition, rather than an assumption to revisit after migration.

The percentage here describes the required parity gate. It is not a claim about availability, error rate, or performance.

## Why the gate matters

A review service has two responsibilities in this context: preserve the merchant's review and communicate changes downstream. A migration can appear healthy at the request layer while still producing different stored data or different downstream behavior.

Making review parity explicit gives the migration a concrete question to answer: does the replacement preserve the data the service is responsible for?

## Trade-offs

A strict comparison gate adds instrumentation and investigation work before switching traffic. It also makes differences visible while there is still an opportunity to understand them.

The definition of a match is as important as the target percentage. Data normalization, ordering, missing fields, and time-sensitive values can all affect a comparison. Those are dimensions to document precisely when revisiting a migration, not details to hide inside a single green metric.

## Questions to return to

- Which fields define review equivalence, and which differences are acceptable transformations?
- How are newly arriving updates represented during the comparison window?
- How would a mismatch be traced back to its source record and transformation?
- What evidence is needed to verify downstream notifications separately from stored review parity?

## What I learned

The migration's success criteria should describe the business data being preserved. Telemetry is most useful when it makes a release decision possible, not merely when it shows that a service is running.
