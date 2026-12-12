# ADR 002: Incremental sync by cursor, with full reconciliation as a separate pass

## Status

Accepted. Encoded in `src/integration_lab/sync.py` (`extract_batch`,
`run_sync`) and `src/integration_lab/reconcile.py`.

## Context

An incremental sync that only looks at records whose `modified_at`
timestamp moved is cheap and fast, but it has a structural blind
spot: if something changes a record's eligibility without touching
`modified_at` — a batch recalculation, a scheduled job, a backfill
that writes with the original timestamp preserved — incremental sync
will never see it, no matter how often it runs. That is not a bug in
the cursor logic; it is what "incremental" means. Treating it as a
bug and trying to fix it by scanning more often just makes the same
blind spot narrower, not gone.

A second, narrower problem with naive cursor logic: if two records
share the exact same `modified_at` (timestamp resolution limits, or
two writes genuinely landing in the same second), and the cursor
advances strictly past the last-seen timestamp, one of them can be
skipped forever the moment the other one is processed first.

## Decision

- `extract_batch()` re-reads a small overlap window behind the
  cursor (`overlap_seconds`, default 5) on every run, using `>=`
  rather than `>`. This means the record(s) at the cursor's exact
  position are always re-read on the next run too — they come back
  as `skipped_duplicate` via the idempotency key, which costs a
  cheap re-check, not a double-apply. In exchange, two records that
  share a timestamp can never cause one of them to be silently
  dropped, and a record whose write becomes visible to this process
  slightly after a later-timestamped record already advanced the
  cursor past it is still picked up.
- Full reconciliation (`reconcile()`) is a separate, deliberately
  expensive full-table comparison between every CRM record and its
  downstream counterpart. It is the only mechanism in this lab that
  can catch the "changed without a timestamp" case, because it does
  not use the cursor at all.
- Reconciliation also surfaces two other things incremental sync
  cannot: CRM records that have *never* reached downstream at all
  (`source_only` — which, as it happens, is also exactly where a
  permanently-quarantined record shows up once the cursor has moved
  past it; see the sample report for a worked example), and
  downstream records with no matching CRM record at all
  (`downstream_only`, treated as drift to investigate rather than
  data to delete automatically, since the CRM is the source of
  truth).
- Reconciliation does not re-flag a record whose CRM status is
  simply unmapped (`MappingError`): that is incremental sync's own
  quarantine responsibility, and reconciliation would not even know
  what "expected" value to compare against.

## Consequences

- Incremental sync stays cheap: it only re-reads a few seconds'
  worth of already-seen records on top of whatever is genuinely new.
- Reconciliation is the only place "silent eligibility drift" is
  ever caught, and it has to actually run on its own cadence (the
  CLI exposes it as `reconcile`, separate from `sync`) — it is not
  something a tighter sync interval can substitute for.
- The trade-off is explicit, not accidental: this lab chooses to
  under-trust the cursor rather than over-trust it, and pays for
  that with a small amount of redundant re-checking on every
  incremental run.
