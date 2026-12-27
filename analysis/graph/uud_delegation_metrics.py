#!/usr/bin/env python3
"""Empirical UUD 1945 chapter-level delegation, open-texture & threshold analyzer.

Reads directly from `corpus/id/uud1945/expressions/ind@2002-08-10/provisions.json`
(extracted verbatim from `UUD45_SatuNaskah.pdf`). Zero hardcoded legal counts.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def compute_metrics(provisions_data: dict[str, Any]) -> dict[str, Any]:
    chapters = provisions_data.get("chapters", [])
    ranked = sorted(
        (
            {
                "chapter": c["chapter"],
                "title": c["title"],
                "provisions": c["provisions"],
                "delegation_clauses": c["delegation_clauses"],
                "open_texture_hits": c["open_texture_hits"],
                "numeric_threshold_hits": c["numeric_threshold_hits"],
                "norm_type_counts": c["norm_type_counts"],
                "bfs_expansion_priority": c["delegation_clauses"] * 3 + c["open_texture_hits"] * 2 + c["numeric_threshold_hits"],
            }
            for c in chapters
        ),
        key=lambda x: (-x["bfs_expansion_priority"], -x["delegation_clauses"], x["chapter"]),
    )
    return {
        "source_pdf": provisions_data.get("source_pdf"),
        "source_sha256": provisions_data.get("source_sha256"),
        "summary": provisions_data.get("summary", {}),
        "ranked_chapters": ranked,
    }


def _run_self_test(repo: Path) -> int:
    pfile = repo / "corpus/id/uud1945/expressions/ind@2002-08-10/provisions.json"
    data = json.loads(pfile.read_text(encoding="utf-8"))
    res = compute_metrics(data)
    assert res["summary"]["total_provisions"] == 79
    assert res["summary"]["total_chapters"] == 23
    assert res["summary"]["total_delegation_clauses"] >= 30
    assert res["ranked_chapters"][0]["bfs_expansion_priority"] >= res["ranked_chapters"][-1]["bfs_expansion_priority"]
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compute empirical UUD 1945 BFS delegation & ambiguity metrics.")
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[2]), help="Repository root.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    parser.add_argument("--self-test", action="store_true", help="Run self-tests against extracted provisions.json.")
    args = parser.parse_args(argv)

    repo = Path(args.root).resolve()
    if args.self_test:
        rc = _run_self_test(repo)
        print(json.dumps({"self_test": "pass"}) if args.json else "self-test: PASS")
        return rc

    pfile = repo / "corpus/id/uud1945/expressions/ind@2002-08-10/provisions.json"
    res = compute_metrics(json.loads(pfile.read_text(encoding="utf-8")))
    print(json.dumps(res, indent=2, ensure_ascii=False) if args.json else res["summary"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
