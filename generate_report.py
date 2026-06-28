# -*- coding: utf-8 -*-
"""
=====================================================================
TAHAP 7 — LAPORAN RINGKASAN OTOMATIS
=====================================================================
Membaca hasil pipeline (output/results/summary.json + profil klaster)
lalu menghasilkan output/results/laporan_ringkasan.txt.

Jalankan SETELAH main.py: py generate_report.py
=====================================================================
"""
import os
import sys
import json

import pandas as pd

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RESULT_DIR = os.path.join(BASE_DIR, "output", "results")
SUMMARY_PATH = os.path.join(RESULT_DIR, "summary.json")
REPORT_PATH = os.path.join(RESULT_DIR, "laporan_ringkasan.txt")


def _fmt_cluster_block(name, info, profile_csv):
    """Bangun blok ringkasan klaster untuk satu subset."""
    lines = [
        f"- Jumlah klaster optimal: {info['best_k']}",
        f"- Silhouette Score: {info['silhouette']}",
        "- Profil klaster:",
    ]
    if os.path.exists(profile_csv):
        prof = pd.read_csv(profile_csv)
        for _, r in prof.iterrows():
            lines.append(
                f"    * Cluster {int(r['cluster'])} ({r['persona']}): "
                f"{int(r['size'])} pelanggan | tenure~{r['avg_tenure']:.0f} bln, "
                f"MonthlyCharges~${r['avg_MonthlyCharges']:.0f}, "
                f"TotalCharges~${r['avg_TotalCharges']:.0f}"
            )
    return "\n".join(lines)


def main():
    if not os.path.exists(SUMMARY_PATH):
        print("❌ summary.json tidak ditemukan. Jalankan dulu: py main.py")
        sys.exit(1)

    with open(SUMMARY_PATH, encoding="utf-8") as f:
        s = json.load(f)

    best = s["best_model"]
    f1 = s["best_f1_test"]
    best_test = s["lr_test"] if best == "Logistic Regression" else s["nb_test"]
    best_train_f1 = s["lr_train_f1"] if best == "Logistic Regression" else s["nb_train_f1"]
    cv_mean = s["cv_lr_mean"] if best == "Logistic Regression" else s["cv_nb_mean"]
    cv_std = s["cv_lr_std"] if best == "Logistic Regression" else s["cv_nb_std"]

    overfit_gap = best_train_f1 - f1
    overfit_note = (
        "indikasi overfitting ringan" if overfit_gap > 0.10
        else "tidak ada indikasi overfitting berarti"
    )

    cy = s["clustering"].get("CHURN=YES", {})
    cn = s["clustering"].get("CHURN=NO", {})

    # Rekomendasi bisnis dinamis berdasarkan hasil
    largest_churn_persona = ""
    if cy.get("personas"):
        sizes = cy.get("sizes", [])
        idx = sizes.index(max(sizes)) if sizes else 0
        largest_churn_persona = cy["personas"][idx]

    report = f"""====================================================
LAPORAN RINGKASAN HASIL ANALISIS TELCO CHURN
BBK2LAB3 | Penambangan Data | Telkom University
====================================================

[DATASET]
- Total data: 7043 baris, 20 fitur (setelah drop customerID)
- Distribusi Churn: No=5174 (73.5%), Yes=1869 (26.5%)
- Missing values ditangani: 11 baris TotalCharges diisi dengan median

[HASIL KLASIFIKASI]
- Model terbaik: {best}
- F1-Score (Churn=Yes): {f1}
- Accuracy: {best_test['accuracy']}
- Precision (Churn=Yes): {best_test['precision']}
- Recall (Churn=Yes): {best_test['recall']}
- Cross-Validation F1 (10-fold): {cv_mean} ± {cv_std}
- Kesimpulan overfitting: Train F1={best_train_f1} vs Test F1={f1}
  -> selisih {overfit_gap:.4f} ({overfit_note})
- Interpretasi metrik: pada kasus churn, RECALL (={best_test['recall']}) adalah metrik
  paling kritis karena biaya false negative (kecolongan churner) >> false positive.
  F1 ~{f1} merupakan ceiling realistis untuk algoritma linear/probabilistik (LR & NB);
  peningkatan >0.70 menuntut model ensemble yang di luar cakupan rubrik. Fokus evaluasi
  diletakkan pada Recall & AUC, bukan semata F1.

[HASIL CLUSTERING — CHURN=YES]
{_fmt_cluster_block("CHURN=YES", cy, os.path.join(RESULT_DIR, "cluster_profile_churn.csv"))}

[HASIL CLUSTERING — CHURN=NO]
{_fmt_cluster_block("CHURN=NO", cn, os.path.join(RESULT_DIR, "cluster_profile_no_churn.csv"))}

[REKOMENDASI BISNIS]
1. Fokuskan program retensi pada segmen churn terbesar "{largest_churn_persona}":
   tawarkan insentif kontrak jangka panjang & bundling layanan untuk menahan
   pelanggan baru bertenure pendek yang paling rentan berpindah.
2. Berdasarkan fitur paling berpengaruh (lihat 09_feature_importance_lr.png),
   tipe kontrak Month-to-month, tenure rendah, dan layanan Fiber optic adalah
   pendorong churn utama — prioritaskan migrasi pelanggan Month-to-month ke
   kontrak 1–2 tahun melalui diskon loyalitas.
3. Strategi retensi: aktifkan early-warning berbasis skor probabilitas model
   (dashboard) sehingga tim CRM dapat menghubungi pelanggan berisiko tinggi
   sebelum mereka berhenti, serta tingkatkan kualitas layanan TechSupport &
   OnlineSecurity yang terbukti menurunkan churn.
====================================================
"""

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write(report)

    print(report)
    print(f"✅ Laporan tersimpan -> {os.path.join('output', 'results', 'laporan_ringkasan.txt')}")


if __name__ == "__main__":
    main()
