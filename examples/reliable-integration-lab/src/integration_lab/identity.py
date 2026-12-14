"""Identity resolution: deciding which downstream row a CRM record is.

The rule this module exists to enforce: match on the CRM's stable,
scoped `external_id`, never on email. Email is a login label and a
contact channel, not a durable identity key (see
adr/001-stable-identity.md). The one place email appears here at all
is resolving *legacy* downstream rows that predate the external_id
being populated. Even there, if more than one CRM member shares that
email, this fails closed: it quarantines the ambiguity rather than
picking either candidate.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from enum import Enum

from .models import CrmMember


class ResolutionKind(Enum):
    MATCHED_BY_EXTERNAL_ID = "matched_by_external_id"
    LINKED_LEGACY_BY_EMAIL = "linked_legacy_by_email"
    NEW_RECORD = "new_record"
    AMBIGUOUS = "ambiguous"


@dataclass(frozen=True, slots=True)
class IdentityResolution:
    kind: ResolutionKind
    external_id: str
    detail: str | None = None


def resolve_identity(conn: sqlite3.Connection, member: CrmMember) -> IdentityResolution:
    existing = conn.execute(
        "SELECT external_id FROM downstream_members WHERE external_id = ?",
        (member.external_id,),
    ).fetchone()
    if existing is not None:
        return IdentityResolution(ResolutionKind.MATCHED_BY_EXTERNAL_ID, member.external_id)

    # No row keyed by external_id yet. Before treating this as brand new,
    # check for a legacy row that predates external_id population and is
    # only identifiable by email.
    legacy_rows = conn.execute(
        "SELECT external_id, email FROM downstream_members "
        "WHERE external_id IS NULL AND email = ?",
        (member.email,),
    ).fetchall()

    if not legacy_rows:
        return IdentityResolution(ResolutionKind.NEW_RECORD, member.external_id)

    if len(legacy_rows) > 1:
        return IdentityResolution(
            ResolutionKind.AMBIGUOUS,
            member.external_id,
            detail=(
                f"{len(legacy_rows)} unlinked legacy downstream rows share email "
                f"{member.email!r}; cannot determine which one is this member "
                "without a human decision"
            ),
        )

    # Exactly one legacy candidate. But a shared household email is a real
    # pattern in membership data: confirm no *other current CRM member*
    # also uses this email before linking, since that would make the link
    # a guess dressed up as a match.
    other_crm_members_sharing_email = conn.execute(
        "SELECT COUNT(*) FROM crm_members WHERE email = ? AND external_id != ?",
        (member.email, member.external_id),
    ).fetchone()[0]

    if other_crm_members_sharing_email > 0:
        return IdentityResolution(
            ResolutionKind.AMBIGUOUS,
            member.external_id,
            detail=(
                f"email {member.email!r} is shared with another current CRM member; "
                "linking the legacy row by email would be a guess"
            ),
        )

    return IdentityResolution(
        ResolutionKind.LINKED_LEGACY_BY_EMAIL,
        member.external_id,
        detail="linked one unlinked legacy downstream row by email; no ambiguity found",
    )
