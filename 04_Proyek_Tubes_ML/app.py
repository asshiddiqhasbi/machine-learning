import os
import warnings
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

# =============================================================================
# KONFIGURASI HALAMAN
# =============================================================================
st.set_page_config(
    page_title="Deteksi Dini Kesehatan Mental Mahasiswa | Kelompok 5",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "Model", "model_kesehatan_mental_terbaik.joblib")
DATASET_PATH = os.path.join(
    BASE_DIR, "Dataset", "indonesia_kesehatan_mental_gen_z_akademik_enriched_2026_2.csv"
)

# Styling ringan dan bersih
st.markdown(
    """
    <style>
    .main-header {
        background: linear-gradient(135deg, #143054 0%, #1d5b6e 100%);
        padding: 1.5rem 2rem;
        border-radius: 12px;
        color: #ffffff;
        margin-bottom: 1.2rem;
    }
    .main-header h1 {
        margin: 0;
        font-size: 1.7rem;
        color: #ffffff;
    }
    .main-header p {
        margin: 0.4rem 0 0 0;
        color: #dcebf2;
        font-size: 0.96rem;
    }
    .risk-card {
        padding: 1.25rem 1.5rem;
        border-radius: 10px;
        border-left: 6px solid;
        margin-bottom: 1rem;
    }
    .risk-minimal { background-color: #ecfdf5; border-color: #10b981; color: #065f46; }
    .risk-ringan  { background-color: #eff6ff; border-color: #3b82f6; color: #1e40af; }
    .risk-sedang  { background-color: #fffbeb; border-color: #f59e0b; color: #92400e; }
    .risk-kritis  { background-color: #fef2f2; border-color: #ef4444; color: #991b1b; }
    .disclaimer-box {
        background-color: #f8fafc;
        border: 1px solid #cbd5e1;
        border-radius: 8px;
        padding: 0.9rem 1.1rem;
        font-size: 0.88rem;
        color: #334155;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# =============================================================================
# OPSI KATEGORI SESUAI DATASET RESMI
# =============================================================================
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
        "ikon": "🟢",
        "ringkasan": "Kondisi kesehatan mental terpantau relatif stabil dan resilien.",
        "aksi": [
            "Pertahankan durasi tidur ideal (7-8 jam/hari) dan keseimbangan waktu belajar.",
            "Lanjutkan kebiasaan positif serta dukungan sosial bersama teman dan keluarga.",
            "Lakukan evaluasi mandiri berkala terutama menjelang UTS, UAS, atau penyusunan skripsi.",
        ],
    },
    "Ringan": {
        "css": "risk-ringan",
        "ikon": "🔵",
        "ringkasan": "Terdeteksi indikasi stres ringan yang masih adaptif dan dapat dikelola mandiri.",
        "aksi": [
            "Atur ulang jadwal istirahat dan kurangi paparan layar (*screen time*) menjelang tidur.",
            "Terapkan teknik relaksasi ringan (*deep breathing*, olahraga rutin, atau *journaling*).",
            "Pecah beban tugas akademik menjadi target harian kecil agar tidak menumpuk.",
        ],
    },
    "Sedang": {
        "css": "risk-sedang",
        "ikon": "🟠",
        "ringkasan": "Terdeteksi risiko distres psikologis tingkat sedang yang memerlukan perhatian aktif.",
        "aksi": [
            "Mulai berdiskusi terbuka dengan dosen wali, teman terpercaya, atau layanan *peer counseling* kampus.",
            "Prioritaskan pemulihan pola tidur dan evaluasi ulang beban SKS atau aktivitas sampingan.",
            "Pertimbangkan menjadwalkan sesi konsultasi awal dengan layanan Bimbingan Konseling (BK) kampus.",
        ],
    },
    "Berat / Kritis": {
        "css": "risk-kritis",
        "ikon": "🔴",
        "ringkasan": "PERHATIAN: Terdeteksi risiko distres tingkat tinggi / kritis.",
        "aksi": [
            "Sangat disarankan segera menghubungi layanan Psikolog / Bimbingan Konseling (BK) kampus atau layanan telemedisin profesional.",
            "Jangan memendam beban sendirian; hubungi keluarga, dosen pembimbing akademik, atau orang terdekat.",
            "Jika mengalami keluhan fisik/somatik berulang, segera periksakan kondisi kesehatan ke klinik atau puskesmas terdekat.",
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


# =============================================================================
# LOAD MODEL & DATASET (CACHED + AUTO-FALLBACK CLOUD)
# =============================================================================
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


def _latih_fallback_svm():
    """Fallback otomatis jika file .joblib tidak kompatibel dengan versi sklearn server cloud."""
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
    scaler_angka = StandardScaler()
    X[kolom_angka] = scaler_angka.fit_transform(X[kolom_angka])

    X_latih, _, y_latih, _ = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42
    )
    model = SVC(C=2.0, probability=True, class_weight="balanced", random_state=42)
    model.fit(X_latih, y_latih)

    return {
        "nama_model": "SVM (Tuned)",
        "model": model,
        "scaler": scaler_angka,
        "label_encoder": pengkode,
        "kolom_fitur_final": list(X.columns),
        "kolom_angka": list(kolom_angka),
        "kolom_kategori": list(kolom_kategori),
        "nama_kelas": nama_kelas,
        "sumber_muat": "Fallback Re-train Cloud (SVM C=2.0)",
    }


@st.cache_resource
def muat_model():
    if os.path.exists(MODEL_PATH):
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                paket = joblib.load(MODEL_PATH)
            # Uji cepat inferensi 1 baris untuk memastikan kompatibilitas versi scikit-learn
            dummy = pd.DataFrame(
                [[0.0] * len(paket["kolom_fitur_final"])],
                columns=paket["kolom_fitur_final"],
            )
            _ = paket["model"].predict_proba(dummy)
            paket["sumber_muat"] = "Artefak .joblib"
            return paket
        except Exception:
            pass
    return _latih_fallback_svm()


@st.cache_data
def muat_dataset():
    if not os.path.exists(DATASET_PATH):
        return None
    return pd.read_csv(DATASET_PATH)


def prediksi_risiko(paket, profil_dict):
    df_baru = pd.DataFrame([profil_dict])
    df_enc = pd.get_dummies(
        df_baru,
        columns=[k for k in paket["kolom_kategori"] if k in df_baru.columns],
        dtype=int,
    )
    df_enc = df_enc.reindex(columns=paket["kolom_fitur_final"], fill_value=0)

    if paket["scaler"] is not None:
        kol_num = [k for k in paket["kolom_angka"] if k in df_enc.columns]
        df_enc[kol_num] = paket["scaler"].transform(df_enc[kol_num])

    pred_idx = paket["model"].predict(df_enc)[0]
    prob = paket["model"].predict_proba(df_enc)[0]
    label_hasil = paket["label_encoder"].inverse_transform([pred_idx])[0]
    peluang = {
        paket["nama_kelas"][i]: round(float(prob[i]) * 100, 1)
        for i in range(len(paket["nama_kelas"]))
    }
    return label_hasil, peluang


def deteksi_sinyal_personal(profil):
    sinyal = []
    if profil["frekuensi_keluhan_somatik_mingguan"] >= 4:
        sinyal.append(
            f"Keluhan somatik tinggi ({profil['frekuensi_keluhan_somatik_mingguan']} hari/minggu) - pemicu #1 model."
        )
    if profil["skor_kecemasan_akademik"] >= 4:
        sinyal.append(
            f"Kecemasan akademik tinggi (skor {profil['skor_kecemasan_akademik']}/5) - pemicu #2 model."
        )
    if profil["durasi_tidur_harian_jam"] < 5.5:
        sinyal.append(
            f"Defisit tidur harian ({profil['durasi_tidur_harian_jam']:.1f} jam/hari, ideal 7-8 jam) - pemicu #3 model."
        )
    if profil["skor_kesepian_dan_isolasi_sosial"] >= 4:
        sinyal.append(
            f"Tingkat kesepian / isolasi sosial tinggi (skor {profil['skor_kesepian_dan_isolasi_sosial']}/5)."
        )
    if profil["skor_tekanan_finansial"] >= 4:
        sinyal.append(
            f"Tekanan finansial tinggi (skor {profil['skor_tekanan_finansial']}/5)."
        )
    if profil["skor_tekanan_masa_depan_karir"] >= 4:
        sinyal.append(
            f"Tekanan masa depan karir tinggi (skor {profil['skor_tekanan_masa_depan_karir']}/5)."
        )
    if profil["durasi_layar_harian_jam"] >= 10.5:
        sinyal.append(
            f"Paparan layar (*screen time*) sangat tinggi ({profil['durasi_layar_harian_jam']:.1f} jam/hari)."
        )
    return sinyal


# Inisialisasi session state form
if "form_data" not in st.session_state:
    st.session_state.form_data = PRESETS["sedang"].copy()


def terapkan_preset(kunci):
    st.session_state.form_data = PRESETS[kunci].copy()


# =============================================================================
# SIDEBAR
# =============================================================================
paket_model = muat_model()
df_dataset = muat_dataset()

with st.sidebar:
    st.title("🧠 Kelompok 5 - ML")
    st.caption("S1 Informatika, Universitas Ma'soem\nTahun Akademik 2026/2027")
    st.divider()

    st.subheader("Informasi Model Aktif")
    st.success(f"Model: **{paket_model['nama_model']}**")
    st.markdown(
        """
        - **Akurasi Uji:** `91,8%`
        - **F1 Macro Uji:** `90,8%`
        - **Recall Berat / Kritis:** `95,1%`
        - **ROC AUC:** `0,990`
        - **Fitur Aktif:** `17 input` -> `45 fitur`
        """
    )
    st.divider()
    st.subheader("Anggota Kelompok 5")
    st.markdown(
        """
        1. **Hasbi As Shiddiq** (Ketua)
        2. **Rizky Septian**
        3. **Irham Muhamad Syam**
        4. **Rachman Fauzy**

        *Dosen Pengampu:*
        Titik Wihayanti, S.T., M.Kom.
        """
    )

# =============================================================================
# HEADER UTAMA
# =============================================================================
st.markdown(
    """
    <div class="main-header">
        <h1>Sistem Deteksi Dini Risiko Kesehatan Mental Mahasiswa</h1>
        <p>Purwarupa Aplikasi Web Berbasis Supervised Machine Learning (SVM Tuned) | Dataset 10.000 Mahasiswa Indonesia</p>
    </div>
    """,
    unsafe_allow_html=True,
)

tab1, tab2, tab3 = st.tabs(
    [
        "🩺 Skrining Mandiri (Demo Live)",
        "📊 Evaluasi & Performa Model",
        "🏛️ Wawasan Agregat Kampus (10k Data)",
    ]
)

# =============================================================================
# TAB 1: SKRINING MANDIRI (LIVE PREDICTION)
# =============================================================================
with tab1:
    st.subheader("Simulasi Cepat (Preset Demo Presentasi)")
    c_p1, c_p2, c_p3 = st.columns(3)
    with c_p1:
        st.button(
            "🟢 Isi Contoh: Profil Stabil",
            width="stretch",
            on_click=terapkan_preset,
            args=("stabil",),
        )
    with c_p2:
        st.button(
            "🟠 Isi Contoh: Profil Sedang",
            width="stretch",
            on_click=terapkan_preset,
            args=("sedang",),
        )
    with c_p3:
        st.button(
            "🔴 Isi Contoh: Profil Risiko Tinggi",
            width="stretch",
            on_click=terapkan_preset,
            args=("kritis",),
        )

    fd = st.session_state.form_data

    with st.form("form_skrining"):
        col_kiri, col_kanan = st.columns(2, gap="large")

        with col_kiri:
            st.markdown("#### 1. Profil Akademik & Institusi")
            rumpun = st.selectbox(
                "Jenjang & Rumpun Studi",
                OPSI_RUMPUN,
                index=OPSI_RUMPUN.index(fd["jenjang_dan_rumpun_studi"]),
            )
            status_pt = st.selectbox(
                "Status Perguruan Tinggi",
                OPSI_STATUS_PT,
                index=OPSI_STATUS_PT.index(fd["status_perguruan_tinggi"]),
            )
            c_a1, c_a2, c_a3 = st.columns(3)
            with c_a1:
                semester = st.number_input(
                    "Semester", min_value=1, max_value=14, value=int(fd["semester_studi"])
                )
            with c_a2:
                ipk = st.number_input(
                    "IPK (0.00 - 4.00)",
                    min_value=0.0,
                    max_value=4.0,
                    value=float(fd["indeks_prestasi_kumulatif_ipk"]),
                    step=0.05,
                )
            with c_a3:
                sks = st.number_input(
                    "Beban SKS", min_value=6, max_value=24, value=int(fd["beban_sks_semester_ini"])
                )

            st.markdown("#### 2. Kondisi Finansial & Dukungan Sosial")
            ukt = st.selectbox(
                "Golongan UKT / Beasiswa",
                OPSI_UKT,
                index=OPSI_UKT.index(fd["golongan_ukt"]),
            )
            tempat = st.selectbox(
                "Kondisi Tempat Tinggal",
                OPSI_TEMPAT_TINGGAL,
                index=OPSI_TEMPAT_TINGGAL.index(fd["kondisi_tempat_tinggal"]),
            )
            pengeluaran = st.number_input(
                "Pengeluaran Bulanan Total (Rp)",
                min_value=500000,
                max_value=15000000,
                value=int(fd["pengeluaran_bulanan_total_idr"]),
                step=250000,
            )
            pekerjaan = st.selectbox(
                "Aktivitas Pekerjaan Sampingan",
                OPSI_PEKERJAAN,
                index=OPSI_PEKERJAAN.index(fd["aktivitas_pekerjaan_sampingan"]),
            )
            konseling = st.selectbox(
                "Riwayat Akses Layanan Konseling",
                OPSI_KONSELING,
                index=OPSI_KONSELING.index(fd["akses_layanan_konseling"]),
            )

        with col_kanan:
            st.markdown("#### 3. Gaya Hidup & Indikator Psikososial")
            tidur = st.slider(
                "Durasi Tidur Harian (Jam/Hari)",
                min_value=2.0,
                max_value=12.0,
                value=float(fd["durasi_tidur_harian_jam"]),
                step=0.1,
            )
            layar = st.slider(
                "Durasi Layar / Screen Time (Jam/Hari)",
                min_value=1.0,
                max_value=18.0,
                value=float(fd["durasi_layar_harian_jam"]),
                step=0.5,
            )
            somatik = st.slider(
                "Frekuensi Keluhan Somatik (Hari/Minggu) - misal pusing, susah tidur, maag",
                min_value=0,
                max_value=7,
                value=int(fd["frekuensi_keluhan_somatik_mingguan"]),
            )
            st.caption("Skala Likert (1 = Sangat Rendah, 5 = Sangat Tinggi):")
            kecemasan_akd = st.slider(
                "Skor Kecemasan Akademik (1-5)",
                1,
                5,
                int(fd["skor_kecemasan_akademik"]),
            )
            tek_finansial = st.slider(
                "Skor Tekanan Finansial (1-5)",
                1,
                5,
                int(fd["skor_tekanan_finansial"]),
            )
            tek_karir = st.slider(
                "Skor Tekanan Masa Depan & Karir (1-5)",
                1,
                5,
                int(fd["skor_tekanan_masa_depan_karir"]),
            )
            kesepian = st.slider(
                "Skor Kesepian & Isolasi Sosial (1-5)",
                1,
                5,
                int(fd["skor_kesepian_dan_isolasi_sosial"]),
            )

        submit = st.form_submit_button(
            "🔍 Analisis Tingkat Risiko Sekarang", type="primary", width="stretch"
        )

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

    if submit:
        st.session_state.form_data = profil_input.copy()

    # Tampilkan hasil prediksi (otomatis terhitung saat pertama buka & setiap submit)
    label_hasil, peluang_dict = prediksi_risiko(paket_model, profil_input)
    info_rek = REKOMENDASI[label_hasil]
    skor_yakin = peluang_dict.get(label_hasil, 0.0)

    st.divider()
    st.subheader("Hasil Skrining Model SVM (Tuned)")

    res_col1, res_col2 = st.columns([1.2, 1], gap="large")
    with res_col1:
        st.markdown(
            f"""
            <div class="risk-card {info_rek['css']}">
                <h3 style="margin:0;">{info_rek['ikon']} Kategori Risiko: {label_hasil}</h3>
                <p style="margin:0.4rem 0 0 0; font-size:1rem;">
                    <b>Tingkat Keyakinan Model:</b> {skor_yakin:.1f}%<br>
                    {info_rek['ringkasan']}
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("#### Rekomendasi Tindakan Terarah")
        for poin in info_rek["aksi"]:
            st.markdown(f"- {poin}")

        sinyal_list = deteksi_sinyal_personal(profil_input)
        st.markdown("#### Sorotan Sinyal Pemicu dari Profil Input")
        if sinyal_list:
            for s in sinyal_list:
                st.warning(s)
        else:
            st.info("Tidak ada indikator ekstrem di zona waspada pada profil input saat ini.")

    with res_col2:
        st.markdown("#### Distribusi Probabilitas 4 Kelas (%)")
        urutan_kelas = ["Minimal", "Ringan", "Sedang", "Berat / Kritis"]
        nilai_prob = [peluang_dict.get(k, 0.0) for k in urutan_kelas]
        warna_bar = ["#10b981", "#3b82f6", "#f59e0b", "#ef4444"]

        fig, ax = plt.subplots(figsize=(5.5, 3.4))
        bars = ax.barh(urutan_kelas, nilai_prob, color=warna_bar, height=0.55)
        ax.set_xlim(0, 112)
        ax.set_xlabel("Probabilitas (%)")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        for bar, val in zip(bars, nilai_prob):
            ax.text(
                val + 1.8,
                bar.get_y() + bar.get_height() / 2,
                f"{val:.1f}%",
                va="center",
                fontweight="bold",
                fontsize=10,
            )
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

        st.markdown(
            """
            <div class="disclaimer-box">
                <b>Catatan Etis (Non-Diagnosis):</b> Sistem ini merupakan alat penyaringan awal
                (<i>early warning / self-screening</i>) berbasis pola statistik data survei,
                <b>bukan pengganti diagnosis medis</b> dari psikolog atau psikiater profesional.
            </div>
            """,
            unsafe_allow_html=True,
        )


# =============================================================================
# TAB 2: RINGKASAN EVALUASI & PERFORMA MODEL
# =============================================================================
with tab2:
    st.subheader("Performa Model Terbaik: SVM (Tuned, C=2.0)")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Akurasi Uji", "91,8%", "+1,8% vs Baseline")
    m2.metric("F1 Macro Uji", "90,8%", "+1,6% vs Baseline")
    m3.metric("Recall Berat / Kritis", "95,1%", "Prioritas Anti-FN")
    m4.metric("ROC AUC (OvR)", "0,990", "Status: WAJAR (Gap 0,062)")

    st.divider()
    col_e1, col_e2 = st.columns([1.25, 1], gap="large")

    with col_e1:
        st.markdown("#### Komparasi Akhir Seluruh 7 Varian Model (Tahap 10)")
        df_eval = pd.DataFrame(
            [
                ["SVM (Tuned)", 0.918, 0.908, 0.951, 0.990, 0.062, "WAJAR", 0.925],
                ["SVM (Baseline)", 0.900, 0.892, 0.969, 0.987, 0.053, "WAJAR", 0.922],
                ["Random Forest (Tuned)", 0.902, 0.891, 0.920, 0.986, 0.085, "WAJAR", 0.902],
                ["Random Forest (Baseline)", 0.913, 0.900, 0.878, 0.988, 0.099, "WAJAR", 0.891],
                ["Decision Tree (Tuned)", 0.863, 0.840, 0.875, 0.948, 0.078, "WAJAR", 0.854],
                ["Decision Tree (Baseline)", 0.863, 0.834, 0.840, 0.893, 0.166, "OVERFITTING", 0.836],
                ["Naive Bayes", 0.790, 0.761, 0.774, 0.922, -0.005, "WAJAR", 0.766],
            ],
            columns=[
                "Model",
                "Akurasi Uji",
                "F1 Macro Uji",
                "Recall Kritis",
                "ROC AUC",
                "Selisih Latih-Uji",
                "Diagnosis",
                "Skor Seleksi",
            ],
        )
        st.dataframe(df_eval, width="stretch", hide_index=True)

        st.markdown("#### 3 Keputusan Teknis Kunci dalam Pipeline")
        st.markdown(
            """
            1. **Pencegahan *Data Leakage*:** 11 kolom ID, teks bebas, dan turunan skor target (`indeks_beban_stres_kumulatif`, `skor_resiliensi_psikologis`, `penalaran_psikologis_cot`, dll.) dibuang sejak awal agar akurasi 91,8% murni berasal dari pola perilaku mahasiswa.
            2. **Kebijakan *Outlier* Berbasis Domain (`biarkan`):** Seluruh 6 kolom dengan *outlier* IQR (tidur 2,5 jam, beban 6 SKS skripsi, semester 13, IPK 1,8) dipertahankan karena valid di realita mahasiswa dan menjadi sinyal penting kelas kritis. Validasi `ATURAN_WAJAR` memastikan 0 nilai mustahil.
            3. **Penanganan *Imbalanced Data* (Rasio 0,18):** Menerapkan *Stratified Split* 80:20, `class_weight="balanced"`, dan optimasi `GridSearchCV` berbasis `f1_macro`.
            """
        )

    with col_e2:
        st.markdown("#### Top 10 Faktor Pemicu Dominan (*Feature Importance*)")
        df_fi = pd.DataFrame(
            [
                ("Keluhan Somatik Mingguan", 24.35),
                ("Kecemasan Akademik", 16.18),
                ("Durasi Tidur Harian", 6.83),
                ("Kesepian & Isolasi Sosial", 5.33),
                ("Tekanan Finansial", 4.89),
                ("Tekanan Masa Depan Karir", 4.42),
                ("Semester Studi", 4.33),
                ("IPK", 3.57),
                ("Durasi Layar Harian", 3.41),
                ("Pengeluaran Bulanan", 3.26),
            ],
            columns=["Fitur", "Kontribusi (%)"],
        ).iloc[::-1]

        fig_fi, ax_fi = plt.subplots(figsize=(5.6, 4.4))
        colors_fi = ["#94a3b8"] * 7 + ["#0ea5e9", "#0284c7", "#143054"]
        bars_fi = ax_fi.barh(df_fi["Fitur"], df_fi["Kontribusi (%)"], color=colors_fi)
        ax_fi.set_xlim(0, 29)
        ax_fi.set_xlabel("Bobot Kontribusi (%)")
        ax_fi.spines["top"].set_visible(False)
        ax_fi.spines["right"].set_visible(False)
        for bar, val in zip(bars_fi, df_fi["Kontribusi (%)"]):
            ax_fi.text(
                val + 0.4,
                bar.get_y() + bar.get_height() / 2,
                f"{val:.2f}%",
                va="center",
                fontsize=8.8,
            )
        plt.tight_layout()
        st.pyplot(fig_fi)
        plt.close(fig_fi)


# =============================================================================
# TAB 3: WAWASAN AGREGAT DATASET (LEVEL INSTITUSI)
# =============================================================================
with tab3:
    st.subheader("Dashboard Analitik Anonim (10.000 Mahasiswa Indonesia)")
    st.caption(
        "Simulasi manfaat level makro (*Privacy-Preserving Analytics*) untuk evaluasi Prodi, Fakultas, dan BK kampus tanpa membuka identitas pribadi mahasiswa."
    )

    if df_dataset is None:
        st.warning("File dataset CSV tidak ditemukan di folder Dataset/.")
    else:
        total_n = len(df_dataset)
        pct_kritis = (df_dataset["kategori_keparahan_depresi_kecemasan"] == "Berat / Kritis").mean() * 100
        pct_stigma = df_dataset["akses_layanan_konseling"].str.contains("Belum Pernah", na=False).mean() * 100
        rata_tidur_kritis = df_dataset.loc[
            df_dataset["kategori_keparahan_depresi_kecemasan"] == "Berat / Kritis",
            "durasi_tidur_harian_jam",
        ].mean()

        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Total Responden", f"{total_n:,}")
        k2.metric("Proporsi Berat / Kritis", f"{pct_kritis:.1f}%")
        k3.metric("Belum Pernah Konseling", f"{pct_stigma:.1f}%")
        k4.metric("Rata-rata Tidur (Kritis)", f"{rata_tidur_kritis:.2f} jam/hari")

        st.divider()
        dimensi = st.selectbox(
            "Lihat Proporsi Kelas Keparahan Berdasarkan:",
            [
                "jenjang_dan_rumpun_studi",
                "akses_layanan_konseling",
                "kondisi_tempat_tinggal",
                "aktivitas_pekerjaan_sampingan",
                "golongan_ukt",
            ],
            format_func=lambda x: x.replace("_", " ").title(),
        )

        ct = (
            pd.crosstab(
                df_dataset[dimensi],
                df_dataset["kategori_keparahan_depresi_kecemasan"],
                normalize="index",
            )
            * 100
        )
        urutan = [c for c in ["Minimal", "Ringan", "Sedang", "Berat / Kritis"] if c in ct.columns]
        ct = ct[urutan].sort_values(by="Berat / Kritis", ascending=True)

        fig_ag, ax_ag = plt.subplots(figsize=(9, 4.5))
        ct.plot(
            kind="barh",
            stacked=True,
            ax=ax_ag,
            color=["#10b981", "#3b82f6", "#f59e0b", "#ef4444"],
        )
        ax_ag.set_xlabel("Persentase Mahasiswa (%)")
        ax_ag.set_ylabel("")
        ax_ag.legend(title="Kategori Risiko", bbox_to_anchor=(1.02, 1), loc="upper left")
        ax_ag.spines["top"].set_visible(False)
        ax_ag.spines["right"].set_visible(False)
        plt.tight_layout()
        st.pyplot(fig_ag)
        plt.close(fig_ag)
