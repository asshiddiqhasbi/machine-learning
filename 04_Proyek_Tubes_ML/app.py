from datetime import datetime
import html
import io
import os
import warnings

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

# =============================================================================
# KONFIGURASI HALAMAN & STYLE BERSIH
# =============================================================================
st.set_page_config(
    page_title="Deteksi Risiko Kesehatan Mental Mahasiswa | Kelompok 5",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "Model", "model_kesehatan_mental_terbaik.joblib")
DATASET_PATH = os.path.join(
    BASE_DIR, "Dataset", "indonesia_kesehatan_mental_gen_z_akademik_enriched_2026_2.csv"
)
DUMMY_100_PATH = os.path.join(BASE_DIR, "Dataset", "data_dummy_testing_100.csv")

st.markdown(
    """
    <style>
    .block-container {
        padding-top: 1.4rem;
        padding-bottom: 2rem;
        max-width: 1200px;
    }
    .app-banner {
        background: linear-gradient(135deg, #0f2744 0%, #164e63 100%);
        padding: 1.25rem 1.6rem;
        border-radius: 12px;
        color: #ffffff;
        margin-bottom: 1.1rem;
        box-shadow: 0 2px 10px rgba(15, 39, 68, 0.12);
    }
    .app-banner h2 {
        margin: 0;
        font-size: 1.45rem;
        font-weight: 700;
        letter-spacing: -0.01em;
        color: #ffffff;
    }
    .app-banner p {
        margin: 0.3rem 0 0 0;
        font-size: 0.9rem;
        color: #cbd5e1;
    }
    .result-card {
        padding: 1.05rem 1.35rem;
        border-radius: 10px;
        border-left: 5px solid;
        margin-bottom: 1rem;
    }
    .result-card h3 {
        margin: 0;
        font-size: 1.15rem;
        font-weight: 700;
    }
    .result-card p {
        margin: 0.3rem 0 0 0;
        font-size: 0.92rem;
    }
    .risk-minimal { background-color: #ecfdf5; border-color: #10b981; color: #065f46; }
    .risk-ringan  { background-color: #eff6ff; border-color: #3b82f6; color: #1e40af; }
    .risk-sedang  { background-color: #fffbeb; border-color: #f59e0b; color: #92400e; }
    .risk-kritis  { background-color: #fef2f2; border-color: #ef4444; color: #991b1b; }
    .section-label {
        font-size: 0.95rem;
        font-weight: 600;
        color: #0f2744;
        margin: 0.4rem 0 0.5rem 0;
    }
    div[data-testid="stMetric"] {
        background-color: #f8fafc;
        border: 1px solid #e2e8f0;
        padding: 0.75rem 0.95rem;
        border-radius: 10px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# =============================================================================
# KONSTANTA & PRESET DEMO
# =============================================================================
URUTAN_KELAS = ["Minimal", "Ringan", "Sedang", "Berat / Kritis"]
WARNA_KELAS = {
    "Minimal": "#10b981",
    "Ringan": "#3b82f6",
    "Sedang": "#f59e0b",
    "Berat / Kritis": "#ef4444",
}
BG_KELAS = {
    "Minimal": "background-color: #ecfdf5; color: #065f46; font-weight: 600;",
    "Ringan": "background-color: #eff6ff; color: #1e40af; font-weight: 600;",
    "Sedang": "background-color: #fffbeb; color: #92400e; font-weight: 600;",
    "Berat / Kritis": "background-color: #fef2f2; color: #991b1b; font-weight: 600;",
}

OPSI_RUMPUN = [
    "Ilmu Komputer & IT",
    "Teknik & Rekayasa",
    "Ekonomi & Bisnis",
    "Kedokteran & Kesehatan",
    "Ilmu Sosial & Politik",
    "Hukum",
    "MIPA & Sains Murni",
    "Pendidikan & Keguruan",
    "Sastra & Seni Desain",
]

OPSI_STATUS_PT = [
    "PTN Badan Hukum (PTN-BH)",
    "PTN BLU / Satker",
    "PTS Akreditasi Unggul",
    "Politeknik Negeri / Vokasi",
    "Perguruan Tinggi Keagamaan",
]

OPSI_UKT = [
    "Penerima Beasiswa KIP-Kuliah / Penuh",
    "UKT Golongan 1-2 (Rp 500rb - 1jt)",
    "UKT Golongan 3-4 (Rp 2jt - 4jt)",
    "UKT Golongan 5-6 (Rp 5jt - 8jt)",
    "UKT Golongan 7-8 (> Rp 9jt)",
]

OPSI_TEMPAT_TINGGAL = [
    "Tinggal Bersama Orang Tua",
    "Kost Sendiri",
    "Kontrakan Bersama Teman",
    "Asrama Mahasiswa",
    "Rumah Saudara/Kerabat",
]

OPSI_PEKERJAAN = [
    "Tidak Bekerja / Fokus Kuliah",
    "Freelance / Desain / Coding",
    "Kerja Part-Time F&B / Ritel",
    "Usaha Online / Jualan Medsos",
    "Ojek Online / Kurir Logistik",
]

OPSI_KONSELING = [
    "Belum Pernah Karena Malu / Takut Stigma",
    "Belum Pernah Karena Kendala Biaya",
    "Konseling Komunitas / Teman Sebaya",
    "Pernah Konseling Psikolog Kampus",
    "Pernah Konseling Telemedisin Online",
]

REKOMENDASI = {
    "Minimal": {
        "css": "risk-minimal",
        "ringkasan": "Kondisi mental terpantau stabil dan resilien.",
        "aksi": [
            "Pertahankan durasi tidur 7-8 jam/hari dan keseimbangan jadwal kuliah.",
            "Jaga dukungan sosial bersama keluarga, teman, dan lingkungan kampus.",
            "Lakukan evaluasi mandiri berkala menjelang UTS, UAS, atau skripsi.",
        ],
    },
    "Ringan": {
        "css": "risk-ringan",
        "ringkasan": "Indikasi stres ringan yang masih dapat dikelola secara mandiri.",
        "aksi": [
            "Atur ulang jam tidur dan batasi paparan layar menjelang istirahat.",
            "Terapkan olahraga rutin, teknik relaksasi, atau manajemen target harian.",
            "Bagi beban tugas akademik menjadi tahapan kecil agar tidak menumpuk.",
        ],
    },
    "Sedang": {
        "css": "risk-sedang",
        "ringkasan": "Risiko distres tingkat sedang yang memerlukan perhatian aktif.",
        "aksi": [
            "Diskusikan beban akademik dengan dosen wali atau peer counseling kampus.",
            "Prioritaskan pemulihan pola tidur serta evaluasi ulang SKS dan aktivitas sampingan.",
            "Jadwalkan sesi konsultasi awal ke layanan Bimbingan Konseling (BK) kampus.",
        ],
    },
    "Berat / Kritis": {
        "css": "risk-kritis",
        "ringkasan": "Risiko distres tingkat tinggi / kritis. Disarankan tindak lanjut segera.",
        "aksi": [
            "Segera hubungi Psikolog / layanan BK kampus atau layanan telemedisin profesional.",
            "Jangan memendam sendiri; libatkan keluarga, dosen pembimbing, atau orang terdekat.",
            "Periksakan keluhan fisik/somatik berulang ke klinik atau puskesmas terdekat.",
        ],
    },
}

PRESETS = {
    "stabil": {
        "jenjang_dan_rumpun_studi": "Ilmu Komputer & IT",
        "status_perguruan_tinggi": "PTS Akreditasi Unggul",
        "semester_studi": 4,
        "golongan_ukt": "UKT Golongan 3-4 (Rp 2jt - 4jt)",
        "indeks_prestasi_kumulatif_ipk": 3.55,
        "beban_sks_semester_ini": 20,
        "durasi_layar_harian_jam": 6.0,
        "durasi_tidur_harian_jam": 7.5,
        "kondisi_tempat_tinggal": "Tinggal Bersama Orang Tua",
        "pengeluaran_bulanan_total_idr": 2000000,
        "aktivitas_pekerjaan_sampingan": "Tidak Bekerja / Fokus Kuliah",
        "skor_tekanan_finansial": 2,
        "skor_kecemasan_akademik": 2,
        "skor_tekanan_masa_depan_karir": 2,
        "skor_kesepian_dan_isolasi_sosial": 1,
        "frekuensi_keluhan_somatik_mingguan": 0,
        "akses_layanan_konseling": "Konseling Komunitas / Teman Sebaya",
    },
    "sedang": {
        "jenjang_dan_rumpun_studi": "Teknik & Rekayasa",
        "status_perguruan_tinggi": "PTN Badan Hukum (PTN-BH)",
        "semester_studi": 6,
        "golongan_ukt": "UKT Golongan 3-4 (Rp 2jt - 4jt)",
        "indeks_prestasi_kumulatif_ipk": 3.10,
        "beban_sks_semester_ini": 21,
        "durasi_layar_harian_jam": 9.5,
        "durasi_tidur_harian_jam": 5.8,
        "kondisi_tempat_tinggal": "Kost Sendiri",
        "pengeluaran_bulanan_total_idr": 3200000,
        "aktivitas_pekerjaan_sampingan": "Kerja Part-Time F&B / Ritel",
        "skor_tekanan_finansial": 3,
        "skor_kecemasan_akademik": 4,
        "skor_tekanan_masa_depan_karir": 4,
        "skor_kesepian_dan_isolasi_sosial": 3,
        "frekuensi_keluhan_somatik_mingguan": 3,
        "akses_layanan_konseling": "Belum Pernah Karena Kendala Biaya",
    },
    "kritis": {
        "jenjang_dan_rumpun_studi": "Ilmu Komputer & IT",
        "status_perguruan_tinggi": "PTS Akreditasi Unggul",
        "semester_studi": 8,
        "golongan_ukt": "UKT Golongan 5-6 (Rp 5jt - 8jt)",
        "indeks_prestasi_kumulatif_ipk": 2.65,
        "beban_sks_semester_ini": 18,
        "durasi_layar_harian_jam": 12.5,
        "durasi_tidur_harian_jam": 4.2,
        "kondisi_tempat_tinggal": "Kost Sendiri",
        "pengeluaran_bulanan_total_idr": 4500000,
        "aktivitas_pekerjaan_sampingan": "Freelance / Desain / Coding",
        "skor_tekanan_finansial": 5,
        "skor_kecemasan_akademik": 5,
        "skor_tekanan_masa_depan_karir": 5,
        "skor_kesepian_dan_isolasi_sosial": 4,
        "frekuensi_keluhan_somatik_mingguan": 6,
        "akses_layanan_konseling": "Belum Pernah Karena Malu / Takut Stigma",
    },
}

KOLOM_DIBUANG_PIPELINE = [
    "responden_id",
    "timestamp_survei",
    "provinsi_domisili_kampus",
    "teks_refleksi_kondisi_mental",
    "panjang_karakter_refleksi",
    "jumlah_kata_refleksi",
    "penalaran_psikologis_cot",
    "posterior_confidence",
    "indeks_beban_stres_kumulatif",
    "skor_resiliensi_psikologis",
    "rasio_defisit_tidur_terhadap_layar",
]
TARGET_COL = "kategori_keparahan_depresi_kecemasan"


# =============================================================================
# MUAT MODEL & MESIN PREDIKSI (RESEP LENGKAP .JOBLIB + AUTO-FALLBACK CLOUD)
# =============================================================================
def _latih_fallback_svm():
    """Fallback otomatis jika versi scikit-learn server cloud berbeda dengan artefak .joblib."""
    from sklearn.model_selection import train_test_split
    from sklearn.preprocessing import LabelEncoder, StandardScaler
    from sklearn.svm import SVC

    df = pd.read_csv(DATASET_PATH)
    data = df.drop(columns=[k for k in KOLOM_DIBUANG_PIPELINE if k in df.columns]).copy()

    kolom_kategori = [
        k for k in data.columns
        if k != TARGET_COL and not pd.api.types.is_numeric_dtype(data[k])
    ]
    kolom_angka = [
        k for k in data.columns
        if k != TARGET_COL and pd.api.types.is_numeric_dtype(data[k])
    ]
    for k in kolom_kategori:
        data[k] = data[k].astype(str).str.strip()

    pengkode = LabelEncoder()
    y = pd.Series(pengkode.fit_transform(data[TARGET_COL]), index=data.index)
    nama_kelas = [str(k) for k in pengkode.classes_]

    X = pd.get_dummies(data.drop(columns=[TARGET_COL]), columns=kolom_kategori, dtype=int)
    kolom_encoding = list(X.columns)
    scaler_angka = StandardScaler()
    X[kolom_angka] = scaler_angka.fit_transform(X[kolom_angka])

    X_latih, _, y_latih, _ = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42
    )
    model = SVC(C=10.0, gamma=0.03, probability=True, class_weight="balanced", random_state=42)
    model.fit(X_latih, y_latih)

    fitur_asal = [k for k in data.columns if k != TARGET_COL]
    profil_ref = data[fitur_asal].copy()
    profil_ref["kelas"] = data[TARGET_COL].values
    profil_ref = pd.concat(
        [g.sample(min(len(g), 300), random_state=42) for _, g in profil_ref.groupby("kelas")]
    ).reset_index(drop=True)

    return {
        "nama_model": "SVM (Tuned)",
        "model": model,
        "jenis_tugas": "klasifikasi",
        "nama_kelas": nama_kelas,
        "kolom_masuk": fitur_asal,
        "kolom_angka": list(kolom_angka),
        "kolom_kategori": list(kolom_kategori),
        "aturan_wajar": {
            "semester_studi": (1, 14),
            "indeks_prestasi_kumulatif_ipk": (0, 4),
            "beban_sks_semester_ini": (6, 24),
            "durasi_layar_harian_jam": (0, 24),
            "durasi_tidur_harian_jam": (0, 24),
            "frekuensi_keluhan_somatik_mingguan": (0, 7),
        },
        "isi_angka": {k: float(data[k].median()) for k in kolom_angka},
        "isi_kategori": {k: str(data[k].mode().iloc[0]) for k in kolom_kategori},
        "fitur_baru": {},
        "isi_fitur_baru": {},
        "batas_klip": {},
        "kolom_encoding": kolom_encoding,
        "kolom_skala": list(kolom_angka),
        "penskala": scaler_angka,
        "pca": None,
        "kolom_akhir": list(X.columns),
        "profil": profil_ref,
        "scaler": scaler_angka,
        "label_encoder": pengkode,
        "kolom_fitur_final": list(X.columns),
    }


@st.cache_resource
def muat_model():
    if os.path.exists(MODEL_PATH):
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                paket = joblib.load(MODEL_PATH)
            kol_uji = paket.get("kolom_akhir", paket.get("kolom_fitur_final"))
            dummy = pd.DataFrame([[0.0] * len(kol_uji)], columns=kol_uji)
            _ = paket["model"].predict_proba(dummy)
            return paket
        except Exception:
            pass
    return _latih_fallback_svm()


def baca_csv_fleksibel(file_obj):
    """Membaca CSV dengan auto-deteksi pemisah koma (,) atau titik koma (;) dari Excel."""
    raw = file_obj.getvalue() if hasattr(file_obj, "getvalue") else file_obj.read()
    teks = raw.decode("utf-8-sig", errors="replace") if isinstance(raw, bytes) else str(raw)
    baris_pertama = teks.splitlines()[0] if teks.splitlines() else ""
    pemisah = ";" if baris_pertama.count(";") > baris_pertama.count(",") else ","
    return pd.read_csv(io.StringIO(teks), sep=pemisah)


def prediksi_dataframe(paket, df_input):
    """Menjalankan resep preprocessing lengkap dari .joblib lalu memprediksi 1 atau banyak baris."""
    df_kerja = df_input.copy()
    df_kerja.columns = [str(c).strip() for c in df_kerja.columns]
    peringatan = []

    kol_masuk = paket.get("kolom_masuk", [])
    kol_hilang = [k for k in kol_masuk if k not in df_kerja.columns]
    if kol_hilang:
        peringatan.append(
            f"{len(kol_hilang)} kolom fitur tidak ditemukan di file CSV dan otomatis diisi nilai median/modus latih: "
            + ", ".join(kol_hilang[:5])
            + (" ..." if len(kol_hilang) > 5 else "")
        )

    for kol, (bmin, bmax) in paket.get("aturan_wajar", {}).items():
        if kol in df_kerja.columns:
            df_kerja[kol] = pd.to_numeric(df_kerja[kol], errors="coerce")
            salah = pd.Series(False, index=df_kerja.index)
            if bmin is not None:
                salah |= df_kerja[kol] < bmin
            if bmax is not None:
                salah |= df_kerja[kol] > bmax
            if int(salah.sum()) > 0:
                peringatan.append(
                    f"Kolom '{kol}': {int(salah.sum())} nilai di luar batas wajar ({bmin}-{bmax}) diisi median latih."
                )
                df_kerja.loc[salah, kol] = np.nan

    isi_angka = paket.get("isi_angka", {})
    for kol in paket.get("kolom_angka", []):
        if kol not in df_kerja.columns:
            df_kerja[kol] = isi_angka.get(kol, 0.0)
        else:
            df_kerja[kol] = pd.to_numeric(df_kerja[kol], errors="coerce").fillna(
                isi_angka.get(kol, 0.0)
            )

    isi_kategori = paket.get("isi_kategori", {})
    for kol in paket.get("kolom_kategori", []):
        if kol not in df_kerja.columns:
            df_kerja[kol] = isi_kategori.get(kol, "")
        else:
            df_kerja[kol] = (
                df_kerja[kol].fillna(isi_kategori.get(kol, "")).astype(str).str.strip()
            )

    for nama_baru, rumus in paket.get("fitur_baru", {}).items():
        val = df_kerja.eval(rumus).replace([np.inf, -np.inf], np.nan)
        df_kerja[nama_baru] = val.fillna(paket.get("isi_fitur_baru", {}).get(nama_baru, 0.0))

    for kol, (bawah, atas) in paket.get("batas_klip", {}).items():
        if kol in df_kerja.columns:
            df_kerja[kol] = df_kerja[kol].clip(bawah, atas)

    kol_kat = [k for k in paket.get("kolom_kategori", []) if k in df_kerja.columns]
    df_enc = pd.get_dummies(df_kerja, columns=kol_kat, dtype=int)
    kol_encoding = paket.get("kolom_encoding", paket.get("kolom_fitur_final"))
    df_enc = df_enc.reindex(columns=kol_encoding, fill_value=0)

    penskala = paket.get("penskala", paket.get("scaler"))
    kol_skala = paket.get(
        "kolom_skala",
        [k for k in paket.get("kolom_angka", []) if k in df_enc.columns],
    )
    if penskala is not None and kol_skala:
        df_enc[kol_skala] = penskala.transform(df_enc[kol_skala])

    pca_obj = paket.get("pca")
    kol_akhir = paket.get("kolom_akhir", paket.get("kolom_fitur_final"))
    if pca_obj is not None:
        df_final = pd.DataFrame(pca_obj.transform(df_enc), columns=kol_akhir)
    else:
        df_final = df_enc.reindex(columns=kol_akhir, fill_value=0)

    pred_idx = paket["model"].predict(df_final)
    probs = paket["model"].predict_proba(df_final)
    nama_kelas = paket["nama_kelas"]
    label_pred = [nama_kelas[int(i)] for i in pred_idx]
    return label_pred, probs, peringatan


def hitung_referensi_kelas(paket):
    """Rata-rata indikator kunci untuk kelas Minimal dan Berat / Kritis dari profil .joblib."""
    profil_df = paket.get("profil")
    default_min = {
        "frekuensi_keluhan_somatik_mingguan": 0.6,
        "skor_kecemasan_akademik": 1.8,
        "durasi_tidur_harian_jam": 7.3,
        "durasi_layar_harian_jam": 6.4,
        "skor_kesepian_dan_isolasi_sosial": 1.6,
        "skor_tekanan_finansial": 1.9,
        "skor_tekanan_masa_depan_karir": 2.0,
    }
    if profil_df is None or "kelas" not in profil_df.columns:
        return default_min
    sub = profil_df[profil_df["kelas"] == "Minimal"]
    if sub.empty:
        return default_min
    return {k: round(float(sub[k].mean()), 1) for k in default_min if k in sub.columns}


def buat_tabel_indikator(profil, ref_minimal):
    """Ringkasan indikator kunci dibandingkan rata-rata mahasiswa kelas Minimal."""
    spek = [
        ("Keluhan Somatik", "frekuensi_keluhan_somatik_mingguan", "hr/mgg", lambda v: "Tinggi" if v >= 4 else ("Sedang" if v >= 2 else "Normal")),
        ("Kecemasan Akademik", "skor_kecemasan_akademik", "/ 5", lambda v: "Tinggi" if v >= 4 else ("Sedang" if v == 3 else "Normal")),
        ("Durasi Tidur", "durasi_tidur_harian_jam", "jam", lambda v: "Kurang" if v < 5.5 else ("Cukup" if v < 6.5 else "Ideal")),
        ("Durasi Layar", "durasi_layar_harian_jam", "jam", lambda v: "Tinggi" if v >= 10.5 else "Normal"),
        ("Kesepian & Isolasi", "skor_kesepian_dan_isolasi_sosial", "/ 5", lambda v: "Tinggi" if v >= 4 else ("Sedang" if v == 3 else "Normal")),
        ("Tekanan Finansial", "skor_tekanan_finansial", "/ 5", lambda v: "Tinggi" if v >= 4 else ("Sedang" if v == 3 else "Normal")),
        ("Tekanan Karir", "skor_tekanan_masa_depan_karir", "/ 5", lambda v: "Tinggi" if v >= 4 else ("Sedang" if v == 3 else "Normal")),
    ]
    baris = []
    for label, kol, satuan, fn_status in spek:
        v = profil[kol]
        ref_v = ref_minimal.get(kol, "-")
        fmt_v = f"{v:.1f} {satuan}" if isinstance(v, float) else f"{v} {satuan}"
        fmt_r = f"{ref_v} {satuan}" if ref_v != "-" else "-"
        baris.append((label, fmt_v, fmt_r, fn_status(v)))
    return pd.DataFrame(baris, columns=["Indikator", "Nilai Input", "Rata-rata Stabil", "Status"])


def _style_status(val):
    if val in ("Tinggi", "Kurang"):
        return "background-color: #fef2f2; color: #991b1b; font-weight: 600;"
    if val in ("Sedang", "Cukup"):
        return "background-color: #fffbeb; color: #92400e; font-weight: 600;"
    return "background-color: #ecfdf5; color: #065f46; font-weight: 600;"


def _style_risiko(val):
    return BG_KELAS.get(val, "")


def buat_grafik_profil_stres(profil):
    """Grafik batang horizontal 6 indeks risiko ternormalisasi (0-100%) untuk baca cepat."""
    skor_norm = {
        "Keluhan Somatik": min(profil["frekuensi_keluhan_somatik_mingguan"] / 7.0 * 100, 100),
        "Kecemasan Akademik": (profil["skor_kecemasan_akademik"] - 1) / 4.0 * 100,
        "Defisit Tidur": min(max((8.0 - profil["durasi_tidur_harian_jam"]) / 5.0, 0.0) * 100, 100),
        "Kesepian & Isolasi": (profil["skor_kesepian_dan_isolasi_sosial"] - 1) / 4.0 * 100,
        "Tekanan Finansial": (profil["skor_tekanan_finansial"] - 1) / 4.0 * 100,
        "Tekanan Karir": (profil["skor_tekanan_masa_depan_karir"] - 1) / 4.0 * 100,
    }
    labels = list(skor_norm.keys())[::-1]
    vals = [skor_norm[k] for k in labels]
    colors = ["#ef4444" if v >= 70 else ("#f59e0b" if v >= 45 else "#0d9488") for v in vals]

    fig, ax = plt.subplots(figsize=(5.2, 2.7))
    bars = ax.barh(labels, vals, color=colors, height=0.55)
    ax.set_xlim(0, 114)
    ax.set_xlabel("Intensitas Risiko (%)")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", alpha=0.25)
    for bar, v in zip(bars, vals):
        ax.text(v + 2, bar.get_y() + bar.get_height() / 2, f"{v:.0f}%", va="center", fontsize=8.5)
    plt.tight_layout()
    return fig


# =============================================================================
# GENERATOR LAPORAN SIAP UNDUH (HTML SIAP CETAK PDF)
# =============================================================================
def _bungkus_html(judul, isi_html):
    waktu = datetime.now().strftime("%d-%m-%Y %H:%M")
    return f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<title>{html.escape(judul)}</title>
<style>
  body {{ font-family: 'Segoe UI', Arial, sans-serif; color: #1e293b; margin: 32px; line-height: 1.5; }}
  h1 {{ font-size: 20px; color: #0f2744; margin-bottom: 4px; }}
  h2 {{ font-size: 15px; color: #0f2744; margin-top: 22px; border-bottom: 1px solid #cbd5e1; padding-bottom: 4px; }}
  .meta {{ font-size: 12px; color: #64748b; margin-bottom: 18px; }}
  .badge {{ display: inline-block; padding: 6px 12px; border-radius: 6px; font-weight: 700; color: #fff; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 13px; }}
  th, td {{ border: 1px solid #cbd5e1; padding: 7px 10px; text-align: left; }}
  th {{ background: #f1f5f9; color: #0f172a; }}
  .note {{ margin-top: 20px; font-size: 12px; color: #475569; background: #f8fafc; padding: 10px; border: 1px solid #e2e8f0; }}
</style>
</head>
<body>
  <h1>{html.escape(judul)}</h1>
  <div class="meta">Model: SVM (Tuned, C=10.0, gamma=0.03) | Kelompok 5, S1 Informatika Universitas Ma'soem | Dicetak: {waktu}</div>
  {isi_html}
  <div class="note"><b>Catatan:</b> Laporan ini adalah hasil skrining awal berbasis Machine Learning, bukan pengganti diagnosis medis profesional.</div>
</body>
</html>"""


def buat_laporan_manual_html(profil, label_hasil, peluang_dict, df_indikator):
    warna = WARNA_KELAS.get(label_hasil, "#0f2744")
    info = REKOMENDASI[label_hasil]
    baris_prob = "".join(
        f"<tr><td>{html.escape(k)}</td><td>{peluang_dict.get(k, 0.0):.1f}%</td></tr>"
        for k in URUTAN_KELAS
    )
    baris_ind = "".join(
        f"<tr><td>{html.escape(r['Indikator'])}</td><td>{html.escape(str(r['Nilai Input']))}</td>"
        f"<td>{html.escape(str(r['Rata-rata Stabil']))}</td><td>{html.escape(r['Status'])}</td></tr>"
        for _, r in df_indikator.iterrows()
    )
    list_aksi = "".join(f"<li>{html.escape(a)}</li>" for a in info["aksi"])
    isi = f"""
    <p><span class="badge" style="background:{warna};">Kategori Risiko: {html.escape(label_hasil)} ({peluang_dict.get(label_hasil, 0.0):.1f}%)</span></p>
    <p>{html.escape(info['ringkasan'])}</p>
    <h2>1. Distribusi Probabilitas</h2>
    <table><thead><tr><th>Kategori Risiko</th><th>Probabilitas</th></tr></thead><tbody>{baris_prob}</tbody></table>
    <h2>2. Indikator Utama vs Rata-rata Profil Stabil</h2>
    <table><thead><tr><th>Indikator</th><th>Nilai Input</th><th>Rata-rata Stabil</th><th>Status</th></tr></thead><tbody>{baris_ind}</tbody></table>
    <h2>3. Profil Akademik &amp; Sosial</h2>
    <table>
      <tbody>
        <tr><th>Rumpun Studi</th><td>{html.escape(str(profil['jenjang_dan_rumpun_studi']))}</td><th>Status PT</th><td>{html.escape(str(profil['status_perguruan_tinggi']))}</td></tr>
        <tr><th>Semester / SKS / IPK</th><td>Sem {profil['semester_studi']} | {profil['beban_sks_semester_ini']} SKS | IPK {profil['indeks_prestasi_kumulatif_ipk']:.2f}</td><th>Tempat Tinggal</th><td>{html.escape(str(profil['kondisi_tempat_tinggal']))}</td></tr>
        <tr><th>Golongan UKT</th><td>{html.escape(str(profil['golongan_ukt']))}</td><th>Akses Konseling</th><td>{html.escape(str(profil['akses_layanan_konseling']))}</td></tr>
      </tbody>
    </table>
    <h2>4. Rekomendasi Tindakan</h2>
    <ul>{list_aksi}</ul>
    """
    return _bungkus_html("Laporan Hasil Skrining Kesehatan Mental Mahasiswa", isi)


def buat_laporan_batch_html(df_hasil, df_rekap):
    baris_rekap = "".join(
        f"<tr><td>{html.escape(r['Kategori Risiko'])}</td><td>{r['Jumlah']}</td><td>{r['Persentase (%)']:.1f}%</td></tr>"
        for _, r in df_rekap.iterrows()
    )
    kol_tampil = [
        c for c in [
            "prediksi_risiko",
            "keyakinan_persen",
            "jenjang_dan_rumpun_studi",
            "semester_studi",
            "durasi_tidur_harian_jam",
            "skor_kecemasan_akademik",
            "frekuensi_keluhan_somatik_mingguan",
        ]
        if c in df_hasil.columns
    ]
    df_kritis = df_hasil[df_hasil["prediksi_risiko"] == "Berat / Kritis"].head(25)[kol_tampil]
    df_top = df_hasil.head(50)[kol_tampil]

    def _to_html_table(frame):
        if frame.empty:
            return "<p>Tidak ada data pada kelompok ini.</p>"
        hdr = "".join(f"<th>{html.escape(c)}</th>" for c in frame.columns)
        rows = "".join(
            "<tr>" + "".join(f"<td>{html.escape(str(v))}</td>" for v in r) + "</tr>"
            for r in frame.itertuples(index=False)
        )
        return f"<table><thead><tr>{hdr}</tr></thead><tbody>{rows}</tbody></table>"

    isi = f"""
    <p>Total data diproses: <b>{len(df_hasil):,} mahasiswa</b>.</p>
    <h2>1. Rekap Distribusi Kategori Risiko</h2>
    <table><thead><tr><th>Kategori Risiko</th><th>Jumlah</th><th>Persentase (%)</th></tr></thead><tbody>{baris_rekap}</tbody></table>
    <h2>2. Daftar Prioritas Tindak Lanjut (Kategori Berat / Kritis, Maks. 25 Baris)</h2>
    {_to_html_table(df_kritis)}
    <h2>3. Ringkasan Hasil Keseluruhan (Maks. 50 Baris Pertama)</h2>
    {_to_html_table(df_top)}
    """
    return _bungkus_html("Laporan Rekap Skrining Batch Kesehatan Mental Mahasiswa", isi)


# =============================================================================
# STATE & SIDEBAR
# =============================================================================
if "form_data" not in st.session_state:
    st.session_state.form_data = PRESETS["sedang"].copy()
if "pakai_dummy_100" not in st.session_state:
    st.session_state.pakai_dummy_100 = False


def terapkan_preset(kunci):
    st.session_state.form_data = PRESETS[kunci].copy()


paket_model = muat_model()
kol_wajib = paket_model.get("kolom_masuk", list(PRESETS["stabil"].keys()))
ref_minimal = hitung_referensi_kelas(paket_model)

with st.sidebar:
    st.markdown("### 🧠 Kelompok 5 - ML")
    st.caption("S1 Informatika, Universitas Ma'soem")
    st.divider()
    st.markdown(f"**Model Aktif:** `{paket_model['nama_model']}`")
    st.caption("Kernel RBF | C=10.0 | gamma=0.03")
    st.markdown(
        """
        - Skor CV (5-Fold): `91,5%`
        - Akurasi Uji: `92,1%`
        - F1 Macro Uji: `91,1%`
        - Recall Kritis: `93,7%`
        - ROC AUC: `0,991`
        """
    )
    with st.expander("Daftar 17 Fitur Input"):
        st.markdown("\n".join(f"- `{k}`" for k in kol_wajib))
    st.divider()
    st.caption("Hasbi As Shiddiq, Rizky Septian, Irham Muhamad Syam, Rachman Fauzy.")
    st.caption("Catatan: Alat skrining awal (non-diagnosis medis).")

# =============================================================================
# HEADER UTAMA & TAB
# =============================================================================
st.markdown(
    """
    <div class="app-banner">
        <h2>Sistem Deteksi Dini Risiko Kesehatan Mental Mahasiswa</h2>
        <p>SVM (Tuned) | Akurasi 92,1% | Recall Kritis 93,7% | Input Manual &amp; Batch CSV</p>
    </div>
    """,
    unsafe_allow_html=True,
)

tab_manual, tab_csv, tab_model = st.tabs(
    ["📝 Input Manual", "📂 Input File CSV", "📊 Performa & Optimasi Model"]
)

# =============================================================================
# TAB 1: INPUT MANUAL (1 DATA)
# =============================================================================
with tab_manual:
    p1, p2, p3 = st.columns(3)
    p1.button("Contoh: Profil Stabil", width="stretch", on_click=terapkan_preset, args=("stabil",))
    p2.button("Contoh: Profil Sedang", width="stretch", on_click=terapkan_preset, args=("sedang",))
    p3.button("Contoh: Risiko Tinggi", width="stretch", on_click=terapkan_preset, args=("kritis",))

    fd = st.session_state.form_data

    with st.form("form_manual"):
        col_l, col_r = st.columns(2, gap="large")
        with col_l:
            st.markdown('<div class="section-label">1. Data Akademik & Finansial</div>', unsafe_allow_html=True)
            rumpun = st.selectbox("Rumpun Studi", OPSI_RUMPUN, index=OPSI_RUMPUN.index(fd["jenjang_dan_rumpun_studi"]))
            status_pt = st.selectbox("Status Perguruan Tinggi", OPSI_STATUS_PT, index=OPSI_STATUS_PT.index(fd["status_perguruan_tinggi"]))
            a1, a2, a3 = st.columns(3)
            semester = a1.number_input("Semester", 1, 14, int(fd["semester_studi"]))
            ipk = a2.number_input("IPK", 0.0, 4.0, float(fd["indeks_prestasi_kumulatif_ipk"]), step=0.05)
            sks = a3.number_input("SKS", 6, 24, int(fd["beban_sks_semester_ini"]))
            ukt = st.selectbox("Golongan UKT", OPSI_UKT, index=OPSI_UKT.index(fd["golongan_ukt"]))
            tempat = st.selectbox("Tempat Tinggal", OPSI_TEMPAT_TINGGAL, index=OPSI_TEMPAT_TINGGAL.index(fd["kondisi_tempat_tinggal"]))
            pengeluaran = st.number_input("Pengeluaran Bulanan (Rp)", 500000, 15000000, int(fd["pengeluaran_bulanan_total_idr"]), step=250000)
            pekerjaan = st.selectbox("Pekerjaan Sampingan", OPSI_PEKERJAAN, index=OPSI_PEKERJAAN.index(fd["aktivitas_pekerjaan_sampingan"]))
            konseling = st.selectbox("Akses Konseling", OPSI_KONSELING, index=OPSI_KONSELING.index(fd["akses_layanan_konseling"]))

        with col_r:
            st.markdown('<div class="section-label">2. Gaya Hidup & Indikator Psikososial</div>', unsafe_allow_html=True)
            tidur = st.slider("Durasi Tidur (Jam/Hari)", 2.0, 12.0, float(fd["durasi_tidur_harian_jam"]), 0.1)
            layar = st.slider("Durasi Layar (Jam/Hari)", 1.0, 18.0, float(fd["durasi_layar_harian_jam"]), 0.5)
            somatik = st.slider("Keluhan Somatik (Hari/Minggu)", 0, 7, int(fd["frekuensi_keluhan_somatik_mingguan"]))
            kecemasan_akd = st.slider("Kecemasan Akademik (1-5)", 1, 5, int(fd["skor_kecemasan_akademik"]))
            tek_finansial = st.slider("Tekanan Finansial (1-5)", 1, 5, int(fd["skor_tekanan_finansial"]))
            tek_karir = st.slider("Tekanan Masa Depan & Karir (1-5)", 1, 5, int(fd["skor_tekanan_masa_depan_karir"]))
            kesepian = st.slider("Kesepian & Isolasi Sosial (1-5)", 1, 5, int(fd["skor_kesepian_dan_isolasi_sosial"]))

        submit_manual = st.form_submit_button("Prediksi Risiko", type="primary", width="stretch")

    profil_input = {
        "jenjang_dan_rumpun_studi": rumpun,
        "status_perguruan_tinggi": status_pt,
        "semester_studi": int(semester),
        "golongan_ukt": ukt,
        "indeks_prestasi_kumulatif_ipk": float(ipk),
        "beban_sks_semester_ini": int(sks),
        "durasi_layar_harian_jam": float(layar),
        "durasi_tidur_harian_jam": float(tidur),
        "kondisi_tempat_tinggal": tempat,
        "pengeluaran_bulanan_total_idr": int(pengeluaran),
        "aktivitas_pekerjaan_sampingan": pekerjaan,
        "skor_tekanan_finansial": int(tek_finansial),
        "skor_kecemasan_akademik": int(kecemasan_akd),
        "skor_tekanan_masa_depan_karir": int(tek_karir),
        "skor_kesepian_dan_isolasi_sosial": int(kesepian),
        "frekuensi_keluhan_somatik_mingguan": int(somatik),
        "akses_layanan_konseling": konseling,
    }
    if submit_manual:
        st.session_state.form_data = profil_input.copy()

    label_list, probs_arr, _ = prediksi_dataframe(paket_model, pd.DataFrame([profil_input]))
    label_hasil = label_list[0]
    peluang_dict = {
        paket_model["nama_kelas"][i]: round(float(probs_arr[0][i]) * 100, 1)
        for i in range(len(paket_model["nama_kelas"]))
    }
    info_rek = REKOMENDASI[label_hasil]
    skor_yakin = peluang_dict.get(label_hasil, 0.0)
    df_indikator = buat_tabel_indikator(profil_input, ref_minimal)

    st.divider()
    st.markdown(
        f"""
        <div class="result-card {info_rek['css']}">
            <h3>Kategori Risiko: {label_hasil} ({skor_yakin:.1f}%)</h3>
            <p>{info_rek['ringkasan']}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    r_col1, r_col2 = st.columns(2, gap="large")
    with r_col1:
        st.markdown('<div class="section-label">Tabel Probabilitas 4 Kelas</div>', unsafe_allow_html=True)
        df_prob = pd.DataFrame(
            {
                "Kategori Risiko": URUTAN_KELAS,
                "Probabilitas (%)": [peluang_dict.get(k, 0.0) for k in URUTAN_KELAS],
            }
        )
        st.dataframe(
            df_prob,
            width="stretch",
            hide_index=True,
            column_config={
                "Probabilitas (%)": st.column_config.ProgressColumn(
                    "Probabilitas (%)", min_value=0.0, max_value=100.0, format="%.1f%%"
                )
            },
        )

        st.markdown('<div class="section-label">Profil Intensitas Pemicu Risiko</div>', unsafe_allow_html=True)
        fig_prof = buat_grafik_profil_stres(profil_input)
        st.pyplot(fig_prof)
        plt.close(fig_prof)

    with r_col2:
        st.markdown('<div class="section-label">Indikator Utama vs Rata-rata Profil Stabil</div>', unsafe_allow_html=True)
        st.dataframe(
            df_indikator.style.map(_style_status, subset=["Status"]),
            width="stretch",
            hide_index=True,
        )

        st.markdown('<div class="section-label">Rekomendasi Tindakan</div>', unsafe_allow_html=True)
        for poin in info_rek["aksi"]:
            st.markdown(f"- {poin}")

    df_manual_export = pd.DataFrame([profil_input])
    df_manual_export.insert(0, "prediksi_risiko", label_hasil)
    df_manual_export.insert(1, "keyakinan_persen", skor_yakin)
    for k in URUTAN_KELAS:
        df_manual_export[f"peluang_{k.lower().replace(' / ', '_').replace(' ', '_')}_persen"] = peluang_dict.get(k, 0.0)

    laporan_manual_html = buat_laporan_manual_html(profil_input, label_hasil, peluang_dict, df_indikator)
    dl1, dl2 = st.columns(2)
    dl1.download_button(
        "Unduh Laporan (.html / Siap Cetak PDF)",
        data=laporan_manual_html.encode("utf-8"),
        file_name="laporan_skrining_individu.html",
        mime="text/html",
        width="stretch",
        type="primary",
    )
    dl2.download_button(
        "Unduh Data Hasil (.csv)",
        data=df_manual_export.to_csv(index=False).encode("utf-8"),
        file_name="hasil_skrining_individu.csv",
        mime="text/csv",
        width="stretch",
    )

# =============================================================================
# TAB 2: INPUT FILE CSV (PREDIKSI BATCH)
# =============================================================================
with tab_csv:
    top_l, top_m, top_r = st.columns([2.2, 1, 1], vertical_alignment="bottom")
    with top_l:
        file_csv = st.file_uploader("Unggah file CSV data mahasiswa (pemisah , atau ;)", type=["csv"])
    with top_m:
        df_contoh = pd.DataFrame([PRESETS["stabil"], PRESETS["sedang"], PRESETS["kritis"]])[kol_wajib]
        st.download_button(
            "Unduh Template CSV",
            data=df_contoh.to_csv(index=False).encode("utf-8"),
            file_name="template_input_mahasiswa.csv",
            mime="text/csv",
            width="stretch",
        )
    with top_r:
        ada_dummy = os.path.exists(DUMMY_100_PATH)
        if st.button(
            "Muat Contoh 100 Data" if not st.session_state.pakai_dummy_100 else "Tutup Contoh 100 Data",
            width="stretch",
            disabled=not ada_dummy,
        ):
            st.session_state.pakai_dummy_100 = not st.session_state.pakai_dummy_100

    df_upload = None
    sumber_batch = None
    if file_csv is not None:
        try:
            df_upload = baca_csv_fleksibel(file_csv)
            sumber_batch = f"File unggahan: {file_csv.name}"
        except Exception as e:
            st.error(f"Gagal membaca CSV: {e}")
    elif st.session_state.pakai_dummy_100 and os.path.exists(DUMMY_100_PATH):
        df_upload = pd.read_csv(DUMMY_100_PATH)
        sumber_batch = "Contoh uji bawaan: data_dummy_testing_100.csv"

    if df_upload is not None:
        if df_upload.empty:
            st.warning("File CSV kosong.")
        else:
            st.caption(f"Sumber aktif: `{sumber_batch}` ({len(df_upload):,} baris x {df_upload.shape[1]} kolom)")
            label_batch, prob_batch, peringatan_batch = prediksi_dataframe(paket_model, df_upload)
            for msg in peringatan_batch:
                st.warning(msg)

            df_hasil = df_upload.copy()
            df_hasil.insert(0, "prediksi_risiko", label_batch)
            df_hasil.insert(1, "keyakinan_persen", np.round(np.max(prob_batch, axis=1) * 100, 1))
            for idx_k, nm_k in enumerate(paket_model["nama_kelas"]):
                kol_p = f"peluang_{nm_k.lower().replace(' / ', '_').replace(' ', '_')}_persen"
                df_hasil[kol_p] = np.round(prob_batch[:, idx_k] * 100, 1)

            hitung_kelas = pd.Series(label_batch).value_counts()
            total_n = len(df_hasil)
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Total Data", f"{total_n:,}")
            m2.metric("Minimal / Ringan", int(hitung_kelas.get("Minimal", 0) + hitung_kelas.get("Ringan", 0)))
            m3.metric("Sedang", int(hitung_kelas.get("Sedang", 0)))
            m4.metric("Berat / Kritis", int(hitung_kelas.get("Berat / Kritis", 0)))

            df_rekap = pd.DataFrame(
                [
                    {
                        "Kategori Risiko": k,
                        "Jumlah": int(hitung_kelas.get(k, 0)),
                        "Persentase (%)": round(float(hitung_kelas.get(k, 0)) / total_n * 100, 1),
                    }
                    for k in URUTAN_KELAS
                ]
            )

            c_rekap, c_chart = st.columns([1, 1.3], gap="large")
            with c_rekap:
                st.markdown('<div class="section-label">Tabel Rekap Distribusi</div>', unsafe_allow_html=True)
                st.dataframe(
                    df_rekap,
                    width="stretch",
                    hide_index=True,
                    column_config={
                        "Persentase (%)": st.column_config.ProgressColumn(
                            "Persentase (%)", min_value=0.0, max_value=100.0, format="%.1f%%"
                        )
                    },
                )
            with c_chart:
                st.markdown('<div class="section-label">Grafik Distribusi Hasil</div>', unsafe_allow_html=True)
                fig, ax = plt.subplots(figsize=(5.5, 2.7))
                vals = df_rekap["Jumlah"].tolist()
                colors = [WARNA_KELAS[k] for k in df_rekap["Kategori Risiko"]]
                bars = ax.barh(df_rekap["Kategori Risiko"], vals, color=colors, height=0.55)
                ax.set_xlim(0, max(vals + [1]) * 1.18)
                ax.spines["top"].set_visible(False)
                ax.spines["right"].set_visible(False)
                ax.grid(axis="x", alpha=0.25)
                for bar, v in zip(bars, vals):
                    ax.text(v + max(vals + [1]) * 0.02, bar.get_y() + bar.get_height() / 2, str(v), va="center", fontsize=9)
                plt.tight_layout()
                st.pyplot(fig)
                plt.close(fig)

            st.divider()
            f_col1, f_col2 = st.columns([2, 1], vertical_alignment="center")
            f_col1.markdown('<div class="section-label">Tabel Hasil Prediksi</div>', unsafe_allow_html=True)
            filter_kat = f_col2.selectbox("Filter Kategori", ["Semua"] + URUTAN_KELAS, label_visibility="collapsed")
            df_tampil = df_hasil if filter_kat == "Semua" else df_hasil[df_hasil["prediksi_risiko"] == filter_kat]
            st.dataframe(
                df_tampil.style.map(_style_risiko, subset=["prediksi_risiko"]),
                width="stretch",
                hide_index=True,
            )

            laporan_batch_html = buat_laporan_batch_html(df_hasil, df_rekap)
            b_dl1, b_dl2 = st.columns(2)
            b_dl1.download_button(
                "Unduh Hasil Prediksi (.csv)",
                data=df_hasil.to_csv(index=False).encode("utf-8"),
                file_name="hasil_prediksi_batch.csv",
                mime="text/csv",
                width="stretch",
                type="primary",
            )
            b_dl2.download_button(
                "Unduh Laporan Rekap (.html / Siap Cetak PDF)",
                data=laporan_batch_html.encode("utf-8"),
                file_name="laporan_skrining_batch.html",
                mime="text/html",
                width="stretch",
            )

# =============================================================================
# TAB 3: PERFORMA & OPTIMASI MODEL (SELARAS POIN PRESENTASI UAS)
# =============================================================================
with tab_model:
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Skor CV (5-Fold)", "91,5%", "+2,1% setelah tuning")
    k2.metric("Akurasi Uji", "92,1%", "+2,1% vs baseline")
    k3.metric("Recall Kritis", "93,7%", "F1 Macro: 91,1%")
    k4.metric("ROC AUC (OvR)", "0,991", "Status: WAJAR (Gap 0,066)")

    st.divider()
    d1, d2 = st.columns([1.15, 1], gap="large")
    with d1:
        st.markdown('<div class="section-label">Dampak Optimasi Tuning (Skor CV Sebelum vs Sesudah)</div>', unsafe_allow_html=True)
        df_delta = pd.DataFrame(
            [
                ["SVM", 0.894, 0.915, "+0.021", "0.053 -> 0.066", "WAJAR -> WAJAR"],
                ["Random Forest", 0.881, 0.889, "+0.007", "0.099 -> 0.082", "WAJAR -> WAJAR"],
                ["Decision Tree", 0.820, 0.833, "+0.013", "0.166 -> 0.081", "OVERFITTING -> WAJAR"],
                ["Naive Bayes", 0.737, 0.780, "+0.043", "-0.005 -> -0.005", "WAJAR -> WAJAR"],
            ],
            columns=["Model", "CV Sebelum", "CV Sesudah", "Delta CV", "Gap Latih-Uji", "Status"],
        )
        st.dataframe(df_delta, width="stretch", hide_index=True)

    with d2:
        st.markdown('<div class="section-label">Grafik Kenaikan Skor CV (5-Fold)</div>', unsafe_allow_html=True)
        fig_cv, ax_cv = plt.subplots(figsize=(5.4, 2.75))
        pos = np.arange(len(df_delta))
        ax_cv.bar(pos - 0.18, df_delta["CV Sebelum"], width=0.36, label="Sebelum Tuning", color="#94a3b8")
        ax_cv.bar(pos + 0.18, df_delta["CV Sesudah"], width=0.36, label="Sesudah Tuning", color="#0f2744")
        for i, row in df_delta.iterrows():
            ax_cv.text(i + 0.18, row["CV Sesudah"] + 0.009, row["Delta CV"], ha="center", fontsize=8.5, fontweight="bold", color="#0d9488")
        ax_cv.set_xticks(pos)
        ax_cv.set_xticklabels(df_delta["Model"], fontsize=8.5)
        ax_cv.set_ylim(0.68, 0.97)
        ax_cv.set_ylabel("F1 Macro CV")
        ax_cv.spines["top"].set_visible(False)
        ax_cv.spines["right"].set_visible(False)
        ax_cv.grid(axis="y", alpha=0.25)
        ax_cv.legend(loc="lower right", fontsize=8)
        plt.tight_layout()
        st.pyplot(fig_cv)
        plt.close(fig_cv)

    st.divider()
    e1, e2 = st.columns([1.3, 1], gap="large")
    with e1:
        st.markdown('<div class="section-label">Komparasi Akhir 8 Varian Model (Seleksi Berbasis Skor CV)</div>', unsafe_allow_html=True)
        df_eval = pd.DataFrame(
            [
                ["★ SVM (Tuned)", 0.915, 0.921, 0.911, 0.937, 0.991, 0.066, "WAJAR"],
                ["SVM (Baseline)", 0.894, 0.900, 0.892, 0.969, 0.987, 0.053, "WAJAR"],
                ["Random Forest (Tuned)", 0.889, 0.923, 0.912, 0.923, 0.990, 0.082, "WAJAR"],
                ["Random Forest (Baseline)", 0.881, 0.913, 0.900, 0.878, 0.988, 0.099, "WAJAR"],
                ["Decision Tree (Tuned)", 0.833, 0.862, 0.839, 0.882, 0.944, 0.081, "WAJAR"],
                ["Decision Tree (Baseline)", 0.820, 0.863, 0.834, 0.840, 0.893, 0.166, "OVERFITTING"],
                ["Naive Bayes (Tuned)", 0.780, 0.815, 0.795, 0.794, 0.939, -0.005, "WAJAR"],
                ["Naive Bayes (Baseline)", 0.737, 0.790, 0.761, 0.774, 0.922, -0.005, "WAJAR"],
            ],
            columns=[
                "Model",
                "Skor CV",
                "Akurasi",
                "F1 Macro",
                "Recall Kritis",
                "ROC AUC",
                "Gap",
                "Diagnosis",
            ],
        )
        st.dataframe(df_eval, width="stretch", hide_index=True)

    with e2:
        st.markdown('<div class="section-label">Top 10 Faktor Pemicu Dominan</div>', unsafe_allow_html=True)
        df_fi = pd.DataFrame(
            [
                ("Keluhan Somatik", 24.35),
                ("Kecemasan Akademik", 16.18),
                ("Durasi Tidur", 6.83),
                ("Kesepian & Isolasi", 5.33),
                ("Tekanan Finansial", 4.89),
                ("Tekanan Karir", 4.42),
                ("Semester Studi", 4.33),
                ("IPK", 3.57),
                ("Durasi Layar", 3.41),
                ("Pengeluaran Bulanan", 3.26),
            ],
            columns=["Fitur", "Kontribusi (%)"],
        ).iloc[::-1]

        fig_fi, ax_fi = plt.subplots(figsize=(5.2, 3.6))
        colors_fi = ["#94a3b8"] * 7 + ["#0ea5e9", "#0284c7", "#0f2744"]
        bars_fi = ax_fi.barh(df_fi["Fitur"], df_fi["Kontribusi (%)"], color=colors_fi)
        ax_fi.set_xlim(0, 29)
        ax_fi.set_xlabel("Kontribusi (%)")
        ax_fi.spines["top"].set_visible(False)
        ax_fi.spines["right"].set_visible(False)
        for bar, val in zip(bars_fi, df_fi["Kontribusi (%)"]):
            ax_fi.text(val + 0.4, bar.get_y() + bar.get_height() / 2, f"{val:.1f}%", va="center", fontsize=8.5)
        plt.tight_layout()
        st.pyplot(fig_fi)
        plt.close(fig_fi)
