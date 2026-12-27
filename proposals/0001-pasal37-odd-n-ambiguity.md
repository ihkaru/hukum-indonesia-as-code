---
proposal_id: "0001"
title: "Eliminasi Ambiguitas Kuorum '50% + 1' pada Pasal 37 ayat (4) untuk N Ganjil"
status: draft_proposal
review_status: draft
author_type: ai_assisted
affected_uris:
  - "/akn/id/act/uud1945/1945-08-18/ind@2002-08-10#pasal_37__ayat_4"
created_at: "2026-12-28"
---

## 1. Masalah Kepastian Hukum (AS-IS)

Teks resmi Pasal 37 ayat (4) UUD NRI 1945 menyatakan persetujuan sekurang-kurangnya *"lima puluh persen ditambah satu anggota dari seluruh anggota Majelis Permusyawaratan Rakyat."*

Verifikasi integer eksak melalui `python3 analysis/game-theory/voting_power_and_quorum.py --json` menunjukkan **celah ambiguitas 1 suara** setiap kali total anggota MPR (`N`) bernilai **ganjil**:

- **MPR 2024–2029 (`N = 732`, genap):** `strict_majority (> N/2) = 367` dan `ceil(N/2 + 1) = 367` (`ambiguity_gap_votes = 0`).
- **MPR 2019–2024 (`N = 711`, ganjil):** `strict_majority (> 355,5) = 356`, tetapi literal `ceil(355,5 + 1) = 357` (`ambiguity_gap_votes = 1`).

Pada pemungutan suara margin tipis (`yes_votes = 356` saat `N = 711`), keabsahan perubahan konstitusi menjadi rentan terhadap sengketa tafsir prosedural.

## 2. Analisis Systems Thinking

- **Loop:** Ambiguitas batas 1 suara pada `N` ganjil meningkatkan probabilitas sengketa keabsahan sidang → memicu krisis legitimasi & delegitimasi hasil amandemen → memperbesar beban tafsir lembaga pengadilan/politik.
- **Delay:** Karena amandemen jarang terjadi, bug laten ini bersembunyi bertahun-tahun sampai komposisi kursi berubah menjadi ganjil (mis. pemekaran provinsi mengubah jumlah anggota DPD).

## 3. Analisis Game Theory & Matematika Relevan

- **Strategi aktor pada margin tipis:** Jika aturan pembulatan tidak dikunci sebelum pemungutan suara, pihak pendukung memilih `floor(N/2) + 1` (356), sedangkan pihak penolak memilih `ceil(N/2 + 1)` (357) — menghasilkan **permainan koordinasi tidak deterministik (*ambiguity rent-seeking*)**.
- **Pivotality:** Pergeseran kuorum 1 suara pada ambang kemenangan dapat mengubah *Shapley-Shubik / Banzhaf pivot* bagi blok minoritas kecil (seperti DPD atau koalisi kecil). Lihat skrip reproduksi: `python3 analysis/game-theory/voting_power_and_quorum.py --json`.

## 4. Rekomendasi Perbaikan (TO-BE — Tanpa Perlu Amandemen Konstitusi Terlebih Dahulu)

1. **Solusi cepat (Tata Tertib MPR / UU MD3):** Tetapkan rumus integer deterministik secara eksplisit (pilihan paling konservatif terhadap teks literal *"50% ditambah satu"* adalah `ceil_half_plus_one`: `yes_votes * 2 >= total_members + 2`, atau nyatakan eksplisit bila menghendaki mayoritas mutlak `yes_votes * 2 > total_members`).
2. **Solusi struktural (saat evaluasi jangka panjang):** Selalu desain komposisi total kursi atau definisi kuorum dalam bentuk pertidaksamaan tanpa frasa pembulatan implisit (mis. *"lebih dari separuh"* atau *"sekurang-kurangnya dua pertiga"* dengan aturan pembulatan ke atas yang tertulis).

## 5. Verifikasi & Kriteria Keberhasilan

- `ambiguity_gap_votes` pada mesin aturan turun menjadi **0** untuk seluruh `N >= 1` (genap maupun ganjil).
- Uji unit `rules/id/uud1945/2002-08-10/pasal37/pasal37_test.rego` lulus untuk `N = 711` dan `N = 732`.
