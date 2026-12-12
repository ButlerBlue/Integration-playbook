from __future__ import annotations

from conftest import insert_crm_member, insert_downstream_row, make_member

from integration_lab.downstream_client import FakeDownstreamClient
from integration_lab.reconcile import reconcile
from integration_lab.sync import run_sync


def test_reconciliation_catches_eligibility_drift_invisible_to_incremental_sync(conn):
    # A member originally synced while active...
    member = make_member("EXT-600", email="drift@example.test", status="active",
                          version=1, modified_at="2026-01-01T00:00:00Z")
    insert_crm_member(conn, member)
    client = FakeDownstreamClient()
    first = run_sync(conn, client)
    assert first.applied == 1

    # ...then a background eligibility recalculation changes their status
    # WITHOUT bumping modified_at or version -- the exact pattern that is
    # invisible to a modified_at-driven incremental sync.
    conn.execute(
        "UPDATE crm_members SET status = 'lapsed', eligibility_dirty = 1 WHERE external_id = ?",
        ("EXT-600",),
    )
    conn.commit()

    # Prove it really is invisible to sync: a second incremental run finds
    # nothing new to do for this record.
    second = run_sync(conn, client)
    assert second.applied == 0
    assert second.skipped_duplicate == 1

    # Reconciliation, a full-table comparison, is what catches it.
    report = reconcile(conn, client, repair=False)
    assert len(report.mismatches) == 1
    mismatch = report.mismatches[0]
    assert mismatch["external_id"] == "EXT-600"
    assert mismatch["expected"] == "non_billable"
    assert mismatch["actual"] == "billable"
    assert mismatch["repaired"] is False

    # Without repair, the downstream row and the dirty flag are untouched.
    row = conn.execute(
        "SELECT billing_status FROM downstream_members WHERE external_id = ?", ("EXT-600",)
    ).fetchone()
    assert row["billing_status"] == "billable"


def test_reconciliation_repair_mode_fixes_the_drift_and_clears_the_flag(conn):
    member = make_member("EXT-601", email="repair@example.test", status="active",
                          version=1, modified_at="2026-01-01T00:00:00Z")
    insert_crm_member(conn, member)
    client = FakeDownstreamClient()
    run_sync(conn, client)
    conn.execute(
        "UPDATE crm_members SET status = 'suspended', eligibility_dirty = 1 WHERE external_id = ?",
        ("EXT-601",),
    )
    conn.commit()

    report = reconcile(conn, client, repair=True)
    assert report.repaired == 1
    assert report.mismatches[0]["repaired"] is True

    row = conn.execute(
        "SELECT billing_status FROM downstream_members WHERE external_id = ?", ("EXT-601",)
    ).fetchone()
    assert row["billing_status"] == "non_billable"
    dirty = conn.execute(
        "SELECT eligibility_dirty FROM crm_members WHERE external_id = ?", ("EXT-601",)
    ).fetchone()
    assert dirty["eligibility_dirty"] == 0


def test_reconciliation_flags_source_only_and_downstream_only_records(conn):
    never_synced = make_member("EXT-700", email="never@example.test")
    insert_crm_member(conn, never_synced)
    insert_downstream_row(conn, external_id="EXT-9999", email="orphan@example.test",
                           billing_status="billable", updated_at="2026-01-01T00:00:00Z",
                           source_version=1)

    client = FakeDownstreamClient()
    report = reconcile(conn, client, repair=False)

    assert "EXT-700" in report.source_only
    assert "EXT-9999" in report.downstream_only


def test_reconciliation_does_not_reflag_already_known_unmapped_status(conn):
    # Synced normally first, so a downstream row exists...
    weird = make_member("EXT-800", email="weird@example.test", status="active",
                         version=1, modified_at="2026-01-01T00:00:00Z")
    insert_crm_member(conn, weird)
    client = FakeDownstreamClient()
    run_sync(conn, client)

    # ...then its status drifts to a value the mapping table has never
    # heard of. This is sync's problem to quarantine on its next pass;
    # reconciliation should not also report it as a billing-status
    # mismatch it can't even compute an expected value for.
    conn.execute(
        "UPDATE crm_members SET status = 'not_a_real_status' WHERE external_id = ?",
        ("EXT-800",),
    )
    conn.commit()

    report = reconcile(conn, client, repair=False)
    assert all(m["external_id"] != "EXT-800" for m in report.mismatches)
