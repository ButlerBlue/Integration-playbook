"""Versioned mapping contract: CRM member -> downstream billing record.

The mapping is versioned (`MAPPING_VERSION`) because the lesson this
lab exists to demonstrate is that status mappings are a product
decision, not an incidental detail: changing one without a version
bump is how a sync silently starts billing (or un-billing) the wrong
people. See contracts/member.schema.json for the shape this produces,
and adr/001-stable-identity.md for why identity matching is handled
separately in identity.py rather than folded in here.
"""

from __future__ import annotations

from .models import CrmMember, DownstreamMember, MappingError

MAPPING_VERSION = "1.0.0"

# Every lifecycle status the fictional CRM is known to emit, mapped to a
# fictional billing status. A status not in this table is not guessed
# at: it is a MappingError, and the caller quarantines the record.
#
# "pending_resignation" deliberately maps to a non-billing status with
# a balance-owed variant, rather than being treated as still-billable
# by default. That is the one lesson this lab's mapping table encodes
# on purpose: a status most sync logic would otherwise pass straight
# through as "still active" is the one most likely to overbill someone
# who has already given notice.
STATUS_MAP: dict[str, str] = {
    "active": "billable",
    "lapsed": "non_billable",
    "suspended": "non_billable",
    "pending_resignation": "non_billable",
    "pending_resignation_balance_owed": "non_billable_balance_owed",
}


def map_status(raw_status: str) -> str:
    try:
        return STATUS_MAP[raw_status]
    except KeyError as exc:
        raise MappingError(
            f"no mapping for CRM status {raw_status!r} (mapping version {MAPPING_VERSION})"
        ) from exc


def map_crm_to_downstream(member: CrmMember) -> DownstreamMember:
    """Transform a CRM record into the downstream shape. Raises MappingError
    for an unrecognized status; the caller is responsible for quarantining
    rather than retrying, since retrying will not change the outcome."""
    billing_status = map_status(member.status)
    return DownstreamMember(
        external_id=member.external_id,
        email=member.email,
        billing_status=billing_status,
        updated_at=member.modified_at,
        source_version=member.version,
    )


def to_wire_dict(record: DownstreamMember) -> dict:
    """The over-the-wire shape described by contracts/member.schema.json.
    Nothing in this lab actually serializes to JSON for transport, since
    FakeDownstreamClient takes the dataclass directly, but this is what a
    real HTTP client would send, with the mapping_version the schema
    requires."""
    return {
        "external_id": record.external_id,
        "email": record.email,
        "billing_status": record.billing_status,
        "updated_at": record.updated_at,
        "source_version": record.source_version,
        "mapping_version": MAPPING_VERSION,
    }
