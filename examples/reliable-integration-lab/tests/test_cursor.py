from __future__ import annotations

from conftest import insert_crm_member, make_member

from integration_lab.downstream_client import FakeDownstreamClient
from integration_lab.sync import extract_batch, process_record, run_sync


def test_equal_modified_at_timestamps_are_both_processed_in_one_run(conn):
    same_time = "2026-03-01T00:00:00Z"
    member_a = make_member("EXT-A", email="a@example.test", modified_at=same_time)
    member_b = make_member("EXT-B", email="b@example.test", modified_at=same_time)
    insert_crm_member(conn, member_a)
    insert_crm_member(conn, member_b)

    client = FakeDownstreamClient()
    result = run_sync(conn, client)

    assert result.applied == 2
    # Deterministic tie-break order: (modified_at, external_id).
    assert [o[0] for o in result.outcomes] == ["EXT-A", "EXT-B"]
    assert result.last_seen == (same_time, "EXT-B")


def test_overlap_window_rescues_a_late_arriving_earlier_timestamp(conn):
    ahead = make_member("EXT-400", email="ahead@example.test", modified_at="2026-03-01T00:00:10Z")
    insert_crm_member(conn, ahead)
    client = FakeDownstreamClient()
    first = run_sync(conn, client, overlap_seconds=5)
    assert first.applied == 1

    # A record whose write becomes visible to this process only after the
    # cursor already advanced past its timestamp (e.g. replication lag).
    late = make_member("EXT-401", email="late@example.test", modified_at="2026-03-01T00:00:08Z")
    insert_crm_member(conn, late)

    # Without an overlap window, this record would already be behind the
    # cursor and invisible to extraction -- silently lost.
    batch_no_overlap = extract_batch(conn, overlap_seconds=0)
    assert "EXT-401" not in [m.external_id for m in batch_no_overlap], (
        "sanity check: with zero overlap the late record is excluded, "
        "which is exactly the failure mode the overlap window prevents"
    )

    second = run_sync(conn, client, overlap_seconds=5)
    assert any(ext_id == "EXT-401" and outcome == "applied" for ext_id, outcome, _ in second.outcomes), (
        "the overlap window must re-include a record whose timestamp falls "
        "behind the cursor before sync ever saw it"
    )


def test_older_event_arriving_after_newer_is_rejected_not_applied(conn):
    member_v2 = make_member("EXT-500", email="v2@example.test", status="active",
                             version=2, modified_at="2026-03-01T00:00:00Z")
    insert_crm_member(conn, member_v2)
    client = FakeDownstreamClient()
    result = process_record(conn, client, member_v2, correlation_id="corr-1")
    assert result == "applied"
    assert client.upserted[-1].billing_status == "billable"

    # An older version of the same record, delivered out of order after the
    # newer one already landed. This must never regress the downstream state.
    stale_event = make_member("EXT-500", email="v2@example.test", status="lapsed",
                               version=1, modified_at="2026-02-01T00:00:00Z")
    outcome = process_record(conn, client, stale_event, correlation_id="corr-2")

    assert outcome == "skipped_stale"
    current = conn.execute(
        "SELECT billing_status, source_version FROM downstream_members WHERE external_id = ?",
        ("EXT-500",),
    ).fetchone()
    assert current["billing_status"] == "billable", "a stale event must never overwrite a newer state"
    assert current["source_version"] == 2
