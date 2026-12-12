from __future__ import annotations

from conftest import insert_crm_member, insert_downstream_row, make_member

from integration_lab.identity import ResolutionKind, resolve_identity


def test_new_record_has_no_downstream_row(conn):
    member = make_member("EXT-1", email="new@example.test")
    resolution = resolve_identity(conn, member)
    assert resolution.kind is ResolutionKind.NEW_RECORD


def test_matched_by_external_id_when_downstream_row_already_keyed(conn):
    member = make_member("EXT-2", email="known@example.test")
    insert_downstream_row(conn, external_id="EXT-2", email="known@example.test",
                           billing_status="billable", updated_at="2026-01-01T00:00:00Z",
                           source_version=1)
    resolution = resolve_identity(conn, member)
    assert resolution.kind is ResolutionKind.MATCHED_BY_EXTERNAL_ID


def test_links_single_legacy_candidate_by_email(conn):
    member = make_member("EXT-3", email="legacy@example.test")
    insert_downstream_row(conn, external_id=None, email="legacy@example.test",
                           billing_status="billable", updated_at="2025-01-01T00:00:00Z",
                           source_version=0)
    resolution = resolve_identity(conn, member)
    assert resolution.kind is ResolutionKind.LINKED_LEGACY_BY_EMAIL


def test_ambiguous_when_multiple_legacy_rows_share_email(conn):
    member = make_member("EXT-4", email="crowded@example.test")
    insert_downstream_row(conn, external_id=None, email="crowded@example.test",
                           billing_status="billable", updated_at="2025-01-01T00:00:00Z",
                           source_version=0)
    insert_downstream_row(conn, external_id=None, email="crowded@example.test",
                           billing_status="non_billable", updated_at="2025-02-01T00:00:00Z",
                           source_version=0)
    resolution = resolve_identity(conn, member)
    assert resolution.kind is ResolutionKind.AMBIGUOUS
    assert "2 unlinked" in resolution.detail


def test_ambiguous_when_household_email_shared_by_another_current_member(conn):
    # One legacy candidate exists, but a second *current* CRM member also
    # uses this email: linking would be a guess, so it must fail closed.
    insert_downstream_row(conn, external_id=None, email="shared.household@example.test",
                           billing_status="billable", updated_at="2025-01-01T00:00:00Z",
                           source_version=0)
    member_a = make_member("EXT-5A", email="shared.household@example.test")
    member_b = make_member("EXT-5B", email="shared.household@example.test")
    insert_crm_member(conn, member_b)

    resolution = resolve_identity(conn, member_a)
    assert resolution.kind is ResolutionKind.AMBIGUOUS
    assert "shared with another current CRM member" in resolution.detail


def test_never_matches_on_email_alone_without_ambiguity_check(conn):
    # Sanity check on the rule this module exists to enforce: a record
    # with no downstream row and no legacy email match is NEW_RECORD,
    # never silently treated as a match because the email merely exists
    # somewhere else in the downstream table under a different purpose.
    insert_downstream_row(conn, external_id="EXT-OTHER", email="unrelated@example.test",
                           billing_status="billable", updated_at="2025-01-01T00:00:00Z",
                           source_version=1)
    member = make_member("EXT-6", email="different@example.test")
    resolution = resolve_identity(conn, member)
    assert resolution.kind is ResolutionKind.NEW_RECORD
