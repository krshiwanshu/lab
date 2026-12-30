---
date: 2026-12-06
summary: Why I chose a modular monolith for a healthcare platform built by one engineer, and which boundaries I made explicit despite sharing a database.
tags: [Architecture, Healthcare, Domain boundaries]
kind: Engineering decision
status: published
---

# A modular monolith a small team could operate

## Context and ownership

I started NADIS as an independent project and built the product as its only engineer: backend, frontend, infrastructure, and clinical AI. The platform connects patient records, appointments, clinical care, diagnostics, pharmacy, billing, and communications.

Today it is used across **24 facilities** with **121 daily active users** and manages **27,000+ registered patient records**. Those are current adoption figures, including use after handover. I handed the platform over in June 2025 and now provide engineering guidance when needed.

The work received an **AWS Activate Grant**.

## The architectural choice

I chose a modular monolith over microservices. For one engineer, deployment and operational complexity were part of the architectural decision, not an issue to defer until after shipping.

A shared deployment did not mean unrestricted coupling. Modules used a shared PostgreSQL database, with explicit boundaries: **no cross-module foreign keys or imports**. I accepted duplicated ID-resolution logic instead of introducing shared libraries that would couple the modules.

## The trade-off

| Decision                     | Benefit                                      | Cost                                                        |
| ---------------------------- | -------------------------------------------- | ----------------------------------------------------------- |
| One modular application      | A smaller deployment and operations surface  | Module boundaries need deliberate enforcement               |
| Shared database              | A common persistence layer                   | Database sharing can hide coupling                          |
| No cross-module foreign keys | Modules avoid direct relational dependencies | Cross-module integrity requires application-level attention |
| Duplicated ID resolution     | Avoids shared-library coupling               | Similar logic can diverge and needs maintenance             |

The difficult choice was not simply “monolith or microservices.” It was how to preserve enough independence between domains without making the system too expensive for a small team to operate.

## Identity was a domain boundary

The identity model separated the human, their seat at a facility, their clinical eligibility, and the facility itself. Those lifecycles have different meanings and should not be collapsed into a single active flag.

Clinical deactivation is not equivalent to login suspension. Treating them as the same operation can either remove legitimate access to historical records or leave inappropriate access to tenant data.

I describe those distinctions in [the identity lifecycle note](identity-lifecycles.md).

## Delivery and operations

The product included web interfaces and an installable PWA, backed by AWS ECS Fargate, RDS PostgreSQL, Celery, and Redis. Communications included SMS and email, scheduled notifications, templates, and credit-based usage tracking.

Clinical AI included summaries, differential diagnosis suggestions, and lab Q&A with clinician review. Billing required explicit treatment of invoices, payments, refunds, GST rules, receipt sequencing, and concurrent credit operations.

These domains all belonged in the product, but they did not all need independently deployed services to be modeled carefully.

## What I would choose again

I would again make operational ownership an input to the architecture. A system a small team can understand and operate is valuable long before a service boundary becomes an independent deployment.

I would also keep identity and access boundaries explicit from the beginning. Features can be added incrementally; ambiguous access semantics are much harder to untangle after workflows depend on them.
