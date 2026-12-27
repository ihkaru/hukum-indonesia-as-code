#!/usr/bin/env python3
"""BFS-to-A* roadmap scheduler & integrity auditor for `hukum-indonesia-as-code`.

Validates:
  1. Unique 4-digit+ phase IDs in `roadmap/frontier.json`.
  2. Every `phase_file` exists on disk (no broken roadmap links).
  3. Dependency DAG acyclicity (3-color DFS) and valid `depends_on` targets.
  4. Strict mode ordering: no `astar` phase marked `in_progress`/`done` while
     blocking `bfs` prerequisites remain unfinished.

Selects `--next`:
  - Drains ready `mode == "bfs"` phases first (ascending numeric ID).
  - Once no ready `bfs` phases remain (and all BFS gates are done), picks the
    ready `mode == "astar"` phase maximizing S(n) = h_impact(n) - g_cost(n).
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path
from typing import Any

VALID_STATUS = {"pending", "in_progress", "done", "blocked"}
VALID_MODES = {"bfs", "astar"}


def _detect_cycles(graph: dict[str, list[str]]) -> list[str]:
    state: dict[str, int] = {}
    cycles: list[str] = []

    def dfs(node: str) -> None:
        state[node] = 1
        for dep in graph.get(node, []):
            st = state.get(dep, 0)
            if st == 1:
                cycles.append(f"{node} -> {dep}")
            elif st == 0 and dep in graph:
                dfs(dep)
        state[node] = 2

    for n in graph:
        if state.get(n, 0) == 0:
            dfs(n)
    return cycles


def _astar_score(phase: dict[str, Any]) -> tuple[float, float, float]:
    h_map = phase.get("heuristic", {})
    h_impact = round(sum(float(v) for v in h_map.values()), 3) if isinstance(h_map, dict) else 0.0
    g_cost = float(phase.get("g_cost", 0.0))
    return round(h_impact - g_cost, 3), h_impact, g_cost


def load_frontier(root: Path) -> dict[str, Any]:
    fpath = root / "roadmap" / "frontier.json"
    return json.loads(fpath.read_text(encoding="utf-8"))


def audit_roadmap(root: Path, data: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    phases: list[dict[str, Any]] = data.get("phases", [])

    by_id: dict[str, dict[str, Any]] = {}
    for p in phases:
        pid = str(p.get("id", ""))
        if not pid:
            errors.append("Phase missing 'id'.")
            continue
        if pid in by_id:
            errors.append(f"Duplicate phase id: {pid}")
        by_id[pid] = p

    dep_graph: dict[str, list[str]] = {}
    status_counts = {s: 0 for s in VALID_STATUS}
    mode_counts = {m: 0 for m in VALID_MODES}

    for pid, p in by_id.items():
        status = p.get("status")
        mode = p.get("mode")
        if status not in VALID_STATUS:
            errors.append(f"Phase {pid}: invalid status {status!r}")
        else:
            status_counts[status] += 1
        if mode not in VALID_MODES:
            errors.append(f"Phase {pid}: invalid mode {mode!r}")
        else:
            mode_counts[mode] += 1

        pf = p.get("phase_file", "")
        if not pf or not (root / pf).exists():
            errors.append(f"Phase {pid}: missing phase_file '{pf}'")

        deps = p.get("depends_on", [])
        dep_graph[pid] = [str(d) for d in deps]
        for d in dep_graph[pid]:
            if d not in by_id:
                errors.append(f"Phase {pid}: unknown depends_on target '{d}'")
            elif status in {"in_progress", "done"} and by_id[d].get("status") != "done":
                errors.append(f"Phase {pid} is '{status}' while prerequisite '{d}' is '{by_id[d].get('status')}'")

    cycles = _detect_cycles(dep_graph)
    for c in cycles:
        errors.append(f"Cycle in roadmap DAG: {c}")

    return {
        "errors": errors,
        "warnings": warnings,
        "summary": {
            "total_phases": len(by_id),
            "status_counts": status_counts,
            "mode_counts": mode_counts,
            "cycles": len(cycles),
        },
    }


def select_next(data: dict[str, Any]) -> dict[str, Any]:
    phases = data.get("phases", [])
    by_id = {str(p["id"]): p for p in phases}

    ready = [
        p
        for p in phases
        if p.get("status") in {"pending", "in_progress"}
        and all(by_id.get(str(d), {}).get("status") == "done" for d in p.get("depends_on", []))
    ]

    if not ready:
        return {"next_phase": None, "reason": "No ready phases (all done or blocked)."}

    # Ancestor-scoped gating (no global head-of-line blocking on unrelated BFS branches):
    # A phase is eligible whenever all of its own `depends_on` prerequisites are `done`.
    # Among ready phases, prefer in_progress -> ready BFS -> highest-scoring A*.
    bfs_ready = sorted(
        (p for p in ready if p.get("mode") == "bfs"),
        key=lambda p: (0 if p.get("status") == "in_progress" else 1, str(p["id"])),
    )
    astar_ready = sorted(
        (p for p in ready if p.get("mode") == "astar"),
        key=lambda p: (-_astar_score(p)[0], str(p["id"])),
    )

    if astar_ready and not bfs_ready:
        chosen = astar_ready[0]
        score, h_val, g_val = _astar_score(chosen)
        return {
            "mode_selected": "astar",
            "gating": "ancestor_scoped",
            "next_phase": chosen["id"],
            "title": chosen["title"],
            "phase_file": chosen["phase_file"],
            "priority_score_S": score,
            "h_impact": h_val,
            "g_cost": g_val,
            "requires_full_source_file": chosen.get("requires_full_source_file", False),
            "ready_astar_count": len(astar_ready),
        }

    chosen = bfs_ready[0]
    return {
        "mode_selected": "bfs",
        "gating": "ancestor_scoped",
        "next_phase": chosen["id"],
        "title": chosen["title"],
        "phase_file": chosen["phase_file"],
        "requires_full_source_file": chosen.get("requires_full_source_file", False),
        "ready_bfs_count": len(bfs_ready),
        "ready_astar_count": len(astar_ready),
    }


def _run_self_test() -> int:
    # 1. Ancestor-scoped gating: ready A* branch is NOT blocked by unrelated unfinished BFS branch
    #    once its own prerequisites are done.
    sample = {
        "phases": [
            {"id": "0001", "title": "BFS root", "mode": "bfs", "status": "done", "phase_file": "a.md", "depends_on": []},
            {"id": "0024", "title": "Unrelated colonial OCR", "mode": "bfs", "status": "blocked", "phase_file": "b.md", "depends_on": ["0001"]},
            {"id": "0200", "title": "A* low", "mode": "astar", "status": "pending", "phase_file": "c.md", "depends_on": ["0001"], "g_cost": 5, "heuristic": {"impact": 20}},
            {"id": "0201", "title": "A* high", "mode": "astar", "status": "pending", "phase_file": "d.md", "depends_on": ["0001"], "g_cost": 2, "heuristic": {"impact": 50}},
            {"id": "0202", "title": "A* gated by 0024", "mode": "astar", "status": "pending", "phase_file": "e.md", "depends_on": ["0024"], "g_cost": 1, "heuristic": {"impact": 99}},
        ]
    }
    nxt = select_next(sample)
    # 0024 is blocked (not ready), 0202 is gated by 0024, so A* picks 0201 (48 > 15)!
    assert nxt["mode_selected"] == "astar" and nxt["next_phase"] == "0201" and nxt["priority_score_S"] == 48.0

    # 2. Cycle detection & broken file link.
    with tempfile.TemporaryDirectory() as td:
        cyc_data = {
            "phases": [
                {"id": "0001", "title": "A", "mode": "bfs", "status": "pending", "phase_file": "missing.md", "depends_on": ["0002"]},
                {"id": "0002", "title": "B", "mode": "bfs", "status": "pending", "phase_file": "missing.md", "depends_on": ["0001"]},
            ]
        }
        res = audit_roadmap(Path(td), cyc_data)
        assert res["summary"]["cycles"] >= 1
        assert any("missing phase_file" in e for e in res["errors"])
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="BFS-to-A* roadmap scheduler & integrity auditor.")
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[2]), help="Repository root.")
    parser.add_argument("--audit", action="store_true", help="Validate frontier.json, phase files, and DAG.")
    parser.add_argument("--next", action="store_true", help="Return optimal next phase (BFS -> A*).")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    parser.add_argument("--self-test", action="store_true", help="Run scheduler self-tests.")
    args = parser.parse_args(argv)

    if args.self_test:
        rc = _run_self_test()
        print(json.dumps({"self_test": "pass"}) if args.json else "self-test: PASS")
        return rc

    root = Path(args.root).resolve()
    data = load_frontier(root)

    if args.next and not args.audit:
        out = select_next(data)
        print(json.dumps(out, indent=2) if args.json else out)
        return 0

    audit_res = audit_roadmap(root, data)
    if args.next:
        audit_res["next"] = select_next(data)
    exit_code = 1 if audit_res["errors"] else 0
    audit_res["exit_code"] = exit_code

    if args.json:
        print(json.dumps(audit_res, indent=2))
    else:
        for e in audit_res["errors"]:
            print(f"ERROR: {e}")
        print(f"Summary: {audit_res['summary']} exit={exit_code}")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
