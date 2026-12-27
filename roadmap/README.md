# Master Roadmap — `hukum-indonesia-as-code`

Strategi pemetaan memakai **pencarian graf dua tahap**:
- **Tahap Awal (`BFS` — *Breadth-First Search*):** Sapu bersih seluruh **UUD NRI 1945 (Perubahan Keempat, 2002)** dari halaman pertama (**Pembukaan**) hingga akhir (**Bab I–XVI termasuk VIIA/VIIB/VIIIA/IXA/XA, Aturan Peralihan I–III, dan Aturan Tambahan I–II**), lengkap dengan **file sumber utuh resmi** dan diff historis (1925 → 2002).
- **Tahap Tengah & Akhir (`A*` — *Impact-Weighted Priority Search*):** Dari *edge* `delegates_to` & konflik norma yang ditemukan BFS, perluasan ke **TAP MPR → UU/Perppu → PP → Perpres → Perlem/Permen → Perda** diprioritaskan oleh skorer A* menuju korpus yang paling berdampak meningkatkan **kepastian hukum**.

> **Aturan Besi Anti-Halusinasi:** Setiap korpus wajib memiliki **file utuh resmi dari internet** (`source_url`, `retrieved_at`, `sha256`, `byte_size`) sebelum diturunkan ke `rules/` atau dipromosikan dari `draft`. Lihat [docs/source-acquisition-policy.md](../docs/source-acquisition-policy.md).

## Navigasi Cepat untuk Agent & Kontributor

```bash
# Lihat fase optimal berikutnya yang harus dikerjakan (BFS sebelum A*)
python3 analysis/graph/roadmap_scheduler.py --next --json

# Validasi integritas seluruh fase, dependensi DAG, & tautan file
python3 analysis/graph/roadmap_scheduler.py --audit --json
```

File antrean mesin: [frontier.json](./frontier.json) (mendukung ribuan fase via *sharded buckets* 100 fase/folder).

## Rentang Nomor Fase (Skalabel ke 10.000+ Fase)

| Bucket | Rentang | Mode | Cakupan | Status |
| :--- | :--- | :--- | :--- | :--- |
| `0000-0099` | `0000`–`0024` | `BFS` | Bootstrap, akuisisi PDF utuh UUD 1945, & sapu bersih Pembukaan + 21 Bab (20 aktif + Bab IV dihapus) + Aturan Peralihan/Tambahan + diff historis | Aktif (24 fase) |
| `0100-0199` | `0100`–`0103` | `BFS` | Jembatan kausal (`parameters.yaml → rules/ → analysis/`), pipeline MKRI, kalibrator A*, generator Policy Brief | Terjadwal |
| `0200-0299` | `0200`–`0202+` | `A*` | Seed awal UU/Perppu berdampak tinggi (`UU 12/2011 jo. 13/2022`, `UU 27/2022 PDP`, `UU MD3 / Tatib MPR`) | Terkunci sampai BFS `0000–0024` & `0100–0103` selesai |
| `0300-0999` | *(slot terbuka)* | `A*` | Perluasan TAP MPR & Undang-Undang / Perppu hasil penemuan `delegates_to` | Terbuka |
| `1000-4999` | *(slot terbuka)* | `A*` | PP, Perpres, Peraturan Lembaga/Menteri, Perda (dipilih berdasarkan skor dampak A*) | Terbuka |
| `5000-9999` | *(slot terbuka)* | `A*` | Gelombang RFC reformasi, stress-test *game theory* / *systems thinking*, Policy Brief & umpan balik empiris | Terbuka |

## Formula Prioritas A* (Tahap `0200+`)

Untuk node kandidat $n$ yang seluruh dependensinya (`depends_on`) telah `done`:

$$S(n) = h_{\text{impact}}(n) - g_{\text{cost}}(n)$$

- **$g_{\text{cost}}(n) \in [0, 10]$**: Estimasi biaya/effort akuisisi file utuh, verifikasi MK, dan kompleksitas pemodelan (semakin rendah semakin siap dieksekusi).
- **$h_{\text{impact}}(n) \in [0, 100]$**: Heuristik estimasi dampak kepastian hukum = jumlah berbobot dari: `ambiguity_density`, `orphan_delegations`, `mk_dispute_frequency`, `deterrence_gap`, `cross_law_conflict`, dan `economic_population_reach`.
- Bobot bersifat eksplisit & dapat dikalibrasi ulang pada Fase `0102`.

## Indeks Fase Awal

- **Tahap 0 (`BFS` — UUD 1945 Lengkap):** lihat [phases/0000-0099/](./phases/0000-0099/) (`0000` selesai; berikutnya `0001`).
- **Tahap 1 (`BFS` — Jembatan Kausal):** lihat [phases/0100-0199/](./phases/0100-0199/).
- **Tahap 2 (`A*` — Kandidat Awal UU):** lihat [phases/0200-0299/](./phases/0200-0299/).
