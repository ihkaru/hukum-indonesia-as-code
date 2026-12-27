#!/usr/bin/env python3
"""Deterministic extractor for official `UUD45_SatuNaskah.pdf`.

Produces:
  - corpus/id/uud1945/expressions/ind@2002-08-10/provisions.json
  - corpus/id/uud1945/expressions/ind@2002-08-10/manifestations/chapters/*.md

Uses `pdftotext -layout` on the verified SHA-256 PDF (zero LLM hallucination).
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
from pathlib import Path
from typing import Any

DELEGATION_RE = re.compile(
    r"diatur\s+(?:lebih\s+lanjut\s+)?(?:dengan|dalam)\s+(?:undang-undang|peraturan\s+pemerintah|ketetapan)|"
    r"ditetapkan\s+dengan\s+undang-undang",
    re.IGNORECASE,
)
OPEN_TEXTURE_RE = re.compile(
    r"kepentingan\s+umum|kegentingan\s+yang\s+memaksa|sebesar-besarnya\s+kemakmuran\s+rakyat|"
    r"cabang-cabang\s+produksi\s+yang\s+penting|kemanusiaan|keadilan\s+sosial|nilai-nilai\s+agama|"
    r"moral|ketertiban\s+umum|keamanan|layak|wajar|proporsional|sewajarnya",
    re.IGNORECASE,
)
NUMERIC_RE = re.compile(
    r"\b\d+\s*%|\b\d+/\d+\b|\b\d+\s+(?:hari|tahun|bulan|kali|orang)\b|"
    r"lima\s+puluh\s+persen|dua\s+puluh\s+persen|dua\s+pertiga|satu\s+pertiga|seperlima|tiga\s+perempat|"
    r"lima\s+tahun|satu\s+kali|tiga\s+puluh\s+hari",
    re.IGNORECASE,
)
CHAPTER_RE = re.compile(r"^\s*(BAB\s+[IVX]+[A-Z]?)\s*(?:\*{1,4}\))?\s*$")
ATURAN_RE = re.compile(r"^\s*(ATURAN\s+PERALIHAN|ATURAN\s+TAMBAHAN)\s*$")
PASAL_RE = re.compile(r"^\s*Pasal\s+([0-9]+[A-Z]?|[IVX]+)\s*(?:\*{1,4}\))?(.*)$")
HEADER_FOOTER_RE = re.compile(
    r"^\s*(?:\*\){1,4}|MAJELIS\s+PERMUSYAWARATAN\s+RAKYAT(?!\s+DAN)|SEKRETARIAT\s+JENDERAL|"
    r"UNDANG-UNDANG\s+DASAR|NEGARA\s+REPUBLIK\s+INDONESIA\s+TAHUN\s+1945|"
    r"DALAM\s+SATU\s+NASKAH|TAHUN\s+1945|\*{1,4}\)\s*:|\-\d+\-|\d+\s*$)"
)


def _clean_title(title: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"\*{1,4}\)", "", title)).strip(" ,")


def _clean_line(raw: str) -> str:
    return raw.replace("\u00ad", "-").replace("\f", "").rstrip()


def _classify_norm(text: str) -> dict[str, Any]:
    delegations = len(DELEGATION_RE.findall(text))
    open_terms = len(OPEN_TEXTURE_RE.findall(text))
    numeric_hits = len(NUMERIC_RE.findall(text))
    if numeric_hits > 0 and open_terms == 0:
        norm_type = "enforceable"
    elif delegations > 0 and numeric_hits == 0:
        norm_type = "delegated"
    elif open_terms > 0:
        norm_type = "interpretive"
    elif numeric_hits > 0:
        norm_type = "enforceable"
    else:
        norm_type = "interpretive"
    return {
        "norm_type_heuristic": norm_type,
        "delegation_clauses": delegations,
        "open_texture_hits": open_terms,
        "numeric_threshold_hits": numeric_hits,
    }


def parse_uud(raw_text: str) -> list[dict[str, Any]]:
    sections: list[dict[str, Any]] = []
    current_chapter = "PEMBUKAAN"
    current_title = "Pembukaan (Preambule)"
    current_pasal = "PREAMBLE"
    buffer: list[str] = []
    in_preamble = False

    def flush() -> None:
        nonlocal buffer
        body = " ".join(ln.strip() for ln in buffer if ln.strip())
        body = re.sub(r"\s+", " ", body).strip()
        if not body:
            buffer = []
            return
        if current_chapter == "PEMBUKAAN" and current_pasal == "PREAMBLE":
            pid = "pembukaan"
        elif current_chapter in {"ATURAN PERALIHAN", "ATURAN TAMBAHAN"}:
            slug = current_chapter.lower().replace(" ", "_")
            pid = f"{slug}__pasal_{current_pasal.lower()}"
        else:
            pid = f"pasal_{current_pasal.lower()}"
        sections.append({
            "uri": f"/akn/id/act/uud1945/1945-08-18/ind@2002-08-10#{pid}",
            "chapter": current_chapter,
            "chapter_title": current_title,
            "pasal": current_pasal,
            "text": body,
            **_classify_norm(body),
        })
        buffer = []

    lines = [_clean_line(ln) for ln in raw_text.splitlines()]
    expect_title = False
    for raw in lines:
        s = raw.strip()
        if not s:
            continue
        if s == "PEMBUKAAN":
            in_preamble = True
            current_chapter = "PEMBUKAAN"
            current_title = "Pembukaan (Preambule)"
            current_pasal = "PREAMBLE"
            continue
        if s.startswith("(Preambule)") or HEADER_FOOTER_RE.match(s) or re.match(r"^-+$", s):
            continue
        if s.startswith("Ditetapkan di") or s.startswith("Disahkan di") or s.startswith("Jakarta,"):
            # Stop before signature tail if past Aturan Tambahan.
            if current_chapter == "ATURAN TAMBAHAN":
                break
        if expect_title:
            # Handle wrapped multi-line titles (e.g., BAB XIV, BAB XV) until Pasal/BAB begins.
            if s.startswith("Pasal ") or CHAPTER_RE.match(s) or ATURAN_RE.match(s):
                expect_title = False
            elif current_title == current_chapter:
                current_title = _clean_title(s)
                continue
            else:
                current_title = _clean_title(f"{current_title} {s}")
                continue

        m_ch = CHAPTER_RE.match(s)
        if m_ch:
            flush()
            in_preamble = False
            current_chapter = re.sub(r"\s+", " ", m_ch.group(1))
            current_title = current_chapter
            current_pasal = ""
            expect_title = True
            continue

        m_at = ATURAN_RE.match(s)
        if m_at:
            flush()
            in_preamble = False
            current_chapter = re.sub(r"\s+", " ", m_at.group(1))
            current_title = current_chapter.title()
            current_pasal = ""
            continue

        m_p = PASAL_RE.match(s)
        if m_p and not in_preamble:
            flush()
            current_pasal = m_p.group(1)
            rest = m_p.group(2).strip()
            if rest:
                buffer.append(rest)
            continue

        if in_preamble or current_pasal:
            buffer.append(s)

    flush()
    return sections


def main() -> int:
    repo = Path(__file__).resolve().parents[1]
    expr_dir = repo / "corpus/id/uud1945/expressions/ind@2002-08-10"
    pdf_path = expr_dir / "raw/UUD45_SatuNaskah.pdf"
    if not pdf_path.exists():
        raise SystemExit(f"Missing verified PDF: {pdf_path}")

    sha = hashlib.sha256(pdf_path.read_bytes()).hexdigest()
    raw_text = subprocess.check_output(["pdftotext", "-layout", str(pdf_path), "-"], text=True)
    provisions = parse_uud(raw_text)

    # Aggregate chapter stats
    chapters: dict[str, dict[str, Any]] = {}
    for p in provisions:
        ch = p["chapter"]
        st = chapters.setdefault(ch, {
            "chapter": ch,
            "title": p["chapter_title"],
            "provisions": 0,
            "delegation_clauses": 0,
            "open_texture_hits": 0,
            "numeric_threshold_hits": 0,
            "norm_type_counts": {"enforceable": 0, "delegated": 0, "interpretive": 0},
        })
        st["provisions"] += 1
        st["delegation_clauses"] += p["delegation_clauses"]
        st["open_texture_hits"] += p["open_texture_hits"]
        st["numeric_threshold_hits"] += p["numeric_threshold_hits"]
        st["norm_type_counts"][p["norm_type_heuristic"]] += 1

    out_json = expr_dir / "provisions.json"
    payload = {
        "source_pdf": "raw/UUD45_SatuNaskah.pdf",
        "source_sha256": sha,
        "expression_uri": "/akn/id/act/uud1945/1945-08-18/ind@2002-08-10",
        "review_status": "draft",
        "extraction_method": "pdftotext -layout + deterministic regex classifier (heuristik awal, menunggu HITL review)",
        "summary": {
            "total_provisions": len(provisions),
            "total_chapters": len(chapters),
            "total_delegation_clauses": sum(p["delegation_clauses"] for p in provisions),
            "total_open_texture_hits": sum(p["open_texture_hits"] for p in provisions),
            "total_numeric_threshold_hits": sum(p["numeric_threshold_hits"] for p in provisions),
        },
        "chapters": list(chapters.values()),
        "provisions": provisions,
    }
    out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Write chapter-by-chapter verbatim markdown manifestations.
    ch_dir = expr_dir / "manifestations/chapters"
    ch_dir.mkdir(parents=True, exist_ok=True)
    grouped: dict[str, list[dict[str, Any]]] = {}
    for p in provisions:
        grouped.setdefault(p["chapter"], []).append(p)
    for ch, items in grouped.items():
        slug = re.sub(r"[^a-z0-9]+", "-", ch.lower()).strip("-")
        md_lines = [
            f"# {ch} — {items[0]['chapter_title']}",
            "",
            f"- **Source PDF:** `raw/UUD45_SatuNaskah.pdf` (SHA-256: `{sha[:16]}…`)",
            "- **Status Ekstraksi:** `draft` (hasil `pdftotext -layout`; menunggu verifikasi HITL)",
            "",
        ]
        for it in items:
            md_lines.extend([
                f"## Pasal {it['pasal']} (`{it['norm_type_heuristic']}`)",
                f"- **URI:** `{it['uri']}`",
                f"- **Deteksi:** delegasi={it['delegation_clauses']}, open-texture={it['open_texture_hits']}, ambang-numerik={it['numeric_threshold_hits']}",
                "",
                f"> {it['text']}",
                "",
            ])
        (ch_dir / f"{slug}.md").write_text("\n".join(md_lines), encoding="utf-8")

    print(json.dumps(payload["summary"], indent=2))
    print(f"Wrote {len(grouped)} chapter markdown files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
