# -*- coding: utf-8 -*-
"""
=====================================================================
TAHAP 6 — DEPLOYMENT: DASHBOARD STREAMLIT
=====================================================================
Dashboard interaktif Telco Customer Churn dengan 4 halaman:
  1. Overview Dataset
  2. Exploratory Data Analysis
  3. Model Klasifikasi (+ form prediksi interaktif)
  4. Segmentasi Pelanggan (Clustering)

Jalankan: streamlit run dashboard.py
Catatan: jalankan main.py terlebih dahulu agar model & gambar tersedia.
=====================================================================
"""
import os
import json

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st
import joblib

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "WA_Fn-UseC_-Telco-Customer-Churn.csv")
FIG_DIR = os.path.join(BASE_DIR, "output", "figures")
MODEL_DIR = os.path.join(BASE_DIR, "output", "models")
RESULT_DIR = os.path.join(BASE_DIR, "output", "results")

st.set_page_config(page_title="Telco Churn Dashboard", page_icon="📊", layout="wide")


# ----------------------------- Data & artefak (cached) -----------------------------
@st.cache_data
def load_data():
    df = pd.read_csv(DATA_PATH)
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
    df["TotalCharges"] = df["TotalCharges"].fillna(df["TotalCharges"].median())
    return df


@st.cache_resource
def load_artifacts():
    art = {}
    paths = {
        "scaler": "scaler.pkl",
        "lr": "logistic_regression.pkl",
        "nb": "naive_bayes.pkl",
        "feature_columns": "feature_columns.pkl",
    }
    for key, fname in paths.items():
        fp = os.path.join(MODEL_DIR, fname)
        art[key] = joblib.load(fp) if os.path.exists(fp) else None
    meta_fp = os.path.join(MODEL_DIR, "metadata.json")
    art["metadata"] = json.load(open(meta_fp, encoding="utf-8")) if os.path.exists(meta_fp) else None
    return art


def fig_path(name):
    return os.path.join(FIG_DIR, name)


def show_figure(name, caption=""):
    fp = fig_path(name)
    if os.path.exists(fp):
        st.image(fp, caption=caption, use_container_width=True)
    else:
        st.warning(f"Gambar belum tersedia: {name}. Jalankan `py main.py` dahulu.")


df = load_data()
art = load_artifacts()

# ----------------------------- Sidebar navigasi -----------------------------
st.sidebar.title("📌 Navigasi")
page = st.sidebar.radio(
    "Pilih halaman:",
    ["📊 Overview Dataset", "🔍 Exploratory Data Analysis",
     "🤖 Model Klasifikasi", "🗂️ Segmentasi Pelanggan"],
)
st.sidebar.markdown("---")
st.sidebar.caption("BBK2LAB3 · Penambangan Data\nTelkom University · 2025/2026")


# ============================ HALAMAN 1: OVERVIEW ============================
if page == "📊 Overview Dataset":
    st.title("📊 Overview Dataset — Telco Customer Churn")
    total = len(df)
    churn_yes = int((df["Churn"] == "Yes").sum())
    churn_rate = churn_yes / total * 100

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Pelanggan", f"{total:,}")
    c2.metric("Pelanggan Churn", f"{churn_yes:,}")
    c3.metric("Churn Rate", f"{churn_rate:.1f}%")

    col_left, col_right = st.columns([1, 1])
    with col_left:
        st.subheader("Distribusi Churn")
        counts = df["Churn"].value_counts()
        fig, ax = plt.subplots(figsize=(5, 5))
        ax.pie(counts.values, labels=counts.index, autopct="%1.1f%%",
               startangle=90, colors=["#4C72B0", "#DD8452"], explode=(0, 0.05))
        ax.set_title("Proporsi Churn")
        st.pyplot(fig)
    with col_right:
        st.subheader("Sample 10 Baris Pertama")
        st.dataframe(df.head(10), use_container_width=True)

    st.subheader("Statistik Deskriptif (Numerik)")
    st.dataframe(df[["tenure", "MonthlyCharges", "TotalCharges"]].describe(),
                 use_container_width=True)


# ============================ HALAMAN 2: EDA ============================
elif page == "🔍 Exploratory Data Analysis":
    st.title("🔍 Exploratory Data Analysis")

    cat_cols = ["Contract", "PaymentMethod", "InternetService", "SeniorCitizen",
                "Partner", "Dependents", "PaperlessBilling", "gender",
                "OnlineSecurity", "TechSupport"]
    st.subheader("Churn Rate per Fitur Kategorik")
    chosen_cat = st.selectbox("Pilih fitur kategorik:", cat_cols)
    rate = (df.groupby(chosen_cat)["Churn"]
            .apply(lambda s: (s == "Yes").mean() * 100)
            .sort_values(ascending=False))
    fig, ax = plt.subplots(figsize=(9, 4))
    bars = ax.bar(rate.index.astype(str), rate.values, color="#C44E52")
    ax.set_ylabel("Churn Rate (%)")
    ax.set_title(f"Churn Rate per {chosen_cat}")
    for b, v in zip(bars, rate.values):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.4, f"{v:.1f}%", ha="center")
    plt.xticks(rotation=20)
    st.pyplot(fig)

    st.subheader("Distribusi Fitur Numerik (filter Churn)")
    num_col = st.selectbox("Pilih fitur numerik:", ["tenure", "MonthlyCharges", "TotalCharges"])
    churn_filter = st.radio("Filter Churn:", ["Semua", "Yes", "No"], horizontal=True)
    plot_df = df if churn_filter == "Semua" else df[df["Churn"] == churn_filter]
    fig, ax = plt.subplots(figsize=(9, 4))
    sns.histplot(data=plot_df, x=num_col, hue="Churn", kde=True, ax=ax, palette="Set1")
    ax.set_title(f"Distribusi {num_col}")
    st.pyplot(fig)

    st.subheader("Correlation Heatmap")
    show_figure("04_correlation_heatmap.png", "Korelasi fitur numerik")


# ============================ HALAMAN 3: MODEL KLASIFIKASI ============================
elif page == "🤖 Model Klasifikasi":
    st.title("🤖 Model Klasifikasi — LR vs Naive Bayes")

    comp_fp = os.path.join(RESULT_DIR, "model_comparison.csv")
    if os.path.exists(comp_fp):
        comp = pd.read_csv(comp_fp)
        st.subheader("Tabel Perbandingan Metrik (Train vs Test)")
        st.dataframe(comp, use_container_width=True)
        # tentukan model terbaik dari F1_Test
        best_row = comp.loc[comp["F1_Test"].idxmax()]
        st.success(f"🏆 Model terbaik: **{best_row['Model']}** "
                   f"(F1 Test = {best_row['F1_Test']:.4f})")
    else:
        st.warning("model_comparison.csv belum ada. Jalankan `py main.py` dahulu.")

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Confusion Matrix")
        show_figure("06_confusion_matrix_comparison.png")
    with c2:
        st.subheader("ROC Curve")
        show_figure("07_roc_curve.png")

    st.markdown("---")
    st.subheader("🔮 Form Prediksi Churn Interaktif")
    st.caption("Masukkan profil pelanggan untuk memprediksi kemungkinan churn "
               "(menggunakan model Logistic Regression).")

    if art["lr"] is None or art["feature_columns"] is None or art["metadata"] is None:
        st.error("Artefak model belum lengkap. Jalankan `py main.py` dahulu.")
    else:
        with st.form("predict_form"):
            colA, colB, colC = st.columns(3)
            with colA:
                tenure = st.slider("Tenure (bulan)", 0, 72, 12)
                monthly = st.slider("Monthly Charges ($)", 18.0, 120.0, 70.0)
                senior = st.selectbox("Senior Citizen?", ["No", "Yes"])
            with colB:
                contract = st.selectbox("Contract", ["Month-to-month", "One year", "Two year"])
                internet = st.selectbox("Internet Service", ["DSL", "Fiber optic", "No"])
                partner = st.selectbox("Partner?", ["No", "Yes"])
            with colC:
                payment = st.selectbox("Payment Method",
                                       ["Electronic check", "Mailed check",
                                        "Bank transfer (automatic)", "Credit card (automatic)"])
                total = st.number_input("Total Charges ($)", 0.0, 9000.0, float(tenure * monthly))
            submitted = st.form_submit_button("Prediksi Churn")

        if submitted:
            # Bangun satu baris fitur selaras dengan feature_columns
            feat_cols = art["feature_columns"]
            row = pd.DataFrame(np.zeros((1, len(feat_cols))), columns=feat_cols)
            meta = art["metadata"]

            # Isi nilai numerik mentah lalu scale memakai statistik tersimpan
            raw_numeric = {"tenure": tenure, "MonthlyCharges": monthly, "TotalCharges": total}
            for col in meta["numeric_features"]:
                mean = meta["scaler_mean"][col]
                scale = meta["scaler_scale"][col]
                if col in row.columns:
                    row.at[0, col] = (raw_numeric[col] - mean) / scale

            # Fitur biner langsung
            def setcol(name, value):
                if name in row.columns:
                    row.at[0, name] = value

            setcol("SeniorCitizen", 1 if senior == "Yes" else 0)
            setcol("Partner", 1 if partner == "Yes" else 0)
            # one-hot (drop_first=True -> kategori basis tidak punya kolom)
            setcol(f"Contract_{contract}", 1)
            setcol(f"InternetService_{internet}", 1)
            setcol(f"PaymentMethod_{payment}", 1)

            proba = art["lr"].predict_proba(row)[0, 1]
            pred = int(proba >= 0.5)
            st.markdown("### Hasil Prediksi")
            if pred == 1:
                st.error(f"⚠️ Pelanggan ini diprediksi **AKAN CHURN**")
            else:
                st.success(f"✅ Pelanggan ini diprediksi **TIDAK CHURN**")
            st.metric("Probabilitas Churn", f"{proba*100:.1f}%")
            st.progress(float(proba))


# ============================ HALAMAN 4: SEGMENTASI ============================
elif page == "🗂️ Segmentasi Pelanggan":
    st.title("🗂️ Segmentasi Pelanggan (K-Means Clustering)")

    subset = st.radio("Pilih subset pelanggan:",
                      ["Pelanggan Churn", "Pelanggan Tidak Churn"], horizontal=True)
    if subset == "Pelanggan Churn":
        scatter_img = "12_cluster_scatter_churn_yes.png"
        profile_csv = "cluster_profile_churn.csv"
    else:
        scatter_img = "13_cluster_scatter_churn_no.png"
        profile_csv = "cluster_profile_no_churn.csv"

    c1, c2 = st.columns([1, 1])
    with c1:
        st.subheader("Scatter Plot Klaster (PCA 2D)")
        show_figure(scatter_img)
    with c2:
        st.subheader("Distribusi Klaster")
        show_figure("15_cluster_distribution.png")

    st.subheader("Profil Karakteristik Klaster")
    prof_fp = os.path.join(RESULT_DIR, profile_csv)
    if os.path.exists(prof_fp):
        prof = pd.read_csv(prof_fp)
        st.dataframe(prof, use_container_width=True)

        st.subheader("Penjelasan Bisnis per Klaster")
        for _, r in prof.iterrows():
            with st.expander(f"Cluster {int(r['cluster'])} — {r['persona']} "
                             f"({int(r['size'])} pelanggan)"):
                st.write(
                    f"- **Rata-rata tenure**: {r['avg_tenure']:.1f} bulan\n"
                    f"- **Rata-rata Monthly Charges**: ${r['avg_MonthlyCharges']:.2f}\n"
                    f"- **Rata-rata Total Charges**: ${r['avg_TotalCharges']:.2f}\n\n"
                    f"Segmen **{r['persona']}** ini dapat menjadi target strategi "
                    f"pemasaran/retensi yang spesifik sesuai karakteristik di atas."
                )
    else:
        st.warning(f"{profile_csv} belum ada. Jalankan `py main.py` dahulu.")

    st.subheader("Cluster Profile Heatmap")
    show_figure("14_cluster_heatmap.png")
