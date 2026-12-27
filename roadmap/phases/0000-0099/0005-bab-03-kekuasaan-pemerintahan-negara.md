# Phase 0005 — Bab III — Kekuasaan Pemerintahan Negara (Pasal 4–16; catatan Bab IV dihapus)

- **Mode:** `bfs`
- **Status:** `pending`
- **Depends On:** 0001
- **Full Raw Source File Gate:** WAJIB — unduh file utuh resmi + SHA-256 + `source_url` sebelum ekstraksi pasal.

## Tujuan
Presiden/Wapres, Pasal 7 (sudah ada draf awal — rekonsiliasi terhadap PDF utuh!), 7A–7C, 8–16; catat Bab IV DPA dihapus pada Perubahan IV.

## Definition of Done
- [ ] File sumber utuh resmi tersimpan/terindeks (jika berlaku) dengan `source_url`, `retrieved_at`, `sha256`, `byte_size`.
- [ ] Ekspresi `corpus/` + edge `delegates_to` / `continues_via` / `interprets` tercatat.
- [ ] Seluruh pasal diklasifikasikan (`enforceable` | `delegated` | `interpretive`); rule `enforceable` dilengkapi `*_test.rego`.
- [ ] Status awal artefak AI: `review_status: draft` (tunggu HITL sesuai `docs/hitl-policy.md`).
- [ ] `python3 scripts/repo_audit.py --json` lulus (`exit_code: 0`).
