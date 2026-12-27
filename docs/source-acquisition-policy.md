# Primary-Source Full-File Acquisition Policy (Anti-Hallucination Gate)

**Aturan Wajib:** Tidak ada pasal, penjelasan, atau Putusan Pengadilan yang boleh ditulis ulang ke `corpus/` atau `jurisprudence/` hanya dari ingatan LLM. Setiap unit korpus **wajib memiliki file utuh resmi dari internet** yang dapat diverifikasi ulang secara kriptografis.

## 1. Sumber Primer yang Diakui (Urutan Otoritas)

1. **Peraturan Perundang-undangan:**
   - `https://peraturan.bpk.go.id/` (JDIH BPK RI — PDF Lembaran Negara / Tambahan Lembaran Negara)
   - `https://jdih.setneg.go.id/` (Sekretariat Negara)
   - `https://peraturan.go.id/` (Kemenkumham)
   - `https://www.dpr.go.id/` & `https://www.mpr.go.id/` (Naskah UUD 1945 & Risalah)
2. **Yurisprudensi:**
   - `https://www.mkri.id/` (Putusan Mahkamah Konstitusi RI)
   - `https://putusan3.mahkamahagung.go.id/` (Direktori Putusan Mahkamah Agung RI)
3. **Naskah Kolonial / Historis:**
   - Arsip resmi (*Staatsblad*, ANRI, JDIH BPK, atau repositori akademik terpercaya dengan metadata provenance eksplisit).

## 2. Lokasi Penyimpanan & Manifest Bukti

Untuk setiap Expression di `corpus/id/<work>/expressions/<lang>@<valid_from>/`:
- Simpan file utuh asli di `raw/` (atau lampirkan referensi SHA-256 + URL permanen bila ukuran file terlalu besar untuk Git, dicatat via manifest GitOps).
- Catat metadata wajib di `expression.meta.yaml`:
  ```yaml
  acquisition_status: "verified_full_file"   # pending_raw_file | verified_full_file | scan_needs_ocr
  source_url: "https://peraturan.bpk.go.id/..."
  retrieved_at: "YYYY-MM-DD"
  raw_file: "raw/uud1945-perubahan-iv.pdf"
  sha256: "<64-hex-sha256>"
  byte_size: 123456
  mime_type: "application/pdf"
  ```

## 3. Batas Penyimpanan Biner (Skala Ribuan Fase)

- PDF resmi berukuran **<= 2 MB** (seperti UUD 1945 dan perubahan I–IV) boleh disimpan langsung di `raw/` dalam Git.
- PDF resmi berukuran **> 2 MB** atau gelombang korpus skala besar (`0200+`) sebaiknya disimpan di **Git LFS / object storage (S3)**, sementara `expression.meta.yaml` tetap menyimpan `source_url`, `retrieved_at`, `sha256`, `byte_size`, dan `storage_backend` di Git agar clone & CI tetap ringan.

## 4. Protokol Bila File Utuh Belum Tersedia

- Set `acquisition_status: "pending_raw_file"`.
- **Dilarang** mengisi teks pasal penuh dari memori model.
- Rule `rules/` yang merujuk korpus `pending_raw_file` **dilarang** dipromosikan dari `review_status: draft` sampai file utuh diperoleh dan dicocokkan baris-per-baris.
- Gunakan ekstraksi deterministik / OCR terverifikasi (untuk scan lama seperti *Staatsblad* 1925) dan tandai `review_status: draft` hingga lolos HITL check.
