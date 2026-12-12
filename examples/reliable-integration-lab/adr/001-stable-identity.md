# ADR 001: Match identity on a stable external ID, never on email

## Status

Accepted. Encoded in `src/integration_lab/identity.py`.

## Context

The most common way an integration quietly double-creates or
cross-links member records is matching on whatever field looks like
a unique identifier at a glance: usually email. Email is not stable.
People change jobs, change last names, share a household inbox, or
get re-issued a new email by an IT system, and none of that changes
who the member actually is. A CRM's own internally-assigned ID is
the one field guaranteed not to change out from under the
integration, because the CRM itself is the one thing that assigns
and never reassigns it.

This lab's fictional CRM calls that field `external_id`. The
temptation this ADR exists to head off: when a downstream system
predates the CRM's `external_id` being populated on every record
(a real, common state during a vendor migration), it's easy to
"just match on email for now" and never revisit it.

## Decision

- `resolve_identity()` matches on `external_id` first, always.
- Email is consulted only to link a *legacy* downstream row that has
  no `external_id` at all yet — the migration-era case — and never
  to re-match a row that already has one.
- Before trusting a legacy email match, the resolver checks two
  things that could make it wrong:
  1. More than one legacy row shares that email (ambiguous: which
     one is this member?).
  2. Another *current* CRM member also shares that email (a shared
     household inbox is common in membership data; linking to either
     candidate would be a guess, not a match).
- Either condition fails closed: the record is quarantined for a
  human decision. It is never silently linked to the
  "most likely" candidate, and it never falls back to creating a
  second downstream record under a guessed identity.

## Consequences

- A migration-era backlog of email-only legacy rows does not get
  linked instantly; ambiguous ones sit in quarantine until a human
  confirms which member they actually belong to. That is treated as
  correct behavior, not a defect to engineer around.
- A member who changes their email never gets treated as a new
  person, because identity was never keyed on email in the first
  place.
- The cost is a small amount of quarantine volume during any period
  where legacy rows and ambiguous household emails exist. The
  alternative — guessing — produces a cross-linked billing record,
  which is a worse failure because it is silent.
