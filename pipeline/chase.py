#!/usr/bin/env python3
"""Helpers for the TRADITECH chase agent (validate + rebuild)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEADS = ROOT / "pipeline" / "leads.json"
REQUIRED = {
    "id",
    "company",
    "company_type",
    "location",
    "fit_score",
    "urgency",
    "status",
    "source",
    "project_signal",
    "created_at",
    "updated_at",
}
STATUSES = {
    "new",
    "qualified",
    "contacted",
    "meeting",
    "proposal",
    "won",
    "lost",
    "nurture",
    "obsolete",
}


def validate() -> list[str]:
    data = json.loads(LEADS.read_text(encoding="utf-8"))
    errs: list[str] = []
    ids: set[str] = set()
    for i, lead in enumerate(data.get("leads", [])):
        missing = REQUIRED - set(lead)
        if missing:
            errs.append(f"lead[{i}] missing {sorted(missing)}")
        lid = lead.get("id")
        if lid in ids:
            errs.append(f"duplicate id {lid}")
        ids.add(lid)
        if lead.get("status") not in STATUSES:
            errs.append(f"{lid}: bad status {lead.get('status')}")
        score = lead.get("fit_score")
        if not isinstance(score, int) or not 0 <= score <= 100:
            errs.append(f"{lid}: fit_score must be 0–100 int")
    return errs


def main(argv: list[str]) -> int:
    cmd = argv[1] if len(argv) > 1 else "check"
    if cmd == "check":
        errs = validate()
        if errs:
            print("INVALID:")
            for e in errs:
                print(" -", e)
            return 1
        data = json.loads(LEADS.read_text(encoding="utf-8"))
        print(f"OK — {len(data.get('leads', []))} leads")
        return 0
    if cmd == "rebuild":
        errs = validate()
        if errs:
            print("INVALID — fix before rebuild:")
            for e in errs:
                print(" -", e)
            return 1
        from build_board import main as build_main

        return build_main()
    print("usage: chase.py [check|rebuild]")
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
