# Phase 0022 — Bab XVI — Perubahan Undang-Undang Dasar (Pasal 37)

- **Mode:** `bfs`
- **Status:** `pending`
- **Depends On:** 0001
- **Full Raw Source File Gate:** WAJIB — unduh file utuh resmi + SHA-256 + `source_url` sebelum ekstraksi pasal.

## Tujuan
Rekonsiliasi draf Pasal 37 terhadap PDF utuh, ayat (1)–(5), & invariant NKRI.

## Definition of Done
- [ ] File sumber utuh resmi tersimpan/terindeks (jika berlaku) dengan `source_url`, `retrieved_at`, `sha256`, `byte_size`.
- [ ] Ekspresi `corpus/` + edge `delegates_to` / `continues_via` / `interprets` tercatat.
- [ ] Seluruh pasal diklasifikasikan (`enforceable` | `delegated` | `interpretive`); rule `enforceable` dilengkapi `*_test.rego`.
- [ ] Status awal artefak AI: `review_status: draft` (tunggu HITL sesuai `docs/hitl-policy.md`).
- [ ] `python3 scripts/repo_audit.py --json` lulus (`exit_code: 0`).
