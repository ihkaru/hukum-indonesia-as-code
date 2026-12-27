#!/usr/bin/env python3
"""Deterministic HITL governance, SoD, and automation-bias auditor.

Validates:
  1. `AGENTS.md` exists, stays concise (<= 150 lines), and contains no machine-local paths.
  2. `GEMINI.md` delegates cleanly to `AGENTS.md` (single source of truth).
  3. `audits/hitl_decisions.jsonl` entries satisfy schema, Separation of Duties
     (`author != reviewer`), and Cognitive Forcing Function (CFF) flags for strict planes.
  4. Automation-bias monitoring: warns if >= 10 non-seeded decisions show < 5%
     override/modify/reject rate.
"""

from __future__ import annotations

import argparse
import json
import re
import tempfile
from pathlib import Path
from typing import Any

VALID_ACTIONS = {"approve", "modify", "reject", "override"}
CHALLENGE_ACTIONS = {"modify", "reject", "override"}
STRICT_PLANES = {"corpus", "jurisprudence", "rules"}
LOCAL_PATH_RE = re.compile(r"(?:/root/|/home/[A-Za-z0-9._-]+/|~/\.gemini|/data/data/)")
REQUIRED_KEYS = {
    "decision_id",
    "decided_at",
    "target_uri",
    "plane",
    "author",
    "reviewer",
    "action",
    "provisional_judgment_recorded",
    "source_verified",
    "rationale",
    "seeded_error",
}


def validate_ledger_lines(lines: list[str]) -> tuple[list[str], list[str], dict[str, Any]]:
    errors: list[str] = []
    warnings: list[str] = []
    total_real = 0
    challenged_real = 0
    seeded_count = 0
    seen_ids: set[str] = set()

    for line_no, raw in enumerate(lines, start=1):
        stripped = raw.strip()
        if not stripped:
            continue
        try:
            entry = json.loads(stripped)
        except json.JSONDecodeError as exc:
            errors.append(f"hitl_decisions.jsonl:{line_no}: invalid JSON ({exc})")
            continue
        if not isinstance(entry, dict):
            errors.append(f"hitl_decisions.jsonl:{line_no}: entry must be a JSON object")
            continue

        missing = sorted(REQUIRED_KEYS - set(entry.keys()))
        if missing:
            errors.append(f"hitl_decisions.jsonl:{line_no}: missing required keys {missing}")
            continue

        did = str(entry["decision_id"])
        if did in seen_ids:
            errors.append(f"hitl_decisions.jsonl:{line_no}: duplicate decision_id '{did}'")
        seen_ids.add(did)

        author = str(entry["author"]).strip().lower()
        reviewer = str(entry["reviewer"]).strip().lower()
        if not author or not reviewer:
            errors.append(f"hitl_decisions.jsonl:{line_no}: empty author or reviewer")
        elif author == reviewer:
            errors.append(f"hitl_decisions.jsonl:{line_no}: SoD violation (author == reviewer == '{author}')")

        action = entry["action"]
        if action not in VALID_ACTIONS:
            errors.append(f"hitl_decisions.jsonl:{line_no}: invalid action '{action}'")

        plane = entry["plane"]
        if plane in STRICT_PLANES and action in {"approve", "modify"}:
            if entry["provisional_judgment_recorded"] is not True:
                errors.append(f"hitl_decisions.jsonl:{line_no}: CFF violation — provisional_judgment_recorded must be true")
            if entry["source_verified"] is not True:
                errors.append(f"hitl_decisions.jsonl:{line_no}: source_verified must be true for plane '{plane}'")

        if entry["seeded_error"] is True:
            seeded_count += 1
        else:
            total_real += 1
            if action in CHALLENGE_ACTIONS:
                challenged_real += 1

    override_rate = round(challenged_real / total_real, 4) if total_real > 0 else None
    if total_real >= 10 and override_rate is not None and override_rate < 0.05:
        warnings.append(
            f"automation_bias_warning: override/modify/reject rate is {override_rate:.2%} "
            f"across {total_real} non-seeded decisions (< 5%). Run manual sample audit."
        )

    return errors, warnings, {
        "decisions_real": total_real,
        "decisions_seeded": seeded_count,
        "challenged_real": challenged_real,
        "override_or_reject_rate": override_rate,
    }


def audit_hitl(root: Path) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []

    agents_md = root / "AGENTS.md"
    if not agents_md.exists():
        errors.append("Missing canonical AGENTS.md at repository root.")
    else:
        agents_text = agents_md.read_text(encoding="utf-8")
        line_count = len(agents_text.splitlines())
        if line_count > 150:
            warnings.append(f"AGENTS.md has {line_count} lines (> 150); consider trimming to avoid context bloat.")
        if LOCAL_PATH_RE.search(agents_text):
            errors.append("AGENTS.md contains non-portable machine-local path.")

    gemini_md = root / "GEMINI.md"
    if not gemini_md.exists():
        warnings.append("Missing GEMINI.md shim referencing AGENTS.md.")
    else:
        gtext = gemini_md.read_text(encoding="utf-8")
        if "AGENTS.md" not in gtext:
            errors.append("GEMINI.md does not reference AGENTS.md (single source of truth drift).")
        if LOCAL_PATH_RE.search(gtext):
            errors.append("GEMINI.md contains non-portable machine-local path.")

    ledger_path = root / "audits" / "hitl_decisions.jsonl"
    if not ledger_path.exists():
        errors.append("Missing audits/hitl_decisions.jsonl ledger.")
        stats: dict[str, Any] = {}
    else:
        l_err, l_warn, stats = validate_ledger_lines(ledger_path.read_text(encoding="utf-8").splitlines())
        errors.extend(l_err)
        warnings.extend(l_warn)

    return {"errors": errors, "warnings": warnings, "summary": stats}


def _run_self_test() -> int:
    # 1. Catch self-approval (SoD violation) & missing CFF on strict plane.
    bad_line = json.dumps({
        "decision_id": "HITL-BAD-1",
        "decided_at": "2026-12-28T00:00:00Z",
        "target_uri": "/akn/id/act/uud1945/1945-08-18/ind@2002-08-10#pasal_37",
        "plane": "rules",
        "author": "ihkaru",
        "reviewer": "ihkaru",
        "action": "approve",
        "provisional_judgment_recorded": False,
        "source_verified": False,
        "rationale": "looks fine",
        "seeded_error": False,
    })
    errs, _, _ = validate_ledger_lines([bad_line])
    assert any("SoD violation" in e for e in errs)
    assert any("CFF violation" in e for e in errs)
    assert any("source_verified" in e for e in errs)

    # 2. Detect automation-bias warning when 10 straight approvals occur with 0 challenges.
    ten_approvals = [
        json.dumps({
            "decision_id": f"HITL-{i}",
            "decided_at": "2026-12-28T00:00:00Z",
            "target_uri": "/akn/id/act/uud1945/1945-08-18/ind@2002-08-10#pasal_37",
            "plane": "rules",
            "author": "ai-agent",
            "reviewer": "ihkaru",
            "action": "approve",
            "provisional_judgment_recorded": True,
            "source_verified": True,
            "rationale": "checked",
            "seeded_error": False,
        })
        for i in range(10)
    ]
    errs, warns, stats = validate_ledger_lines(ten_approvals)
    assert not errs
    assert stats["override_or_reject_rate"] == 0.0
    assert any("automation_bias_warning" in w for w in warns)

    # 3. Healthy repo stub check.
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        (tmp / "audits").mkdir()
        (tmp / "AGENTS.md").write_text("# AGENTS\nPortable rules.\n", encoding="utf-8")
        (tmp / "GEMINI.md").write_text("@AGENTS.md\n", encoding="utf-8")
        (tmp / "audits" / "hitl_decisions.jsonl").write_text("", encoding="utf-8")
        res = audit_hitl(tmp)
        assert not res["errors"] and not res["warnings"]
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit HITL ledger, SoD, CFF flags, and AGENTS.md integrity.")
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[2]), help="Repository root.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    parser.add_argument("--self-test", action="store_true", help="Run self-tests.")
    args = parser.parse_args(argv)

    if args.self_test:
        rc = _run_self_test()
        print(json.dumps({"self_test": "pass"}) if args.json else "self-test: PASS")
        return rc

    res = audit_hitl(Path(args.root).resolve())
    exit_code = 1 if res["errors"] else 0
    res["exit_code"] = exit_code
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        for e in res["errors"]:
            print(f"ERROR: {e}")
        for w in res["warnings"]:
            print(f"WARN: {w}")
        print(f"Summary: {res['summary']} exit={exit_code}")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
