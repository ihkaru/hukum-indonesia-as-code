# Phase 0021 — Bab XV — Bendera, Bahasa, Lambang Negara & Lagu Kebangsaan (Pasal 35–36C)

- **Mode:** `bfs`
- **Status:** `pending`
- **Depends On:** 0001
- **Full Raw Source File Gate:** WAJIB — unduh file utuh resmi + SHA-256 + `source_url` sebelum ekstraksi pasal.

## Tujuan
Identitas kenegaraan & delegasi UU.

## Definition of Done
- [ ] File sumber utuh resmi tersimpan/terindeks (jika berlaku) dengan `source_url`, `retrieved_at`, `sha256`, `byte_size`.
- [ ] Ekspresi `corpus/` + edge `delegates_to` / `continues_via` / `interprets` tercatat.
- [ ] Seluruh pasal diklasifikasikan (`enforceable` | `delegated` | `interpretive`); rule `enforceable` dilengkapi `*_test.rego`.
- [ ] Status awal artefak AI: `review_status: draft` (tunggu HITL sesuai `docs/hitl-policy.md`).
- [ ] `python3 scripts/repo_audit.py --json` lulus (`exit_code: 0`).
