---
date: 2026-12-06
summary: How batching related merchant IDs and limiting concurrent calls relieved task exhaustion across 7+ production applications.
tags: [Concurrency, Distributed systems, Reliability]
kind: Engineering decision
status: published
---

# Less work in flight: batching and bounded concurrency

## The problem

Merchant hierarchies connect a parent to multiple child merchant identifiers, or BLIDs. A request for a parent could trigger separate downstream calls for those children. Under concurrent load, those calls multiplied the amount of work competing for the same per-pod resources.

I diagnosed task saturation and resource exhaustion across **7+ production applications**. The important distinction was between useful business operations and the network requests required to complete them: those two counts did not need to grow together.

## The decisions

I used two complementary changes. First, I bounded the number of concurrent network calls. Second, I batched multiple merchant BLIDs associated with a parent into one call instead of issuing a separate call for each identifier.

The concurrency limit addressed the amount of work active at once. Batching addressed the total amount of network work required. Either intervention on its own leaves the other dimension untouched.

This is a conceptual request flow, rather than production configuration:

```text
Parent merchant
  → related child BLIDs
  → batches of identifiers
  → bounded concurrent requests
  → downstream service
```

## Architecture and trade-offs

| Choice                 | What it improves                                            | What it gives up or complicates                 |
| ---------------------- | ----------------------------------------------------------- | ----------------------------------------------- |
| Bound concurrent calls | Controls simultaneous resource consumption                  | Some work waits instead of starting immediately |
| Batch child BLIDs      | Reduces request overhead and the number of downstream calls | Larger payloads and a larger unit of failure    |

The right concurrency cap depends on the resources consumed by each call and the capacity of the downstream service. The largest possible batch is not automatically the best batch: payload size, response time, and failure granularity all matter.

These are separate controls. A small number of very large requests can still create pressure, and a concurrency cap cannot eliminate unnecessary calls.

## Observed outcome

The reported merchant-request latency changed from **40–70 ms to approximately 10 ms**. The work resolved the task-exhaustion bottleneck across the affected production applications.

This note deliberately does not label that pair as p95 or p99. The original percentile labels need to be reconciled before making a percentile-specific claim. The before/after pair is useful evidence; it is not a substitute for the original measurement conditions.

## What I would preserve for the next investigation

- The request shape: number of children per parent and distribution of batch sizes.
- The relationship between active calls, resource use, and downstream latency.
- Failure behavior at the batch boundary, including how retries affect concurrent load.
- A comparison that holds traffic shape and the measurement window constant.

## The lesson

More parallelism can make a system slower when the work competes for limited resources. I would start by asking whether every downstream call is necessary, then control how much necessary work runs at once.

The next question is not simply “Can this run concurrently?” It is “How much concurrency can the whole request path sustain?”
