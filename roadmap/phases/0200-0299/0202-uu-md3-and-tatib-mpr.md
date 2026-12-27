# Phase 0202 — UU MD3 & Tata Tertib MPR (prosedur legislasi & kuorum)

- **Mode:** `astar`
- **Status:** `pending`
- **Depends On:** 0103
- **Full Raw Source File Gate:** WAJIB — unduh file utuh resmi + SHA-256 + `source_url` sebelum ekstraksi pasal.

## Tujuan
Turunan operasional Pasal 2, 3, 20, dan 37 untuk menutup RFC 0001.

## Estimasi Heuristik A* (Sementara — Dikalibrasi di Fase `0102`)
- `g_cost`: `4.0`
- `h_impact`: `58` (`{"ambiguity_density": 12, "orphan_delegations": 8, "mk_dispute_frequency": 12, "deterrence_gap": 6, "cross_law_conflict": 10, "economic_population_reach": 10}`)
- `S(n) = h_impact - g_cost = 54.0`

## Definition of Done
- [ ] File sumber utuh resmi tersimpan/terindeks (jika berlaku) dengan `source_url`, `retrieved_at`, `sha256`, `byte_size`.
- [ ] Ekspresi `corpus/` + edge `delegates_to` / `continues_via` / `interprets` tercatat.
- [ ] Seluruh pasal diklasifikasikan (`enforceable` | `delegated` | `interpretive`); rule `enforceable` dilengkapi `*_test.rego`.
- [ ] Status awal artefak AI: `review_status: draft` (tunggu HITL sesuai `docs/hitl-policy.md`).
- [ ] `python3 scripts/repo_audit.py --json` lulus (`exit_code: 0`).
