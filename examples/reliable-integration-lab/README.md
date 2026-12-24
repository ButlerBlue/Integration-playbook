# Reliable Integration Lab

A small, runnable, entirely fictional demonstration of the patterns
this playbook argues for: stable-identity matching, idempotent
cursor-based sync, bounded retry with immediate quarantine on
permanent failure, and full-table reconciliation as the safety net
for drift incremental sync cannot see.

No real CRM, client, vendor, or production system appears anywhere
in this package. The "CRM" and "downstream billing system" are both
made up, and the only backend is a local SQLite file.

## Why this exists

A playbook of prose guidance is easy to nod along to and hard to
argue with in the abstract. This lab exists so a reader can run the
failure scenarios themselves — duplicate events, out-of-order
versions, an identity match that's genuinely ambiguous, a downstream
system that's down, a status change that never bumps a timestamp —
and see exactly what the code does, rather than taking the playbook's
word for it. See `adr/` for the three design decisions this lab is
built to demonstrate, and `reports/sample-reconciliation.md` for a
real (not fabricated) run's output.

## Requirements

Python 3.12+. No third-party runtime dependencies. `pytest` for the
test suite (`pip install pytest`, or `pip install -e .[dev]`).

## Quick start

```bash
cd examples/reliable-integration-lab
export PYTHONPATH=src   # or: pip install -e .

python -m integration_lab init
python -m integration_lab load-fixtures
python -m integration_lab sync --inject-failures
python -m integration_lab quarantine
```

`load-fixtures` seeds `fixtures/crm_members.json` (11 fictional
members, deliberately including an unmapped status, a household email
shared by two current members, and a one-candidate legacy email link)
and `fixtures/downstream_members.json` (two legacy rows and one
orphan). `--inject-failures` applies
`fixtures/failure_scenarios.json`, which makes one member's upsert
fail twice before succeeding and another fail permanently, so the
retry and quarantine paths have something real to do without needing
an actual flaky network.

### Walking through the eligibility-drift scenario by hand

This is the one case incremental sync cannot see by design (ADR 002).
To reproduce it:

```bash
python3 -c "
import sqlite3
conn = sqlite3.connect('lab.db')
conn.execute(\"UPDATE crm_members SET status='lapsed', eligibility_dirty=1 WHERE external_id='EXT-1011'\")
conn.commit()
"
python -m integration_lab sync --inject-failures      # EXT-1011 is NOT touched
python -m integration_lab reconcile --repair --inject-failures --out reports/sample-reconciliation.md
```

The second `sync` run will not mention `EXT-1011` at all — that's the
point. `reconcile` is what catches it, reported as a mismatch with the
reason "eligibility changed via background recalculation without a
modified_at update," and `--repair` fixes the downstream record and
clears the dirty flag. `reports/sample-reconciliation.md` in this
repository is the actual output of this exact sequence.

### Other commands

```bash
python -m integration_lab reset              # drop and recreate all tables
python -m integration_lab sync                # without injected failures
python -m integration_lab reconcile           # report only, no repair
```

## Running the tests

```bash
cd examples/reliable-integration-lab
python -m pytest tests/ -v
```

All 24 tests pass against a fresh in-memory database per test; this
is genuine output from this repository, not a transcribed claim:

```
tests/test_cursor.py::test_equal_modified_at_timestamps_are_both_processed_in_one_run PASSED
tests/test_cursor.py::test_overlap_window_rescues_a_late_arriving_earlier_timestamp PASSED
tests/test_cursor.py::test_older_event_arriving_after_newer_is_rejected_not_applied PASSED
tests/test_failures.py::test_transient_failure_retries_then_succeeds_within_budget PASSED
tests/test_failures.py::test_transient_failure_exceeding_retry_budget_is_quarantined PASSED
tests/test_failures.py::test_permanent_validation_failure_is_quarantined_without_any_retry PASSED
tests/test_failures.py::test_unmapped_status_is_quarantined_and_never_retried_against_downstream PASSED
tests/test_failures.py::test_crash_after_write_before_checkpoint_is_safe_to_replay PASSED
tests/test_failures.py::test_lost_response_after_write_is_not_sent_again[3] PASSED
tests/test_failures.py::test_lost_response_after_write_is_not_sent_again[1] PASSED
tests/test_failures.py::test_failed_send_keeps_the_legacy_row[plan0] PASSED
tests/test_failures.py::test_failed_send_keeps_the_legacy_row[plan1] PASSED
tests/test_idempotency.py::test_duplicate_event_is_skipped_not_reapplied PASSED
tests/test_idempotency.py::test_full_sync_run_is_idempotent_across_two_runs_with_no_new_data PASSED
tests/test_identity.py::test_new_record_has_no_downstream_row PASSED
tests/test_identity.py::test_matched_by_external_id_when_downstream_row_already_keyed PASSED
tests/test_identity.py::test_links_single_legacy_candidate_by_email PASSED
tests/test_identity.py::test_ambiguous_when_multiple_legacy_rows_share_email PASSED
tests/test_identity.py::test_ambiguous_when_household_email_shared_by_another_current_member PASSED
tests/test_identity.py::test_never_matches_on_email_alone_without_ambiguity_check PASSED
tests/test_reconciliation.py::test_reconciliation_catches_eligibility_drift_invisible_to_incremental_sync PASSED
tests/test_reconciliation.py::test_reconciliation_repair_mode_fixes_the_drift_and_clears_the_flag PASSED
tests/test_reconciliation.py::test_reconciliation_flags_source_only_and_downstream_only_records PASSED
tests/test_reconciliation.py::test_reconciliation_does_not_reflag_already_known_unmapped_status PASSED

24 passed in 0.09s
```

## What's in here

- `src/integration_lab/models.py` — the fictional data model and the
  three exception types the rest of the package distinguishes.
- `src/integration_lab/mapping.py` — a versioned status-mapping
  table (`MAPPING_VERSION`), deliberately encoding one real lesson:
  "pending resignation" maps to non-billable rather than defaulting
  to billable, because that is the status most sync logic would
  otherwise pass straight through.
- `src/integration_lab/identity.py` — stable-ID-first identity
  resolution with a fail-closed ambiguity check (ADR 001).
- `src/integration_lab/db.py` — the SQLite schema and cursor
  storage.
- `src/integration_lab/downstream_client.py` — a fake downstream
  client with injectable transient/permanent failure, so retry and
  quarantine behavior is reproducible without a real network.
- `src/integration_lab/sync.py` — the incremental sync engine:
  extraction with an overlap window, identity resolution, mapping,
  the version policy, retry/quarantine, and cursor advancement
  (ADR 002, ADR 003).
- `src/integration_lab/reconcile.py` — the full-table reconciliation
  pass and its Markdown report.
- `src/integration_lab/cli.py` — the command-line entry point.
- `contracts/member.schema.json`, `contracts/openapi.yaml` — the
  wire-format contract the mapping produces, versioned alongside
  `MAPPING_VERSION`.
- `tests/` — the acceptance tests, organized by the property each
  file demonstrates rather than by source file.
- `adr/` — the three design decisions above, with their trade-offs
  stated rather than glossed over.
- `diagrams/` — a system-context diagram, a sequence diagram of one
  sync run, and a data-model diagram of the six SQLite tables.
- `reports/sample-reconciliation.md` — real output from the
  eligibility-drift walkthrough above.

## Limitations

This is a demonstration of the logic, not a production integration,
and it would be a mistake to read it as proving more than it does:

- **Local SQLite is not a distributed system.** Everything here —
  the "CRM," the "downstream system," the cursor, the idempotency
  table — lives in one local SQLite file. That makes the logic easy
  to read and test, but it sidesteps the hardest part of a real
  integration: two systems that can each independently fail, retry,
  and disagree about what happened. A real downstream system can
  still accept a write this process believes failed (or the reverse)
  in ways no amount of local idempotency logic can fully rule out.
- **Local idempotency is not guaranteed remote deduplication.** The
  `processed_events` table proves this process won't *resubmit* a
  record it already durably applied. It says nothing about whether a
  real downstream API would itself deduplicate two concurrent writes
  from two different processes — that depends entirely on that
  system's own documented guarantees, and `contracts/openapi.yaml`
  deliberately notes it as an assumption to verify, not a given.
- **`FakeDownstreamClient` simulates failure modes, not a real API.**
  It raises the right exception types with the right timing to
  exercise the retry and quarantine logic, but it has no latency, no
  partial failures, no authentication, and no rate-limit headers to
  parse. A real client needs all of those.
- **The simulated auth boundary is not production security.** There
  is no OAuth, no token, and no transport security anywhere in this
  lab, because there is no real network call to secure. Do not treat
  the absence of auth code here as a statement about how a real
  integration should handle it.
- **The acceptance tests use small, hand-built fixtures.** They are
  chosen to exercise each specific behavior precisely (an exact
  timestamp collision, an exact version regression), not to represent
  realistic data volume or variety.
