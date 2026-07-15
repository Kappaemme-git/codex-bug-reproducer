#!/usr/bin/env python3
"""Write a discovery-only or status-only evidence JSON object."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

STATUSES = [
    "REPRODUCED",
    "NOT_REPRODUCED",
    "NO_BUG_PROVEN",
    "INCONCLUSIVE",
    "STILL_FAILING",
    "FIX_UNVERIFIED",
    "FIX_REGRESSION",
    "FIX_PROVEN",
]


def load_capture(path: Path | None) -> dict[str, Any]:
    if path is None:
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Expected an object in {path}")
    return data


def build_evidence(
    status: str,
    reason: str,
    reproduction: str,
    full_suite: str,
    before: dict[str, Any],
    after: dict[str, Any],
) -> dict[str, Any]:
    same_command = True
    if before and after:
        same_command = before.get("command") == after.get("command")
    return {
        "schema_version": 1,
        "status": status,
        "reason": reason,
        "reproduction": reproduction,
        "full_suite": full_suite,
        "same_command": same_command,
        "before": before,
        "after": after,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--status", choices=STATUSES, required=True)
    parser.add_argument("--reason", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--reproduction",
        choices=["confirmed", "unconfirmed"],
        default="confirmed",
    )
    parser.add_argument(
        "--full-suite",
        choices=["passed", "failed", "not-run"],
        default="not-run",
    )
    parser.add_argument("--before", type=Path, default=None)
    parser.add_argument("--after", type=Path, default=None)
    args = parser.parse_args()

    before = load_capture(args.before)
    after = load_capture(args.after)
    evidence = build_evidence(
        args.status,
        args.reason,
        args.reproduction,
        args.full_suite,
        before,
        after,
    )
    output = args.output.expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(f"{args.status}: wrote {output}")


if __name__ == "__main__":
    main()
