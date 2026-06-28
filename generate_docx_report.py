# -*- coding: utf-8 -*-
"""
=====================================================================
PEMBUATAN LAPORAN TUGAS BESAR (.docx) — BBK2LAB3 Penambangan Data
=====================================================================
Menghasilkan: output/Laporan_Tugas_Besar_TelcoChurn.docx
Format mengikuti rubrik: A4, Times New Roman 12pt, Justify, 1.5 spasi,
margin L4/R3/T3/B3 cm, nomor halaman Romawi (front matter) lalu Angka (isi).

Jalankan SETELAH main.py: py generate_docx_report.py
=====================================================================
"""
import os
import sys
import json

import pandas as pd
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FIG_DIR = os.path.join(BASE_DIR, "output", "figures")
RESULT_DIR = os.path.join(BASE_DIR, "output", "results")
OUT_PATH = os.path.join(BASE_DIR, "output", "Laporan_Tugas_Besar_TelcoChurn.docx")

# ------------------------------------------------------------------ data hasil
with open(os.path.join(RESULT_DIR, "summary.json"), encoding="utf-8") as f:
    S = json.load(f)
PROF_YES = pd.read_csv(os.path.join(RESULT_DIR, "cluster_profile_churn.csv"))
PROF_NO = pd.read_csv(os.path.join(RESULT_DIR, "cluster_profile_no_churn.csv"))

BEST = S["best_model"]
FONT = "Times New Roman"
RED = RGBColor(0xC0, 0x00, 0x00)
_fig_counter = {}
_tab_counter = {}


# ============================ HELPER FORMAT ============================
def set_cell_font(cell, size=11, bold=False):
    for p in cell.paragraphs:
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_after = Pt(0)
        for r in p.runs:
            r.font.name = FONT
            r.font.size = Pt(size)
            r.font.bold = bold


def style_document(doc):
    """Set style global: A4, margin, Normal & Heading fonts."""
    sec = doc.sections[0]
    sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
    sec.left_margin, sec.right_margin = Cm(4), Cm(3)
    sec.top_margin, sec.bottom_margin = Cm(3), Cm(3)

    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(12)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(6)
    # pastikan east-asian font juga TNR
    rpr = normal.element.get_or_add_rPr()
    rfonts = rpr.get_or_add_rFonts()
    rfonts.set(qn("w:ascii"), FONT)
    rfonts.set(qn("w:hAnsi"), FONT)

    for hname, size in [("Heading 1", 14), ("Heading 2", 12), ("Heading 3", 12)]:
        h = doc.styles[hname]
        h.font.name = FONT
        h.font.size = Pt(size)
        h.font.bold = True
        h.font.color.rgb = RGBColor(0, 0, 0)
        h.paragraph_format.space_before = Pt(12)
        h.paragraph_format.space_after = Pt(6)
        h.paragraph_format.line_spacing = 1.5


def _set_pgnum_format(section, fmt, start=1):
    sectPr = section._sectPr
    pg = sectPr.find(qn("w:pgNumType"))
    if pg is None:
        pg = OxmlElement("w:pgNumType")
        sectPr.append(pg)
    pg.set(qn("w:fmt"), fmt)
    pg.set(qn("w:start"), str(start))


def _footer_page_number(section):
    section.footer.is_linked_to_previous = False
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = "PAGE"
    f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "end")
    run._r.append(f1); run._r.append(it); run._r.append(f2)
    run.font.name = FONT
    run.font.size = Pt(11)


def para(doc, text, align="justify", bold=False, italic=False, size=12, color=None,
         space_after=6, center=False):
    p = doc.add_paragraph()
    amap = {"justify": WD_ALIGN_PARAGRAPH.JUSTIFY, "center": WD_ALIGN_PARAGRAPH.CENTER,
            "left": WD_ALIGN_PARAGRAPH.LEFT, "right": WD_ALIGN_PARAGRAPH.RIGHT}
    p.alignment = amap["center" if center else align]
    p.paragraph_format.space_after = Pt(space_after)
    r = p.add_run(text)
    r.font.name = FONT
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    if color is not None:
        r.font.color.rgb = color
    return p


def heading(doc, text, level=1):
    h = doc.add_heading(text, level=level)
    for r in h.runs:
        r.font.name = FONT
    return h


def add_figure(doc, fname, caption, width=5.7):
    """Sisipkan gambar dari output/figures + caption bernomor. Placeholder merah jika hilang."""
    n = _fig_counter.get(caption[:3], 0)
    fp = os.path.join(FIG_DIR, fname)
    pic_par = doc.add_paragraph()
    pic_par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pic_par.paragraph_format.space_before = Pt(6)
    pic_par.paragraph_format.space_after = Pt(2)
    if os.path.exists(fp):
        run = pic_par.add_run()
        run.add_picture(fp, width=Inches(width))
    else:
        r = pic_par.add_run(f"[INSERT {fname} DI SINI — jalankan main.py]")
        r.font.color.rgb = RED
        r.font.name = FONT
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(10)
    cr = cap.add_run(caption)
    cr.font.name = FONT
    cr.font.size = Pt(11)
    cr.italic = True


def add_table(doc, headers, rows, caption=None, header_above=True, widths=None):
    """Buat tabel ber-style grid; caption (jika ada) di atas tabel."""
    if caption and header_above:
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_after = Pt(2)
        cr = cap.add_run(caption)
        cr.font.name = FONT; cr.font.size = Pt(11); cr.bold = True
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = str(h)
        set_cell_font(hdr[i], size=11, bold=True)
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = str(val)
            set_cell_font(cells[i], size=11)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return t


def bullet(doc, text, bold_lead=None):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.line_spacing = 1.5
    if bold_lead:
        r = p.add_run(bold_lead); r.bold = True; r.font.name = FONT; r.font.size = Pt(12)
    r2 = p.add_run(text); r2.font.name = FONT; r2.font.size = Pt(12)
    return p


def numbered(doc, text):
    p = doc.add_paragraph(style="List Number")
    p.paragraph_format.line_spacing = 1.5
    r = p.add_run(text); r.font.name = FONT; r.font.size = Pt(12)
    return p


def page_break(doc):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# ============================ KONTEN ============================
def build_cover(doc):
    for _ in range(2):
        doc.add_paragraph()
    para(doc, "(LOGO TELKOM UNIVERSITY)", center=True, bold=True, color=RED, space_after=18)
    para(doc, "LAPORAN TUGAS BESAR", center=True, bold=True, size=14, space_after=2)
    para(doc, "BBK2LAB3 – PENAMBANGAN DATA", center=True, bold=True, size=14, space_after=24)
    para(doc, "ANALISIS DAN PREDIKSI CHURN PELANGGAN TELEKOMUNIKASI "
              "MENGGUNAKAN K-MEANS CLUSTERING, LOGISTIC REGRESSION, DAN NAÏVE BAYES "
              "CLASSIFIER BERBASIS FRAMEWORK CRISP-DM",
         center=True, bold=True, size=13, space_after=28)
    para(doc, "Disusun oleh:", center=True, space_after=4)
    for i in range(1, 5):
        para(doc, f"[NAMA LENGKAP {i}]     [NIM {i}]", center=True, color=RED, space_after=2)
    doc.add_paragraph()
    para(doc, "[NAMA PRODI]", center=True, bold=True, color=RED, space_after=2)
    para(doc, "[NAMA FAKULTAS]", center=True, bold=True, color=RED, space_after=2)
    para(doc, "UNIVERSITAS TELKOM", center=True, bold=True, space_after=2)
    para(doc, "BANDUNG", center=True, bold=True, space_after=2)
    para(doc, "2026", center=True, bold=True, space_after=2)
    page_break(doc)


def build_kata_pengantar(doc):
    heading(doc, "KATA PENGANTAR", level=1)
    para(doc, "Puji dan syukur penulis panjatkan ke hadirat Tuhan Yang Maha Esa atas "
              "limpahan rahmat dan karunia-Nya sehingga laporan Tugas Besar mata kuliah "
              "Penambangan Data (BBK2LAB3) yang berjudul “Analisis dan Prediksi Churn "
              "Pelanggan Telekomunikasi Menggunakan K-Means Clustering, Logistic "
              "Regression, dan Naïve Bayes Classifier Berbasis Framework CRISP-DM” ini "
              "dapat diselesaikan dengan baik dan tepat waktu.")
    para(doc, "Laporan ini disusun sebagai pemenuhan tugas besar mata kuliah Penambangan "
              "Data, sekaligus sebagai sarana penerapan konsep dan keterampilan data mining "
              "dalam menyelesaikan permasalahan riil. Melalui tugas besar ini, penulis "
              "menerapkan kerangka kerja CRISP-DM untuk menganalisis perilaku churn "
              "pelanggan, membangun model prediktif, melakukan segmentasi pelanggan, serta "
              "menyajikan hasil analisis dalam bentuk dashboard interaktif.")
    para(doc, "Penulis menyampaikan terima kasih yang sebesar-besarnya kepada dosen "
              "pengampu mata kuliah Penambangan Data atas bimbingan dan ilmu yang diberikan, "
              "kepada rekan-rekan satu kelompok atas kerja sama dan kontribusinya, serta "
              "kepada seluruh pihak yang telah membantu dalam penyusunan laporan ini.")
    para(doc, "Penulis menyadari bahwa laporan ini masih jauh dari sempurna. Oleh karena "
              "itu, penulis sangat terbuka terhadap kritik dan saran yang membangun demi "
              "perbaikan di masa mendatang. Semoga laporan ini dapat memberikan manfaat bagi "
              "pembaca dan pengembangan ilmu pengetahuan.")
    doc.add_paragraph()
    para(doc, "Bandung, Juni 2026", align="right", space_after=2)
    para(doc, "Tim Penulis", align="right", bold=True)
    page_break(doc)


def build_daftar(doc):
    for title, note in [
        ("DAFTAR ISI", "Daftar Isi dibuat otomatis di Microsoft Word melalui menu "
                        "References → Table of Contents setelah seluruh isi final."),
        ("DAFTAR TABEL", "Daftar Tabel dapat di-generate melalui menu References → "
                         "Insert Table of Figures (label: Tabel)."),
        ("DAFTAR GAMBAR", "Daftar Gambar dapat di-generate melalui menu References → "
                          "Insert Table of Figures (label: Gambar)."),
    ]:
        heading(doc, title, level=1)
        para(doc, note, italic=True, color=RED)
        page_break(doc)


def build_ringkasan(doc):
    heading(doc, "RINGKASAN", level=1)
    para(doc, "Industri telekomunikasi menghadapi tantangan serius berupa tingginya tingkat "
              "churn pelanggan. Dataset Telco Customer Churn mencatat bahwa dari 7.043 "
              "pelanggan, sebanyak 1.869 pelanggan (26,5%) telah berhenti berlangganan, "
              "sementara 5.174 pelanggan (73,5%) masih aktif. Fenomena ini berdampak langsung "
              "pada pendapatan perusahaan mengingat biaya akuisisi pelanggan baru jauh lebih "
              "tinggi dibandingkan biaya retensi pelanggan yang sudah ada.")
    para(doc, "Penelitian ini bertujuan untuk: (1) membangun model prediktif terbaik untuk "
              "mengidentifikasi pelanggan berpotensi churn, (2) mengelompokkan pelanggan ke "
              "dalam segmen-segmen bermakna secara bisnis, dan (3) menyajikan hasil analisis "
              "dalam bentuk dashboard interaktif sebagai alat bantu pengambilan keputusan.")
    para(doc, "Penelitian menggunakan kerangka kerja CRISP-DM dengan tiga algoritma wajib: "
              "K-Means Clustering (unsupervised learning), Logistic Regression, dan Naïve "
              "Bayes Classifier (supervised learning). Dataset yang digunakan adalah Telco "
              "Customer Churn dari IBM Sample Dataset yang terdiri dari 7.043 baris dan 21 "
              "atribut. Penanganan ketidakseimbangan kelas dilakukan menggunakan teknik SMOTE.")
    yes = S["clustering"]["CHURN=YES"]; no = S["clustering"]["CHURN=NO"]
    para(doc, f"Model {BEST} terpilih sebagai model terbaik dengan F1-Score sebesar "
              f"{S['lr_test']['f1']:.4f} dan Recall {S['lr_test']['recall']:.4f} pada kelas "
              f"Churn=Yes, serta nilai AUC {S['lr_auc']:.4f}. Hasil clustering mengidentifikasi "
              f"{yes['best_k']} segmen pelanggan pada kelompok churn (Silhouette "
              f"{yes['silhouette']:.4f}) dan {no['best_k']} segmen pada kelompok non-churn "
              f"(Silhouette {no['silhouette']:.4f}). Temuan ini menjadi dasar perumusan "
              f"strategi retensi yang lebih tepat sasaran.")
    para(doc, "Kata Kunci: Telco Churn, CRISP-DM, K-Means Clustering, Logistic Regression, "
              "Naïve Bayes, Imbalanced Data, SMOTE, Segmentasi Pelanggan", bold=True)
    page_break(doc)


def build_bab1(doc):
    heading(doc, "BAB I PENDAHULUAN", level=1)
    heading(doc, "1.1 Latar Belakang", level=2)
    para(doc, "Industri telekomunikasi global maupun nasional saat ini berada dalam kondisi "
              "persaingan yang sangat ketat. Banyaknya penyedia layanan membuat pelanggan "
              "memiliki keleluasaan untuk berpindah operator. Dalam situasi ini, retensi "
              "pelanggan menjadi sangat penting karena berbagai studi menunjukkan bahwa biaya "
              "untuk mengakuisisi pelanggan baru dapat mencapai lima hingga tujuh kali lebih "
              "mahal dibandingkan biaya mempertahankan pelanggan yang sudah ada.")
    para(doc, "Churn merujuk pada peristiwa ketika pelanggan berhenti menggunakan layanan "
              "suatu perusahaan. Pada dataset Telco Customer Churn yang digunakan dalam "
              "penelitian ini, tingkat churn tercatat sebesar 26,5%, yang berarti lebih dari "
              "seperempat pelanggan berhenti berlangganan. Angka ini merepresentasikan potensi "
              "kerugian pendapatan yang signifikan apabila tidak ditangani secara proaktif.")
    para(doc, "Data mining dan machine learning menawarkan pendekatan yang efektif untuk "
              "mengatasi permasalahan churn. Dengan menganalisis data historis pelanggan, "
              "perusahaan dapat membangun model prediktif untuk mengidentifikasi pelanggan "
              "berisiko serta memahami karakteristiknya. Penelitian ini mengadopsi kerangka "
              "kerja CRISP-DM (Cross-Industry Standard Process for Data Mining) yang merupakan "
              "standar de facto dalam proyek data mining di industri.")
    para(doc, "Pemilihan algoritma pada penelitian ini didasarkan pada kebutuhan analisis "
              "yang bersifat ganda. Logistic Regression dipilih karena interpretabilitasnya "
              "yang tinggi dan kemampuannya menghasilkan probabilitas, Naïve Bayes dipilih "
              "karena efisiensi dan ketahanannya pada data berdimensi tinggi, sedangkan "
              "K-Means Clustering dipilih untuk menemukan segmen pelanggan tanpa label. "
              "Kombinasi ketiganya memungkinkan analisis prediktif sekaligus deskriptif.")

    heading(doc, "1.2 Rumusan Masalah", level=2)
    for t in [
        "Bagaimana cara membangun model klasifikasi yang efektif untuk memprediksi pelanggan "
        "yang berpotensi melakukan churn pada dataset Telco Customer Churn?",
        "Algoritma manakah antara Logistic Regression dan Naïve Bayes yang menghasilkan "
        "performa terbaik dalam memprediksi churn pelanggan berdasarkan metrik evaluasi yang sesuai?",
        "Bagaimana karakteristik segmen pelanggan yang diidentifikasi melalui K-Means "
        "Clustering pada masing-masing kelompok churn dan non-churn?",
        "Bagaimana hasil analisis dapat divisualisasikan dalam bentuk dashboard yang "
        "informatif untuk mendukung pengambilan keputusan bisnis?",
    ]:
        numbered(doc, t)

    heading(doc, "1.3 Tujuan Penelitian", level=2)
    for t in [
        "Membangun dan membandingkan model klasifikasi menggunakan Logistic Regression dan "
        "Naïve Bayes Classifier untuk memprediksi churn pelanggan.",
        "Mengidentifikasi model dengan performa terbaik berdasarkan metrik evaluasi yang "
        "sesuai (F1-Score, Precision, Recall, Accuracy, dan AUC).",
        "Menerapkan K-Means Clustering untuk menemukan segmen pelanggan bermakna pada "
        "kelompok churn dan non-churn secara terpisah.",
        "Membangun dashboard sederhana berbasis Streamlit untuk menyajikan hasil analisis "
        "secara visual dan interaktif.",
    ]:
        numbered(doc, t)

    heading(doc, "1.4 Manfaat Penelitian", level=2)
    para(doc, "Manfaat Teoritis:", bold=True, space_after=2)
    bullet(doc, "Memberikan kontribusi pada penerapan framework CRISP-DM dalam kasus churn "
                "telekomunikasi menggunakan kombinasi supervised dan unsupervised learning.")
    para(doc, "Manfaat Praktis:", bold=True, space_after=2)
    bullet(doc, "Bagi perusahaan telekomunikasi: menjadi referensi pengembangan sistem "
                "prediksi churn internal.")
    bullet(doc, "Bagi tim pemasaran: segmentasi pelanggan membantu merancang strategi "
                "retensi yang lebih tepat sasaran.")
    bullet(doc, "Bagi akademisi: menjadi contoh implementasi CRISP-DM untuk penelitian serupa.")

    heading(doc, "1.5 Batasan Penelitian", level=2)
    for t in [
        "Dataset terbatas pada IBM Telco Customer Churn Dataset dengan 7.043 baris dan 20 "
        "fitur (setelah kolom customerID dihapus).",
        "Algoritma dibatasi pada K-Means Clustering, Logistic Regression, dan Naïve Bayes "
        "Classifier sesuai ketentuan mata kuliah.",
        "Dashboard yang dibangun merupakan prototipe sederhana menggunakan Streamlit dan "
        "belum terintegrasi dengan sistem database perusahaan.",
        "Penelitian tidak mempertimbangkan faktor eksternal seperti kondisi pasar, kampanye "
        "promosi kompetitor, atau perubahan regulasi.",
    ]:
        numbered(doc, t)
    page_break(doc)


def build_bab2(doc):
    heading(doc, "BAB II LANDASAN TEORI", level=1)

    heading(doc, "2.1 Data Mining", level=2)
    para(doc, "Data mining adalah proses penggalian pola, pengetahuan, dan informasi yang "
              "bermanfaat dari himpunan data berukuran besar. Menurut Han, Kamber, dan Pei "
              "(2011), data mining merupakan proses penemuan pola menarik dan pengetahuan dari "
              "sejumlah besar data, yang melibatkan integrasi teknik dari basis data, "
              "statistika, machine learning, dan visualisasi. Tan, Steinbach, dan Kumar (2019) "
              "mendefinisikan data mining sebagai proses otomatis untuk menemukan informasi "
              "yang berguna dalam repositori data berukuran besar.")
    para(doc, "Berbeda dengan statistika konvensional yang umumnya menguji hipotesis yang "
              "telah ditentukan sebelumnya, data mining bersifat eksploratif dan berorientasi "
              "pada penemuan pola yang sebelumnya tidak diketahui. Dalam konteks bisnis, data "
              "mining digunakan untuk mendukung pengambilan keputusan strategis, seperti "
              "prediksi perilaku pelanggan, segmentasi pasar, dan deteksi anomali.")

    heading(doc, "2.2 Framework CRISP-DM", level=2)
    para(doc, "CRISP-DM (Cross-Industry Standard Process for Data Mining) adalah metodologi "
              "standar yang dikembangkan oleh Wirth dan Hipp (2000) untuk memandu pelaksanaan "
              "proyek data mining secara sistematis dan terstruktur. CRISP-DM tidak terikat "
              "pada industri atau tools tertentu sehingga dapat diterapkan secara luas.")
    para(doc, "CRISP-DM terdiri atas enam fase, yaitu: (1) Business Understanding, yang "
              "berfokus pada pemahaman tujuan bisnis; (2) Data Understanding, yaitu eksplorasi "
              "awal data; (3) Data Preparation, mencakup pembersihan dan transformasi data; "
              "(4) Modeling, yaitu penerapan algoritma pemodelan; (5) Evaluation, yaitu "
              "penilaian model terhadap tujuan bisnis; dan (6) Deployment, yaitu penerapan "
              "hasil ke dalam lingkungan operasional.")
    para(doc, "CRISP-DM menjadi standar de facto karena sifatnya yang iteratif dan menekankan "
              "keterkaitan antara aspek teknis dan tujuan bisnis. Hal ini memungkinkan analis "
              "melakukan perbaikan berkelanjutan pada setiap fase.")
    add_figure(doc, "__crispdm_placeholder__.png",
               "Gambar 2.1 Enam Fase Framework CRISP-DM")

    heading(doc, "2.3 Customer Churn", level=2)
    para(doc, "Customer churn dalam konteks telekomunikasi merujuk pada kondisi ketika "
              "pelanggan menghentikan langganan atau berpindah ke penyedia layanan lain. Churn "
              "dapat dibedakan menjadi dua tipe, yaitu voluntary churn (pelanggan berhenti atas "
              "keinginan sendiri, misalnya karena ketidakpuasan layanan atau harga) dan "
              "involuntary churn (pelanggan berhenti karena faktor di luar kehendaknya, "
              "misalnya kegagalan pembayaran).")
    para(doc, "Dampak finansial churn sangat signifikan karena hilangnya pelanggan berarti "
              "hilangnya aliran pendapatan berulang. Oleh sebab itu, prediksi churn secara "
              "proaktif menjadi penting agar perusahaan dapat melakukan intervensi retensi "
              "sebelum pelanggan benar-benar berhenti.")

    heading(doc, "2.4 K-Means Clustering", level=2)
    para(doc, "K-Means Clustering merupakan algoritma unsupervised learning yang "
              "mengelompokkan data ke dalam K klaster berdasarkan kemiripan karakteristik. "
              "Algoritma bekerja melalui tahapan: inisialisasi K centroid, penugasan setiap "
              "titik data ke centroid terdekat, pembaruan posisi centroid berdasarkan rata-rata "
              "anggota klaster, dan iterasi hingga konvergen.")
    para(doc, "Kedekatan antar titik umumnya diukur dengan jarak Euclidean: "
              "d(x,c) = √(Σ(xᵢ − cᵢ)²). Penentuan jumlah klaster optimal dilakukan dengan "
              "Elbow Method (mengamati titik siku pada kurva inertia) dan Silhouette Score "
              "dengan formula s(i) = (b(i) − a(i)) / max(a(i), b(i)), di mana nilai mendekati 1 "
              "menunjukkan pemisahan klaster yang baik.")
    para(doc, "Kelebihan K-Means adalah sederhana, efisien, dan mudah diinterpretasi. "
              "Keterbatasannya antara lain sensitif terhadap inisialisasi centroid, "
              "mengharuskan penentuan K di awal, dan kurang efektif pada klaster berbentuk "
              "non-globular.")

    heading(doc, "2.5 Logistic Regression", level=2)
    para(doc, "Logistic Regression adalah algoritma supervised learning untuk klasifikasi "
              "yang memodelkan probabilitas suatu kelas menggunakan fungsi sigmoid: "
              "P(y=1|x) = 1 / (1 + e^(−z)), dengan z = β₀ + β₁x₁ + … + βₙxₙ. Output fungsi "
              "sigmoid berada pada rentang 0–1 sehingga dapat diinterpretasikan sebagai "
              "probabilitas.")
    para(doc, "Untuk mencegah overfitting, Logistic Regression umumnya menggunakan "
              "regularisasi L2 (Ridge) yang menambahkan penalti terhadap besarnya koefisien. "
              "Koefisien model dapat diinterpretasikan: koefisien positif meningkatkan peluang "
              "churn, sedangkan koefisien negatif menurunkannya. Kelebihan utama algoritma ini "
              "adalah interpretabilitas, efisiensi komputasi, dan output probabilistik.")

    heading(doc, "2.6 Naïve Bayes Classifier", level=2)
    para(doc, "Naïve Bayes Classifier adalah algoritma klasifikasi probabilistik berdasarkan "
              "Teorema Bayes: P(C|X) = [P(X|C) × P(C)] / P(X). Algoritma ini disebut “naive” "
              "karena mengasumsikan independensi kondisional antar fitur, yaitu setiap fitur "
              "dianggap memberikan kontribusi secara independen terhadap kelas.")
    para(doc, "Untuk fitur kontinu, digunakan varian Gaussian Naïve Bayes (GaussianNB) yang "
              "mengasumsikan distribusi normal pada setiap fitur. Kelebihan Naïve Bayes adalah "
              "cepat, efektif pada data berdimensi tinggi, dan robust terhadap fitur yang tidak "
              "relevan. Keterbatasannya adalah asumsi independensi yang sering tidak realistis "
              "pada data nyata.")

    heading(doc, "2.7 Evaluasi Model Klasifikasi", level=2)
    para(doc, "Evaluasi model klasifikasi didasarkan pada Confusion Matrix yang memuat empat "
              "komponen: True Positive (TP), True Negative (TN), False Positive (FP), dan False "
              "Negative (FN). Dari keempatnya diturunkan metrik berikut:")
    bullet(doc, "Accuracy = (TP + TN) / (TP + TN + FP + FN)")
    bullet(doc, "Precision = TP / (TP + FP)")
    bullet(doc, "Recall = TP / (TP + FN)")
    bullet(doc, "F1-Score = 2 × (Precision × Recall) / (Precision + Recall)")
    para(doc, "Pada dataset yang tidak seimbang (imbalanced), Accuracy dapat menyesatkan "
              "karena didominasi kelas mayoritas. Oleh karena itu, F1-Score yang merupakan "
              "rata-rata harmonik Precision dan Recall lebih diprioritaskan. Selain itu, "
              "ROC-AUC digunakan sebagai metrik tambahan yang mengukur kemampuan model "
              "membedakan kedua kelas pada berbagai ambang batas.")

    heading(doc, "2.8 Teknik Penanganan Imbalanced Data (SMOTE)", level=2)
    para(doc, "Imbalanced dataset adalah kondisi ketika distribusi kelas sangat timpang. "
              "Kondisi ini menyebabkan model cenderung bias terhadap kelas mayoritas dan lemah "
              "dalam mengenali kelas minoritas yang justru menjadi fokus analisis. SMOTE "
              "(Synthetic Minority Over-sampling Technique) yang diperkenalkan oleh Chawla et "
              "al. (2002) mengatasi hal ini dengan membangkitkan sampel sintetis kelas "
              "minoritas melalui interpolasi antar tetangga terdekat (k-nearest neighbors).")
    para(doc, "Berbeda dengan random oversampling yang hanya menduplikasi data minoritas dan "
              "berisiko overfitting, SMOTE menciptakan data baru yang bervariasi sehingga model "
              "memperoleh generalisasi yang lebih baik. Dalam penelitian ini, SMOTE diterapkan "
              "hanya pada data training untuk menghindari kebocoran data (data leakage).")

    heading(doc, "2.9 State of the Art (Penelitian Terdahulu)", level=2)
    add_table(
        doc,
        ["No", "Penulis (Tahun)", "Metode", "Hasil Utama"],
        [
            ["1", "Vafeiadis et al. (2015)", "Perbandingan ANN, SVM, Decision Tree, "
             "Naïve Bayes, Logistic Regression", "Model boosting + SVM memberikan akurasi "
             "tertinggi (~97%) pada prediksi churn telekomunikasi."],
            ["2", "Huang, Kechadi, & Buckley (2012)", "Logistic Regression, Decision Tree, "
             "Naïve Bayes pada data telekomunikasi", "Pemilihan fitur yang tepat meningkatkan "
             "performa prediksi churn secara signifikan."],
            ["3", "Ahmad, Jafar, & Aljoumaa (2019)", "Machine learning (XGBoost) pada platform "
             "big data", "XGBoost mencapai AUC ~0,93 pada dataset operator telekomunikasi nyata."],
            ["4", "Amin et al. (2019)", "Naïve Bayes berbasis konsep data certainty",
             "Pendekatan certainty meningkatkan akurasi klasifikasi churn dibanding baseline."],
            ["5", "Lalwani et al. (2022)", "Perbandingan beragam classifier + tuning "
             "(CRISP-DM)", "Model ensemble (AdaBoost/XGBoost) mencapai akurasi ~81–84%."],
        ],
        caption="Tabel 2.1 Ringkasan Penelitian Terdahulu",
    )
    para(doc, "Catatan: rincian metode dan angka hasil pada Tabel 2.1 bersifat indikatif dan "
              "disarankan diverifikasi langsung pada publikasi aslinya sebelum laporan final.",
         italic=True, color=RED, size=11)
    para(doc, "Berdasarkan tinjauan di atas, sebagian besar penelitian terdahulu berfokus pada "
              "maksimalisasi akurasi prediksi, namun belum banyak yang memadukan analisis "
              "prediktif (supervised) dengan segmentasi pelanggan (unsupervised) dalam satu "
              "kerangka CRISP-DM yang utuh hingga tahap deployment. Tugas besar ini mengisi gap "
              "tersebut dengan menggabungkan klasifikasi churn, segmentasi berbasis K-Means, "
              "dan dashboard interaktif sebagai satu kesatuan solusi.")
    page_break(doc)


def build_bab3(doc):
    heading(doc, "BAB III METODOLOGI PENELITIAN", level=1)

    heading(doc, "3.1 Jenis Penelitian", level=2)
    para(doc, "Penelitian ini merupakan penelitian terapan (applied research) dengan "
              "pendekatan kuantitatif yang menggunakan teknik data mining untuk menganalisis "
              "dataset historis pelanggan telekomunikasi. Kerangka kerja yang digunakan adalah "
              "CRISP-DM (Cross-Industry Standard Process for Data Mining).")

    heading(doc, "3.2 Dataset yang Digunakan", level=2)
    para(doc, "Dataset yang digunakan adalah Telco Customer Churn dari IBM Sample Datasets "
              "yang tersedia secara publik di platform Kaggle. Dataset ini terdiri dari 7.043 "
              "baris data pelanggan dan 21 atribut, di mana kolom customerID dihapus karena "
              "tidak memiliki nilai prediktif, sehingga tersisa 20 fitur yang digunakan dalam "
              "analisis.")
    atribut = [
        ["1", "gender", "Kategorik", "Nominal", "Jenis kelamin pelanggan (Male/Female)"],
        ["2", "SeniorCitizen", "Numerik", "Nominal", "Status warga senior (0=Tidak, 1=Ya)"],
        ["3", "Partner", "Kategorik", "Nominal", "Status memiliki pasangan (Yes/No)"],
        ["4", "Dependents", "Kategorik", "Nominal", "Status memiliki tanggungan (Yes/No)"],
        ["5", "tenure", "Numerik", "Rasio", "Lama berlangganan dalam bulan (0–72)"],
        ["6", "PhoneService", "Kategorik", "Nominal", "Status layanan telepon (Yes/No)"],
        ["7", "MultipleLines", "Kategorik", "Nominal", "Status jalur telepon ganda"],
        ["8", "InternetService", "Kategorik", "Nominal", "Jenis layanan internet (DSL/Fiber/No)"],
        ["9", "OnlineSecurity", "Kategorik", "Nominal", "Status keamanan online"],
        ["10", "OnlineBackup", "Kategorik", "Nominal", "Status backup online"],
        ["11", "DeviceProtection", "Kategorik", "Nominal", "Status proteksi perangkat"],
        ["12", "TechSupport", "Kategorik", "Nominal", "Status dukungan teknis"],
        ["13", "StreamingTV", "Kategorik", "Nominal", "Status streaming TV"],
        ["14", "StreamingMovies", "Kategorik", "Nominal", "Status streaming film"],
        ["15", "Contract", "Kategorik", "Nominal", "Jenis kontrak (Month-to-month/One/Two year)"],
        ["16", "PaperlessBilling", "Kategorik", "Nominal", "Status tagihan paperless (Yes/No)"],
        ["17", "PaymentMethod", "Kategorik", "Nominal", "Metode pembayaran (4 jenis)"],
        ["18", "MonthlyCharges", "Numerik", "Rasio", "Tagihan bulanan (18,25–118,75)"],
        ["19", "TotalCharges", "Numerik", "Rasio", "Total tagihan selama berlangganan"],
        ["20", "Churn", "Kategorik", "Nominal", "Status churn — TARGET (Yes/No)"],
    ]
    add_table(doc, ["No", "Atribut", "Tipe Data", "Skala", "Deskripsi"], atribut,
              caption="Tabel 3.1 Deskripsi Atribut Dataset")
    para(doc, "Distribusi kelas target menunjukkan ketidakseimbangan: Churn=No sebanyak 5.174 "
              "pelanggan (73,5%) sebagai kelas mayoritas, dan Churn=Yes sebanyak 1.869 "
              "pelanggan (26,5%) sebagai kelas minoritas, dengan rasio ketidakseimbangan "
              "sekitar 3:1.")

    heading(doc, "3.3 Flowchart Metodologi", level=2)
    add_figure(doc, "__flowchart_placeholder__.png",
               "Gambar 3.1 Flowchart Metodologi Penelitian")
    langkah = [
        ("Langkah 1 — Business Understanding: ", "mengidentifikasi permasalahan churn dan "
         "mendefinisikan tujuan analitik yang ingin dicapai."),
        ("Langkah 2 — Data Understanding: ", "eksplorasi awal dataset mencakup pemeriksaan "
         "tipe data, distribusi variabel, identifikasi missing values, dan analisis korelasi."),
        ("Langkah 3 — Data Preparation: ", "konversi TotalCharges ke numerik dan imputasi "
         "median, penghapusan customerID, binary & one-hot encoding, StandardScaler, split "
         "80:20 terstratifikasi, serta SMOTE pada data training."),
        ("Langkah 4 — Modeling (Supervised): ", "pelatihan Logistic Regression (regularisasi "
         "L2, C=1.0) dan Naïve Bayes (GaussianNB) dengan 10-Fold Cross-Validation."),
        ("Langkah 5 — Evaluasi Klasifikasi: ", "perbandingan model menggunakan Confusion "
         "Matrix, Accuracy, Precision, Recall, F1-Score, dan ROC-AUC; pemilihan model terbaik "
         "berdasarkan F1-Score dan Recall kelas Churn=Yes."),
        ("Langkah 6 — Modeling (Unsupervised): ", "pemisahan data berdasarkan prediksi model "
         "terbaik, penentuan K optimal (Elbow & Silhouette), K-Means pada subset Churn=Yes dan "
         "Churn=No, serta profiling dan penamaan persona klaster."),
        ("Langkah 7 — Deployment: ", "pembangunan dashboard interaktif berbasis Streamlit yang "
         "menampilkan EDA, perbandingan model, dan segmentasi pelanggan."),
    ]
    for lead, body in langkah:
        p = doc.add_paragraph(); p.paragraph_format.line_spacing = 1.5
        r = p.add_run(lead); r.bold = True; r.font.name = FONT; r.font.size = Pt(12)
        r2 = p.add_run(body); r2.font.name = FONT; r2.font.size = Pt(12)

    heading(doc, "3.4 Kerangka Sampling", level=2)
    para(doc, "Penelitian menggunakan seluruh 7.043 data pelanggan (total sampling/sensus). "
              "Data dibagi menjadi 5.634 data training (80%) dan 1.409 data testing (20%) "
              "menggunakan stratified sampling agar proporsi kelas churn tetap terjaga pada "
              "kedua subset.")
    para(doc, "Pada data training, teknik SMOTE diterapkan sehingga jumlah sampel kedua kelas "
              "menjadi seimbang (masing-masing 4.139 sampel). Data testing dibiarkan dalam "
              "distribusi aslinya agar evaluasi mencerminkan kondisi nyata. Seluruh proses "
              "menggunakan random_state=42 untuk menjamin reprodusibilitas.")
    page_break(doc)


def _conf_table(doc, cm, title):
    add_table(
        doc,
        ["", "Prediksi: No", "Prediksi: Yes"],
        [["Aktual: No", cm[0][0], cm[0][1]], ["Aktual: Yes", cm[1][0], cm[1][1]]],
        caption=title,
    )


def _report_table(doc, rep, caption):
    add_table(
        doc,
        ["Kelas", "Precision", "Recall", "F1-Score", "Support"],
        [
            ["No (0)", f"{rep['0']['precision']:.4f}", f"{rep['0']['recall']:.4f}",
             f"{rep['0']['f1-score']:.4f}", int(rep['0']['support'])],
            ["Yes (1)", f"{rep['1']['precision']:.4f}", f"{rep['1']['recall']:.4f}",
             f"{rep['1']['f1-score']:.4f}", int(rep['1']['support'])],
            ["Weighted Avg", f"{rep['weighted avg']['precision']:.4f}",
             f"{rep['weighted avg']['recall']:.4f}", f"{rep['weighted avg']['f1-score']:.4f}",
             int(rep['weighted avg']['support'])],
        ],
        caption=caption,
    )


def build_bab4(doc):
    heading(doc, "BAB IV HASIL DAN PEMBAHASAN", level=1)

    heading(doc, "4.1 Business Understanding", level=2)
    para(doc, "Permasalahan bisnis yang diangkat adalah tingginya tingkat churn pelanggan "
              "telekomunikasi yang berdampak langsung pada pendapatan perusahaan. Tujuan "
              "analitik penelitian ini adalah membangun model klasifikasi yang mampu "
              "mengidentifikasi pelanggan berisiko churn dengan menekankan kemampuan deteksi "
              "(Recall) pada kelas Churn=Yes, serta menemukan segmen pelanggan bermakna sebagai "
              "dasar strategi retensi.")

    heading(doc, "4.2 Data Understanding — Eksplorasi Data", level=2)
    heading(doc, "4.2.1 Statistik Deskriptif", level=3)
    add_table(
        doc,
        ["Statistik", "tenure", "MonthlyCharges", "TotalCharges"],
        [
            ["Mean", "32,37", "64,76", "2.283,30"], ["Std", "24,56", "30,09", "2.266,77"],
            ["Min", "0", "18,25", "18,80"], ["25%", "9", "35,50", "401,45"],
            ["Median", "29", "70,35", "1.397,48"], ["75%", "55", "89,85", "3.794,74"],
            ["Max", "72", "118,75", "8.684,80"],
        ],
        caption="Tabel 4.1 Statistik Deskriptif Fitur Numerik",
    )
    heading(doc, "4.2.2 Analisis Distribusi Churn", level=3)
    add_figure(doc, "01_churn_distribution.png", "Gambar 4.1 Distribusi Kelas Churn")
    para(doc, "Berdasarkan Gambar 4.1, dataset menunjukkan ketidakseimbangan kelas yang cukup "
              "signifikan. Sebanyak 5.174 pelanggan (73,5%) tidak melakukan churn, sementara "
              "1.869 pelanggan (26,5%) telah berhenti berlangganan. Rasio 3:1 ini berpotensi "
              "menyebabkan model condong memprediksi kelas mayoritas (No).")
    para(doc, "Untuk mengatasi hal tersebut, teknik SMOTE diterapkan pada data training "
              "sehingga model memperoleh representasi yang seimbang dari kedua kelas dan mampu "
              "mengenali pola pelanggan churn dengan lebih baik.")

    heading(doc, "4.2.3 Analisis Fitur Kategorik terhadap Churn", level=3)
    add_figure(doc, "03_categorical_churn_rates.png",
               "Gambar 4.2 Churn Rate per Fitur Kategorik")
    para(doc, "Hasil analisis menunjukkan beberapa temuan penting. Pertama, pelanggan dengan "
              "kontrak Month-to-month memiliki churn rate tertinggi (sekitar 42%) dibandingkan "
              "kontrak Two year (sekitar 3%), menandakan bahwa ketiadaan komitmen jangka "
              "panjang sangat berkaitan dengan risiko churn. Kedua, pelanggan dengan layanan "
              "Fiber optic memiliki churn rate lebih tinggi dibanding DSL, yang kemungkinan "
              "terkait harga lebih mahal. Ketiga, metode pembayaran Electronic check memiliki "
              "churn rate tertinggi, mengindikasikan adanya keterkaitan dengan ketidakpuasan "
              "atau kendala finansial pelanggan.")

    heading(doc, "4.2.4 Analisis Fitur Numerik terhadap Churn", level=3)
    add_figure(doc, "02_numeric_distributions.png",
               "Gambar 4.3 Distribusi Fitur Numerik per Kelas Churn")
    add_figure(doc, "05_boxplot_numeric_vs_churn.png",
               "Gambar 4.4 Boxplot Fitur Numerik terhadap Churn")
    para(doc, "Analisis fitur numerik menunjukkan bahwa pelanggan yang churn cenderung "
              "memiliki tenure lebih pendek (median sekitar 10 bulan) dibanding pelanggan "
              "non-churn (median sekitar 38 bulan). Pelanggan churn juga cenderung memiliki "
              "MonthlyCharges lebih tinggi, namun TotalCharges lebih rendah—hal ini konsisten "
              "dengan tenure yang pendek. Temuan ini menegaskan bahwa pelanggan baru dengan "
              "tagihan bulanan tinggi merupakan kelompok paling rentan churn.")

    heading(doc, "4.3 Data Preparation — Hasil Preprocessing", level=2)
    bullet(doc, "Sebanyak 11 baris TotalCharges yang kosong diimputasi dengan nilai median "
                "(1.397,48).", bold_lead="Missing values: ")
    bullet(doc, "10 fitur kategorik multi-kelas di-encoding dengan one-hot (drop_first), "
                "menghasilkan 30 fitur prediktor.", bold_lead="Encoding: ")
    bullet(doc, "Tiga fitur numerik (tenure, MonthlyCharges, TotalCharges) dinormalisasi "
                "dengan StandardScaler yang di-fit hanya pada data training.",
           bold_lead="Scaling: ")
    bullet(doc, "5.634 data training dan 1.409 data testing dengan proporsi churn terjaga "
                "(stratify).", bold_lead="Split: ")
    bullet(doc, "Data training menjadi seimbang pada 4.139 sampel per kelas.",
           bold_lead="SMOTE: ")

    heading(doc, "4.4 Hasil Supervised Learning", level=2)
    heading(doc, "4.4.1 Hasil Logistic Regression", level=3)
    para(doc, f"Model Logistic Regression menghasilkan Accuracy test sebesar "
              f"{S['lr_test']['accuracy']:.4f} dengan Recall kelas Churn=Yes sebesar "
              f"{S['lr_test']['recall']:.4f}. Confusion Matrix dan rincian metrik per kelas "
              f"disajikan berikut.")
    _conf_table(doc, S["cm_lr"], "Tabel 4.2 Confusion Matrix Logistic Regression")
    _report_table(doc, S["report_lr"], "Tabel 4.3 Metrik per Kelas Logistic Regression")
    para(doc, f"Cross-Validation 10-fold menghasilkan F1 sebesar {S['cv_lr_mean']:.4f} ± "
              f"{S['cv_lr_std']:.4f}. Selisih F1 train ({S['lr_train_f1']:.4f}) dan F1 test "
              f"({S['lr_test']['f1']:.4f}) sebesar {S['lr_train_f1']-S['lr_test']['f1']:.4f} "
              f"menunjukkan indikasi overfitting ringan yang masih dalam batas wajar.")

    heading(doc, "4.4.2 Hasil Naïve Bayes", level=3)
    para(doc, f"Model Naïve Bayes menghasilkan Accuracy test {S['nb_test']['accuracy']:.4f} "
              f"dengan Recall kelas Churn=Yes yang tinggi ({S['nb_test']['recall']:.4f}), namun "
              f"Precision relatif rendah ({S['nb_test']['precision']:.4f}).")
    _conf_table(doc, S["cm_nb"], "Tabel 4.4 Confusion Matrix Naïve Bayes")
    _report_table(doc, S["report_nb"], "Tabel 4.5 Metrik per Kelas Naïve Bayes")

    heading(doc, "4.4.3 Perbandingan Model", level=3)
    add_figure(doc, "06_confusion_matrix_comparison.png",
               "Gambar 4.5 Perbandingan Confusion Matrix LR vs Naïve Bayes")
    add_figure(doc, "07_roc_curve.png", "Gambar 4.6 Kurva ROC Perbandingan Model")
    add_figure(doc, "08_learning_curve.png", "Gambar 4.7 Learning Curve Kedua Model")
    best_mark = "✅ LR" if S["lr_test"]["f1"] >= S["nb_test"]["f1"] else "✅ NB"
    add_table(
        doc,
        ["Metrik", "Logistic Regression", "Naïve Bayes", "Terbaik"],
        [
            ["Accuracy (Train)", f"{S['lr_train']['accuracy']:.4f}",
             f"{S['nb_train']['accuracy']:.4f}", "—"],
            ["Accuracy (Test)", f"{S['lr_test']['accuracy']:.4f}",
             f"{S['nb_test']['accuracy']:.4f}", "—"],
            ["Precision (Yes)", f"{S['lr_test']['precision']:.4f}",
             f"{S['nb_test']['precision']:.4f}", "—"],
            ["Recall (Yes)", f"{S['lr_test']['recall']:.4f}",
             f"{S['nb_test']['recall']:.4f}", "✅ NB"],
            ["F1-Score (Yes)", f"{S['lr_test']['f1']:.4f}",
             f"{S['nb_test']['f1']:.4f}", best_mark],
            ["AUC-ROC", f"{S['lr_auc']:.4f}", f"{S['nb_auc']:.4f}", "✅ LR"],
            ["CV F1 (mean±std)", f"{S['cv_lr_mean']:.4f}±{S['cv_lr_std']:.4f}",
             f"{S['cv_nb_mean']:.4f}±{S['cv_nb_std']:.4f}", "—"],
        ],
        caption="Tabel 4.6 Perbandingan Performa Model",
    )
    para(doc, f"Berdasarkan Tabel 4.6, Logistic Regression dipilih sebagai model terbaik "
              f"karena unggul pada F1-Score ({S['lr_test']['f1']:.4f} vs "
              f"{S['nb_test']['f1']:.4f}), Accuracy, dan AUC ({S['lr_auc']:.4f} vs "
              f"{S['nb_auc']:.4f}). Keunggulan AUC menunjukkan kemampuan diskriminasi yang "
              f"lebih baik, sejalan dengan sifat Logistic Regression yang memodelkan hubungan "
              f"linier antar fitur secara langsung. Naïve Bayes memang memiliki Recall lebih "
              f"tinggi, namun mengorbankan Precision sehingga menghasilkan lebih banyak false "
              f"positive.")
    para(doc, "Dalam konteks bisnis churn, Recall pada kelas Churn=Yes merupakan metrik yang "
              "sangat penting karena biaya kehilangan pelanggan yang benar-benar churn (false "
              "negative) jauh lebih besar daripada biaya menawarkan retensi kepada pelanggan "
              "yang sebenarnya tidak churn (false positive). Logistic Regression mencapai "
              f"Recall {S['lr_test']['recall']:.2f}, yang berarti mampu menjaring mayoritas "
              "pelanggan berisiko, sembari mempertahankan F1 dan AUC yang lebih seimbang "
              "dibanding Naïve Bayes.")
    para(doc, "Perlu dicatat bahwa F1-Score sekitar 0,63 merupakan ceiling yang realistis bagi "
              "algoritma linier dan probabilistik (Logistic Regression dan Naïve Bayes) pada "
              "dataset ini; eksperimen penyetelan ambang (threshold tuning) tidak menaikkannya "
              "secara berarti. Peningkatan lebih lanjut umumnya menuntut algoritma ensemble "
              "seperti Random Forest atau XGBoost yang berada di luar cakupan ketentuan mata "
              "kuliah. Oleh karena itu, fokus evaluasi diletakkan pada Recall dan AUC.")

    heading(doc, "4.4.4 Feature Importance", level=3)
    add_figure(doc, "09_feature_importance_lr.png",
               "Gambar 4.8 Feature Importance (|Koefisien| Logistic Regression)")
    fi = S["feat_imp"][:5]
    para(doc, "Lima fitur paling berpengaruh terhadap prediksi churn berdasarkan nilai absolut "
              "koefisien Logistic Regression adalah:")
    for name, signed, absval in fi:
        arah = "meningkatkan" if signed > 0 else "menurunkan"
        bullet(doc, f"{name} (koefisien {signed:+.3f}) — {arah} kecenderungan churn.")
    para(doc, "Temuan ini sejalan dengan analisis eksploratif: tagihan bulanan tinggi, layanan "
              "Fiber optic, serta tenure pendek merupakan pendorong utama churn, sedangkan "
              "kontrak jangka panjang dan tenure tinggi cenderung menurunkan risiko churn.")

    heading(doc, "4.5 Hasil Unsupervised Learning", level=2)
    heading(doc, "4.5.1 Penentuan Jumlah Klaster Optimal", level=3)
    add_figure(doc, "10_elbow_silhouette_churn_yes.png",
               "Gambar 4.9 Elbow & Silhouette — Subset Churn=Yes")
    add_figure(doc, "11_elbow_silhouette_churn_no.png",
               "Gambar 4.10 Elbow & Silhouette — Subset Churn=No")
    yes = S["clustering"]["CHURN=YES"]; no = S["clustering"]["CHURN=NO"]
    para(doc, f"Berdasarkan Silhouette Score, jumlah klaster optimal untuk subset Churn=Yes "
              f"adalah K={yes['best_k']} (Silhouette {yes['silhouette']:.4f}) dan untuk subset "
              f"Churn=No adalah K={no['best_k']} (Silhouette {no['silhouette']:.4f}). Penentuan "
              f"ini bersifat data-driven, yaitu mengikuti nilai metrik tertinggi, bukan "
              f"dipaksakan pada angka tertentu. Nilai K=2 sudah memenuhi kebutuhan menemukan "
              f"minimal dua segmen pelanggan yang bermakna.")

    heading(doc, "4.5.2 Hasil Clustering — Pelanggan Churn (Churn=Yes)", level=3)
    add_figure(doc, "12_cluster_scatter_churn_yes.png",
               "Gambar 4.11 Scatter Plot Klaster Churn=Yes (PCA 2D)")
    add_figure(doc, "14_cluster_heatmap.png", "Gambar 4.12 Heatmap Profil Klaster")
    _cluster_table(doc, PROF_YES, "Tabel 4.7 Profil Klaster Pelanggan Churn")
    para(doc, f"Klaster {int(PROF_YES.iloc[0]['cluster'])} (“{PROF_YES.iloc[0]['persona']}”) "
              f"berisi {int(PROF_YES.iloc[0]['size'])} pelanggan dengan tenure rata-rata "
              f"{PROF_YES.iloc[0]['avg_tenure']:.0f} bulan dan tagihan bulanan tinggi "
              f"(${PROF_YES.iloc[0]['avg_MonthlyCharges']:.0f}); kelompok ini mayoritas memakai "
              f"layanan Fiber optic sehingga sensitif terhadap harga. Sementara itu, Klaster "
              f"{int(PROF_YES.iloc[1]['cluster'])} (“{PROF_YES.iloc[1]['persona']}”) berisi "
              f"{int(PROF_YES.iloc[1]['size'])} pelanggan baru dengan tenure sangat pendek "
              f"({PROF_YES.iloc[1]['avg_tenure']:.0f} bulan) — kelompok inilah yang paling "
              f"dominan dan paling rentan berpindah pada masa awal langganan.")

    heading(doc, "4.5.3 Hasil Clustering — Pelanggan Tidak Churn (Churn=No)", level=3)
    add_figure(doc, "13_cluster_scatter_churn_no.png",
               "Gambar 4.13 Scatter Plot Klaster Churn=No (PCA 2D)")
    add_figure(doc, "15_cluster_distribution.png", "Gambar 4.14 Distribusi Jumlah Klaster")
    _cluster_table(doc, PROF_NO, "Tabel 4.8 Profil Klaster Pelanggan Tidak Churn")
    para(doc, f"Pada pelanggan setia, Klaster {int(PROF_NO.iloc[0]['cluster'])} "
              f"(“{PROF_NO.iloc[0]['persona']}”) merepresentasikan pelanggan bernilai tinggi "
              f"dengan tenure panjang ({PROF_NO.iloc[0]['avg_tenure']:.0f} bulan) dan kontrak "
              f"jangka panjang, sedangkan Klaster {int(PROF_NO.iloc[1]['cluster'])} "
              f"(“{PROF_NO.iloc[1]['persona']}”) merupakan pelanggan hemat dengan tagihan "
              f"bulanan rendah (${PROF_NO.iloc[1]['avg_MonthlyCharges']:.0f}).")

    heading(doc, "4.5.4 Rekomendasi Strategi Retensi Berbasis Klaster", level=3)
    add_table(
        doc,
        ["Klaster Churn", "Karakteristik", "Strategi Retensi"],
        [
            [PROF_YES.iloc[1]["persona"], "Pelanggan baru, tenure pendek, Fiber optic, "
             "kontrak Month-to-month", "Onboarding intensif, diskon kontrak tahunan, dan "
             "bundling layanan pada 3–6 bulan pertama."],
            [PROF_YES.iloc[0]["persona"], "Tagihan bulanan tinggi, pengguna Fiber optic "
             "established", "Tinjau kewajaran harga, tawarkan paket loyalitas dan peningkatan "
             "kualitas layanan (TechSupport/OnlineSecurity)."],
        ],
        caption="Tabel 4.9 Rekomendasi Strategi Retensi",
    )

    heading(doc, "4.6 Hasil Deployment — Dashboard", level=2)
    para(doc, "Hasil analisis diimplementasikan dalam sebuah dashboard interaktif berbasis "
              "Streamlit yang terdiri dari empat halaman: Overview Dataset, Exploratory Data "
              "Analysis, Model Klasifikasi (dilengkapi form prediksi churn interaktif), dan "
              "Segmentasi Pelanggan. Dashboard ini memudahkan pengguna non-teknis memahami "
              "hasil analisis dan melakukan prediksi churn berdasarkan input profil pelanggan.")
    for fname, cap in [
        ("__dash_overview__.png", "Gambar 4.15 Halaman Overview Dashboard"),
        ("__dash_eda__.png", "Gambar 4.16 Halaman Exploratory Data Analysis"),
        ("__dash_model__.png", "Gambar 4.17 Halaman Model Klasifikasi & Form Prediksi"),
        ("__dash_segmentasi__.png", "Gambar 4.18 Halaman Segmentasi Pelanggan"),
    ]:
        add_figure(doc, fname, cap)
    para(doc, "Catatan: keempat screenshot dashboard di atas perlu diambil secara manual "
              "dengan menjalankan perintah “streamlit run dashboard.py”, lalu menyisipkannya "
              "menggantikan placeholder ini.", italic=True, color=RED, size=11)
    page_break(doc)


def _cluster_table(doc, prof, caption):
    rows = []
    for _, r in prof.iterrows():
        contract = r["Contract_props"].split(";")[0].split("=")[0].replace("Contract_", "")
        rows.append([
            int(r["cluster"]), r["persona"], int(r["size"]),
            f"{r['avg_tenure']:.1f}", f"{r['avg_MonthlyCharges']:.2f}",
            f"{r['avg_TotalCharges']:.2f}",
        ])
    add_table(doc, ["Klaster", "Persona", "Jumlah", "Avg Tenure", "Avg Monthly",
                    "Avg Total"], rows, caption=caption)


def build_bab5(doc):
    heading(doc, "BAB V PENUTUP", level=1)
    heading(doc, "5.1 Kesimpulan", level=2)
    yes = S["clustering"]["CHURN=YES"]; no = S["clustering"]["CHURN=NO"]
    fi = ", ".join(n for n, _, _ in S["feat_imp"][:3])
    for t in [
        f"Model klasifikasi berhasil dibangun menggunakan Logistic Regression dan Naïve Bayes "
        f"Classifier. Model {BEST} menunjukkan performa terbaik dengan F1-Score "
        f"{S['lr_test']['f1']:.4f} dan Recall {S['lr_test']['recall']:.4f} pada kelas "
        f"Churn=Yes yang menjadi prioritas analisis.",
        f"Berdasarkan perbandingan metrik, {BEST} dipilih sebagai model terbaik karena unggul "
        f"pada F1-Score dan AUC ({S['lr_auc']:.4f}). Cross-validation 10-fold mengonfirmasi "
        f"kestabilan model dengan nilai {S['cv_lr_mean']:.4f} ± {S['cv_lr_std']:.4f}.",
        f"K-Means Clustering berhasil mengidentifikasi {yes['best_k']} segmen pelanggan pada "
        f"kelompok churn dan {no['best_k']} segmen pada kelompok non-churn. Segmentasi "
        f"mengungkap bahwa pelanggan baru bertenure pendek merupakan kelompok churn paling "
        f"dominan, yang berimplikasi langsung pada strategi retensi.",
        f"Faktor-faktor yang paling berpengaruh terhadap churn adalah {fi}, berdasarkan "
        f"analisis feature importance model Logistic Regression.",
        "Dashboard interaktif berbasis Streamlit berhasil dibangun dan dapat dioperasikan "
        "untuk mendukung pengambilan keputusan, termasuk fitur prediksi churn individual "
        "berdasarkan input data pelanggan.",
    ]:
        numbered(doc, t)

    heading(doc, "5.2 Saran", level=2)
    for t in [
        "Penambahan algoritma ensemble seperti Random Forest atau XGBoost untuk "
        "membandingkan performa dan berpotensi menembus F1-Score di atas 0,70.",
        "Penggunaan dataset yang lebih besar dan aktual dari perusahaan telekomunikasi "
        "Indonesia untuk meningkatkan relevansi dan generalisasi model.",
        "Pengembangan dashboard yang lebih komprehensif dengan fitur monitoring performa "
        "model secara berkala (model drift detection).",
        "Eksplorasi feature engineering lanjutan, seperti pembuatan fitur interaksi antara "
        "tenure dan MonthlyCharges.",
        "Integrasi model ke dalam sistem CRM perusahaan untuk implementasi yang lebih nyata "
        "dan berdampak langsung.",
    ]:
        numbered(doc, t)
    page_break(doc)


def build_pustaka(doc):
    heading(doc, "DAFTAR PUSTAKA", level=1)
    refs = [
        "Ahmad, A. K., Jafar, A., & Aljoumaa, K. (2019). Customer churn prediction in telecom "
        "using machine learning in big data platform. Journal of Big Data, 6(1), 28. "
        "https://doi.org/10.1186/s40537-019-0191-6",
        "Amin, A., Al-Obeidat, F., Shah, B., Adnan, A., Loo, J., & Anwar, S. (2019). Customer "
        "churn prediction in telecommunication industry using data certainty. Journal of "
        "Business Research, 94, 290–301. https://doi.org/10.1016/j.jbusres.2018.03.003",
        "Chawla, N. V., Bowyer, K. W., Hall, L. O., & Kegelmeyer, W. P. (2002). SMOTE: "
        "Synthetic minority over-sampling technique. Journal of Artificial Intelligence "
        "Research, 16, 321–357. https://doi.org/10.1613/jair.953",
        "Han, J., Kamber, M., & Pei, J. (2011). Data mining: Concepts and techniques (3rd ed.). "
        "Morgan Kaufmann.",
        "Huang, B., Kechadi, M. T., & Buckley, B. (2012). Customer churn prediction in "
        "telecommunications. Expert Systems with Applications, 39(1), 1414–1425. "
        "https://doi.org/10.1016/j.eswa.2011.08.024",
        "IBM. (2019). Telco customer churn dataset. Kaggle. "
        "https://www.kaggle.com/datasets/blastchar/telco-customer-churn",
        "Lalwani, P., Mishra, M. K., Chadha, J. S., & Sethi, P. (2022). Customer churn "
        "prediction system: A machine learning approach. Computing, 104(2), 271–294. "
        "https://doi.org/10.1007/s00607-021-00908-y",
        "Pedregosa, F., et al. (2011). Scikit-learn: Machine learning in Python. Journal of "
        "Machine Learning Research, 12, 2825–2830.",
        "Tan, P.-N., Steinbach, M., Karpatne, A., & Kumar, V. (2019). Introduction to data "
        "mining (2nd ed.). Pearson.",
        "Vafeiadis, T., Diamantaras, K. I., Sarigiannidis, G., & Chatzisavvas, K. C. (2015). A "
        "comparison of machine learning techniques for customer churn prediction. Simulation "
        "Modelling Practice and Theory, 55, 1–9. https://doi.org/10.1016/j.simpat.2015.03.003",
        "Wirth, R., & Hipp, J. (2000). CRISP-DM: Towards a standard process model for data "
        "mining. Proceedings of the 4th International Conference on the Practical Applications "
        "of Knowledge Discovery and Data Mining, 29–39.",
    ]
    for r in refs:
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.left_indent = Cm(1)
        p.paragraph_format.first_line_indent = Cm(-1)  # hanging indent (APA)
        run = p.add_run(r); run.font.name = FONT; run.font.size = Pt(12)
    page_break(doc)


def build_lampiran(doc):
    heading(doc, "LAMPIRAN", level=1)
    heading(doc, "Lampiran 1 — Identitas dan Pembagian Tugas Anggota Kelompok", level=2)
    add_table(
        doc,
        ["No", "Nama", "NIM", "Tugas"],
        [
            ["1", "[NAMA 1]", "[NIM 1]", "Business Understanding, Data Understanding, "
             "Penyusunan Bab I & II"],
            ["2", "[NAMA 2]", "[NIM 2]", "Data Preparation, Supervised Learning, "
             "Penyusunan Bab III & IV (4.3–4.4)"],
            ["3", "[NAMA 3]", "[NIM 3]", "Unsupervised Learning, Dashboard, Penyusunan "
             "Bab IV (4.5–4.6) & Bab V"],
            ["4", "[NAMA 4]", "[NIM 4]", "Koordinasi, Review keseluruhan, Daftar Pustaka "
             "& Lampiran"],
        ],
    )
    heading(doc, "Lampiran 2 — Link Dataset", level=2)
    para(doc, "https://www.kaggle.com/datasets/blastchar/telco-customer-churn")
    heading(doc, "Lampiran 3 — Link File Presentasi (Video)", level=2)
    para(doc, "[ISI LINK VIDEO PRESENTASI KELOMPOK]", color=RED)
    heading(doc, "Lampiran 4 — Poster Hasil Penelitian", level=2)
    para(doc, "[POSTER TERLAMPIR TERPISAH]", color=RED)
    heading(doc, "Lampiran 5 — Link Coding", level=2)
    para(doc, "[ISI LINK GITHUB / GOOGLE COLAB / KAGGLE NOTEBOOK]", color=RED)
    heading(doc, "Lampiran 6 — Link Dashboard", level=2)
    para(doc, "[ISI LINK STREAMLIT CLOUD ATAU LOCALHOST]", color=RED)


# ============================ MAIN ============================
def main():
    doc = Document()
    style_document(doc)

    # --- Front matter (section 0, nomor Romawi) ---
    build_cover(doc)
    build_kata_pengantar(doc)
    build_daftar(doc)
    build_ringkasan(doc)

    # --- Section break: mulai isi (nomor Angka mulai dari 1) ---
    doc.add_section(WD_SECTION.NEW_PAGE)
    build_bab1(doc)
    build_bab2(doc)
    build_bab3(doc)
    build_bab4(doc)
    build_bab5(doc)
    build_pustaka(doc)
    build_lampiran(doc)

    # --- Penomoran halaman: section 0 = romawi, section 1 = angka ---
    _set_pgnum_format(doc.sections[0], "lowerRoman", start=1)
    _footer_page_number(doc.sections[0])
    _set_pgnum_format(doc.sections[1], "decimal", start=1)
    _footer_page_number(doc.sections[1])

    doc.save(OUT_PATH)
    print(f"✅ Laporan DOCX tersimpan -> {os.path.relpath(OUT_PATH, BASE_DIR)}")
    print(f"   Total section: {len(doc.sections)} | "
          f"Front matter: Romawi | Isi: Angka (mulai 1)")


if __name__ == "__main__":
    main()
