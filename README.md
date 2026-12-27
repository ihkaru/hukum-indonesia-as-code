# Hukum Indonesia as Code (`hukum-indonesia-as-code`)

Repositori ini memetakan **sejarah hukum & konstitusi Indonesia sejak era pra-1945 hingga UUD NRI 1945 Perubahan Keempat (2002)** dalam arsitektur **5-Plane Rules-as-Code** berbasis FRBR (Akoma Ntoso / LegalDocML), pemodelan bitemporal, **OPA/Rego 1.0**, **Systems Thinking**, dan **Game Theory / Mechanism Design**.

## Tujuan Besar

Meningkatkan **kepastian hukum (*legal certainty*)** di Indonesia melalui siklus tertutup:
1. **Korpus Historis & Bitemporal Terverifikasi** (`corpus/`) — merekonstruksi norma yang berlaku pada tanggal tertentu (*valid time*) terpisah dari waktu pencatatan Git (*transaction time*).
2. **Jejak Tafsir Yudisial** (`jurisprudence/`) — melacak *living constitution* (Putusan MK/MA) tanpa mengubah naskah historis asli.
3. **Verifikasi Deterministik** (`rules/`) — OPA/Rego 1.0 fail-closed, pemisahan `parameters.yaml` dari logika, dan uji batas (`even`/`odd`, input kosong, konflik hierarki).
4. **Analisis Sistem & Teori Permainan** (`analysis/`) — memetakan *feedback loops*, penundaan delegasi, indeks kekuatan suara (Shapley-Shubik / Banzhaf), ambiguitas kuorum, dan model insentif/deterrence (Becker `p * F >= G`).
5. **Rekomendasi Reformasi Terkarantina** (`proposals/`) — rekomendasi perbaikan berbasis AI agent + tinjauan manusia dengan bukti matematis dan simulasi dampak (*what-if*), terisolasi penuh dari hukum aktif.

## Arsitektur 5 Plane

```text
corpus/         # Plane 1: Immutable FRBR Work -> Expression -> Manifestation + lineage DAG
jurisprudence/  # Plane 2: Putusan MK / MA ledger (non-mutating interpretation overlay)
rules/          # Plane 3: Executable OPA/Rego 1.0 + parameters.yaml + *_test.rego
analysis/       # Plane 4: Systems thinking, game theory math, & graph/bitemporal auditors
proposals/      # Plane 5: Quarantined reform RFCs (AI/human) — NEVER active law
scripts/        # Deterministic repository audit runner
```

## Quickstart

```bash
# Audit seluruh struktur, DAG lineage, interval bitemporal, karantina proposals, & uji matematika
python3 scripts/repo_audit.py --json

# Jalankan analisis kuorum & indeks kekuatan suara (Pasal 37 even vs odd N)
python3 analysis/game-theory/voting_power_and_quorum.py --json

# Jalankan simulasi deterrence & ambiguitas kepastian hukum (Becker / sensitivity)
python3 analysis/game-theory/enforcement_deterrence.py --json

# (Opsional, bila opa & regal terpasang)
opa check --strict rules/
opa test rules/
opa inspect -a rules/
```

## Roadmap & Akuisisi Sumber Utuh

- **`roadmap/README.md` & `roadmap/frontier.json`**: Peta jalan **BFS → A\*** berskala ribuan fase (sharded 100 fase/folder). Fase awal (`0000–0024`) menyapu bersih UUD 1945 dari Pembukaan hingga Aturan Tambahan; ekspansi turunan (`0200+`) diprioritaskan oleh skorer A\*.
- **`docs/source-acquisition-policy.md`**: Aturan wajib memperoleh **file utuh resmi dari internet** (`source_url`, `retrieved_at`, `sha256`, `byte_size`) untuk setiap korpus guna mencegah halusinasi.
- Lihat fase berikutnya: `python3 analysis/graph/roadmap_scheduler.py --next --json`.

## Tata Kelola Agen & HITL

- **`AGENTS.md`**: *Single source of truth* lintas-agen (batas **Always / Ask First / Never**, dirujuk oleh shim `GEMINI.md`).
- **`docs/hitl-policy.md`**: Prinsip HITL berjenjang (*HOTL / HOOTL / HITL*), *Cognitive Forcing Functions*, *Separation of Duties*, dan pemantauan *automation bias*.
- **`.github/CODEOWNERS` & `.github/PULL_REQUEST_TEMPLATE/hitl-legal-review.md`**: Routing tinjauan risiko & checklist anti-*rubber-stamping*.
- **`audits/hitl_decisions.jsonl`**: Ledger keputusan tinjauan manusia yang diaudit oleh `analysis/governance/hitl_audit.py`.

## Status Verifikasi

- Revisi terakhir UUD NRI 1945 yang sah secara hukum hingga Desember 2026: **Perubahan Keempat (10 Agustus 2002)**.
- Wacana Amandemen Kelima (PPHN, dll.) **bukan** hukum aktif; bila dimodelkan, wajib berada di `proposals/` dengan `status: draft_proposal`.
- Semua draf yang dihasilkan AI agent wajib dimulai pada `review_status: draft` dan diverifikasi terhadap naskah resmi (JDIH, DPR, MPR, MKRI, Lembaran Negara).
