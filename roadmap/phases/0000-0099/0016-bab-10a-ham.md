# Phase 0016 — Bab XA — Hak Asasi Manusia (Pasal 28A–28J)

- **Mode:** `bfs`
- **Status:** `pending`
- **Depends On:** 0001
- **Full Raw Source File Gate:** WAJIB — unduh file utuh resmi + SHA-256 + `source_url` sebelum ekstraksi pasal.

## Tujuan
Katalog HAM, non-retroaktif Pasal 28I(1), privasi 28G(1), informasi 28F, uji pembatasan 28J(2).

## Definition of Done
- [ ] File sumber utuh resmi tersimpan/terindeks (jika berlaku) dengan `source_url`, `retrieved_at`, `sha256`, `byte_size`.
- [ ] Ekspresi `corpus/` + edge `delegates_to` / `continues_via` / `interprets` tercatat.
- [ ] Seluruh pasal diklasifikasikan (`enforceable` | `delegated` | `interpretive`); rule `enforceable` dilengkapi `*_test.rego`.
- [ ] Status awal artefak AI: `review_status: draft` (tunggu HITL sesuai `docs/hitl-policy.md`).
- [ ] `python3 scripts/repo_audit.py --json` lulus (`exit_code: 0`).
