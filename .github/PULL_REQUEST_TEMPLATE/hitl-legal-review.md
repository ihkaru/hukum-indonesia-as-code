## Ringkasan Perubahan & Tier Risiko
- Plane terdampak: `corpus/` | `jurisprudence/` | `rules/` | `analysis/` | `proposals/` | `governance`
- Tier HITL: `HOTL` | `HOOTL` | `HITL Hard Gate` | `HITL Strict Gate`
- Semantic URI terdampak: `/akn/id/...`
- Status review target: `draft` | `legal_reviewed` | `verified`

## Cognitive Forcing Functions (Wajib Diisi Sebelum Approve)
- [ ] **Provisional Judgment First:** Saya sudah membaca & merumuskan tafsir teks resmi *sebelum* mengevaluasi output/kode AI.
- [ ] **Active Source Verification:** Nomor pasal / Staatsblad / Putusan MK sudah diverifikasi langsung dari sumber resmi (URL tercantum).
- [ ] **Bitemporal Check:** `valid_from` / `valid_to` (valid time) akurat dan tidak menimpa ekspresi historis lama.
- [ ] **Boundary & Fail-Closed Check:** Input kosong `{}`, salah tipe, serta batas `even`/`odd` (jika ada kuorum) sudah teruji.
- [ ] **No Weakened Invariants:** Tidak ada penurunan `norm_type` atau penghapusan test hanya demi meloloskan CI.

## Separation of Duties & Reconciliation
- Author (agent/human):
- Independent Reviewer:
- Jika berbeda dari output AI, alasan override/reconciliation:
- Apakah entri keputusan sudah dicatat di `audits/hitl_decisions.jsonl`? (`ya` / `tidak berlaku`)

## Verifikasi Deterministik
- [ ] `python3 scripts/repo_audit.py --json` lulus (`exit=0`)
- [ ] `opa check --strict rules/` & `opa test rules/` lulus (jika tersedia di environment)
