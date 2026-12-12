"""Command-line entry point.

    python -m integration_lab init
    python -m integration_lab load-fixtures
    python -m integration_lab sync
    python -m integration_lab reconcile [--repair]
    python -m integration_lab quarantine
    python -m integration_lab reset

All commands operate on ./lab.db by default; pass --db PATH to use
another file.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import db
from .downstream_client import FakeDownstreamClient
from .reconcile import reconcile
from .sync import run_sync

PACKAGE_DIR = Path(__file__).resolve().parent.parent.parent
FIXTURES_DIR = PACKAGE_DIR / "fixtures"


def cmd_init(args: argparse.Namespace) -> None:
    conn = db.connect(args.db)
    db.init_schema(conn)
    print(f"Initialized schema in {args.db}")


def cmd_reset(args: argparse.Namespace) -> None:
    conn = db.connect(args.db)
    db.reset_schema(conn)
    print(f"Reset schema in {args.db}")


def cmd_load_fixtures(args: argparse.Namespace) -> None:
    conn = db.connect(args.db)
    db.init_schema(conn)

    crm_rows = json.loads((FIXTURES_DIR / "crm_members.json").read_text())
    for m in crm_rows:
        conn.execute(
            """
            INSERT INTO crm_members (external_id, email, first_name, last_name, status,
                                      version, modified_at, eligibility_dirty)
            VALUES (:external_id, :email, :first_name, :last_name, :status,
                    :version, :modified_at, :eligibility_dirty)
            ON CONFLICT(external_id) DO UPDATE SET
                email=excluded.email, first_name=excluded.first_name, last_name=excluded.last_name,
                status=excluded.status, version=excluded.version, modified_at=excluded.modified_at,
                eligibility_dirty=excluded.eligibility_dirty
            """,
            {**m, "eligibility_dirty": int(m.get("eligibility_dirty", False))},
        )

    downstream_rows = json.loads((FIXTURES_DIR / "downstream_members.json").read_text())
    for d in downstream_rows:
        conn.execute(
            """
            INSERT INTO downstream_members (external_id, email, billing_status, updated_at, source_version)
            VALUES (:external_id, :email, :billing_status, :updated_at, :source_version)
            """,
            d,
        )

    conn.commit()
    print(f"Loaded {len(crm_rows)} CRM member(s) and {len(downstream_rows)} downstream record(s) into {args.db}")


def _load_failure_plan() -> dict:
    scenarios = json.loads((FIXTURES_DIR / "failure_scenarios.json").read_text())
    return scenarios.get("failure_plan", {})


def cmd_sync(args: argparse.Namespace) -> None:
    conn = db.connect(args.db)
    client = FakeDownstreamClient(failure_plan=_load_failure_plan() if args.inject_failures else None)
    result = run_sync(conn, client)
    print(f"Sync run {result.correlation_id}")
    print(f"  applied:           {result.applied} (of which linked-legacy: {result.linked_legacy})")
    print(f"  skipped duplicate: {result.skipped_duplicate}")
    print(f"  skipped stale:     {result.skipped_stale}")
    print(f"  quarantined:       {result.quarantined}")


def cmd_reconcile(args: argparse.Namespace) -> None:
    conn = db.connect(args.db)
    client = FakeDownstreamClient(failure_plan=_load_failure_plan() if args.inject_failures else None)
    report = reconcile(conn, client, repair=args.repair)
    markdown = report.to_markdown()
    print(markdown)
    if args.out:
        Path(args.out).write_text(markdown)
        print(f"\nWritten to {args.out}", file=sys.stderr)


def cmd_quarantine(args: argparse.Namespace) -> None:
    conn = db.connect(args.db)
    rows = conn.execute(
        "SELECT id, external_id, reason, raw_value, quarantined_at, resolved FROM quarantine ORDER BY id"
    ).fetchall()
    if not rows:
        print("Quarantine is empty.")
        return
    for r in rows:
        status = "resolved" if r["resolved"] else "open"
        print(f"[{status}] #{r['id']} {r['external_id']}: {r['reason']} ({r['raw_value']}) at {r['quarantined_at']}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="integration_lab")
    parser.add_argument("--db", default="lab.db", help="SQLite file path (default: ./lab.db)")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("init").set_defaults(func=cmd_init)
    sub.add_parser("reset").set_defaults(func=cmd_reset)
    sub.add_parser("load-fixtures").set_defaults(func=cmd_load_fixtures)

    p_sync = sub.add_parser("sync")
    p_sync.add_argument("--inject-failures", action="store_true",
                         help="apply fixtures/failure_scenarios.json to this run")
    p_sync.set_defaults(func=cmd_sync)

    p_reconcile = sub.add_parser("reconcile")
    p_reconcile.add_argument("--repair", action="store_true", help="apply fixes for mismatches found")
    p_reconcile.add_argument("--inject-failures", action="store_true")
    p_reconcile.add_argument("--out", help="write the report to this path as well as stdout")
    p_reconcile.set_defaults(func=cmd_reconcile)

    sub.add_parser("quarantine").set_defaults(func=cmd_quarantine)

    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
