#!/usr/bin/env python3
"""Unified deterministic audit runner for `hukum-indonesia-as-code`.

Executes:
  1. Bitemporal, lineage DAG, source_uri & proposal-quarantine audit
  2. Game-theory voting-power & Pasal 37 quorum self-tests
  3. Becker enforcement-deterrence self-tests
  4. Optional `opa check --strict` / `opa test` when `opa` is on PATH
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


def _run_step(name: str, cmd: list[str], optional: bool = False) -> dict[str, Any]:
    if optional and shutil.which(cmd[0]) is None:
        return {"step": name, "status": "skipped", "reason": f"'{cmd[0]}' not found on PATH"}
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    return {
        "step": name,
        "status": "pass" if proc.returncode == 0 else "fail",
        "exit_code": proc.returncode,
        "stdout": proc.stdout.strip(),
        "stderr": proc.stderr.strip(),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run all deterministic audits for hukum-indonesia-as-code.")
    parser.add_argument("--json", action="store_true", help="Emit JSON summary.")
    args = parser.parse_args(argv)

    root = Path(__file__).resolve().parents[1]
    py = sys.executable

    steps = [
        _run_step("legal_graph_audit", [py, str(root / "analysis/graph/legal_graph_audit.py"), "--root", str(root), "--json"]),
        _run_step("legal_graph_self_test", [py, str(root / "analysis/graph/legal_graph_audit.py"), "--self-test", "--json"]),
        _run_step("uud_metrics_self_test", [py, str(root / "analysis/graph/uud_delegation_metrics.py"), "--self-test", "--json"]),
        _run_step("roadmap_audit", [py, str(root / "analysis/graph/roadmap_scheduler.py"), "--root", str(root), "--audit", "--json"]),
        _run_step("roadmap_self_test", [py, str(root / "analysis/graph/roadmap_scheduler.py"), "--self-test", "--json"]),
        _run_step("hitl_audit", [py, str(root / "analysis/governance/hitl_audit.py"), "--root", str(root), "--json"]),
        _run_step("hitl_self_test", [py, str(root / "analysis/governance/hitl_audit.py"), "--self-test", "--json"]),
        _run_step("hitl_review_self_test", [py, str(root / "scripts/hitl_review.py"), "--self-test"]),
        _run_step("voting_power_self_test", [py, str(root / "analysis/game-theory/voting_power_and_quorum.py"), "--self-test", "--json"]),
        _run_step("deterrence_self_test", [py, str(root / "analysis/game-theory/enforcement_deterrence.py"), "--self-test", "--json"]),
        _run_step("opa_check_strict", ["opa", "check", "--strict", str(root / "rules")], optional=True),
        _run_step("opa_test", ["opa", "test", str(root / "rules")], optional=True),
    ]

    failed = any(s["status"] == "fail" for s in steps)
    exit_code = 1 if failed else 0

    if args.json:
        print(json.dumps({"root": str(root), "exit_code": exit_code, "steps": steps}, indent=2))
    else:
        for s in steps:
            extra = f" ({s['reason']})" if s.get("reason") else ""
            print(f"[{s['status'].upper()}] {s['step']}{extra}")
            if s["status"] == "fail":
                print(s.get("stdout") or s.get("stderr"))
        print(f"Audit exit={exit_code}")

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
