# ADR 003: Distinguish transient from permanent failure; never guess, never retry forever

## Status

Accepted. Encoded in `src/integration_lab/sync.py` (`process_record`)
and `src/integration_lab/downstream_client.py`.

## Context

Two different failure shapes get conflated in a lot of integration
code, usually because both arrive as "the downstream call raised an
exception." A rate limit or a momentary 5xx is a transient failure:
retrying later is very likely to succeed, and retrying immediately
with no backoff is likely to make the underlying problem worse. A
422-style validation rejection is a permanent failure: the request
was understood and rejected on its merits, and retrying the exact
same payload will reject again every time. Retrying a permanent
failure wastes calls and delays the human decision it actually
needs. Not retrying a transient failure turns a blip into a data gap.

A related conflation: an unmapped CRM status and an ambiguous
identity match are not downstream failures at all — they never reach
the downstream client — but they have the same two possible wrong
answers as any other failure: guess (map it to the closest-looking
status, or link it to the closest-looking identity) or give up
silently (skip it with no record that anything was wrong).

## Decision

- `FakeDownstreamClient` is written to raise two distinct exception
  types (`TransientDownstreamError`, `PermanentValidationError`)
  rather than one generic failure, so the engine is forced to
  decide, not guess, which kind it is looking at — matching how a
  real HTTP client would distinguish 429/5xx from 422.
- `process_record()`'s retry loop only retries
  `TransientDownstreamError`, with a bounded number of attempts
  (`max_attempts`, default 3) and a backoff delay read from the
  error itself when the downstream system provides one. A
  `PermanentValidationError` is quarantined on the first attempt,
  with no retry at all.
- After a transient error, `process_record()` reads the downstream
  record back before retrying or quarantining. If it already matches
  what was sent, the write is treated as applied. This assumes the
  downstream offers a consistent read by `external_id`; it does not
  protect against a delayed write or a second concurrent writer.
- An unmapped status (`MappingError`) and an ambiguous identity
  match are quarantined immediately, before any downstream call is
  attempted — they are never guessed into "probably still billable"
  or "probably this person."
- A quarantined record is never marked in `processed_events`. This
  is a deliberate asymmetry with every other outcome: it means a
  quarantined record remains eligible to be picked back up by a
  later run, for as long as it stays inside the sync cursor's
  overlap window — and once it falls outside that window, it still
  surfaces on the next full reconciliation pass as a `source_only`
  record (see ADR 002), rather than disappearing.
- Nothing written to `sync_log` or `quarantine` includes the
  member's email or name — only the external ID, the outcome, the
  attempt count, and a short diagnostic string. A log built for
  debugging a sync should not itself become a second, less-protected
  copy of personal data.

## Consequences

- A genuinely flaky downstream call recovers within the same sync
  run, most of the time, without manual intervention.
- A genuinely broken payload (or a genuinely ambiguous identity)
  never consumes a retry budget it cannot use, and is visible for
  human review within one run.
- The cost is operational: someone has to actually look at the
  quarantine table. This lab does not pretend that away with an
  auto-resolution path, because an automatic resolution rule is
  exactly the kind of guess this ADR exists to rule out.
