"""Data model for the Reliable Integration Lab.

Everything here is fictional: a made-up membership CRM syncing member
records into a made-up downstream billing system. No real vendor,
employer, or client appears anywhere in this package.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CrmMember:
    """A member record as the (fictional) CRM reports it.

    `external_id` is the stable, scoped identifier assigned once by the
    CRM and never reassigned. It is the only field this lab matches
    identity on. `email` is mutable and deliberately never used as a
    matching key (see adr/001-stable-identity.md).
    """

    external_id: str
    email: str
    first_name: str
    last_name: str
    status: str
    version: int
    modified_at: str  # ISO 8601 UTC
    eligibility_dirty: bool = False


@dataclass(frozen=True, slots=True)
class DownstreamMember:
    """A member record as the (fictional) downstream billing system holds it."""

    external_id: str | None
    email: str
    billing_status: str
    updated_at: str
    source_version: int


class MappingError(Exception):
    """Raised when a CRM record cannot be mapped to a downstream shape.

    This is a permanent, non-retryable error: retrying an unmapped
    status will never succeed on its own. The caller quarantines the
    record instead of retrying it.
    """


class TransientDownstreamError(Exception):
    """A downstream failure that is expected to clear on retry (429, 5xx)."""

    def __init__(self, message: str, retry_after: float | None = None):
        super().__init__(message)
        self.retry_after = retry_after


class PermanentValidationError(Exception):
    """A downstream failure that will not clear on retry (422-style)."""
