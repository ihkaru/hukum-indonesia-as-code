# Phase 0001 — Akuisisi file utuh resmi UUD 1945 & konstitusi historis

- **Mode:** `bfs`
- **Status:** `pending`
- **Depends On:** 0000
- **Full Raw Source File Gate:** WAJIB — unduh file utuh resmi + SHA-256 + `source_url` sebelum ekstraksi pasal.

## Tujuan
Unduh PDF utuh resmi (mpr.go.id / dpr.go.id / peraturan.bpk.go.id) untuk UUD 1945 Asli, RIS 1949, UUDS 1950, Dekrit 1959, Perubahan I–IV; catat SHA-256 & source_url.

## Definition of Done
- [ ] File sumber utuh resmi tersimpan/terindeks (jika berlaku) dengan `source_url`, `retrieved_at`, `sha256`, `byte_size`.
- [ ] Ekspresi `corpus/` + edge `delegates_to` / `continues_via` / `interprets` tercatat.
- [ ] Seluruh pasal diklasifikasikan (`enforceable` | `delegated` | `interpretive`); rule `enforceable` dilengkapi `*_test.rego`.
- [ ] Status awal artefak AI: `review_status: draft` (tunggu HITL sesuai `docs/hitl-policy.md`).
- [ ] `python3 scripts/repo_audit.py --json` lulus (`exit_code: 0`).
