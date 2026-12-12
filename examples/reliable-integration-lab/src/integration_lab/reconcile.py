"""Full-table reconciliation: the safety net for what incremental sync
structurally cannot see.

The incremental sync in sync.py only ever looks at records whose
`modified_at` moved. A background recalculation that changes a
member's eligibility without bumping that timestamp (the
`eligibility_dirty` flag in the fixtures) is invisible to it by
design, not by bug: that is exactly why reconciliation exists as a
separate, full-table pass rather than a tighter sync interval. See
adr/002-incremental-and-reconciliation.md.
"""

from __future__ import annotations

import sqlite3
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone

from .downstream_client import FakeDownstreamClient
from .mapping import map_status
from .models import MappingError, PermanentValidationError, TransientDownstreamError


def _iso_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


@dataclass
class ReconciliationReport:
    run_at: str
    source_count: int = 0
    downstream_count: int = 0
    matched: int = 0
    repaired: int = 0
    mismatches: list[dict] = field(default_factory=list)
    source_only: list[str] = field(default_factory=list)
    downstream_only: list[str] = field(default_factory=list)
    quarantine_count: int = 0

    def to_markdown(self) -> str:
        lines = [
            f"# Reconciliation report",
            "",
            f"Run at: {self.run_at}",
            "",
            "## Counts",
            "",
            f"- CRM source records: {self.source_count}",
            f"- Downstream records: {self.downstream_count}",
            f"- Matched (no action needed): {self.matched}",
            f"- Repaired this run: {self.repaired}",
            f"- Mismatches found: {len(self.mismatches)}",
            f"- Source-only (never reached downstream): {len(self.source_only)}",
            f"- Downstream-only (no matching CRM record): {len(self.downstream_only)}",
            f"- Open quarantine entries: {self.quarantine_count}",
            "",
        ]
        if self.mismatches:
            lines += ["## Mismatches", ""]
            lines += ["| external_id | CRM status | expected billing status | downstream billing status | reason | repaired |",
                      "|---|---|---|---|---|---|"]
            for m in self.mismatches:
                lines.append(
                    f"| {m['external_id']} | {m['crm_status']} | {m['expected']} | "
                    f"{m['actual']} | {m['reason']} | {'yes' if m['repaired'] else 'no'} |"
                )
            lines.append("")
        if self.source_only:
            lines += ["## Source-only records", "",
                      "Present in the CRM, never reached downstream. If recent, incremental "
                      "sync may simply not have run yet. If not recent, this is a gap worth "
                      "investigating rather than assuming it will resolve itself.", ""]
            for ext_id in self.source_only:
                lines.append(f"- {ext_id}")
            lines.append("")
        if self.downstream_only:
            lines += ["## Downstream-only records", "",
                      "Present downstream with no matching CRM record. The CRM is the "
                      "source of truth for this integration, so this is treated as drift "
                      "to investigate, not as data to delete automatically.", ""]
            for ext_id in self.downstream_only:
                lines.append(f"- {ext_id}")
            lines.append("")
        lines += [
            "## Limitations",
            "",
            "This reconciliation reads and writes a single local SQLite database. It "
            "demonstrates the comparison and repair logic, not distributed exactly-once "
            "delivery: a real downstream system could still accept a write this process "
            "believes failed, or vice versa, which is why the acceptance tests exercise "
            "quarantine and replay rather than claiming the retry loop guarantees anything "
            "about a real remote side effect.",
            "",
        ]
        return "\n".join(lines)


def reconcile(conn: sqlite3.Connection, client: FakeDownstreamClient,
              repair: bool = False) -> ReconciliationReport:
    report = ReconciliationReport(run_at=_iso_now())
    correlation_id = str(uuid.uuid4())

    source_rows = conn.execute("SELECT * FROM crm_members").fetchall()
    downstream_rows = {
        r["external_id"]: r
        for r in conn.execute(
            "SELECT * FROM downstream_members WHERE external_id IS NOT NULL"
        ).fetchall()
    }
    report.source_count = len(source_rows)
    report.downstream_count = len(downstream_rows)

    source_ids = {r["external_id"] for r in source_rows}
    report.downstream_only = sorted(set(downstream_rows) - source_ids)

    for row in source_rows:
        ext_id = row["external_id"]
        downstream_row = downstream_rows.get(ext_id)

        if downstream_row is None:
            report.source_only.append(ext_id)
            continue

        try:
            expected_status = map_status(row["status"])
        except MappingError:
            # Already surfaced by sync's own quarantine path; reconciliation
            # does not re-report every known-unmapped status as fresh drift.
            continue

        actual_status = downstream_row["billing_status"]
        if expected_status == actual_status:
            report.matched += 1
            continue

        reason = (
            "eligibility changed via background recalculation without a "
            "modified_at update; incremental sync never saw it"
            if row["eligibility_dirty"] else
            "downstream value no longer matches the CRM-derived mapping"
        )
        repaired = False
        if repair:
            from .models import DownstreamMember
            repaired_record = DownstreamMember(
                external_id=ext_id, email=row["email"], billing_status=expected_status,
                updated_at=_iso_now(), source_version=row["version"],
            )
            try:
                client.upsert(repaired_record)
                conn.execute(
                    """
                    UPDATE downstream_members SET billing_status = ?, updated_at = ?, source_version = ?
                    WHERE external_id = ?
                    """,
                    (expected_status, repaired_record.updated_at, row["version"], ext_id),
                )
                conn.execute(
                    "UPDATE crm_members SET eligibility_dirty = 0 WHERE external_id = ?",
                    (ext_id,),
                )
                conn.execute(
                    "INSERT INTO sync_log (correlation_id, external_id, outcome, attempts, detail, logged_at) "
                    "VALUES (?, ?, 'reconciliation_repair', 1, ?, ?)",
                    (correlation_id, ext_id, reason, _iso_now()),
                )
                repaired = True
                report.repaired += 1
            except (TransientDownstreamError, PermanentValidationError) as exc:
                reason = f"{reason}; repair attempt failed: {exc}"

        report.mismatches.append({
            "external_id": ext_id, "crm_status": row["status"], "expected": expected_status,
            "actual": actual_status, "reason": reason, "repaired": repaired,
        })

    report.quarantine_count = conn.execute(
        "SELECT COUNT(*) FROM quarantine WHERE resolved = 0"
    ).fetchone()[0]

    conn.commit()
    return report
