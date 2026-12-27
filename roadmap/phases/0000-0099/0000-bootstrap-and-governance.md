# Phase 0000 — Bootstrap 5-plane repo, HITL, AGENTS.md & CI

- **Mode:** `bfs`
- **Status:** `done`
- **Depends On:** *(none)*
- **Full Raw Source File Gate:** Tidak wajib file hukum baru (fase kode/integrasi internal).

## Tujuan
Fondasi 5-plane FRBR, AGENTS.md, HITL, CI GitHub Actions hijau.

## Definition of Done
- [ ] File sumber utuh resmi tersimpan/terindeks (jika berlaku) dengan `source_url`, `retrieved_at`, `sha256`, `byte_size`.
- [ ] Ekspresi `corpus/` + edge `delegates_to` / `continues_via` / `interprets` tercatat.
- [ ] Seluruh pasal diklasifikasikan (`enforceable` | `delegated` | `interpretive`); rule `enforceable` dilengkapi `*_test.rego`.
- [ ] Status awal artefak AI: `review_status: draft` (tunggu HITL sesuai `docs/hitl-policy.md`).
- [ ] `python3 scripts/repo_audit.py --json` lulus (`exit_code: 0`).
