#!/usr/bin/env python3
"""Human-in-the-Loop (HITL) review queue, packet viewer & decision recorder.

Reduces review friction (zero manual JSONL editing) while enforcing Separation
of Duties (SoD), Cognitive Forcing Functions (CFF), and full-source gates.

Subcommands:
  queue   List `review_status: draft` items prioritized by readiness & risk
  show    Print a focused review packet (raw PDF, text, rule, test, checklist)
  record  Validate and append one decision line to `audits/hitl_decisions.jsonl`
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
import tempfile
from pathlib import Path
from typing import Any

import yaml

# Reuse ledger validation directly from hitl_audit (single source of truth).
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "analysis" / "governance"))
import hitl_audit  # type: ignore  # noqa: E402

SOURCE_URI_RE = re.compile(r'source_uri:\s*"([^"]+)"')
REVIEW_STATUS_RE = re.compile(r'review_status:\s*([A-Za-z_]+)')
NORM_TYPE_RE = re.compile(r'norm_type:\s*([A-Za-z_]+)')
TITLE_RE = re.compile(r'^#\s*title:\s*(.+)$', re.MULTILINE)


def _scan_queue(root: Path) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    # Map corpus expression base URI -> acquisition_status + raw files
    expr_info: dict[str, dict[str, Any]] = {}
    corpus_dir = root / "corpus"
    if corpus_dir.exists():
        for mp in sorted(corpus_dir.rglob("expression.meta.yaml")):
            data = yaml.safe_load(mp.read_text(encoding="utf-8")) or {}
            uri = data.get("uri", "")
            acq = data.get("acquisition_status", "pending_raw_file")
            rev = data.get("review_status", "draft")
            raw_files = data.get("raw_files", [])
            expr_info[uri] = {
                "meta_path": str(mp.relative_to(root)),
                "acquisition_status": acq,
                "review_status": rev,
                "raw_files": [str((mp.parent / rf["raw_file"]).relative_to(root)) for rf in raw_files if rf.get("raw_file")],
            }
            if rev == "draft":
                items.append({
                    "id": uri.split("/")[-1] + ":" + mp.parent.parent.parent.name,
                    "plane": "corpus",
                    "uri": uri,
                    "title": f"Corpus Expression — {mp.parent.parent.parent.name} ({mp.parent.name})",
                    "norm_type": "mixed",
                    "review_status": rev,
                    "acquisition_status": acq,
                    "ready_for_human_review": acq == "verified_full_file",
                    "priority": 2 if acq == "verified_full_file" else 9,
                    "files": [str(mp.relative_to(root))] + expr_info[uri]["raw_files"],
                })

    rules_dir = root / "rules"
    if rules_dir.exists():
        for rp in sorted(rules_dir.rglob("*.rego")):
            if rp.name.endswith("_test.rego"):
                continue
            text = rp.read_text(encoding="utf-8")
            rev_m = REVIEW_STATUS_RE.search(text)
            rev = rev_m.group(1) if rev_m else "draft"
            if rev != "draft":
                continue
            uri_m = SOURCE_URI_RE.search(text)
            uri = uri_m.group(1) if uri_m else ""
            base_uri = uri.split("#", 1)[0]
            einfo = expr_info.get(base_uri, {})
            acq = einfo.get("acquisition_status", "pending_raw_file")
            nt_m = NORM_TYPE_RE.search(text)
            t_m = TITLE_RE.search(text)
            test_file = rp.with_name(f"{rp.stem}_test.rego")
            md_file = rp.with_suffix(".md")
            items.append({
                "id": rp.stem,
                "plane": "rules",
                "uri": uri,
                "title": t_m.group(1).strip() if t_m else rp.stem,
                "norm_type": nt_m.group(1) if nt_m else "unknown",
                "review_status": rev,
                "acquisition_status": acq,
                "ready_for_human_review": acq == "verified_full_file",
                "priority": 1 if acq == "verified_full_file" else 8,
                "files": [
                    str(rp.relative_to(root)),
                    str(test_file.relative_to(root)) if test_file.exists() else "",
                    str(md_file.relative_to(root)) if md_file.exists() else "",
                ] + einfo.get("raw_files", []),
            })

    items.sort(key=lambda x: (x["priority"], x["plane"], x["id"]))
    return items


def _next_decision_id(ledger_path: Path) -> str:
    max_num = 0
    if ledger_path.exists():
        for raw in ledger_path.read_text(encoding="utf-8").splitlines():
            s = raw.strip()
            if not s:
                continue
            try:
                did = str(json.loads(s).get("decision_id", ""))
                m = re.match(r"^HITL-(\d+)$", did)
                if m:
                    max_num = max(max_num, int(m.group(1)))
            except json.JSONDecodeError:
                continue
    return f"HITL-{max_num + 1:04d}"


def _build_entry(args: argparse.Namespace, ledger_path: Path) -> dict[str, Any]:
    return {
        "decision_id": _next_decision_id(ledger_path),
        "decided_at": dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).isoformat(timespec="seconds"),
        "target_uri": args.uri,
        "plane": args.plane,
        "author": args.author,
        "reviewer": args.reviewer,
        "action": args.action,
        "provisional_judgment_recorded": bool(args.provisional_judgment),
        "source_verified": bool(args.source_verified),
        "rationale": args.rationale.strip(),
        "seeded_error": bool(args.seeded_error),
    }


def _cmd_queue(root: Path, args: argparse.Namespace) -> int:
    items = _scan_queue(root)
    if args.limit > 0:
        items = items[: args.limit]
    if args.json:
        print(json.dumps({"count": len(items), "items": items}, indent=2, ensure_ascii=False))
        return 0
    if not items:
        print("No draft items waiting for review.")
        return 0
    for idx, it in enumerate(items, start=1):
        flag = "READY" if it["ready_for_human_review"] else "WAIT_RAW_PDF"
        print(f"{idx}. [{flag}] ({it['plane']}) {it['id']} — {it['title']}")
        print(f"   URI: {it['uri']}")
    return 0


def _cmd_show(root: Path, args: argparse.Namespace) -> int:
    items = _scan_queue(root)
    needle = args.target.lower()
    matches = [it for it in items if needle == it["id"].lower() or needle in it["uri"].lower() or needle in it["title"].lower()]
    if not matches:
        msg = f"No draft item matching '{args.target}'."
        print(json.dumps({"error": msg}) if args.json else msg, file=sys.stderr)
        return 2
    it = matches[0]
    files = [f for f in it["files"] if f]
    packet = {
        **it,
        "files_to_open": files,
        "review_questions": [
            "1. Provisional Judgment First: Baca PDF resmi (raw/) dulu & rumuskan tafsir Anda sebelum membaca .rego.",
            "2. Fidelitas & Batas Norma: Apakah teks/pengecualian cocok 100% dan norm_type tepat (enforceable/delegated/interpretive)?",
            "3. Boundary & Fail-Closed: Apakah input={}, salah tipe, dan batas angka/kuorum (even/odd) sudah tertutup?",
        ],
        "record_command_example": (
            f"python3 scripts/hitl_review.py record --uri \"{it['uri']}\" --plane {it['plane']} "
            f"--author ai-agent --reviewer <your-handle> --action approve "
            f"--provisional-judgment --source-verified --rationale \"<alasan singkat>\" --dry-run"
        ),
    }
    if args.json:
        print(json.dumps(packet, indent=2, ensure_ascii=False))
        return 0
    print(f"=== HITL Review Packet: {it['title']} ===")
    print(f"Plane: {it['plane']} | Status: {it['review_status']} | Source: {it['acquisition_status']}")
    print(f"URI:   {it['uri']}")
    print("\nBuka file berikut berurutan:")
    for f in files:
        print(f"  - {f}")
    print("\nChecklist 3 Pertanyaan (Anti Rubber-Stamping):")
    for q in packet["review_questions"]:
        print(f"  {q}")
    print(f"\nCatat keputusan (hapus --dry-run bila siap simpan):\n  {packet['record_command_example']}")
    return 0


def _cmd_record(root: Path, args: argparse.Namespace) -> int:
    ledger = root / "audits" / "hitl_decisions.jsonl"
    entry = _build_entry(args, ledger)
    errs, warns, _ = hitl_audit.validate_ledger_lines([json.dumps(entry)])
    if errs:
        payload = {"status": "rejected", "errors": errs, "entry": entry}
        print(json.dumps(payload, indent=2) if args.json else "ERROR:\n  " + "\n  ".join(errs), file=sys.stderr)
        return 1
    if not args.dry_run:
        ledger.parent.mkdir(parents=True, exist_ok=True)
        with ledger.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    payload = {
        "status": "dry_run_ok" if args.dry_run else "recorded",
        "ledger": str(ledger.relative_to(root)),
        "warnings": warns,
        "entry": entry,
    }
    print(json.dumps(payload, indent=2, ensure_ascii=False) if args.json else f"{payload['status']}: {entry['decision_id']} ({entry['action']})")
    return 0


def _run_self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        (tmp / "audits").mkdir()
        (tmp / "audits/hitl_decisions.jsonl").write_text("", encoding="utf-8")
        # SoD violation must fail.
        bad = argparse.Namespace(
            uri="/akn/id/act/uud1945/1945-08-18/ind@2002-08-10#pasal_37",
            plane="rules", author="ihkaru", reviewer="ihkaru", action="approve",
            provisional_judgment=True, source_verified=True, rationale="test",
            seeded_error=False, dry_run=True, json=True,
        )
        assert _cmd_record(tmp, bad) == 1
        # Valid non-dry-run record must write & validate cleanly.
        good = argparse.Namespace(
            uri="/akn/id/act/uud1945/1945-08-18/ind@2002-08-10#pasal_37",
            plane="rules", author="ai-agent", reviewer="ihkaru", action="approve",
            provisional_judgment=True, source_verified=True, rationale="verified against PDF",
            seeded_error=False, dry_run=False, json=True,
        )
        assert _cmd_record(tmp, good) == 0
        lines = (tmp / "audits/hitl_decisions.jsonl").read_text(encoding="utf-8").splitlines()
        errs, _, stats = hitl_audit.validate_ledger_lines(lines)
        assert not errs and stats["decisions_real"] == 1
        assert json.loads(lines[0])["decision_id"] == "HITL-0001"
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="hitl_review", description="Agent & human-friendly HITL review helper.")
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[1]), help="Repository root.")
    parser.add_argument("--self-test", action="store_true", help="Run self-tests.")
    sub = parser.add_subparsers(dest="cmd")

    p_q = sub.add_parser("queue", help="List draft items awaiting human review.")
    p_q.add_argument("--limit", type=int, default=10, help="Max items to show (default 10).")
    p_q.add_argument("--json", action="store_true")

    p_s = sub.add_parser("show", help="Show focused review packet for an item ID or URI substring.")
    p_s.add_argument("target", help="Item ID (e.g. pasal37) or URI substring.")
    p_s.add_argument("--json", action="store_true")

    p_r = sub.add_parser("record", help="Validate and record a human review decision.")
    p_r.add_argument("--uri", required=True)
    p_r.add_argument("--plane", required=True, choices=["corpus", "jurisprudence", "rules", "analysis", "proposals"])
    p_r.add_argument("--author", required=True)
    p_r.add_argument("--reviewer", required=True)
    p_r.add_argument("--action", required=True, choices=["approve", "modify", "reject", "override"])
    p_r.add_argument("--rationale", required=True)
    p_r.add_argument("--provisional-judgment", action="store_true")
    p_r.add_argument("--source-verified", action="store_true")
    p_r.add_argument("--seeded-error", action="store_true")
    p_r.add_argument("--dry-run", action="store_true")
    p_r.add_argument("--json", action="store_true")

    args = parser.parse_args(argv)
    if args.self_test:
        rc = _run_self_test()
        print("self-test: PASS")
        return rc

    root = Path(args.root).resolve()
    if args.cmd == "queue":
        return _cmd_queue(root, args)
    if args.cmd == "show":
        return _cmd_show(root, args)
    if args.cmd == "record":
        return _cmd_record(root, args)
    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
