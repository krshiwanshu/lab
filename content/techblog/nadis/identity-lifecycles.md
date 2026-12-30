---
date: 2026-12-06
summary: Separating global identity, facility membership, clinical eligibility, and hospital state so that deactivation means the right thing.
tags: [Identity, Authorization, Healthcare]
kind: Architecture note
status: published
---

# Four lifecycles behind a single login

## The problem with one active flag

In a healthcare platform, “active” can refer to a person, their membership at a hospital, their eligibility to practice, or the hospital itself. Those are different questions.

Conflating clinical deactivation with login suspension creates a dangerous ambiguity. A doctor who is no longer clinically active may still need access to historical patient charts and pay information. A suspended facility seat, however, must not retain access to that tenant's data.

## The model I built

| Model          | Scope                          | State                                               |
| -------------- | ------------------------------ | --------------------------------------------------- |
| `UserIdentity` | The global human identity      | `ACTIVE`, `LOCKED`, `DISABLED`                      |
| `HospitalUser` | A person's local facility seat | `PENDING_APPROVAL`, `ACTIVE`, `SUSPENDED`, `MERGED` |
| `Doctor`       | Global clinical eligibility    | Active or inactive                                  |
| `Hospital`     | The facility                   | Status plus a separate `deactivated_at` field       |

For `HospitalUser`, SQLAlchemy `before_insert` and `before_update` events kept `is_active` in sync with the seat's status. That kept the stored convenience flag aligned with the lifecycle it represented.

## Authentication and authorization answer different questions

Successful authentication identifies the person. It does not, by itself, establish that the person has an active seat at a particular facility or permission to perform a clinical action.

The OIDC login handoff and Cognito state therefore had to be considered alongside application-level lifecycle state. The application's access decisions could not collapse all of those dimensions into the identity provider's notion of a successful login.

## From roles to capabilities

I moved role gates toward capability checks: from `@roles_required` to `@permission_required`. A person can wear more than one hat, and a role name alone is not always a sufficiently precise description of the operation being authorized.

The trade-off is an additional policy model to maintain. The benefit is a more explicit relationship between the requested action and the permission that permits it.

## Cases worth testing together

- A clinically inactive doctor with a valid facility seat and a legitimate historical-record workflow.
- An authenticated person whose local seat has been suspended.
- A person with different responsibilities at different facilities.
- A hospital whose status and deactivation timestamp represent different parts of its lifecycle.
- A seat moving between statuses while its derived `is_active` value remains consistent.

These are study and verification cases for the model, not a claim that every combination shares the same access policy.

## The lesson

The useful question is “Which lifecycle changed, and which capability should that affect?” Naming those dimensions explicitly made the access model easier to reason about than a single catch-all notion of an active user.

This separation was part of the broader [modular-monolith decision](modular-monolith.md).
