"""The sync engine: extraction, idempotent upsert, retry/quarantine,
and cursor advancement.

Design choices this module encodes (see the adr/ directory for the
full reasoning):

- Extraction re-reads an overlap window behind the cursor on every
  run, so two records that share an exact modified_at timestamp can
  never cause one of them to be skipped (adr/002).
- Idempotency is enforced by a durable `processed_events` record
  keyed on (external_id, version), not by trusting the caller not to
  resend something. A crash between writing a downstream record and
  advancing the cursor is expected and handled by replay, not avoided.
- A transient downstream failure is retried a bounded number of times;
  a permanent validation failure, an unmapped status, or an identity
  ambiguity is quarantined immediately and is never silently retried
  forever, silently defaulted, or silently merged (adr/003).
- Nothing routed through this module's logging ever carries email,
  name, or any other personal field. Only the external_id, an
  outcome, an attempt count, and a short diagnostic string are kept.
"""

from __future__ import annotations

import sqlite3
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

from . import db
from .downstream_client import FakeDownstreamClient
from .identity import ResolutionKind, resolve_identity
from .mapping import map_crm_to_downstream
from .models import CrmMember, MappingError, PermanentValidationError, TransientDownstreamError

DEFAULT_OVERLAP_SECONDS = 5
DEFAULT_MAX_ATTEMPTS = 3


def _iso_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse_iso(value: str) -> datetime:
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def _format_iso(value: datetime) -> str:
    return value.strftime("%Y-%m-%dT%H:%M:%SZ")


@dataclass
class SyncRunResult:
    correlation_id: str
    applied: int = 0
    skipped_duplicate: int = 0
    skipped_stale: int = 0
    linked_legacy: int = 0
    quarantined: int = 0
    last_seen: tuple[str, str] | None = None
    outcomes: list[tuple[str, str, str]] = field(default_factory=list)  # (external_id, outcome, detail)


def _log(conn: sqlite3.Connection, correlation_id: str, external_id: str | None,
          outcome: str, attempts: int, detail: str) -> None:
    conn.execute(
        "INSERT INTO sync_log (correlation_id, external_id, outcome, attempts, detail, logged_at) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (correlation_id, external_id, outcome, attempts, detail, _iso_now()),
    )


def _quarantine(conn: sqlite3.Connection, external_id: str | None, reason: str,
                 raw_value: str | None) -> None:
    conn.execute(
        "INSERT INTO quarantine (external_id, reason, raw_value, quarantined_at) "
        "VALUES (?, ?, ?, ?)",
        (external_id, reason, raw_value, _iso_now()),
    )


def extract_batch(conn: sqlite3.Connection,
                   overlap_seconds: int = DEFAULT_OVERLAP_SECONDS) -> list[CrmMember]:
    """Pull every CRM record modified at or after (cursor - overlap window),
    ordered by (modified_at, external_id) so processing order is
    deterministic and the tie-breaker is meaningful."""
    last_modified_at, _ = db.get_cursor(conn)
    threshold = _parse_iso(last_modified_at) - timedelta(seconds=overlap_seconds)
    rows = conn.execute(
        "SELECT * FROM crm_members WHERE modified_at >= ? ORDER BY modified_at, external_id",
        (_format_iso(threshold),),
    ).fetchall()
    return [
        CrmMember(
            external_id=r["external_id"], email=r["email"], first_name=r["first_name"],
            last_name=r["last_name"], status=r["status"], version=r["version"],
            modified_at=r["modified_at"], eligibility_dirty=bool(r["eligibility_dirty"]),
        )
        for r in rows
    ]


def process_record(conn: sqlite3.Connection, client: FakeDownstreamClient,
                    member: CrmMember, correlation_id: str,
                    sleep_fn=lambda seconds: None,
                    max_attempts: int = DEFAULT_MAX_ATTEMPTS) -> str:
    """Process one CRM record through identity resolution, mapping, the
    version policy, and the retry/quarantine upsert path. Returns the
    terminal outcome string. Never raises for an expected failure mode;
    every expected failure is logged and/or quarantined instead."""

    idempotency_key = f"{member.external_id}:{member.version}"
    already = conn.execute(
        "SELECT 1 FROM processed_events WHERE idempotency_key = ?", (idempotency_key,)
    ).fetchone()
    if already is not None:
        _log(conn, correlation_id, member.external_id, "skipped_duplicate", 0,
             "idempotency key already processed; no repeated side effect")
        return "skipped_duplicate"

    resolution = resolve_identity(conn, member)
    if resolution.kind is ResolutionKind.AMBIGUOUS:
        _quarantine(conn, member.external_id, "ambiguous identity match", resolution.detail)
        _log(conn, correlation_id, member.external_id, "quarantined", 0,
             f"ambiguous identity: {resolution.detail}")
        return "quarantined"

    try:
        downstream_record = map_crm_to_downstream(member)
    except MappingError as exc:
        _quarantine(conn, member.external_id, "unmapped lifecycle status", member.status)
        _log(conn, correlation_id, member.external_id, "quarantined", 0, str(exc))
        return "quarantined"

    existing = conn.execute(
        "SELECT source_version FROM downstream_members WHERE external_id = ?",
        (member.external_id,),
    ).fetchone()
    if existing is not None and member.version <= existing["source_version"]:
        _log(conn, correlation_id, member.external_id, "skipped_stale", 0,
             f"incoming version {member.version} <= downstream version "
             f"{existing['source_version']}; version policy prevented regression")
        conn.execute(
            "INSERT OR IGNORE INTO processed_events (idempotency_key, external_id, applied_at) "
            "VALUES (?, ?, ?)",
            (idempotency_key, member.external_id, _iso_now()),
        )
        return "skipped_stale"

    attempts = 0
    while True:
        attempts += 1
        try:
            client.upsert(downstream_record)
            break
        except TransientDownstreamError as exc:
            # A failed reply does not mean a failed write. Check before
            # resending, and before quarantining on the last attempt.
            if client.get(member.external_id) == downstream_record:
                break
            if attempts >= max_attempts:
                _quarantine(conn, member.external_id,
                            "transient downstream failure exceeded retry budget", str(exc))
                _log(conn, correlation_id, member.external_id, "quarantined", attempts, str(exc))
                return "quarantined"
            sleep_fn(exc.retry_after or (0.5 * attempts))
            continue
        except PermanentValidationError as exc:
            _quarantine(conn, member.external_id, "permanent downstream validation failure", str(exc))
            _log(conn, correlation_id, member.external_id, "quarantined", attempts, str(exc))
            return "quarantined"

    # Only after the write succeeds, so a failed send keeps the legacy row.
    if resolution.kind is ResolutionKind.LINKED_LEGACY_BY_EMAIL:
        conn.execute(
            "DELETE FROM downstream_members WHERE external_id IS NULL AND email = ?",
            (member.email,),
        )

    conn.execute(
        """
        INSERT INTO downstream_members (external_id, email, billing_status, updated_at, source_version)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(external_id) DO UPDATE SET
            email = excluded.email,
            billing_status = excluded.billing_status,
            updated_at = excluded.updated_at,
            source_version = excluded.source_version
        """,
        (downstream_record.external_id, downstream_record.email,
         downstream_record.billing_status, downstream_record.updated_at,
         downstream_record.source_version),
    )
    conn.execute(
        "INSERT OR IGNORE INTO processed_events (idempotency_key, external_id, applied_at) "
        "VALUES (?, ?, ?)",
        (idempotency_key, member.external_id, _iso_now()),
    )
    outcome = "applied" if resolution.kind is not ResolutionKind.LINKED_LEGACY_BY_EMAIL else "applied_linked_legacy"
    _log(conn, correlation_id, member.external_id, outcome, attempts,
         resolution.detail or "mapped and upserted")
    return outcome


def run_sync(conn: sqlite3.Connection, client: FakeDownstreamClient,
             overlap_seconds: int = DEFAULT_OVERLAP_SECONDS,
             max_attempts: int = DEFAULT_MAX_ATTEMPTS,
             sleep_fn=lambda seconds: None,
             advance_cursor: bool = True) -> SyncRunResult:
    correlation_id = str(uuid.uuid4())
    batch = extract_batch(conn, overlap_seconds=overlap_seconds)
    result = SyncRunResult(correlation_id=correlation_id)

    for member in batch:
        outcome = process_record(conn, client, member, correlation_id,
                                   sleep_fn=sleep_fn, max_attempts=max_attempts)
        result.outcomes.append((member.external_id, outcome, member.modified_at))
        if outcome in ("applied", "applied_linked_legacy"):
            result.applied += 1
        elif outcome == "skipped_duplicate":
            result.skipped_duplicate += 1
        elif outcome == "skipped_stale":
            result.skipped_stale += 1
        elif outcome == "quarantined":
            result.quarantined += 1
        if outcome == "applied_linked_legacy":
            result.linked_legacy += 1
        result.last_seen = (member.modified_at, member.external_id)

    if advance_cursor and result.last_seen is not None:
        db.set_cursor(conn, result.last_seen[0], result.last_seen[1])

    conn.commit()
    return result
