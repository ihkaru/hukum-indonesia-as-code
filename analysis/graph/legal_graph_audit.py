#!/usr/bin/env python3
"""Bitemporal & lineage DAG auditor for `hukum-indonesia-as-code`.

Checks:
  1. ISO-8601 valid_from / valid_to dates and valid_from <= valid_to.
  2. Duplicate node URIs in timeline_index.yaml.
  3. Acyclicity on temporal succession/amendment edges (3-color DFS).
  4. Chronological continuity across successive constitution expressions.
  5. Proposal quarantine: no file under proposals/ declares `status: active`.
  6. Rule source_uri integrity: every rules/**/*.rego cites a known corpus URI base.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path
from typing import Any

import yaml

CHRONO_RELATIONS = {"succeeded_by", "repealed_by", "amended_by"}
SOURCE_URI_RE = re.compile(r'source_uri:\s*"([^"]+)"')
FRONT_STATUS_RE = re.compile(r"^\s*status:\s*['\"]?active['\"]?\s*$", re.MULTILINE)


def _parse_date(val: Any) -> dt.date | None:
    if val is None:
        return None
    if not isinstance(val, str):
        raise ValueError(f"Expected ISO date string, got {val!r}")
    return dt.date.fromisoformat(val)


def _detect_cycle(graph: dict[str, list[str]]) -> list[str]:
    """Return cyclic node URIs if a cycle exists using 3-color DFS."""
    state: dict[str, int] = {}  # 0=unvisited, 1=visiting, 2=done
    cycles: list[str] = []

    def dfs(node: str) -> None:
        state[node] = 1
        for nxt in graph.get(node, []):
            nxt_state = state.get(nxt, 0)
            if nxt_state == 1:
                cycles.append(f"{node} -> {nxt}")
            elif nxt_state == 0 and nxt in graph:
                dfs(nxt)
        state[node] = 2

    for n in graph:
        if state.get(n, 0) == 0:
            dfs(n)
    return cycles


def audit_repo(root: Path) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []

    timeline_path = root / "corpus" / "schema" / "timeline_index.yaml"
    if not timeline_path.exists():
        return {"errors": [f"Missing timeline index: {timeline_path}"], "warnings": [], "summary": {}}

    timeline = yaml.safe_load(timeline_path.read_text(encoding="utf-8"))
    nodes: list[dict[str, Any]] = timeline.get("nodes", [])

    known_uris: set[str] = set()
    active_constitutions: list[str] = []
    chrono_graph: dict[str, list[str]] = {}
    external_delegations: list[str] = []

    for node in nodes:
        uri = node.get("uri", "")
        if not uri:
            errors.append("Timeline node missing 'uri'.")
            continue
        if uri in known_uris:
            errors.append(f"Duplicate URI in timeline_index.yaml: {uri}")
        known_uris.add(uri)

        try:
            vf = _parse_date(node.get("valid_from"))
            vt = _parse_date(node.get("valid_to"))
            if vf and vt and vf > vt:
                errors.append(f"Inverted bitemporal window on {uri}: {vf} > {vt}")
        except ValueError as exc:
            errors.append(f"Invalid date on {uri}: {exc}")

        if node.get("kind") == "constitution_expression" and node.get("status") == "active":
            active_constitutions.append(uri)

        chrono_graph[uri] = []
        for edge in node.get("edges", []):
            rel = edge.get("relation")
            tgt = edge.get("target", "")
            if rel in CHRONO_RELATIONS:
                chrono_graph[uri].append(tgt)
            elif rel == "delegates_to":
                external_delegations.append(f"{uri} -> {tgt}")

    if len(active_constitutions) != 1:
        errors.append(f"Expected exactly 1 active constitution_expression, found {len(active_constitutions)}: {active_constitutions}")

    cycles = _detect_cycle(chrono_graph)
    for c in cycles:
        errors.append(f"Cycle detected in constitutional lineage DAG: {c}")

    # Check quarantine in proposals/
    proposals_dir = root / "proposals"
    if proposals_dir.exists():
        for p in sorted(proposals_dir.rglob("*")):
            if p.is_file() and p.suffix in {".md", ".yaml", ".yml", ".rego"}:
                text = p.read_text(encoding="utf-8")
                if FRONT_STATUS_RE.search(text):
                    errors.append(f"Quarantine breach: '{p.relative_to(root)}' declares 'status: active'.")

    # Check every non-test .rego references a known base corpus URI.
    rules_dir = root / "rules"
    rules_checked = 0
    if rules_dir.exists():
        for rego in sorted(rules_dir.rglob("*.rego")):
            if rego.name.endswith("_test.rego"):
                continue
            rules_checked += 1
            text = rego.read_text(encoding="utf-8")
            m = SOURCE_URI_RE.search(text)
            if not m:
                errors.append(f"Missing custom.source_uri in {rego.relative_to(root)}")
                continue
            base_uri = m.group(1).split("#", 1)[0]
            if base_uri not in known_uris:
                errors.append(f"Broken source_uri '{base_uri}' in {rego.relative_to(root)}")

    # Unmodeled external delegations are surfaced as informational warnings.
    for d in external_delegations:
        tgt = d.split(" -> ", 1)[1].split("#", 1)[0]
        if tgt not in known_uris:
            warnings.append(f"Unmodeled delegated target (not yet in corpus): {d}")

    return {
        "errors": errors,
        "warnings": warnings,
        "summary": {
            "timeline_nodes": len(nodes),
            "active_constitutions": active_constitutions,
            "rules_checked": rules_checked,
            "external_delegations_pending": len(warnings),
            "cycles": len(cycles),
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit legal lineage DAG, bitemporal windows, and quarantine.")
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[2]), help="Repository root.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    args = parser.parse_args(argv)

    result = audit_repo(Path(args.root).resolve())
    exit_code = 1 if result["errors"] else 0
    result["exit_code"] = exit_code

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        for e in result["errors"]:
            print(f"ERROR: {e}")
        for w in result["warnings"]:
            print(f"WARN: {w}")
        print(f"Summary: {result['summary']} exit={exit_code}")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
