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

## Panduan Review Manusia (HITL UX — 3–5 Menit/Item)

Mesin mengurus *mekanik* (`sha256`, siklus DAG, sintaks & test Rego, skema JSONL). **Mata manusia fokus pada substansi hukum & risiko** — maksimal 3–5 item per sesi agar terhindar dari *approval fatigue*:

1. **Lihat antrean prioritas** (hanya item siap dengan PDF utuh terverifikasi):
   ```bash
   python3 scripts/hitl_review.py queue --limit 5
   ```
2. **Buka paket review terfokus** (PDF asli + teks ekstrak + `.rego` + `_test.rego`):
   ```bash
   python3 scripts/hitl_review.py show pasal37
   ```
3. **Baca PDF resmi dulu (*Provisional Judgment First*)** — rumuskan 1 baris pemahaman Anda *sebelum* membaca draf `.rego`. Bila solo-maintainer, beri jeda antar sesi *generate* AI dan sesi *review*.
4. **Cek 3 pertanyaan saja:**
   - Apakah teks ekstrak & klausul pengecualian (*"kecuali"*) cocok 100% dengan PDF resmi?
   - Apakah `norm_type` (`enforceable` / `delegated` / `interpretive`) tidak mengunci frasa kabur menjadi boolean?
   - Apakah batas ekstrem (`{}`, salah tipe, `even`/`odd` pada kuorum) sudah tertutup?
5. **Catat keputusan tanpa edit JSONL manual** (uji dulu dengan `--dry-run`, lalu hapus `--dry-run`):
   ```bash
   python3 scripts/hitl_review.py record \
     --uri "/akn/id/act/uud1945/1945-08-18/ind@2002-08-10#pasal_37" \
     --plane rules --author ai-agent --reviewer ihkaru --action approve \
     --provisional-judgment --source-verified \
     --rationale "Teks Pasal 37 & batas genap/ganjil sesuai UUD45_SatuNaskah.pdf." --dry-run
   ```

### Batch Review Pertama yang Disarankan (Mulai Dari Sini)
1. **PDF Sumber Utama:** [`UUD45_SatuNaskah.pdf`](corpus/id/uud1945/expressions/ind@2002-08-10/raw/UUD45_SatuNaskah.pdf) (28 hlm, resmi Sekjen MPR / JDIH BPK)
2. **Rule 1 (`pasal07`):** [`pasal07.rego`](rules/id/uud1945/2002-08-10/pasal07/pasal07.rego) + [`pasal07_test.rego`](rules/id/uud1945/2002-08-10/pasal07/pasal07_test.rego)
3. **Rule 2 (`pasal20`):** [`pasal20.rego`](rules/id/uud1945/2002-08-10/pasal20/pasal20.rego) + [`pasal20_test.rego`](rules/id/uud1945/2002-08-10/pasal20/pasal20_test.rego)
4. **Rule 3 (`pasal37`) + RFC 0001:** [`pasal37.rego`](rules/id/uud1945/2002-08-10/pasal37/pasal37.rego) + [`0001-pasal37-odd-n-ambiguity.md`](proposals/0001-pasal37-odd-n-ambiguity.md)

## Tata Kelola Agen & HITL

- **`AGENTS.md`**: *Single source of truth* lintas-agen (batas **Always / Ask First / Never**, dirujuk oleh shim `GEMINI.md`).
- **`docs/hitl-policy.md`**: Prinsip HITL berjenjang (*HOTL / HOOTL / HITL*), *Cognitive Forcing Functions*, *Separation of Duties*, dan pemantauan *automation bias*.
- **`.github/CODEOWNERS` & `.github/PULL_REQUEST_TEMPLATE/hitl-legal-review.md`**: Routing tinjauan risiko & checklist anti-*rubber-stamping*.
- **`audits/hitl_decisions.jsonl`**: Ledger keputusan tinjauan manusia yang diaudit oleh `analysis/governance/hitl_audit.py`.

## Status Verifikasi

- Revisi terakhir UUD NRI 1945 yang sah secara hukum hingga Desember 2026: **Perubahan Keempat (10 Agustus 2002)**.
- Wacana Amandemen Kelima (PPHN, dll.) **bukan** hukum aktif; bila dimodelkan, wajib berada di `proposals/` dengan `status: draft_proposal`.
- Semua draf yang dihasilkan AI agent wajib dimulai pada `review_status: draft` dan diverifikasi terhadap naskah resmi (JDIH, DPR, MPR, MKRI, Lembaran Negara).
