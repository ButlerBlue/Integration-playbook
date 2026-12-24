from __future__ import annotations

import pytest
from conftest import insert_crm_member, insert_downstream_row, make_member

from integration_lab import db
from integration_lab.downstream_client import FakeDownstreamClient
from integration_lab.sync import process_record, run_sync


def test_transient_failure_retries_then_succeeds_within_budget(conn):
    member = make_member("EXT-900", email="flaky@example.test")
    client = FakeDownstreamClient(failure_plan={
        "EXT-900": {"mode": "transient", "fail_count": 2, "retry_after": 0}
    })
    sleeps = []
    outcome = process_record(conn, client, member, correlation_id="corr-1",
                              sleep_fn=lambda s: sleeps.append(s), max_attempts=3)

    assert outcome == "applied"
    assert client.attempts_for("EXT-900") == 3
    assert len(sleeps) == 2, "must sleep between the two failed attempts, not before or after"
    assert len(client.upserted) == 1


def test_transient_failure_exceeding_retry_budget_is_quarantined(conn):
    member = make_member("EXT-901", email="toobroken@example.test")
    client = FakeDownstreamClient(failure_plan={
        "EXT-901": {"mode": "transient", "fail_count": 10, "retry_after": 0}
    })
    outcome = process_record(conn, client, member, correlation_id="corr-1",
                              sleep_fn=lambda s: None, max_attempts=3)

    assert outcome == "quarantined"
    assert client.attempts_for("EXT-901") == 3, "must stop retrying once max_attempts is reached"
    assert len(client.upserted) == 0
    q = conn.execute("SELECT reason FROM quarantine WHERE external_id = ?", ("EXT-901",)).fetchone()
    assert "retry budget" in q["reason"]

    # Quarantined records are not marked processed, so a future run with a
    # healthier downstream can pick this one back up rather than losing it.
    already = conn.execute(
        "SELECT 1 FROM processed_events WHERE external_id = ?", ("EXT-901",)
    ).fetchone()
    assert already is None


def test_permanent_validation_failure_is_quarantined_without_any_retry(conn):
    member = make_member("EXT-902", email="invalid@example.test")
    client = FakeDownstreamClient(failure_plan={"EXT-902": {"mode": "permanent"}})
    outcome = process_record(conn, client, member, correlation_id="corr-1",
                              sleep_fn=lambda s: (_ for _ in ()).throw(
                                  AssertionError("a permanent failure must never sleep/retry")
                              ))

    assert outcome == "quarantined"
    assert client.attempts_for("EXT-902") == 1, "a permanent failure must be tried exactly once"
    q = conn.execute("SELECT reason FROM quarantine WHERE external_id = ?", ("EXT-902",)).fetchone()
    assert "permanent" in q["reason"]


def test_unmapped_status_is_quarantined_and_never_retried_against_downstream(conn):
    member = make_member("EXT-903", email="archived@example.test", status="archived_unknown_status")
    client = FakeDownstreamClient()
    outcome = process_record(conn, client, member, correlation_id="corr-1")

    assert outcome == "quarantined"
    assert len(client.upserted) == 0, "an unmapped status must never reach the downstream client at all"
    q = conn.execute("SELECT reason FROM quarantine WHERE external_id = ?", ("EXT-903",)).fetchone()
    assert "unmapped lifecycle status" in q["reason"]


def test_crash_after_write_before_checkpoint_is_safe_to_replay(conn):
    """Simulate a process dying after a record was durably applied but
    before the cursor was persisted, then replay the same batch. Nothing
    should be double-applied, and the cursor still ends up advanced."""
    member_a = make_member("EXT-A1", email="a1@example.test", modified_at="2026-04-01T00:00:00Z")
    member_b = make_member("EXT-A2", email="a2@example.test", modified_at="2026-04-01T00:05:00Z")
    insert_crm_member(conn, member_a)
    insert_crm_member(conn, member_b)
    client = FakeDownstreamClient()

    # advance_cursor=False simulates the crash: both records are durably
    # applied (processed_events + downstream_members are committed), but
    # the cursor checkpoint is never written.
    crashed_run = run_sync(conn, client, advance_cursor=False)
    assert crashed_run.applied == 2
    assert len(client.upserted) == 2

    # Replay from the old (unmoved) cursor.
    replay = run_sync(conn, client, advance_cursor=True)

    assert replay.applied == 0
    assert replay.skipped_duplicate == 2, "replayed records must be recognized as already handled"
    assert len(client.upserted) == 2, "no record may be upserted twice because of the crash"

    last_modified_at, last_tie_breaker = db.get_cursor(conn)
    assert (last_modified_at, last_tie_breaker) == ("2026-04-01T00:05:00Z", "EXT-A2"), (
        "the cursor must now be advanced past both records, even though it "
        "was never persisted after the simulated crash"
    )


@pytest.mark.parametrize("max_attempts", [3, 1])
def test_lost_response_after_write_is_not_sent_again(conn, max_attempts):
    """The downstream accepts the write but the reply never arrives. The
    engine must confirm the write instead of sending it a second time,
    including when that was the last attempt in the retry budget."""
    member = make_member("EXT-904", email="lost@example.test")
    insert_crm_member(conn, member)
    client = FakeDownstreamClient(failure_plan={"EXT-904": {"mode": "lost_response"}})

    outcome = process_record(conn, client, member, correlation_id="corr-1",
                             max_attempts=max_attempts)

    assert outcome == "applied"
    assert len(client.upserted) == 1, "an accepted write must not be sent twice"
    assert client.attempts_for("EXT-904") == 1
    assert conn.execute("SELECT COUNT(*) FROM quarantine").fetchone()[0] == 0
    assert process_record(conn, client, member, correlation_id="corr-2") == "skipped_duplicate"
    assert len(client.upserted) == 1


@pytest.mark.parametrize("plan", [
    {"mode": "permanent"},
    {"mode": "transient", "fail_count": 10, "retry_after": 0},
])
def test_failed_send_keeps_the_legacy_row(conn, plan):
    """A legacy row matched by email is only replaced once the downstream
    write succeeds. A failed send must leave it where it was."""
    member = make_member("EXT-905", email="legacy@example.test")
    insert_crm_member(conn, member)
    insert_downstream_row(conn, external_id=None, email="legacy@example.test",
                          billing_status="active", updated_at="2026-01-01T00:00:00Z",
                          source_version=0)
    client = FakeDownstreamClient(failure_plan={"EXT-905": plan})

    outcome = process_record(conn, client, member, correlation_id="corr-1")

    assert outcome == "quarantined"
    rows = conn.execute("SELECT external_id FROM downstream_members WHERE email = ?",
                        ("legacy@example.test",)).fetchall()
    assert [r["external_id"] for r in rows] == [None], "the legacy row must survive a failed send"
