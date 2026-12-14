from __future__ import annotations

from conftest import insert_crm_member, make_member

from integration_lab.downstream_client import FakeDownstreamClient
from integration_lab.sync import process_record, run_sync


def test_duplicate_event_is_skipped_not_reapplied(conn):
    member = make_member("EXT-100", email="dup@example.test", status="active", version=1)
    insert_crm_member(conn, member)
    client = FakeDownstreamClient()

    first = process_record(conn, client, member, correlation_id="corr-1")
    assert first == "applied"
    assert len(client.upserted) == 1

    # The exact same event (same external_id, same version) delivered again.
    second = process_record(conn, client, member, correlation_id="corr-2")
    assert second == "skipped_duplicate"
    assert len(client.upserted) == 1, "a duplicate event must never cause a second upsert"


def test_full_sync_run_is_idempotent_across_two_runs_with_no_new_data(conn):
    # Both within the default overlap window of each other, so both are
    # guaranteed to be re-extracted on the next run regardless of overlap
    # width -- isolating the thing this test actually checks: that
    # re-extraction never causes a re-upsert.
    members = [
        make_member("EXT-200", email="a@example.test", version=1, modified_at="2026-02-01T00:00:00Z"),
        make_member("EXT-201", email="b@example.test", version=1, modified_at="2026-02-01T00:00:02Z"),
    ]
    for m in members:
        insert_crm_member(conn, m)
    client = FakeDownstreamClient()

    first_result = run_sync(conn, client)
    assert first_result.applied == 2
    assert len(client.upserted) == 2

    second_result = run_sync(conn, client)
    assert second_result.applied == 0
    assert second_result.skipped_duplicate == 2
    assert len(client.upserted) == 2, "re-running sync with no new data must not re-upsert anything"
