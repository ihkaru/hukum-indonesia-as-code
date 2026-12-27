# Phase 0102 — Kalibrasi heuristik A* & metrik kepastian hukum

- **Mode:** `bfs`
- **Status:** `pending`
- **Depends On:** 0100, 0101
- **Full Raw Source File Gate:** Tidak wajib file hukum baru (fase kode/integrasi internal).

## Tujuan
Kalibrasi bobot h_impact(n) dan tetapkan KPI objektif (ambiguity_gap, orphan_delegations, deterrence_gap, conflict_count).

## Definition of Done
- [ ] File sumber utuh resmi tersimpan/terindeks (jika berlaku) dengan `source_url`, `retrieved_at`, `sha256`, `byte_size`.
- [ ] Ekspresi `corpus/` + edge `delegates_to` / `continues_via` / `interprets` tercatat.
- [ ] Seluruh pasal diklasifikasikan (`enforceable` | `delegated` | `interpretive`); rule `enforceable` dilengkapi `*_test.rego`.
- [ ] Status awal artefak AI: `review_status: draft` (tunggu HITL sesuai `docs/hitl-policy.md`).
- [ ] `python3 scripts/repo_audit.py --json` lulus (`exit_code: 0`).
