# Phase 0001 — Akuisisi File Utuh Resmi UUD 1945 & Konstitusi Historis

- **Mode:** `bfs`
- **Status:** `done` *(8 PDF resmi terverifikasi; 3 dokumen pra-1959 dicatat jujur sebagai `pending_raw_file` untuk Phase `0024`)*
- **Depends On:** `0000`
- **Full Raw Source File Gate:** WAJIB — terverifikasi otomatis via SHA-256 oleh `analysis/graph/legal_graph_audit.py`.

## Inventaris PDF Resmi Terverifikasi (2026-12-28)

| Expression | File | Sumber Primer | Ukuran | SHA-256 |
| :--- | :--- | :--- | ---: | :--- |
| `uud1945/ind@1945-08-18` | `raw/UUD45.pdf` (9 hlm) | `https://peraturan.bpk.go.id/Download/92283/UUD45.pdf` | 30,515 B | `c59c0fee8ceff7e5a983c06ce55efca03d6b341ff54c3d0612ae87bf3cedd519` |
| `uud1945/ind@1945-08-18` | `raw/uud1945-asli-mkri.pdf` (18 hlm) | `https://www.mkri.id/public/content/infoumum/regulation/pdf/UUD45%20ASLI.pdf` | 88,588 B | `1d6543303b4134daa74c0d91dc8bb1f7b4cc5ab95bf309f41bddfdd07e67e7a4` |
| `uuds-1950/ind@1950-08-17` | `raw/UU_Nomor_7_Tahun_1950.pdf` | `https://peraturan.bpk.go.id/Download/27229/UU%20Nomor%207%20Tahun%201950.pdf` | 156,316 B | `307bf7849fc7dcc0ca712edc63b8c27f1e4608f5e24acaa1ea97af0a38cc7e39` |
| `uud1945/ind@1999-10-19` | `raw/UUD45_perubahan1.pdf` (3 hlm) | `https://peraturan.bpk.go.id/Download/92284/UUD45_perubahan1.pdf` | 15,922 B | `7d8f3110f8d234b755678986e3584f7c1c1d8e010fe1b1ba21fc17a8d98e23b2` |
| `uud1945/ind@2000-08-18` | `raw/UUD45_perubahan2.pdf` (8 hlm) | `https://peraturan.bpk.go.id/Download/92285/UUD45_perubahan2.pdf` | 23,271 B | `e8f1669214348851b48a1efcc2daafce1a809bb0b312c8cba772459e0e02ab6f` |
| `uud1945/ind@2001-11-09` | `raw/UUD45_perubahan3.pdf` (9 hlm) | `https://peraturan.bpk.go.id/Download/92286/UUD45_perubahan3.pdf` | 26,214 B | `11f12075a6c51610d4ea94361ec315079b9f8f583731e4d84d47556bbfe960e6` |
| `uud1945/ind@2002-08-10` | `raw/UUD45_perubahan4.pdf` (6 hlm) | `https://peraturan.bpk.go.id/Download/92287/UUD45_perubahan4.pdf` | 20,006 B | `fb5f83279e9c3540c51ae6c37d9640ff66224b661e4a31e0e10974b91978e755` |
| `uud1945/ind@2002-08-10` | `raw/UUD45_SatuNaskah.pdf` (28 hlm) | `https://peraturan.bpk.go.id/Download/92288/UUD45_SatuNaskah.pdf` | 196,608 B | `6d629da7bdbec439629899c30ffea9df0aba842bf2406fad8ff6cc393edd3854` |

## Catatan Kejujuran Audit
- 2 ID BPK hasil indeks pencarian web awal (`38743`, `106963`) ternyata **salah dokumen** (Perbup Sleman 2013 & Pergub Gorontalo 2019), langsung dihapus & diganti melalui pencarian langsung ke JDIH BPK (`101646`, `38102`) yang isinya diverifikasi lewat `pdftotext`.
- Masih `pending_raw_file` (tidak menyandera cabang `0002–0023` berkat *ancestor-scoped gating*): `Indische Staatsregeling 1925`, `Konstitusi RIS 1949`, dan `Dekrit Presiden 5 Juli 1959` (diselesaikan di/sebelum Phase `0024`).
