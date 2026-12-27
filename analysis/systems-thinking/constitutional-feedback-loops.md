# Systems Thinking: Feedback Loops dalam Kepastian Hukum Indonesia

Pendekatan *Systems Thinking* memandang sistem hukum bukan sebagai daftar pasal statis, melainkan sistem adaptif kompleks dengan **stock-and-flow**, **delay**, dan **feedback loop**.

## Causal Loop Diagram (CLD)

```mermaid
flowchart LR
    A["Ambiguitas Norma & Open-Texture"] -->|"meningkatkan (+)"| B["Beban Tafsir & Diskresi Aparat"]
    B -->|"meningkatkan (+)"| C["Sengketa / Uji Materiil ke MK & MA"]
    C -->|"delay tinggi: bulan-tahun"| D["Putusan Yudisial Baru"]
    D -->|"tanpa sinkronisasi (+)"| E["Drift Aturan vs Teks UU"]
    E -->|"memperburuk (+)"| A

    F["Delegasi 'Diatur dengan UU/PP'"] -->|"delay legislasi (+)"| G["Kekosongan / Tumpang Tindih Aturan Turunan"]
    G -->|"memperbesar (+)"| A

    B -->|"jika p*F < G (+)"| H["Arbitrase Regulasi & Rent-Seeking"]
    H -->|"menggerus (-)"| I["Kepastian Hukum"]
    I -->|"menurunkan (-)"| H

    J["Rules-as-Code + Audit DAG + Mechanism Design"] -->|"menekan (-)"| A
    J -->|"mempercepat deteksi (-)"| G
    J -->|"mempersempit (-)"| E
    J -->|"meningkatkan (+)"| I
```

## Titik Ungkit (*Leverage Points*, Meadows Hierarchy)

1. **Parameter (Daya ungkit rendah):** Mengubah angka denda atau persentase anggaran tanpa memperbaiki probabilitas deteksi (`p_detect`).
2. **Aturan Umpan Balik / Delay (Sedang–Tinggi):** Mengunci batas waktu pengundangan (seperti Pasal 20 ayat 5 = 30 hari) dan deteksi otomatis `delegated_to` yang belum memiliki aturan pelaksana.
3. **Struktur Aturan & Desain Mekanisme (Tinggi):** Menghilangkan ambiguitas batas bilangan ganjil/genap (Pasal 37 ayat 4), menutup celah *closed-world*, dan menyamakan *incentive compatibility* antara kepatuhan dan penegakan.
4. **Arsitektur Informasi (Sangat Tinggi):** Transparansi publik atas graf relasi norma + Putusan MK *point-in-time* sehingga seluruh aktor (regulator, hakim, warga, AI agent) merujuk *source of truth* yang sama.
