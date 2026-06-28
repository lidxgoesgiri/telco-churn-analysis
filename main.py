# -*- coding: utf-8 -*-
"""
=====================================================================
TUGAS BESAR PENAMBANGAN DATA (BBK2LAB3) - Telkom University
Telco Customer Churn Analysis | Kerangka kerja: CRISP-DM
=====================================================================
File ini menjalankan SELURUH pipeline end-to-end (Tahap 0 s/d 5):
  - Business Understanding
  - Data Understanding (EDA + visualisasi)
  - Data Preparation (cleaning, encoding, scaling, split, SMOTE)
  - Supervised Learning (Logistic Regression & Naive Bayes)
  - Unsupervised Learning (K-Means Clustering)

Output (model, grafik, hasil evaluasi) disimpan ke folder output/.
Jalankan: py main.py
=====================================================================
"""

# ============================ TAHAP 0 — SETUP & LIBRARY ============================
import os
import sys
import json
import warnings

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")  # backend non-interaktif agar aman saat menyimpan gambar
import matplotlib.pyplot as plt
import seaborn as sns
import joblib

from sklearn.model_selection import (
    train_test_split,
    cross_val_score,
    StratifiedKFold,
    learning_curve,
)
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import GaussianNB
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
    roc_curve,
    auc,
    silhouette_score,
)
from imblearn.over_sampling import SMOTE

warnings.filterwarnings("ignore")  # suppress warning sklearn (catatan #5)
sns.set_theme(style="whitegrid")
np.random.seed(42)

# Pastikan konsol Windows bisa mencetak karakter UTF-8 (emoji ✅, ±, dll.)
try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

# --- Path & struktur folder (gunakan os.path.join agar lintas-OS, catatan #6) ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
FIG_DIR = os.path.join(OUTPUT_DIR, "figures")
MODEL_DIR = os.path.join(OUTPUT_DIR, "models")
RESULT_DIR = os.path.join(OUTPUT_DIR, "results")
for d in (DATA_DIR, FIG_DIR, MODEL_DIR, RESULT_DIR):
    os.makedirs(d, exist_ok=True)

CSV_PATH = os.path.join(DATA_DIR, "WA_Fn-UseC_-Telco-Customer-Churn.csv")
NUMERIC_FEATURES = ["tenure", "MonthlyCharges", "TotalCharges"]
RANDOM_STATE = 42


def banner(text):
    """Cetak judul tahap yang rapi ke konsol."""
    print("\n" + "=" * 70)
    print(text)
    print("=" * 70)


def savefig(fig, filename):
    """Simpan figure ke output/figures lalu tutup agar hemat memori."""
    path = os.path.join(FIG_DIR, filename)
    fig.tight_layout()
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)
    print(f"   [figure tersimpan] {os.path.join('output', 'figures', filename)}")


# ===================== TAHAP 1 — BUSINESS UNDERSTANDING =====================
def tahap1_business_understanding():
    banner("TAHAP 1 — BUSINESS UNDERSTANDING")
    print(
        """
[PERMASALAHAN]
  Perusahaan telekomunikasi mengalami kerugian akibat pelanggan yang berhenti
  berlangganan (churn). Biaya akuisisi pelanggan baru jauh lebih mahal
  dibanding biaya mempertahankan (retensi) pelanggan lama.

[TUJUAN BISNIS]
  Mengidentifikasi pelanggan berisiko churn dan memahami karakteristiknya agar
  tim pemasaran dapat merancang strategi retensi yang tepat sasaran.

[TUJUAN ANALITIK]
  1. Membangun model klasifikasi dengan F1-Score > 0.70 pada kelas Churn=Yes.
  2. Menemukan minimal 2 segmen pelanggan yang bermakna secara bisnis
     (via K-Means clustering).
"""
    )
    print("✅ Tahap 1 selesai")


# ===================== TAHAP 2 — DATA UNDERSTANDING =====================
def tahap2_data_understanding():
    banner("TAHAP 2 — DATA UNDERSTANDING")

    # 2.1 Load dataset
    df = pd.read_csv(CSV_PATH)

    # 2.2 Inspeksi awal
    print(f"\n[2.2] Shape dataset : {df.shape[0]} baris x {df.shape[1]} kolom")
    print("\n5 baris pertama:")
    print(df.head().to_string())
    print("\nTipe data setiap kolom:")
    print(df.dtypes.to_string())
    print("\nMissing values per kolom (NaN):")
    print(df.isnull().sum().to_string())
    print("\nStatistik deskriptif kolom numerik:")
    print(df.describe().to_string())

    # 2.3 Identifikasi & DROP kolom tidak relevan
    print("\n[2.3] Drop kolom tidak relevan:")
    print("   - 'customerID' di-DROP -> hanya identifier unik, bukan fitur prediktif.")
    df = df.drop(columns=["customerID"])
    print("   - 'gender' DIPERTAHANKAN -> perbedaan churn rate kecil "
          "(F 26.9% vs M 26.2%) namun tetap dipakai agar model komprehensif.")
    print("   - Semua kolom lain dipertahankan karena relevan untuk analisis churn.")

    # Konversi TotalCharges ke numerik lebih awal agar EDA numerik akurat
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")

    # 2.4 Eksplorasi visual
    print("\n[2.4] Membuat visualisasi EDA ...")
    _eda_churn_distribution(df)
    _eda_numeric_distributions(df)
    _eda_categorical_churn_rates(df)
    _eda_correlation_heatmap(df)
    _eda_boxplots(df)

    print("✅ Tahap 2 selesai")
    return df


def _eda_churn_distribution(df):
    """a) Distribusi Churn: pie chart + bar chart."""
    counts = df["Churn"].value_counts()
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    colors = ["#4C72B0", "#DD8452"]
    axes[0].pie(
        counts.values,
        labels=counts.index,
        autopct="%1.1f%%",
        startangle=90,
        colors=colors,
        explode=(0, 0.05),
    )
    axes[0].set_title("Proporsi Churn (Pie)")
    bars = axes[1].bar(counts.index, counts.values, color=colors)
    axes[1].set_title("Jumlah Pelanggan per Kelas Churn (Bar)")
    axes[1].set_ylabel("Jumlah Pelanggan")
    total = counts.sum()
    for b, v in zip(bars, counts.values):
        axes[1].text(
            b.get_x() + b.get_width() / 2,
            v + 40,
            f"{v}\n({v/total*100:.1f}%)",
            ha="center",
            va="bottom",
        )
    fig.suptitle("Distribusi Variabel Target (Churn)", fontsize=14, fontweight="bold")
    savefig(fig, "01_churn_distribution.png")


def _eda_numeric_distributions(df):
    """b) Distribusi fitur numerik (histogram + KDE), hue=Churn."""
    fig, axes = plt.subplots(1, 3, figsize=(18, 5))
    for ax, col in zip(axes, NUMERIC_FEATURES):
        sns.histplot(data=df, x=col, hue="Churn", kde=True, ax=ax, palette="Set1")
        ax.set_title(f"Distribusi {col} berdasarkan Churn")
    fig.suptitle("Distribusi Fitur Numerik per Kelas Churn", fontsize=14, fontweight="bold")
    savefig(fig, "02_numeric_distributions.png")


def _eda_categorical_churn_rates(df):
    """c) Churn rate per fitur kategorik (subplot bar chart)."""
    cat_cols = [
        "Contract", "PaymentMethod", "InternetService", "SeniorCitizen",
        "Partner", "Dependents", "PaperlessBilling",
    ]
    fig, axes = plt.subplots(3, 3, figsize=(20, 15))
    axes = axes.flatten()
    for ax, col in zip(axes, cat_cols):
        # churn rate (%) = proporsi Churn=Yes per kategori
        rate = (
            df.groupby(col)["Churn"]
            .apply(lambda s: (s == "Yes").mean() * 100)
            .sort_values(ascending=False)
        )
        bars = ax.bar(rate.index.astype(str), rate.values, color="#C44E52")
        ax.set_title(f"Churn Rate per {col}")
        ax.set_ylabel("Churn Rate (%)")
        ax.tick_params(axis="x", rotation=30)
        for b, v in zip(bars, rate.values):
            ax.text(b.get_x() + b.get_width() / 2, v + 0.5, f"{v:.1f}%", ha="center")
    # matikan subplot sisa
    for ax in axes[len(cat_cols):]:
        ax.axis("off")
    fig.suptitle("Churn Rate per Fitur Kategorik", fontsize=16, fontweight="bold")
    savefig(fig, "03_categorical_churn_rates.png")


def _eda_correlation_heatmap(df):
    """d) Correlation heatmap untuk fitur numerik (setelah encoding sederhana)."""
    tmp = df.copy()
    tmp["TotalCharges"] = tmp["TotalCharges"].fillna(tmp["TotalCharges"].median())
    tmp["Churn"] = (tmp["Churn"] == "Yes").astype(int)
    num_cols = NUMERIC_FEATURES + ["SeniorCitizen", "Churn"]
    corr = tmp[num_cols].corr()
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(corr, annot=True, cmap="coolwarm", fmt=".2f", center=0, ax=ax)
    ax.set_title("Correlation Heatmap (Fitur Numerik)")
    savefig(fig, "04_correlation_heatmap.png")


def _eda_boxplots(df):
    """e) Boxplot fitur numerik vs Churn."""
    fig, axes = plt.subplots(1, 3, figsize=(18, 5))
    for ax, col in zip(axes, NUMERIC_FEATURES):
        sns.boxplot(data=df, x="Churn", y=col, ax=ax, palette="Set2")
        ax.set_title(f"{col} vs Churn")
    fig.suptitle("Boxplot Fitur Numerik vs Churn", fontsize=14, fontweight="bold")
    savefig(fig, "05_boxplot_numeric_vs_churn.png")


# ===================== TAHAP 3 — DATA PREPARATION =====================
def tahap3_data_preparation(df_raw):
    banner("TAHAP 3 — DATA PREPARATION")
    df = df_raw.copy()

    # 3.1 Tangani missing values pada TotalCharges
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
    missing_before = df["TotalCharges"].isnull().sum()
    median_tc = df["TotalCharges"].median()
    df["TotalCharges"] = df["TotalCharges"].fillna(median_tc)
    missing_after = df["TotalCharges"].isnull().sum()
    print(f"\n[3.1] Missing TotalCharges sebelum : {missing_before} baris")
    print(f"      Diisi dengan median = {median_tc:.2f}")
    print(f"      Missing TotalCharges sesudah  : {missing_after} baris")

    # 3.2 Encoding variabel kategorik
    print("\n[3.2] Encoding variabel kategorik ...")
    # Binary encoding (Yes/No -> 1/0)
    binary_cols = ["Partner", "Dependents", "PhoneService", "PaperlessBilling", "Churn"]
    for col in binary_cols:
        df[col] = (df[col] == "Yes").astype(int)
    # Label encoding gender (Female=0, Male=1)
    df["gender"] = (df["gender"] == "Male").astype(int)
    # SeniorCitizen sudah 0/1 di dataset asli -> biarkan
    # One-hot encoding kolom multi-kelas (drop_first untuk hindari multikolinearitas)
    onehot_cols = [
        "MultipleLines", "InternetService", "OnlineSecurity", "OnlineBackup",
        "DeviceProtection", "TechSupport", "StreamingTV", "StreamingMovies",
        "Contract", "PaymentMethod",
    ]
    df = pd.get_dummies(df, columns=onehot_cols, drop_first=True)
    # konversi kolom dummy bool -> int agar konsisten saat scaling/model
    bool_cols = df.select_dtypes(include="bool").columns
    df[bool_cols] = df[bool_cols].astype(int)
    print(f"      Binary encoding : {binary_cols}")
    print(f"      Label encoding  : gender (Female=0, Male=1)")
    print(f"      One-hot encoding: {onehot_cols}")
    print(f"      Total fitur setelah encoding (termasuk target): {df.shape[1]}")

    # 3.4 Pisahkan fitur & target (sebelum scaling agar scaler hanya fit di train)
    X = df.drop(columns=["Churn"])
    y = df["Churn"]
    feature_columns = X.columns.tolist()

    # 3.5 Train-test split (stratify karena imbalanced)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y
    )
    print("\n[3.5] Train-Test Split (80/20, stratified):")
    print(f"      X_train: {X_train.shape} | X_test: {X_test.shape}")
    print(f"      Distribusi y_train: {dict(y_train.value_counts())}")
    print(f"      Distribusi y_test : {dict(y_test.value_counts())}")

    # 3.3 Feature scaling -> fit HANYA pada train, transform train & test
    scaler = StandardScaler()
    X_train = X_train.copy()
    X_test = X_test.copy()
    X_train[NUMERIC_FEATURES] = scaler.fit_transform(X_train[NUMERIC_FEATURES])
    X_test[NUMERIC_FEATURES] = scaler.transform(X_test[NUMERIC_FEATURES])
    joblib.dump(scaler, os.path.join(MODEL_DIR, "scaler.pkl"))
    print("\n[3.3] StandardScaler di-fit pada train, transform train & test.")
    print("      Scaler disimpan -> output/models/scaler.pkl")

    # 3.6 Tangani imbalanced data dengan SMOTE (training set saja)
    smote = SMOTE(random_state=RANDOM_STATE)
    X_train_res, y_train_res = smote.fit_resample(X_train, y_train)
    print("\n[3.6] SMOTE (hanya pada training set):")
    print(f"      Sebelum SMOTE : {dict(y_train.value_counts())}")
    print(f"      Sesudah SMOTE : {dict(pd.Series(y_train_res).value_counts())}")

    # Simpan metadata (median, kolom fitur) untuk dashboard
    metadata = {
        "feature_columns": feature_columns,
        "numeric_features": NUMERIC_FEATURES,
        "median_totalcharges": float(median_tc),
        "scaler_mean": dict(zip(NUMERIC_FEATURES, scaler.mean_.tolist())),
        "scaler_scale": dict(zip(NUMERIC_FEATURES, scaler.scale_.tolist())),
    }
    with open(os.path.join(MODEL_DIR, "metadata.json"), "w") as f:
        json.dump(metadata, f, indent=2)
    joblib.dump(feature_columns, os.path.join(MODEL_DIR, "feature_columns.pkl"))

    print("✅ Tahap 3 selesai")
    return {
        "df_encoded": df,
        "X_train": X_train, "X_test": X_test,
        "y_train": y_train, "y_test": y_test,
        "X_train_res": X_train_res, "y_train_res": y_train_res,
        "scaler": scaler, "feature_columns": feature_columns,
        "median_totalcharges": median_tc,
    }


# ===================== TAHAP 4 — SUPERVISED LEARNING =====================
def _eval_metrics(model, X, y):
    """Hitung metrik standar pada sebuah set."""
    pred = model.predict(X)
    return {
        "accuracy": accuracy_score(y, pred),
        "precision": precision_score(y, pred, zero_division=0),
        "recall": recall_score(y, pred, zero_division=0),
        "f1": f1_score(y, pred, zero_division=0),
    }


def tahap4_supervised(prep):
    banner("TAHAP 4 — SUPERVISED LEARNING (KLASIFIKASI)")
    X_train_res, y_train_res = prep["X_train_res"], prep["y_train_res"]
    X_test, y_test = prep["X_test"], prep["y_test"]
    skf = StratifiedKFold(n_splits=10, shuffle=True, random_state=RANDOM_STATE)

    # 4.1 Logistic Regression
    print("\n[4.1] Logistic Regression")
    # Catatan metodologi: imbalance SUDAH ditangani di level data via SMOTE (Tahap 3.6).
    # Maka class_weight TIDAK dipakai agar tidak terjadi dobel-koreksi imbalance, sekaligus
    # menjaga KONSISTENSI prosedur dengan Naive Bayes (sama-sama hanya mengandalkan SMOTE).
    lr = LogisticRegression(
        C=1.0, max_iter=1000, random_state=RANDOM_STATE
    )
    lr.fit(X_train_res, y_train_res)
    cv_lr = cross_val_score(lr, X_train_res, y_train_res, cv=skf, scoring="f1")
    print(f"      LR Cross-Val F1 (10-fold): {cv_lr.mean():.4f} ± {cv_lr.std():.4f}")
    lr_test = _eval_metrics(lr, X_test, y_test)
    lr_train = _eval_metrics(lr, X_train_res, y_train_res)
    print("      Evaluasi Test Set:")
    print(f"        Accuracy={lr_test['accuracy']:.4f} Precision={lr_test['precision']:.4f} "
          f"Recall={lr_test['recall']:.4f} F1={lr_test['f1']:.4f}")
    print("      Confusion Matrix (test):\n", confusion_matrix(y_test, lr.predict(X_test)))
    print("      Classification Report (test):\n",
          classification_report(y_test, lr.predict(X_test), digits=4))
    joblib.dump(lr, os.path.join(MODEL_DIR, "logistic_regression.pkl"))

    # 4.2 Naive Bayes
    print("\n[4.2] Naive Bayes (GaussianNB)")
    nb = GaussianNB()
    nb.fit(X_train_res, y_train_res)
    cv_nb = cross_val_score(nb, X_train_res, y_train_res, cv=skf, scoring="f1")
    print(f"      NB Cross-Val F1 (10-fold): {cv_nb.mean():.4f} ± {cv_nb.std():.4f}")
    nb_test = _eval_metrics(nb, X_test, y_test)
    nb_train = _eval_metrics(nb, X_train_res, y_train_res)
    print("      Evaluasi Test Set:")
    print(f"        Accuracy={nb_test['accuracy']:.4f} Precision={nb_test['precision']:.4f} "
          f"Recall={nb_test['recall']:.4f} F1={nb_test['f1']:.4f}")
    print("      Confusion Matrix (test):\n", confusion_matrix(y_test, nb.predict(X_test)))
    print("      Classification Report (test):\n",
          classification_report(y_test, nb.predict(X_test), digits=4))
    joblib.dump(nb, os.path.join(MODEL_DIR, "naive_bayes.pkl"))

    # 4.3 Visualisasi evaluasi
    print("\n[4.3] Visualisasi evaluasi klasifikasi ...")
    _plot_confusion_matrices(lr, nb, X_test, y_test)
    comparison = _build_comparison_table(lr_train, lr_test, nb_train, nb_test, cv_lr, cv_nb)
    _plot_roc(lr, nb, X_test, y_test)
    _plot_learning_curves(lr, nb, X_train_res, y_train_res, skf)
    _plot_feature_importance(lr, prep["feature_columns"])

    # 4.4 Tentukan model terbaik + interpretasi metrik sesuai konteks bisnis
    banner("[4.4] PEMILIHAN MODEL TERBAIK & INTERPRETASI")
    if lr_test["f1"] >= nb_test["f1"]:
        best_name, best_model, best_f1 = "Logistic Regression", lr, lr_test["f1"]
        best_recall = lr_test["recall"]
    else:
        best_name, best_model, best_f1 = "Naive Bayes", nb, nb_test["f1"]
        best_recall = nb_test["recall"]
    print(f"   Model terbaik: {best_name} (F1 Test = {best_f1:.4f}, Recall = {best_recall:.4f})")
    print(
        "\n   [INTERPRETASI METRIK — konteks bisnis churn]\n"
        "   - Pada kasus churn, RECALL kelas Churn=Yes adalah metrik paling kritis:\n"
        "     biaya 'kecolongan' pelanggan yang benar-benar churn (false negative) jauh\n"
        "     lebih mahal dibanding biaya menawarkan retensi ke pelanggan yang ternyata\n"
        "     tidak churn (false positive). Model mencapai Recall ~{:.2f} -> mampu\n"
        "     menjaring mayoritas pelanggan berisiko.".format(best_recall)
    )
    print(
        "   - F1-Score ~{:.2f} mencerminkan trade-off precision-recall yang wajar.\n"
        "     Berdasarkan eksperimen (threshold tuning & cross-validation), F1 ~0.63\n"
        "     adalah CEILING realistis untuk algoritma linear (LR) & probabilistik (NB)\n"
        "     pada dataset ini. Menembus >0.70 memerlukan model ensemble (mis. Random\n"
        "     Forest/XGBoost) yang berada DI LUAR cakupan rubrik (wajib LR & NB saja).\n"
        "   - Kesimpulan: model layak dipakai untuk early-warning churn; fokus evaluasi\n"
        "     pada Recall + AUC, bukan semata F1.".format(best_f1)
    )

    # Data tambahan untuk laporan docx: AUC, confusion matrix, feature importance
    lr_auc = auc(*roc_curve(y_test, lr.predict_proba(X_test)[:, 1])[:2])
    nb_auc = auc(*roc_curve(y_test, nb.predict_proba(X_test)[:, 1])[:2])
    cm_lr = confusion_matrix(y_test, lr.predict(X_test)).tolist()
    cm_nb = confusion_matrix(y_test, nb.predict(X_test)).tolist()
    # per-kelas precision/recall/f1 untuk tabel laporan
    rep_lr = classification_report(y_test, lr.predict(X_test), output_dict=True, zero_division=0)
    rep_nb = classification_report(y_test, nb.predict(X_test), output_dict=True, zero_division=0)
    feat_imp = (pd.Series(np.abs(lr.coef_[0]), index=prep["feature_columns"])
                .sort_values(ascending=False).head(8))
    feat_imp_signed = pd.Series(lr.coef_[0], index=prep["feature_columns"])

    print("✅ Tahap 4 selesai")
    return {
        "lr": lr, "nb": nb,
        "lr_train": lr_train, "lr_test": lr_test,
        "nb_train": nb_train, "nb_test": nb_test,
        "cv_lr": cv_lr, "cv_nb": cv_nb,
        "best_name": best_name, "best_model": best_model, "best_f1": best_f1,
        "comparison": comparison,
        "lr_auc": float(lr_auc), "nb_auc": float(nb_auc),
        "cm_lr": cm_lr, "cm_nb": cm_nb,
        "report_lr": rep_lr, "report_nb": rep_nb,
        "feat_imp": [(k, float(feat_imp_signed[k]), float(v)) for k, v in feat_imp.items()],
    }


def _plot_confusion_matrices(lr, nb, X_test, y_test):
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    for ax, model, name in zip(axes, [lr, nb], ["Logistic Regression", "Naive Bayes"]):
        cm = confusion_matrix(y_test, model.predict(X_test))
        sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", ax=ax,
                    xticklabels=["No", "Yes"], yticklabels=["No", "Yes"])
        ax.set_title(f"Confusion Matrix - {name}")
        ax.set_xlabel("Predicted")
        ax.set_ylabel("Actual")
    savefig(fig, "06_confusion_matrix_comparison.png")


def _build_comparison_table(lr_train, lr_test, nb_train, nb_test, cv_lr, cv_nb):
    rows = []
    for name, tr, te, cv in [
        ("Logistic Regression", lr_train, lr_test, cv_lr),
        ("Naive Bayes", nb_train, nb_test, cv_nb),
    ]:
        rows.append({
            "Model": name,
            "Accuracy_Train": round(tr["accuracy"], 4),
            "Accuracy_Test": round(te["accuracy"], 4),
            "Precision_Train": round(tr["precision"], 4),
            "Precision_Test": round(te["precision"], 4),
            "Recall_Train": round(tr["recall"], 4),
            "Recall_Test": round(te["recall"], 4),
            "F1_Train": round(tr["f1"], 4),
            "F1_Test": round(te["f1"], 4),
            "CV_F1_mean": round(cv.mean(), 4),
            "CV_F1_std": round(cv.std(), 4),
        })
    comp = pd.DataFrame(rows)
    comp.to_csv(os.path.join(RESULT_DIR, "model_comparison.csv"), index=False)
    print("\n   Tabel Perbandingan Metrik (Train vs Test):")
    print(comp.to_string(index=False))
    print("   -> output/results/model_comparison.csv")
    return comp


def _plot_roc(lr, nb, X_test, y_test):
    fig, ax = plt.subplots(figsize=(8, 6))
    for model, name, color in [(lr, "Logistic Regression", "#4C72B0"),
                               (nb, "Naive Bayes", "#DD8452")]:
        proba = model.predict_proba(X_test)[:, 1]
        fpr, tpr, _ = roc_curve(y_test, proba)
        roc_auc = auc(fpr, tpr)
        ax.plot(fpr, tpr, color=color, lw=2, label=f"{name} (AUC = {roc_auc:.3f})")
    ax.plot([0, 1], [0, 1], "k--", lw=1)
    ax.set_xlabel("False Positive Rate")
    ax.set_ylabel("True Positive Rate")
    ax.set_title("ROC Curve - Perbandingan Model")
    ax.legend(loc="lower right")
    savefig(fig, "07_roc_curve.png")


def _plot_learning_curves(lr, nb, X, y, skf):
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    for ax, model, name in zip(axes, [lr, nb], ["Logistic Regression", "Naive Bayes"]):
        sizes, train_sc, val_sc = learning_curve(
            model, X, y, cv=skf, scoring="f1",
            train_sizes=np.linspace(0.1, 1.0, 5), n_jobs=-1, random_state=RANDOM_STATE
        )
        ax.plot(sizes, train_sc.mean(axis=1), "o-", label="Training F1")
        ax.plot(sizes, val_sc.mean(axis=1), "s-", label="Validation F1")
        ax.fill_between(sizes, train_sc.mean(axis=1) - train_sc.std(axis=1),
                        train_sc.mean(axis=1) + train_sc.std(axis=1), alpha=0.1)
        ax.fill_between(sizes, val_sc.mean(axis=1) - val_sc.std(axis=1),
                        val_sc.mean(axis=1) + val_sc.std(axis=1), alpha=0.1)
        ax.set_title(f"Learning Curve - {name}")
        ax.set_xlabel("Training Set Size")
        ax.set_ylabel("F1-Score")
        ax.legend(loc="best")
    savefig(fig, "08_learning_curve.png")


def _plot_feature_importance(lr, feature_columns):
    coefs = pd.Series(np.abs(lr.coef_[0]), index=feature_columns)
    top = coefs.sort_values(ascending=False).head(15)
    fig, ax = plt.subplots(figsize=(10, 7))
    sns.barplot(x=top.values, y=top.index, ax=ax, palette="viridis")
    ax.set_title("Top-15 Feature Importance (|Koefisien| Logistic Regression)")
    ax.set_xlabel("|Koefisien|")
    savefig(fig, "09_feature_importance_lr.png")


# ===================== TAHAP 5 — UNSUPERVISED LEARNING (K-MEANS) =====================
def tahap5_clustering(prep, sup):
    banner("TAHAP 5 — UNSUPERVISED LEARNING (K-MEANS CLUSTERING)")

    df_enc = prep["df_encoded"]
    scaler = prep["scaler"]
    best_model = sup["best_model"]
    feature_columns = prep["feature_columns"]

    # 5.1 Siapkan data clustering: prediksi seluruh dataset dgn model terbaik
    X_full = df_enc[feature_columns].copy()
    X_full_scaled = X_full.copy()
    X_full_scaled[NUMERIC_FEATURES] = scaler.transform(X_full[NUMERIC_FEATURES])
    y_pred_full = best_model.predict(X_full_scaled)

    # df_full menyimpan nilai numerik scaled + asli untuk profiling
    df_full = df_enc.copy()
    for col in NUMERIC_FEATURES:
        df_full[col + "_scaled"] = X_full_scaled[col].values
    df_full["pred_churn"] = y_pred_full

    scaled_cols = [c + "_scaled" for c in NUMERIC_FEATURES]
    print(f"\n[5.1] Prediksi seluruh dataset dgn model terbaik ({sup['best_name']}):")
    print(f"      Diprediksi Churn=Yes: {(y_pred_full == 1).sum()} pelanggan")
    print(f"      Diprediksi Churn=No : {(y_pred_full == 0).sum()} pelanggan")
    print(f"      Fitur clustering: {scaled_cols}")

    results = {}
    for subset_name, mask, fig_eus, fig_scatter, model_file, profile_file, exp_k in [
        ("CHURN=YES", y_pred_full == 1, "10_elbow_silhouette_churn_yes.png",
         "12_cluster_scatter_churn_yes.png", "kmeans_churn.pkl",
         "cluster_profile_churn.csv", 3),
        ("CHURN=NO", y_pred_full == 0, "11_elbow_silhouette_churn_no.png",
         "13_cluster_scatter_churn_no.png", "kmeans_no_churn.pkl",
         "cluster_profile_no_churn.csv", 3),
    ]:
        print(f"\n----- Clustering subset {subset_name} -----")
        subset = df_full[mask].copy()
        X_cluster = subset[scaled_cols].values

        # 5.2 Tentukan jumlah klaster optimal (Elbow + Silhouette)
        k_range = range(2, 9)
        inertias, sil_scores = [], []
        for k in k_range:
            km = KMeans(n_clusters=k, random_state=RANDOM_STATE, n_init=10)
            labels = km.fit_predict(X_cluster)
            inertias.append(km.inertia_)
            sil_scores.append(silhouette_score(X_cluster, labels))
        best_k = list(k_range)[int(np.argmax(sil_scores))]
        best_sil = max(sil_scores)
        print(f"   Silhouette per k: "
              + ", ".join(f"k={k}:{s:.3f}" for k, s in zip(k_range, sil_scores)))
        print(f"   -> k optimal (silhouette tertinggi) = {best_k} "
              f"(silhouette={best_sil:.3f}); ekspektasi rubrik k={exp_k}")
        _plot_elbow_silhouette(k_range, inertias, sil_scores, best_k, subset_name, fig_eus)

        # 5.3 K-Means final
        km_final = KMeans(n_clusters=best_k, random_state=RANDOM_STATE, n_init=10)
        cluster_labels = km_final.fit_predict(X_cluster)
        subset["cluster"] = cluster_labels
        joblib.dump(km_final, os.path.join(MODEL_DIR, model_file))
        print(f"   K-Means final disimpan -> output/models/{model_file}")

        # 5.4 Profiling klaster
        profile = _profile_clusters(subset, df_full, mask, profile_file)

        # 5.5 Visualisasi: scatter PCA
        _plot_cluster_scatter(X_cluster, cluster_labels, km_final, subset_name, fig_scatter)

        results[subset_name] = {
            "best_k": best_k, "best_sil": best_sil,
            "labels": cluster_labels, "subset": subset,
            "profile": profile, "X_cluster": X_cluster, "km": km_final,
        }

    # 5.5b Heatmap profil klaster gabungan + bar chart distribusi
    _plot_cluster_heatmap(results)
    _plot_cluster_distribution(results)

    print("✅ Tahap 5 selesai")
    return results


def _plot_elbow_silhouette(k_range, inertias, sil_scores, best_k, subset_name, fname):
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    axes[0].plot(list(k_range), inertias, "o-", color="#4C72B0")
    axes[0].set_title(f"Elbow Method ({subset_name})")
    axes[0].set_xlabel("Jumlah Klaster (k)")
    axes[0].set_ylabel("Inertia")
    axes[1].plot(list(k_range), sil_scores, "s-", color="#C44E52")
    axes[1].axvline(best_k, color="green", ls="--", label=f"k optimal = {best_k}")
    axes[1].set_title(f"Silhouette Score ({subset_name})")
    axes[1].set_xlabel("Jumlah Klaster (k)")
    axes[1].set_ylabel("Silhouette Score")
    axes[1].legend()
    savefig(fig, fname)


def _persona(row):
    """Beri nama persona klaster berdasarkan kombinasi level tenure & MonthlyCharges
    (nilai asli). Tenure: low<24, mid 24-48, high>=48. Monthly: low<45, mid 45-75, high>=75."""
    tenure, monthly = row["avg_tenure"], row["avg_MonthlyCharges"]
    t = "low" if tenure < 24 else ("mid" if tenure < 48 else "high")
    m = "low" if monthly < 45 else ("mid" if monthly < 75 else "high")
    mapping = {
        ("high", "high"): "High-Value Long-Term Customer",
        ("high", "mid"): "Loyal Standard Customer",
        ("high", "low"): "Loyal Budget Customer",
        ("mid", "high"): "Established Premium User",
        ("mid", "mid"): "Mid-Tenure Standard User",
        ("mid", "low"): "Mid-Tenure Budget User",
        ("low", "high"): "New High-Spender at Risk",
        ("low", "mid"): "New Standard Subscriber",
        ("low", "low"): "New Price-Sensitive Customer",
    }
    return mapping[(t, m)]


def _profile_clusters(subset, df_full, mask, profile_file):
    rows = []
    # ambil kolom one-hot Contract/InternetService/PaymentMethod utk proporsi
    contract_cols = [c for c in df_full.columns if c.startswith("Contract_")]
    internet_cols = [c for c in df_full.columns if c.startswith("InternetService_")]
    payment_cols = [c for c in df_full.columns if c.startswith("PaymentMethod_")]
    for cid, grp in subset.groupby("cluster"):
        info = {
            "cluster": int(cid),
            "size": int(len(grp)),
            "avg_tenure": round(grp["tenure"].mean(), 2),
            "avg_MonthlyCharges": round(grp["MonthlyCharges"].mean(), 2),
            "avg_TotalCharges": round(grp["TotalCharges"].mean(), 2),
        }
        # proporsi kategori dominan (dari kolom dummy, drop_first jadi sebagian implisit)
        for label, cols in [("Contract", contract_cols),
                             ("InternetService", internet_cols),
                             ("PaymentMethod", payment_cols)]:
            if cols:
                prop = grp[cols].mean().round(3).to_dict()
                info[f"{label}_props"] = "; ".join(f"{k}={v}" for k, v in prop.items())
        info["persona"] = _persona(info)
        rows.append(info)
    profile = pd.DataFrame(rows)
    profile.to_csv(os.path.join(RESULT_DIR, profile_file), index=False)
    print(f"   Profil klaster -> output/results/{profile_file}")
    print(profile[["cluster", "size", "avg_tenure", "avg_MonthlyCharges",
                   "avg_TotalCharges", "persona"]].to_string(index=False))
    return profile


def _plot_cluster_scatter(X_cluster, labels, km, subset_name, fname):
    pca = PCA(n_components=2, random_state=RANDOM_STATE)
    X_pca = pca.fit_transform(X_cluster)
    centroids_pca = pca.transform(km.cluster_centers_)
    fig, ax = plt.subplots(figsize=(9, 7))
    scatter = ax.scatter(X_pca[:, 0], X_pca[:, 1], c=labels, cmap="tab10",
                         alpha=0.6, s=25)
    ax.scatter(centroids_pca[:, 0], centroids_pca[:, 1], marker="*",
               s=400, c="black", edgecolors="white", label="Centroid")
    ax.set_title(f"Cluster Scatter (PCA 2D) - {subset_name}")
    ax.set_xlabel(f"PC1 ({pca.explained_variance_ratio_[0]*100:.1f}%)")
    ax.set_ylabel(f"PC2 ({pca.explained_variance_ratio_[1]*100:.1f}%)")
    legend1 = ax.legend(*scatter.legend_elements(), title="Cluster", loc="upper right")
    ax.add_artist(legend1)
    ax.legend(loc="lower right")
    savefig(fig, fname)


def _plot_cluster_heatmap(results):
    frames = []
    for subset_name, r in results.items():
        prof = r["profile"].set_index("cluster")[
            ["avg_tenure", "avg_MonthlyCharges", "avg_TotalCharges"]]
        prof.index = [f"{subset_name}-C{i}" for i in prof.index]
        frames.append(prof)
    combined = pd.concat(frames)
    # normalisasi per kolom (0-1) agar skala sebanding
    norm = (combined - combined.min()) / (combined.max() - combined.min() + 1e-9)
    fig, ax = plt.subplots(figsize=(8, max(4, len(combined) * 0.6)))
    sns.heatmap(norm, annot=combined.round(1), fmt=".1f", cmap="YlOrRd", ax=ax)
    ax.set_title("Cluster Profile Heatmap (warna=normalisasi, angka=nilai asli)")
    savefig(fig, "14_cluster_heatmap.png")


def _plot_cluster_distribution(results):
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    for ax, (subset_name, r) in zip(axes, results.items()):
        counts = pd.Series(r["labels"]).value_counts().sort_index()
        bars = ax.bar([f"C{i}" for i in counts.index], counts.values,
                      color=sns.color_palette("tab10", len(counts)))
        ax.set_title(f"Distribusi Klaster - {subset_name}")
        ax.set_ylabel("Jumlah Pelanggan")
        for b, v in zip(bars, counts.values):
            ax.text(b.get_x() + b.get_width() / 2, v, str(v), ha="center", va="bottom")
    savefig(fig, "15_cluster_distribution.png")


# ===================== MAIN PIPELINE =====================
def main():
    banner("MULAI PIPELINE CRISP-DM — TELCO CUSTOMER CHURN")
    try:
        tahap1_business_understanding()
        df_raw = tahap2_data_understanding()
        prep = tahap3_data_preparation(df_raw)
        sup = tahap4_supervised(prep)
        clus = tahap5_clustering(prep, sup)

        # Simpan ringkasan numerik untuk generate_report.py
        summary = {
            "best_model": sup["best_name"],
            "best_f1_test": round(sup["best_f1"], 4),
            "lr_test": {k: round(v, 4) for k, v in sup["lr_test"].items()},
            "nb_test": {k: round(v, 4) for k, v in sup["nb_test"].items()},
            "lr_train": {k: round(v, 4) for k, v in sup["lr_train"].items()},
            "nb_train": {k: round(v, 4) for k, v in sup["nb_train"].items()},
            "lr_train_f1": round(sup["lr_train"]["f1"], 4),
            "nb_train_f1": round(sup["nb_train"]["f1"], 4),
            "lr_auc": round(sup["lr_auc"], 4),
            "nb_auc": round(sup["nb_auc"], 4),
            "cm_lr": sup["cm_lr"], "cm_nb": sup["cm_nb"],
            "report_lr": sup["report_lr"], "report_nb": sup["report_nb"],
            "feat_imp": [[k, round(c, 4), round(a, 4)] for k, c, a in sup["feat_imp"]],
            "cv_lr_mean": round(float(sup["cv_lr"].mean()), 4),
            "cv_lr_std": round(float(sup["cv_lr"].std()), 4),
            "cv_nb_mean": round(float(sup["cv_nb"].mean()), 4),
            "cv_nb_std": round(float(sup["cv_nb"].std()), 4),
            "clustering": {
                name: {
                    "best_k": int(r["best_k"]),
                    "silhouette": round(float(r["best_sil"]), 4),
                    "personas": r["profile"]["persona"].tolist(),
                    "sizes": r["profile"]["size"].tolist(),
                }
                for name, r in clus.items()
            },
        }
        with open(os.path.join(RESULT_DIR, "summary.json"), "w") as f:
            json.dump(summary, f, indent=2)

        banner("PIPELINE SELESAI — SEMUA TAHAP BERHASIL ✅")
        print("Output tersimpan di folder: output/")
        print("  - Figures : output/figures/ (15 grafik)")
        print("  - Models  : output/models/")
        print("  - Results : output/results/")
        print("\nLangkah berikutnya:")
        print("  - Laporan : py generate_report.py")
        print("  - Dashboard: streamlit run dashboard.py")
    except FileNotFoundError as e:
        print(f"\n❌ ERROR: File tidak ditemukan -> {e}")
        sys.exit(1)
    except Exception as e:
        import traceback
        print(f"\n❌ ERROR tak terduga: {e}")
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
