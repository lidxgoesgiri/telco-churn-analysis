# Telco Customer Churn Analysis — Tugas Besar Penambangan Data

**BBK2LAB3 | Telkom University | Semester Genap 2025/2026**
Kerangka kerja: **CRISP-DM** · Dataset: Telco Customer Churn (7043 baris, 21 kolom)

Analisis end-to-end untuk (1) memprediksi pelanggan churn (Supervised Learning),
(2) memahami segmen pelanggan (Unsupervised Learning), dan (3) menyajikan hasil
dalam dashboard interaktif.

---

## Struktur Proyek

```
.
├── main.py                 # Pipeline lengkap Tahap 0–5 (EDA, prep, klasifikasi, clustering)
├── generate_report.py      # Tahap 7: laporan ringkasan otomatis (.txt)
├── dashboard.py            # Tahap 6: dashboard Streamlit (4 halaman)
├── data/
│   └── WA_Fn-UseC_-Telco-Customer-Churn.csv
└── output/
    ├── figures/            # 15 grafik (.png)
    ├── models/             # scaler + model (.pkl) + metadata
    └── results/            # tabel perbandingan, profil klaster, laporan
```

## Prasyarat

- Python 3 (diuji pada Python 3.14)
- Library: `pandas numpy matplotlib seaborn scikit-learn imbalanced-learn joblib streamlit`

Instalasi dependensi:

```bash
pip install pandas numpy matplotlib seaborn scikit-learn imbalanced-learn joblib streamlit
```

> Catatan: pada environment ini Python dipanggil dengan `py`. Sesuaikan jika
> sistem Anda memakai `python` / `python3`.

## Cara Menjalankan

**1. Jalankan pipeline utama** (menghasilkan semua model, grafik, dan hasil evaluasi):

```bash
py main.py
```

**2. Hasilkan laporan ringkasan** (`output/results/laporan_ringkasan.txt`):

```bash
py generate_report.py
```

**3. Jalankan dashboard interaktif**:

```bash
streamlit run dashboard.py
```

> Jalankan `main.py` lebih dulu sebelum dashboard, karena dashboard membaca
> model & gambar dari folder `output/`.

## Ringkasan Tahapan (CRISP-DM)

| Tahap | Isi |
|-------|-----|
| 1. Business Understanding | Permasalahan churn, tujuan bisnis & analitik |
| 2. Data Understanding | Inspeksi data, drop `customerID`, 5 grafik EDA |
| 3. Data Preparation | Imputasi median, encoding, scaling, split 80/20, SMOTE |
| 4. Supervised Learning | Logistic Regression & Naive Bayes + CV 10-fold + evaluasi |
| 5. Unsupervised Learning | K-Means (Elbow + Silhouette) pada subset churn/non-churn |
| 6. Deployment | Dashboard Streamlit 4 halaman (termasuk form prediksi) |
| 7. Pelaporan | Laporan ringkasan otomatis berbasis hasil |

## Catatan Hasil

- Model terbaik dipilih otomatis berdasarkan **F1-Score (Churn=Yes)** pada test set.
- Jumlah klaster optimal ditentukan **data-driven** dari Silhouette Score
  (bukan dipaksakan), lalu setiap klaster diberi **nama persona** bisnis.
- Semua proses memakai `random_state=42` untuk reproducibility.
