# Phase 0200 — UU 12/2011 jo. UU 13/2022 — Pembentukan Peraturan Perundang-undangan

- **Mode:** `astar`
- **Status:** `pending`
- **Depends On:** 0103
- **Full Raw Source File Gate:** WAJIB — unduh file utuh resmi + SHA-256 + `source_url` sebelum ekstraksi pasal.

## Tujuan
Meta-hukum hierarki peraturan, metode omnibus, & partisipasi bermakna.

## Estimasi Heuristik A* (Sementara — Dikalibrasi di Fase `0102`)
- `g_cost`: `3.0`
- `h_impact`: `95` (`{"ambiguity_density": 15, "orphan_delegations": 20, "mk_dispute_frequency": 15, "deterrence_gap": 5, "cross_law_conflict": 25, "economic_population_reach": 15}`)
- `S(n) = h_impact - g_cost = 92.0`

## Definition of Done
- [ ] File sumber utuh resmi tersimpan/terindeks (jika berlaku) dengan `source_url`, `retrieved_at`, `sha256`, `byte_size`.
- [ ] Ekspresi `corpus/` + edge `delegates_to` / `continues_via` / `interprets` tercatat.
- [ ] Seluruh pasal diklasifikasikan (`enforceable` | `delegated` | `interpretive`); rule `enforceable` dilengkapi `*_test.rego`.
- [ ] Status awal artefak AI: `review_status: draft` (tunggu HITL sesuai `docs/hitl-policy.md`).
- [ ] `python3 scripts/repo_audit.py --json` lulus (`exit_code: 0`).
