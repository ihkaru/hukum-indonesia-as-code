# Pasal 37 — Perubahan Undang-Undang Dasar

- **URI:** `/akn/id/act/uud1945/1945-08-18/ind@2002-08-10#pasal_37`
- **Asal perubahan:** Perubahan Keempat UUD 1945 (10 Agustus 2002)
- **Tipe norma:** `enforceable` (ayat 4 memiliki catatan ambiguitas matematis untuk `N` ganjil — lihat `proposals/0001-pasal37-odd-n-ambiguity.md`).

- **Ayat (4):** *"Putusan untuk mengubah pasal-pasal Undang-Undang Dasar dilakukan dengan persetujuan sekurang-kurangnya lima puluh persen ditambah satu anggota dari seluruh anggota Majelis Permusyawaratan Rakyat."*
- **Ayat (5):** Hard invariant — bentuk Negara Kesatuan Republik Indonesia tidak dapat dilakukan perubahan.

| Ayat | Pemetaan | Target |
| :--- | :--- | :--- |
| Ayat (1) — Usul >= 1/3 anggota MPR | `enforceable` | `rules/id/uud1945/2002-08-10/pasal37/pasal37.rego` |
| Ayat (2) — Usul tertulis + bagian + alasan | `enforceable` | *(direncanakan iterasi berikutnya)* |
| Ayat (3) — Hadir >= 2/3 anggota MPR | `enforceable` | `rules/id/uud1945/2002-08-10/pasal37/pasal37.rego` |
| Ayat (4) — Setuju >= 50% + 1 seluruh MPR | `enforceable` | `rules/id/uud1945/2002-08-10/pasal37/pasal37.rego` |
| Ayat (5) — NKRI tidak dapat diubah | `enforceable` (`fatal`) | `rules/id/uud1945/2002-08-10/pasal37/pasal37.rego` |
