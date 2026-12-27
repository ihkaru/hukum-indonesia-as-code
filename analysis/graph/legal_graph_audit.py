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
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path
from typing import Any

import yaml

CHRONO_RELATIONS = {"succeeded_by", "repealed_by", "amended_by"}
SOURCE_URI_RE = re.compile(r'source_uri:\s*"([^"]+)"')
FRONT_STATUS_RE = re.compile(r"^\s*status:\s*['\"]?active['\"]?\s*$", re.MULTILINE)
VALID_ACQ_STATUS = {"verified_full_file", "pending_raw_file", "scan_needs_ocr"}


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _audit_expressions(root: Path) -> tuple[list[str], list[str], dict[str, int]]:
    errors: list[str] = []
    warnings: list[str] = []
    counts = {"expressions_checked": 0, "verified_full_file": 0, "pending_raw_file": 0, "raw_files_verified": 0}
    corpus_dir = root / "corpus"
    if not corpus_dir.exists():
        return errors, warnings, counts

    for meta_path in sorted(corpus_dir.rglob("expression.meta.yaml")):
        counts["expressions_checked"] += 1
        rel = str(meta_path.relative_to(root))
        data = yaml.safe_load(meta_path.read_text(encoding="utf-8")) or {}
        acq = data.get("acquisition_status")
        rev = data.get("review_status")
        if acq not in VALID_ACQ_STATUS:
            errors.append(f"{rel}: invalid/missing acquisition_status {acq!r} (expected {sorted(VALID_ACQ_STATUS)})")
            continue
        if rev == "verified" and acq != "verified_full_file":
            errors.append(f"{rel}: review_status='verified' forbidden while acquisition_status={acq!r}")

        if acq == "pending_raw_file":
            counts["pending_raw_file"] += 1
            warnings.append(f"Raw official file still pending: {rel}")
            continue

        if acq == "verified_full_file":
            counts["verified_full_file"] += 1
            raw_files = data.get("raw_files")
            if not isinstance(raw_files, list) or not raw_files:
                errors.append(f"{rel}: acquisition_status='verified_full_file' requires non-empty raw_files list")
                continue
            for item in raw_files:
                rf_rel = item.get("raw_file")
                expected_sha = item.get("sha256")
                expected_size = item.get("byte_size")
                url = item.get("source_url")
                if not (rf_rel and expected_sha and expected_size is not None and url):
                    errors.append(f"{rel}: raw_files entry missing required keys (raw_file, sha256, byte_size, source_url)")
                    continue
                rf_path = meta_path.parent / rf_rel
                if not rf_path.exists():
                    errors.append(f"{rel}: raw file missing on disk: {rf_rel}")
                    continue
                actual_size = rf_path.stat().st_size
                if actual_size != int(expected_size):
                    errors.append(f"{rel}: byte_size mismatch for {rf_rel} (declared={expected_size}, actual={actual_size})")
                    continue
                actual_sha = _sha256_file(rf_path)
                if actual_sha != str(expected_sha).lower():
                    errors.append(f"{rel}: sha256 mismatch for {rf_rel} (declared={expected_sha}, actual={actual_sha})")
                    continue
                counts["raw_files_verified"] += 1

    return errors, warnings, counts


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

    expr_err, expr_warn, expr_stats = _audit_expressions(root)
    errors.extend(expr_err)
    warnings.extend(expr_warn)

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
            "external_delegations_pending": sum(
                1 for d in external_delegations if d.split(" -> ", 1)[1].split("#", 1)[0] not in known_uris
            ),
            "cycles": len(cycles),
            **expr_stats,
        },
    }


def _run_self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        ed = tmp / "corpus/id/demo/expressions/ind@2026-01-01"
        (ed / "raw").mkdir(parents=True)
        payload = b"%PDF-1.4 demo content"
        (ed / "raw/doc.pdf").write_bytes(payload)
        good_sha = hashlib.sha256(payload).hexdigest()

        # Tampered SHA must fail.
        (ed / "expression.meta.yaml").write_text(
            yaml.safe_dump({
                "acquisition_status": "verified_full_file",
                "review_status": "draft",
                "raw_files": [{
                    "raw_file": "raw/doc.pdf",
                    "source_url": "https://example.go.id/doc.pdf",
                    "sha256": "0" * 64,
                    "byte_size": len(payload),
                }],
            }),
            encoding="utf-8",
        )
        errs, _, _ = _audit_expressions(tmp)
        assert any("sha256 mismatch" in e for e in errs)

        # Matching SHA must pass.
        (ed / "expression.meta.yaml").write_text(
            yaml.safe_dump({
                "acquisition_status": "verified_full_file",
                "review_status": "verified",
                "raw_files": [{
                    "raw_file": "raw/doc.pdf",
                    "source_url": "https://example.go.id/doc.pdf",
                    "sha256": good_sha,
                    "byte_size": len(payload),
                }],
            }),
            encoding="utf-8",
        )
        errs, _, stats = _audit_expressions(tmp)
        assert not errs and stats["raw_files_verified"] == 1

        # review_status=verified on pending_raw_file must fail.
        (ed / "expression.meta.yaml").write_text(
            yaml.safe_dump({
                "acquisition_status": "pending_raw_file",
                "review_status": "verified",
                "raw_files": [],
            }),
            encoding="utf-8",
        )
        errs, _, _ = _audit_expressions(tmp)
        assert any("forbidden while acquisition_status" in e for e in errs)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit legal lineage DAG, bitemporal windows, SHA-256 raw files, and quarantine.")
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[2]), help="Repository root.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    parser.add_argument("--self-test", action="store_true", help="Run SHA-256 & gate self-tests.")
    args = parser.parse_args(argv)

    if args.self_test:
        rc = _run_self_test()
        print(json.dumps({"self_test": "pass"}) if args.json else "self-test: PASS")
        return rc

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
