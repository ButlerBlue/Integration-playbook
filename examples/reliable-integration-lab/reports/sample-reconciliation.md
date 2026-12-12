# Reconciliation report

Run at: 2026-12-12T12:00:46Z

## Counts

- CRM source records: 11
- Downstream records: 8
- Matched (no action needed): 6
- Repaired this run: 1
- Mismatches found: 1
- Source-only (never reached downstream): 4
- Downstream-only (no matching CRM record): 1
- Open quarantine entries: 5

## Mismatches

| external_id | CRM status | expected billing status | downstream billing status | reason | repaired |
|---|---|---|---|---|---|
| EXT-1011 | lapsed | non_billable | billable | eligibility changed via background recalculation without a modified_at update; incremental sync never saw it | yes |

## Source-only records

Present in the CRM, never reached downstream. If recent, incremental sync may simply not have run yet. If not recent, this is a gap worth investigating rather than assuming it will resolve itself.

- EXT-1004
- EXT-1005
- EXT-1006
- EXT-1010

## Downstream-only records

Present downstream with no matching CRM record. The CRM is the source of truth for this integration, so this is treated as drift to investigate, not as data to delete automatically.

- EXT-9999

## Limitations

This reconciliation reads and writes a single local SQLite database. It demonstrates the comparison and repair logic, not distributed exactly-once delivery: a real downstream system could still accept a write this process believes failed, or vice versa, which is why the acceptance tests exercise quarantine and replay rather than claiming the retry loop guarantees anything about a real remote side effect.
