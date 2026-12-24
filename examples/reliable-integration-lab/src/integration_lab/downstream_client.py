"""A fake downstream billing API client.

No real HTTP server backs this; `sync.py` depends only on this
protocol-shaped class, so a real client could be substituted later
without changing the sync engine. Failure injection is configured
per external_id from fixtures/failure_scenarios.json, so tests can
reproduce a transient-then-success sequence or a permanent failure
deterministically instead of depending on real network flakiness.
"""

from __future__ import annotations

from .models import DownstreamMember, PermanentValidationError, TransientDownstreamError


class FakeDownstreamClient:
    def __init__(self, failure_plan: dict[str, dict] | None = None):
        """failure_plan: {external_id: {"mode": "transient"|"permanent",
        "fail_count": N}}. A "transient" entry fails the first
        `fail_count` calls with TransientDownstreamError, then succeeds.
        A "permanent" entry always raises PermanentValidationError. A
        "lost_response" entry accepts the first write, then raises
        TransientDownstreamError as if the reply never arrived.
        """
        self._failure_plan = failure_plan or {}
        self._attempt_counts: dict[str, int] = {}
        self.upserted: list[DownstreamMember] = []

    def upsert(self, record: DownstreamMember) -> None:
        plan = self._failure_plan.get(record.external_id or "")
        attempts_so_far = self._attempt_counts.get(record.external_id or "", 0)
        self._attempt_counts[record.external_id or ""] = attempts_so_far + 1

        if plan is not None:
            if plan["mode"] == "permanent":
                raise PermanentValidationError(
                    f"downstream rejected {record.external_id}: simulated permanent validation failure"
                )
            if plan["mode"] == "transient" and attempts_so_far < plan.get("fail_count", 1):
                raise TransientDownstreamError(
                    f"downstream returned a simulated transient failure for {record.external_id} "
                    f"(attempt {attempts_so_far + 1})",
                    retry_after=plan.get("retry_after", 0.0),
                )

        self.upserted.append(record)

        # The write was accepted, but the first reply never reaches the caller.
        if plan is not None and plan["mode"] == "lost_response" and attempts_so_far == 0:
            raise TransientDownstreamError(
                f"no response after write for {record.external_id}", retry_after=0.0
            )

    def get(self, external_id: str) -> DownstreamMember | None:
        """Latest record the downstream holds for this ID, if any."""
        for record in reversed(self.upserted):
            if record.external_id == external_id:
                return record
        return None

    def attempts_for(self, external_id: str) -> int:
        return self._attempt_counts.get(external_id, 0)
