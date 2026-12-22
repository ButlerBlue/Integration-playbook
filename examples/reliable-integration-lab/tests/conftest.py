from __future__ import annotations

import sqlite3

import pytest

from integration_lab import db
from integration_lab.models import CrmMember


@pytest.fixture
def conn() -> sqlite3.Connection:
    c = db.connect(":memory:")
    db.init_schema(c)
    yield c
    c.close()


def insert_crm_member(conn: sqlite3.Connection, member: CrmMember) -> None:
    conn.execute(
        """
        INSERT INTO crm_members (external_id, email, first_name, last_name, status,
                                  version, modified_at, eligibility_dirty)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (member.external_id, member.email, member.first_name, member.last_name,
         member.status, member.version, member.modified_at, int(member.eligibility_dirty)),
    )
    conn.commit()


def insert_downstream_row(conn: sqlite3.Connection, *, external_id: str | None, email: str,
                           billing_status: str, updated_at: str, source_version: int) -> None:
    conn.execute(
        """
        INSERT INTO downstream_members (external_id, email, billing_status, updated_at, source_version)
        VALUES (?, ?, ?, ?, ?)
        """,
        (external_id, email, billing_status, updated_at, source_version),
    )
    conn.commit()


def make_member(external_id: str, email: str = "member@example.test", status: str = "active",
                 version: int = 1, modified_at: str = "2026-01-01T00:00:00Z",
                 eligibility_dirty: bool = False, first_name: str = "Test",
                 last_name: str = "Member") -> CrmMember:
    return CrmMember(
        external_id=external_id, email=email, first_name=first_name, last_name=last_name,
        status=status, version=version, modified_at=modified_at,
        eligibility_dirty=eligibility_dirty,
    )
