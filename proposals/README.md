# Quarantine Zone: Reform Proposals & AI Recommendations

Folder ini **dikarantina secara ketat** dari `corpus/` dan `rules/` aktif.

## Aturan Karantina
1. Tidak ada dokumen, YAML, atau rule `what_if/` di dalam `proposals/` yang boleh mendeklarasikan `status` sebagai aktif (diaudit otomatis oleh `analysis/graph/legal_graph_audit.py`).
2. Setiap rekomendasi AI agent wajib memakai `review_status: draft` dan menyertakan:
   - Sitasi semantic URI yang terdampak (`/akn/id/...`).
   - Analisis **Systems Thinking** (feedback loop, delay, unintended consequences).
   - Analisis **Game Theory / Mechanism Design** (insentif aktor, *pivotality*, risiko *rent-seeking* / *gaming*).
   - Skor delta **Kepastian Hukum** (*ambiguity gap*, *testability*, *delegation completeness*).
   - Pengujian falsifikasi (*boundary test* / sensitivitas parameter).
3. Tidak ada proposal yang dianggap hukum positif sebelum melalui proses legislasi resmi dan verifikasi manusia.
