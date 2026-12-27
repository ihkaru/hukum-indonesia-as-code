# Phase 0103 — Generator output last-mile Policy Brief dari proposals/

- **Mode:** `bfs`
- **Status:** `pending`
- **Depends On:** 0102
- **Full Raw Source File Gate:** Tidak wajib file hukum baru (fase kode/integrasi internal).

## Tujuan
Konversi RFC proposals/ menjadi naskah Policy Brief / masukan partisipasi bermakna siap baca praktisi hukum.

## Definition of Done
- [ ] File sumber utuh resmi tersimpan/terindeks (jika berlaku) dengan `source_url`, `retrieved_at`, `sha256`, `byte_size`.
- [ ] Ekspresi `corpus/` + edge `delegates_to` / `continues_via` / `interprets` tercatat.
- [ ] Seluruh pasal diklasifikasikan (`enforceable` | `delegated` | `interpretive`); rule `enforceable` dilengkapi `*_test.rego`.
- [ ] Status awal artefak AI: `review_status: draft` (tunggu HITL sesuai `docs/hitl-policy.md`).
- [ ] `python3 scripts/repo_audit.py --json` lulus (`exit_code: 0`).
