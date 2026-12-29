from datetime import datetime
import html
import io
import math
import os
import textwrap
import warnings

import joblib
import numpy as np
import pandas as pd
import streamlit as st

# =============================================================================
# KONFIGURASI HALAMAN (TANPA SIDEBAR BAWAAN STREAMLIT)
# =============================================================================
st.set_page_config(
    page_title="Deteksi Dini Kesehatan Mental Mahasiswa | Kelompok 5",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "Model", "model_kesehatan_mental_terbaik.joblib")
DATASET_PATH = os.path.join(
    BASE_DIR, "Dataset", "indonesia_kesehatan_mental_gen_z_akademik_enriched_2026_2.csv"
)
DUMMY_100_PATH = os.path.join(BASE_DIR, "Dataset", "data_dummy_testing_100.csv")


def clean_html(raw_html: str) -> str:
    """Meratakan indentasi HTML agar tidak terdeteksi sebagai blok kode oleh Markdown Streamlit."""
    return "\n".join(line.lstrip() for line in textwrap.dedent(raw_html).splitlines() if line.strip())


# =============================================================================
# SISTEM TEMA ANTI-AI-SLOP (WARM CLINICAL LIGHT & SOFT GRAPHITE DARK)
# =============================================================================
THEMES = {
    "light": {
        "name": "Clinical Bento",
        "bg": "#F4F6F5",
        "surface": "#FFFFFF",
        "surface_low": "#ECF0EE",
        "surface_high": "#E2E8E5",
        "border": "#D5DDD9",
        "text": "#182220",
        "text_muted": "#566360",
        "primary": "#14453D",
        "primary_soft": "#DCECE8",
        "on_primary": "#FFFFFF",
        "track": "#E3EAE7",
        "grid": "#CFD8D4",
        "minimal": "#236B4E",
        "minimal_bg": "#E9F5EF",
        "minimal_border": "#B7DEC9",
        "ringan": "#2E5B7A",
        "ringan_bg": "#EBF2F7",
        "ringan_border": "#BCD1E0",
        "sedang": "#9A5816",
        "sedang_bg": "#FAF2E6",
        "sedang_border": "#E5CBA8",
        "kritis": "#9E3636",
        "kritis_bg": "#F9EDED",
        "kritis_border": "#E2BABA",
    },
    "dark": {
        "name": "Soft Graphite",
        "bg": "#15181C",
        "surface": "#1D2126",
        "surface_low": "#242930",
        "surface_high": "#2D333B",
        "border": "#323942",
        "text": "#E2E6EB",
        "text_muted": "#959EA8",
        "primary": "#69A596",
        "primary_soft": "rgba(105, 165, 150, 0.15)",
        "on_primary": "#111816",
        "track": "#2B3139",
        "grid": "#353C46",
        "minimal": "#6BAE92",
        "minimal_bg": "rgba(107, 174, 146, 0.13)",
        "minimal_border": "rgba(107, 174, 146, 0.32)",
        "ringan": "#7AA1C2",
        "ringan_bg": "rgba(122, 161, 194, 0.13)",
        "ringan_border": "rgba(122, 161, 194, 0.32)",
        "sedang": "#CF9A60",
        "sedang_bg": "rgba(207, 154, 96, 0.13)",
        "sedang_border": "rgba(207, 154, 96, 0.32)",
        "kritis": "#CC6E6E",
        "kritis_bg": "rgba(204, 110, 110, 0.14)",
        "kritis_border": "rgba(204, 110, 110, 0.35)",
    },
}


def token_kelas(t: dict, label: str):
    mapping = {
        "Minimal": (t["minimal"], t["minimal_bg"], t["minimal_border"]),
        "Ringan": (t["ringan"], t["ringan_bg"], t["ringan_border"]),
        "Sedang": (t["sedang"], t["sedang_bg"], t["sedang_border"]),
        "Berat / Kritis": (t["kritis"], t["kritis_bg"], t["kritis_border"]),
    }
    return mapping.get(label, (t["primary"], t["primary_soft"], t["border"]))


def fmt_koma(val: float, desimal: int = 1) -> str:
    return f"{val:.{desimal}f}".replace(".", ",")


# =============================================================================
# KONSTANTA DOMAIN & PRESET DEMO
# =============================================================================
URUTAN_KELAS = ["Minimal", "Ringan", "Sedang", "Berat / Kritis"]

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
        "ringkasan": "Kondisi kesehatan mental terpantau stabil dan resilien.",
        "aksi": [
            "Pertahankan durasi tidur 7-8 jam/hari serta ritme belajar yang teratur.",
            "Jaga komunikasi dan dukungan sosial bersama keluarga maupun teman kampus.",
            "Lakukan evaluasi berkala menjelang periode UTS, UAS, atau tugas akhir.",
        ],
    },
    "Ringan": {
        "ringkasan": "Terdeteksi gejala stres ringan yang masih adaptif dan dapat dikelola mandiri.",
        "aksi": [
            "Batasi paparan layar malam hari untuk menjaga kualitas tidur minimal 7 jam.",
            "Jadwalkan jeda istirahat aktif, olahraga ringan, atau teknik relaksasi.",
            "Pecah beban tugas kuliah menjadi target harian kecil yang terukur.",
        ],
    },
    "Sedang": {
        "ringkasan": "Risiko distres tingkat sedang; memerlukan penyesuaian beban dan perhatian aktif.",
        "aksi": [
            "Diskusikan beban akademik dengan Dosen Wali atau layanan konseling sebaya.",
            "Evaluasi ulang keseimbangan antara beban SKS, jam tidur, dan kerja sampingan.",
            "Jadwalkan sesi konsultasi awal dengan Unit Bimbingan Konseling (BK) kampus.",
        ],
    },
    "Berat / Kritis": {
        "ringkasan": "Risiko distres tingkat tinggi / kritis; disarankan tindak lanjut segera.",
        "aksi": [
            "Segera jadwalkan sesi dengan Layanan Konseling Psikologis Kampus atau profesional.",
            "Koordinasikan beban studi dengan Dosen Wali serta libatkan keluarga terdekat.",
            "Kurangi paparan layar malam hari untuk memulihkan tidur dan pantau keluhan somatik.",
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
# MESIN ML & RESEP PREPROCESSING (.JOBLIB + FALLBACK CLOUD)
# =============================================================================
def _latih_fallback_svm():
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
    raw = file_obj.getvalue() if hasattr(file_obj, "getvalue") else file_obj.read()
    teks = raw.decode("utf-8-sig", errors="replace") if isinstance(raw, bytes) else str(raw)
    baris_pertama = teks.splitlines()[0] if teks.splitlines() else ""
    pemisah = ";" if baris_pertama.count(";") > baris_pertama.count(",") else ","
    return pd.read_csv(io.StringIO(teks), sep=pemisah)


def prediksi_dataframe(paket, df_input):
    df_kerja = df_input.copy()
    df_kerja.columns = [str(c).strip() for c in df_kerja.columns]
    peringatan = []

    kol_masuk = paket.get("kolom_masuk", [])
    kol_hilang = [k for k in kol_masuk if k not in df_kerja.columns]
    if kol_hilang:
        peringatan.append(
            f"{len(kol_hilang)} kolom tidak ada di CSV dan diisi nilai median/modus latih: "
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
    profil_df = paket.get("profil")
    default_min = {
        "frekuensi_keluhan_somatik_mingguan": 0.5,
        "skor_kecemasan_akademik": 1.9,
        "durasi_tidur_harian_jam": 6.8,
        "durasi_layar_harian_jam": 7.5,
        "skor_kesepian_dan_isolasi_sosial": 1.9,
        "skor_tekanan_finansial": 2.4,
        "skor_tekanan_masa_depan_karir": 2.3,
    }
    if profil_df is None or "kelas" not in profil_df.columns:
        return default_min
    sub = profil_df[profil_df["kelas"] == "Minimal"]
    if sub.empty:
        return default_min
    return {k: round(float(sub[k].mean()), 1) for k in default_min if k in sub.columns}


def buat_tabel_indikator(profil, ref_minimal):
    spek = [
        ("Keluhan Somatik", "frekuensi_keluhan_somatik_mingguan", "hr/mgg", lambda v: "Tinggi" if v >= 4 else ("Sedang" if v >= 2 else "Normal")),
        ("Kecemasan Akademik", "skor_kecemasan_akademik", "/ 5", lambda v: "Tinggi" if v >= 4 else ("Sedang" if v == 3 else "Normal")),
        ("Durasi Tidur", "durasi_tidur_harian_jam", "jam", lambda v: "Defisit" if v < 5.5 else ("Cukup" if v < 6.5 else "Ideal")),
        ("Durasi Layar", "durasi_layar_harian_jam", "jam", lambda v: "Berlebih" if v >= 10.5 else "Normal"),
        ("Kesepian & Isolasi", "skor_kesepian_dan_isolasi_sosial", "/ 5", lambda v: "Tinggi" if v >= 4 else ("Sedang" if v == 3 else "Normal")),
        ("Tekanan Finansial", "skor_tekanan_finansial", "/ 5", lambda v: "Tinggi" if v >= 4 else ("Sedang" if v == 3 else "Normal")),
        ("Tekanan Karir", "skor_tekanan_masa_depan_karir", "/ 5", lambda v: "Tinggi" if v >= 4 else ("Sedang" if v == 3 else "Normal")),
    ]
    baris = []
    for label, kol, satuan, fn_status in spek:
        v = profil[kol]
        ref_v = ref_minimal.get(kol, 0.0)
        fmt_v = f"{fmt_koma(v, 1)} {satuan}" if isinstance(v, float) else f"{v} {satuan}"
        fmt_r = f"{fmt_koma(float(ref_v), 1)} {satuan}"
        baris.append((label, fmt_v, fmt_r, fn_status(v)))
    return pd.DataFrame(baris, columns=["Indikator", "Nilai Input", "Rata-rata Stabil", "Status"])


# =============================================================================
# KOMPONEN VISUAL MURNI SVG (TAJAM, RINGAN, ADAPTIF LIGHT & DARK MODE)
# =============================================================================
def svg_radial_gauge(persen: float, warna: str, track: str, text_color: str) -> str:
    r = 40
    keliling = 2 * math.pi * r
    offset = keliling * (1.0 - max(0.0, min(persen, 100.0)) / 100.0)
    label_p = fmt_koma(persen, 1) + "%"
    return f"""
    <div style="position:relative;width:96px;height:96px;display:flex;align-items:center;justify-content:center;flex-shrink:0;">
      <svg viewBox="0 0 100 100" style="width:96px;height:96px;">
        <circle cx="50" cy="50" r="{r}" fill="none" stroke="{track}" stroke-width="9.5"/>
        <circle cx="50" cy="50" r="{r}" fill="none" stroke="{warna}" stroke-width="9.5"
          stroke-linecap="round" stroke-dasharray="{keliling:.1f}" stroke-dashoffset="{offset:.1f}"
          transform="rotate(-90 50 50)"/>
      </svg>
      <span style="position:absolute;font-family:'Spline Sans Mono',monospace;font-size:13px;font-weight:600;color:{text_color};">{label_p}</span>
    </div>
    """


def svg_radar_6axis(profil: dict, ref_min: dict, t: dict, warna_aktif: str) -> str:
    """Radar 6 sumbu poligon dinamis: Profil Saat Ini vs Rata-rata Profil Stabil."""
    cx, cy, max_r = 175.0, 128.0, 86.0
    # 6 sumbu ternormalisasi 0..1 (makin luar = makin berisiko)
    axes = [
        ("Kecemasan", (profil["skor_kecemasan_akademik"] - 1) / 4.0, (ref_min.get("skor_kecemasan_akademik", 1.9) - 1) / 4.0, f"{profil['skor_kecemasan_akademik']}/5"),
        ("Finansial", (profil["skor_tekanan_finansial"] - 1) / 4.0, (ref_min.get("skor_tekanan_finansial", 2.4) - 1) / 4.0, f"{profil['skor_tekanan_finansial']}/5"),
        ("Karir", (profil["skor_tekanan_masa_depan_karir"] - 1) / 4.0, (ref_min.get("skor_tekanan_masa_depan_karir", 2.3) - 1) / 4.0, f"{profil['skor_tekanan_masa_depan_karir']}/5"),
        ("Somatik", profil["frekuensi_keluhan_somatik_mingguan"] / 7.0, ref_min.get("frekuensi_keluhan_somatik_mingguan", 0.5) / 7.0, f"{profil['frekuensi_keluhan_somatik_mingguan']}/7"),
        ("Layar", min(max((profil["durasi_layar_harian_jam"] - 2.0) / 14.0, 0.05), 1.0), min(max((ref_min.get("durasi_layar_harian_jam", 7.5) - 2.0) / 14.0, 0.05), 1.0), f"{fmt_koma(profil['durasi_layar_harian_jam'],1)}j"),
        ("Defisit Tidur", min(max((8.5 - profil["durasi_tidur_harian_jam"]) / 5.5, 0.05), 1.0), min(max((8.5 - ref_min.get("durasi_tidur_harian_jam", 6.8)) / 5.5, 0.05), 1.0), f"{fmt_koma(profil['durasi_tidur_harian_jam'],1)}j"),
    ]

    def titik(idx, rasio, radius=max_r):
        sudut = -math.pi / 2 + idx * (2 * math.pi / 6)
        r = max(0.08, min(1.0, rasio)) * radius
        return cx + r * math.cos(sudut), cy + r * math.sin(sudut)

    rings = []
    for lv in (1.0, 0.66, 0.33):
        pts = " ".join(f"{titik(i, 1.0, max_r * lv)[0]:.1f},{titik(i, 1.0, max_r * lv)[1]:.1f}" for i in range(6))
        dash = "" if lv == 1.0 else 'stroke-dasharray="3 3"'
        rings.append(f'<polygon points="{pts}" fill="none" stroke="{t["grid"]}" stroke-width="1" {dash}/>')

    spokes = []
    for i in range(6):
        ex, ey = titik(i, 1.0, max_r)
        spokes.append(f'<line x1="{cx}" y1="{cy}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{t["grid"]}" stroke-width="1"/>')

    pts_ref = " ".join(f"{titik(i, axes[i][2])[0]:.1f},{titik(i, axes[i][2])[1]:.1f}" for i in range(6))
    pts_cur = " ".join(f"{titik(i, axes[i][1])[0]:.1f},{titik(i, axes[i][1])[1]:.1f}" for i in range(6))

    labels_svg = []
    anchors = ["middle", "start", "start", "middle", "end", "end"]
    offsets = [(0, -10), (8, 3), (8, 5), (0, 16), (-8, 5), (-8, 3)]
    for i, (nm, _, _, val_txt) in enumerate(axes):
        lx, ly = titik(i, 1.0, max_r)
        ox, oy = offsets[i]
        labels_svg.append(
            f'<text x="{lx + ox:.1f}" y="{ly + oy:.1f}" text-anchor="{anchors[i]}" '
            f'fill="{t["text_muted"]}" font-size="10.5" font-family="Plus Jakarta Sans, sans-serif">'
            f'{html.escape(nm)} ({html.escape(val_txt)})</text>'
        )

    dots_cur = "".join(
        f'<circle cx="{titik(i, axes[i][1])[0]:.1f}" cy="{titik(i, axes[i][1])[1]:.1f}" r="3" fill="{warna_aktif}"/>'
        for i in range(6)
    )

    return f"""
    <svg viewBox="0 0 350 256" style="width:100%;max-width:360px;display:block;margin:0 auto;">
      {''.join(rings)}
      {''.join(spokes)}
      <polygon points="{pts_ref}" fill="{t['minimal']}" fill-opacity="0.18" stroke="{t['minimal']}" stroke-width="1.8"/>
      <polygon points="{pts_cur}" fill="{warna_aktif}" fill-opacity="0.22" stroke="{warna_aktif}" stroke-width="2.3"/>
      {dots_cur}
      {''.join(labels_svg)}
    </svg>
    """


def svg_dual_bars(profil: dict, ref_min: dict, t: dict) -> str:
    """Bar perbandingan ganda: Saat Ini vs Rata-rata Profil Stabil."""
    items = [
        (
            f"Durasi Tidur ({fmt_koma(profil['durasi_tidur_harian_jam'],1)} vs {fmt_koma(ref_min.get('durasi_tidur_harian_jam',6.8),1)} jam)",
            profil["durasi_tidur_harian_jam"] / 12.0,
            ref_min.get("durasi_tidur_harian_jam", 6.8) / 12.0,
            t["kritis"] if profil["durasi_tidur_harian_jam"] < 5.5 else (t["sedang"] if profil["durasi_tidur_harian_jam"] < 6.5 else t["minimal"]),
        ),
        (
            f"Durasi Layar ({fmt_koma(profil['durasi_layar_harian_jam'],1)} vs {fmt_koma(ref_min.get('durasi_layar_harian_jam',7.5),1)} jam)",
            profil["durasi_layar_harian_jam"] / 18.0,
            ref_min.get("durasi_layar_harian_jam", 7.5) / 18.0,
            t["kritis"] if profil["durasi_layar_harian_jam"] >= 12.0 else (t["sedang"] if profil["durasi_layar_harian_jam"] >= 9.5 else t["minimal"]),
        ),
        (
            f"Keluhan Somatik ({profil['frekuensi_keluhan_somatik_mingguan']} vs {fmt_koma(ref_min.get('frekuensi_keluhan_somatik_mingguan',0.5),1)} hr/mgg)",
            profil["frekuensi_keluhan_somatik_mingguan"] / 7.0,
            ref_min.get("frekuensi_keluhan_somatik_mingguan", 0.5) / 7.0,
            t["kritis"] if profil["frekuensi_keluhan_somatik_mingguan"] >= 4 else (t["sedang"] if profil["frekuensi_keluhan_somatik_mingguan"] >= 2 else t["minimal"]),
        ),
        (
            f"Rata-rata Tekanan Psikososial ({fmt_koma((profil['skor_kecemasan_akademik']+profil['skor_tekanan_finansial']+profil['skor_tekanan_masa_depan_karir']+profil['skor_kesepian_dan_isolasi_sosial'])/4.0,1)} vs 2,1 / 5)",
            ((profil["skor_kecemasan_akademik"] + profil["skor_tekanan_finansial"] + profil["skor_tekanan_masa_depan_karir"] + profil["skor_kesepian_dan_isolasi_sosial"]) / 4.0) / 5.0,
            2.1 / 5.0,
            t["kritis"] if (profil["skor_kecemasan_akademik"] + profil["skor_tekanan_finansial"]) >= 8 else (t["sedang"] if profil["skor_kecemasan_akademik"] >= 3 else t["minimal"]),
        ),
    ]
    rows = []
    for lbl, cur_r, ref_r, col in items:
        cw = max(3.0, min(100.0, cur_r * 100.0))
        rw = max(3.0, min(100.0, ref_r * 100.0))
        rows.append(
            f"""
            <div style="margin-bottom:11px;">
              <div style="font-size:12px;color:{t['text']};margin-bottom:4px;font-weight:500;">{html.escape(lbl)}</div>
              <div style="position:relative;height:8px;border-radius:99px;background:{t['track']};overflow:hidden;">
                <div style="position:absolute;left:0;top:0;height:8px;width:{rw:.1f}%;background:{t['minimal']};opacity:0.35;border-radius:99px;"></div>
                <div style="position:absolute;left:0;top:0;height:8px;width:{cw:.1f}%;background:{col};border-radius:99px;"></div>
              </div>
            </div>
            """
        )
    return "".join(rows)


def svg_horizontal_bars(items, max_val: float, t: dict, suffix: str = "%") -> str:
    """Bar horizontal bersih untuk fitur pemicu maupun distribusi batch."""
    rows = []
    for label, val, color in items:
        pct = 0.0 if max_val <= 0 else min(100.0, float(val) / max_val * 100.0)
        val_str = fmt_koma(val, 1) + suffix if isinstance(val, float) else f"{val}{suffix}"
        rows.append(
            f"""
            <div style="display:grid;grid-template-columns:145px 1fr 56px;align-items:center;gap:10px;margin-bottom:8px;">
              <span style="font-size:12.5px;color:{t['text']};white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{html.escape(label)}</span>
              <div style="height:8px;border-radius:99px;background:{t['track']};overflow:hidden;">
                <div style="height:100%;width:{pct:.1f}%;background:{color};border-radius:99px;"></div>
              </div>
              <span style="font-family:'Spline Sans Mono',monospace;font-size:12px;color:{t['text_muted']};text-align:right;">{html.escape(val_str)}</span>
            </div>
            """
        )
    return "".join(rows)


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
  body {{ font-family: 'Segoe UI', Arial, sans-serif; color: #1c2422; margin: 32px; line-height: 1.5; }}
  h1 {{ font-size: 20px; color: #14453D; margin-bottom: 4px; }}
  h2 {{ font-size: 15px; color: #14453D; margin-top: 22px; border-bottom: 1px solid #d5ddd9; padding-bottom: 4px; }}
  .meta {{ font-size: 12px; color: #566360; margin-bottom: 18px; }}
  .badge {{ display: inline-block; padding: 6px 12px; border-radius: 6px; font-weight: 700; color: #fff; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 13px; }}
  th, td {{ border: 1px solid #d5ddd9; padding: 7px 10px; text-align: left; }}
  th {{ background: #f4f6f5; color: #182220; }}
  .note {{ margin-top: 20px; font-size: 12px; color: #475569; background: #f8faf9; padding: 10px; border: 1px solid #d5ddd9; }}
</style>
</head>
<body>
  <h1>{html.escape(judul)}</h1>
  <div class="meta">Model: SVM (Tuned, C=10,0, gamma=0,03) | Kelompok 5, S1 Informatika Universitas Ma'soem | Dicetak: {waktu}</div>
  {isi_html}
  <div class="note"><b>Catatan:</b> Alat skrining awal berbasis Machine Learning, bukan pengganti diagnosis medis profesional.</div>
</body>
</html>"""


def buat_laporan_manual_html(profil, label_hasil, peluang_dict, df_indikator):
    warna_map = {
        "Minimal": "#236B4E",
        "Ringan": "#2E5B7A",
        "Sedang": "#9A5816",
        "Berat / Kritis": "#9E3636",
    }
    warna = warna_map.get(label_hasil, "#14453D")
    info = REKOMENDASI[label_hasil]
    baris_prob = "".join(
        f"<tr><td>{html.escape(k)}</td><td>{fmt_koma(peluang_dict.get(k, 0.0), 1)}%</td></tr>"
        for k in URUTAN_KELAS
    )
    baris_ind = "".join(
        f"<tr><td>{html.escape(r['Indikator'])}</td><td>{html.escape(str(r['Nilai Input']))}</td>"
        f"<td>{html.escape(str(r['Rata-rata Stabil']))}</td><td>{html.escape(r['Status'])}</td></tr>"
        for _, r in df_indikator.iterrows()
    )
    list_aksi = "".join(f"<li>{html.escape(a)}</li>" for a in info["aksi"])
    isi = f"""
    <p><span class="badge" style="background:{warna};">Kategori Risiko: {html.escape(label_hasil)} ({fmt_koma(peluang_dict.get(label_hasil, 0.0), 1)}%)</span></p>
    <p>{html.escape(info['ringkasan'])}</p>
    <h2>1. Distribusi Probabilitas 4 Kelas</h2>
    <table><thead><tr><th>Kategori Risiko</th><th>Probabilitas</th></tr></thead><tbody>{baris_prob}</tbody></table>
    <h2>2. Indikator Utama vs Rata-rata Profil Stabil</h2>
    <table><thead><tr><th>Indikator</th><th>Nilai Input</th><th>Rata-rata Stabil</th><th>Status</th></tr></thead><tbody>{baris_ind}</tbody></table>
    <h2>3. Konteks Akademik &amp; Sosial</h2>
    <table>
      <tbody>
        <tr><th>Rumpun Studi</th><td>{html.escape(str(profil['jenjang_dan_rumpun_studi']))}</td><th>Status PT</th><td>{html.escape(str(profil['status_perguruan_tinggi']))}</td></tr>
        <tr><th>Semester / SKS / IPK</th><td>Sem {profil['semester_studi']} | {profil['beban_sks_semester_ini']} SKS | IPK {fmt_koma(profil['indeks_prestasi_kumulatif_ipk'], 2)}</td><th>Tempat Tinggal</th><td>{html.escape(str(profil['kondisi_tempat_tinggal']))}</td></tr>
        <tr><th>Golongan UKT</th><td>{html.escape(str(profil['golongan_ukt']))}</td><th>Akses Konseling</th><td>{html.escape(str(profil['akses_layanan_konseling']))}</td></tr>
      </tbody>
    </table>
    <h2>4. Rekomendasi Tindakan</h2>
    <ul>{list_aksi}</ul>
    """
    return _bungkus_html("Laporan Hasil Skrining Kesehatan Mental Mahasiswa", isi)


def buat_laporan_batch_html(df_hasil, df_rekap):
    baris_rekap = "".join(
        f"<tr><td>{html.escape(r['Kategori Risiko'])}</td><td>{r['Jumlah']}</td><td>{fmt_koma(r['Persentase (%)'], 1)}%</td></tr>"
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
    <h2>2. Daftar Prioritas Tindak Lanjut (Berat / Kritis, Maks. 25 Baris)</h2>
    {_to_html_table(df_kritis)}
    <h2>3. Ringkasan Hasil Keseluruhan (Maks. 50 Baris Pertama)</h2>
    {_to_html_table(df_top)}
    """
    return _bungkus_html("Laporan Rekap Skrining Batch Kesehatan Mental Mahasiswa", isi)


# =============================================================================
# SESSION STATE & INISIALISASI WIDGET KEYS
# =============================================================================
if "tema" not in st.session_state:
    st.session_state.tema = "light"
if "halaman" not in st.session_state:
    st.session_state.halaman = "manual"
if "preset_aktif" not in st.session_state:
    st.session_state.preset_aktif = "kritis"
if "pakai_dummy_100" not in st.session_state:
    st.session_state.pakai_dummy_100 = False


def muat_ke_state(profil_dict):
    for k, v in profil_dict.items():
        st.session_state[f"in_{k}"] = v


if "in_jenjang_dan_rumpun_studi" not in st.session_state:
    muat_ke_state(PRESETS["kritis"])


def pilih_preset(nama_preset: str):
    st.session_state.preset_aktif = nama_preset
    muat_ke_state(PRESETS[nama_preset])


def ganti_halaman(nama_hal: str):
    st.session_state.halaman = nama_hal


def toggle_tema():
    st.session_state.tema = "dark" if st.session_state.tema == "light" else "light"


paket_model = muat_model()
kol_wajib = paket_model.get("kolom_masuk", list(PRESETS["stabil"].keys()))
ref_minimal = hitung_referensi_kelas(paket_model)
T = THEMES[st.session_state.tema]

# =============================================================================
# INJEKSI CSS DINAMIS (MENYEMBUNYIKAN KROM STREAMLIT & MENERAPKAN TEMA)
# =============================================================================
st.markdown(
    clean_html(
        f"""
        <style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Spline+Sans+Mono:wght@500;600&display=swap');

    /* Sembunyikan bingkai bawaan Streamlit agar tidak terlihat seperti template */
    #MainMenu, footer, header[data-testid="stHeader"], div[data-testid="stDecoration"], section[data-testid="stSidebar"] {{
        display: none !important;
    }}

    .stApp {{
        background-color: {T['bg']} !important;
        color: {T['text']} !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
    }}

    .block-container {{
        max-width: 1380px !important;
        padding-top: 1.15rem !important;
        padding-bottom: 2.2rem !important;
        padding-left: 1.5rem !important;
        padding-right: 1.5rem !important;
    }}

    /* Kartu Bento (st.container(border=True)) */
    div[data-testid="stVerticalBlockBorderWrapper"] {{
        background-color: {T['surface']} !important;
        border: 1px solid {T['border']} !important;
        border-radius: 14px !important;
        padding: 1rem 1.15rem !important;
        box-shadow: none !important;
    }}

    /* Label widget */
    label[data-testid="stWidgetLabel"] p, .stMarkdown p, .stCaption {{
        color: {T['text_muted']} !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
    }}

    /* Input, Selectbox, NumberInput */
    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > div,
    div[data-testid="stNumberInputContainer"] {{
        background-color: {T['surface_low']} !important;
        border-color: {T['border']} !important;
        color: {T['text']} !important;
        border-radius: 8px !important;
    }}
    div[data-baseweb="select"] span,
    div[data-testid="stNumberInputContainer"] input {{
        color: {T['text']} !important;
        font-size: 0.88rem !important;
    }}
    div[data-testid="stNumberInputContainer"] button {{
        background-color: {T['surface_high']} !important;
        color: {T['text']} !important;
    }}

    /* Dropdown menu popover */
    ul[data-testid="stSelectboxVirtualDropdown"], div[role="listbox"] {{
        background-color: {T['surface']} !important;
        border: 1px solid {T['border']} !important;
    }}
    li[role="option"] {{
        color: {T['text']} !important;
    }}

    /* File Uploader */
    section[data-testid="stFileUploaderDropzone"] {{
        background-color: {T['surface_low']} !important;
        border: 1px dashed {T['border']} !important;
        border-radius: 10px !important;
    }}
    section[data-testid="stFileUploaderDropzone"] span,
    section[data-testid="stFileUploaderDropzone"] small {{
        color: {T['text_muted']} !important;
    }}

    /* Tombol Standar & Primary */
    .stButton > button, .stDownloadButton > button {{
        border-radius: 9px !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-weight: 600 !important;
        font-size: 0.84rem !important;
        padding: 0.45rem 0.9rem !important;
        transition: all 120ms ease-out !important;
        border: 1px solid {T['border']} !important;
        background-color: {T['surface_low']} !important;
        color: {T['text']} !important;
    }}
    .stButton > button:hover, .stDownloadButton > button:hover {{
        border-color: {T['primary']} !important;
        background-color: {T['surface_high']} !important;
    }}
    .stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] {{
        background-color: {T['primary']} !important;
        color: {T['on_primary']} !important;
        border: 1px solid {T['primary']} !important;
    }}
    .stButton > button[kind="primary"] p, .stDownloadButton > button[kind="primary"] p {{
        color: {T['on_primary']} !important;
    }}

    /* Slider */
    div[data-testid="stSliderTickBarMin"], div[data-testid="stSliderTickBarMax"] {{
        color: {T['text_muted']} !important;
    }}

    /* Tabel HTML Kustom */
    .bento-table {{
        width: 100%;
        border-collapse: collapse;
        font-size: 12.8px;
        border-radius: 10px;
        overflow: hidden;
        border: 1px solid {T['border']};
    }}
    .bento-table th {{
        background-color: {T['surface_low']};
        color: {T['text_muted']};
        font-weight: 600;
        text-align: left;
        padding: 8px 11px;
        border-bottom: 1px solid {T['border']};
    }}
    .bento-table td {{
        padding: 8px 11px;
        color: {T['text']};
        border-bottom: 1px solid {T['border']};
    }}
    .bento-table tr:last-child td {{
        border-bottom: none;
    }}
    .mono {{
        font-family: 'Spline Sans Mono', monospace !important;
        font-variant-numeric: tabular-nums;
    }}
    .editorial-title {{
        font-family: 'Playfair Display', Georgia, serif !important;
        letter-spacing: -0.015em;
    }}
    .card-header {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding-bottom: 9px;
        margin-bottom: 11px;
        border-bottom: 1px solid {T['border']};
    }}
    .card-title {{
        font-size: 14.5px;
        font-weight: 700;
        color: {T['text']};
        margin: 0;
    }}
    .card-badge {{
        font-size: 11.5px;
        color: {T['text_muted']};
        font-family: 'Spline Sans Mono', monospace;
    }}
        </style>
        """
    ),
    unsafe_allow_html=True,
)

# =============================================================================
# FLOATING TOP NAVIGATION BAR (BRAND + VIEW SWITCHER + LIGHT/DARK TOGGLE)
# =============================================================================
with st.container(border=True):
    nav_left, nav_right = st.columns([1.35, 1.15], vertical_alignment="center")
    with nav_left:
        st.markdown(
            clean_html(
                f"""
                <div style="display:flex;align-items:center;gap:13px;">
                  <div style="width:40px;height:40px;border-radius:10px;background:{T['primary']};display:flex;align-items:center;justify-content:center;flex-shrink:0;">
                    <svg width="21" height="21" viewBox="0 0 24 24" fill="none">
                      <path d="M12 3C7.03 3 3 7.03 3 12C3 16.97 7.03 21 12 21C16.97 21 21 16.97 21 12" stroke="{T['on_primary']}" stroke-width="2" stroke-linecap="round"/>
                      <path d="M7 13H10L11.5 9L13.5 16L15 12H18" stroke="{T['on_primary']}" stroke-opacity="0.82" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                    </svg>
                  </div>
                  <div>
                    <div class="editorial-title" style="font-size:20px;font-weight:700;color:{T['text']};line-height:1.2;">
                      Sistem Deteksi Dini Risiko Kesehatan Mental Mahasiswa
                    </div>
                    <div style="display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin-top:4px;">
                      <span style="font-size:12px;color:{T['text_muted']};font-weight:500;">
                        Kelompok 5 - S1 Informatika Universitas Ma'soem
                      </span>
                      <span style="color:{T['border']};">•</span>
                      <span class="mono" style="font-size:11.5px;color:{T['primary']};background:{T['primary_soft']};padding:2px 9px;border-radius:99px;font-weight:600;">
                        SVM (Tuned) | Akurasi 92,1% | Recall Kritis 93,7% | ROC AUC 0,991
                      </span>
                    </div>
                  </div>
                </div>
                """
            ),
            unsafe_allow_html=True,
        )

    with nav_right:
        b1, b2, b3, b4 = st.columns([1.05, 1.05, 1.35, 0.8], gap="small")
        b1.button(
            "Input Manual",
            type="primary" if st.session_state.halaman == "manual" else "secondary",
            width="stretch",
            on_click=ganti_halaman,
            args=("manual",),
        )
        b2.button(
            "Input File CSV",
            type="primary" if st.session_state.halaman == "csv" else "secondary",
            width="stretch",
            on_click=ganti_halaman,
            args=("csv",),
        )
        b3.button(
            "Performa & Optimasi",
            type="primary" if st.session_state.halaman == "model" else "secondary",
            width="stretch",
            on_click=ganti_halaman,
            args=("model",),
        )
        label_tema = "🌙 Gelap" if st.session_state.tema == "light" else "☀️ Terang"
        b4.button(label_tema, width="stretch", on_click=toggle_tema)


# =============================================================================
# HALAMAN 1: INPUT MANUAL (SPLIT-SCREEN 7:5 BENTO STUDIO - REAL-TIME REACTIVE)
# =============================================================================
if st.session_state.halaman == "manual":
    col_kiri, col_kanan = st.columns([1.22, 1.0], gap="medium")

    with col_kiri:
        # Bar Preset Simulasi Cepat
        with st.container(border=True):
            pr_l, pr1, pr2, pr3 = st.columns([1.35, 0.9, 0.9, 0.95], vertical_alignment="center", gap="small")
            pr_l.markdown(
                f"<div style='font-size:13px;font-weight:600;color:{T['text']};'>Simulasi Cepat Profil Mahasiswa</div>",
                unsafe_allow_html=True,
            )
            pr1.button(
                "Profil Stabil",
                type="primary" if st.session_state.preset_aktif == "stabil" else "secondary",
                width="stretch",
                on_click=pilih_preset,
                args=("stabil",),
            )
            pr2.button(
                "Profil Sedang",
                type="primary" if st.session_state.preset_aktif == "sedang" else "secondary",
                width="stretch",
                on_click=pilih_preset,
                args=("sedang",),
            )
            pr3.button(
                "Risiko Tinggi",
                type="primary" if st.session_state.preset_aktif == "kritis" else "secondary",
                width="stretch",
                on_click=pilih_preset,
                args=("kritis",),
            )

        # Bento 1: Konteks Akademik & Kondisi Finansial
        with st.container(border=True):
            st.markdown(
                clean_html(
                    """
                    <div class="card-header">
                      <span class="card-title">1. Konteks Akademik &amp; Kondisi Finansial</span>
                      <span class="card-badge">10 FITUR KONTEKSTUAL</span>
                    </div>
                    """
                ),
                unsafe_allow_html=True,
            )
            r1a, r1b = st.columns(2, gap="small")
            rumpun = r1a.selectbox("Rumpun Studi", OPSI_RUMPUN, key="in_jenjang_dan_rumpun_studi")
            status_pt = r1b.selectbox("Status Perguruan Tinggi", OPSI_STATUS_PT, key="in_status_perguruan_tinggi")

            r2a, r2b, r2c, r2d = st.columns([0.8, 0.85, 0.8, 1.35], gap="small")
            semester = r2a.number_input("Semester", 1, 14, key="in_semester_studi")
            ipk = r2b.number_input("IPK", 0.0, 4.0, step=0.05, key="in_indeks_prestasi_kumulatif_ipk")
            sks = r2c.number_input("Beban SKS", 6, 24, key="in_beban_sks_semester_ini")
            pengeluaran = r2d.number_input("Pengeluaran / Bln (Rp)", 500000, 15000000, step=250000, key="in_pengeluaran_bulanan_total_idr")

            r3a, r3b = st.columns(2, gap="small")
            ukt = r3a.selectbox("Golongan UKT", OPSI_UKT, key="in_golongan_ukt")
            tempat = r3b.selectbox("Tempat Tinggal", OPSI_TEMPAT_TINGGAL, key="in_kondisi_tempat_tinggal")

            r4a, r4b = st.columns(2, gap="small")
            pekerjaan = r4a.selectbox("Pekerjaan Sampingan", OPSI_PEKERJAAN, key="in_aktivitas_pekerjaan_sampingan")
            konseling = r4b.selectbox("Riwayat Akses Konseling", OPSI_KONSELING, key="in_akses_layanan_konseling")

        # Bento 2: Ritme Harian & Keluhan Somatik
        with st.container(border=True):
            st.markdown(
                clean_html(
                    """
                    <div class="card-header">
                      <span class="card-title">2. Ritme Harian &amp; Keluhan Somatik</span>
                      <span class="card-badge">3 INDIKATOR BIOMETRIK PERILAKU</span>
                    </div>
                    """
                ),
                unsafe_allow_html=True,
            )
            b_c1, b_c2, b_c3 = st.columns(3, gap="small")
            tidur = b_c1.slider("Durasi Tidur (Jam/Hari)", 2.0, 12.0, step=0.1, key="in_durasi_tidur_harian_jam")
            layar = b_c2.slider("Durasi Layar (Jam/Hari)", 1.0, 18.0, step=0.5, key="in_durasi_layar_harian_jam")
            somatik = b_c3.slider("Keluhan Somatik (Hr/Mgg)", 0, 7, key="in_frekuensi_keluhan_somatik_mingguan")

            # Kartu indikator biometrik ala Stitch Opsi 1
            st_tidur = ("Defisit", T["kritis"], T["kritis_bg"]) if tidur < 5.5 else (("Cukup", T["sedang"], T["sedang_bg"]) if tidur < 6.5 else ("Ideal", T["minimal"], T["minimal_bg"]))
            st_layar = ("Berlebih", T["sedang"], T["sedang_bg"]) if layar >= 10.5 else ("Normal", T["minimal"], T["minimal_bg"])
            st_som = ("Tinggi", T["kritis"], T["kritis_bg"]) if somatik >= 4 else (("Sedang", T["sedang"], T["sedang_bg"]) if somatik >= 2 else ("Normal", T["minimal"], T["minimal_bg"]))
            seg_som = "".join(
                f"<span style='flex:1;height:6px;border-radius:99px;background:{st_som[1] if i < somatik else T['track']};'></span>"
                for i in range(7)
            )
            st.markdown(
                clean_html(
                    f"""
                    <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:4px;">
                      <div style="background:{T['surface_low']};border:1px solid {T['border']};border-radius:10px;padding:10px 12px;">
                        <div style="display:flex;justify-content:space-between;align-items:center;">
                          <span style="font-size:11.5px;color:{T['text_muted']};">Tidur Harian</span>
                          <span style="font-size:11px;font-weight:600;color:{st_tidur[1]};background:{st_tidur[2]};padding:1px 8px;border-radius:99px;">{st_tidur[0]}</span>
                        </div>
                        <div class="mono" style="font-size:19px;font-weight:600;color:{T['text']};margin:4px 0;">{fmt_koma(tidur,1)} <span style="font-size:11.5px;font-weight:400;color:{T['text_muted']};">jam</span></div>
                        <div style="font-size:11px;color:{T['text_muted']};">Rata-rata stabil: {fmt_koma(ref_minimal.get('durasi_tidur_harian_jam',6.8),1)} jam</div>
                      </div>
                      <div style="background:{T['surface_low']};border:1px solid {T['border']};border-radius:10px;padding:10px 12px;">
                        <div style="display:flex;justify-content:space-between;align-items:center;">
                          <span style="font-size:11.5px;color:{T['text_muted']};">Paparan Layar</span>
                          <span style="font-size:11px;font-weight:600;color:{st_layar[1]};background:{st_layar[2]};padding:1px 8px;border-radius:99px;">{st_layar[0]}</span>
                        </div>
                        <div class="mono" style="font-size:19px;font-weight:600;color:{T['text']};margin:4px 0;">{fmt_koma(layar,1)} <span style="font-size:11.5px;font-weight:400;color:{T['text_muted']};">jam</span></div>
                        <div style="font-size:11px;color:{T['text_muted']};">Rata-rata stabil: {fmt_koma(ref_minimal.get('durasi_layar_harian_jam',7.5),1)} jam</div>
                      </div>
                      <div style="background:{T['surface_low']};border:1px solid {T['border']};border-radius:10px;padding:10px 12px;">
                        <div style="display:flex;justify-content:space-between;align-items:center;">
                          <span style="font-size:11.5px;color:{T['text_muted']};">Somatik Mingguan</span>
                          <span style="font-size:11px;font-weight:600;color:{st_som[1]};background:{st_som[2]};padding:1px 8px;border-radius:99px;">{st_som[0]}</span>
                        </div>
                        <div class="mono" style="font-size:19px;font-weight:600;color:{T['text']};margin:4px 0;">{somatik} <span style="font-size:11.5px;font-weight:400;color:{T['text_muted']};">hari/mgg</span></div>
                        <div style="display:flex;gap:3px;margin-top:5px;">{seg_som}</div>
                      </div>
                    </div>
                    """
                ),
                unsafe_allow_html=True,
            )

        # Bento 3: Tekanan Psikososial (Skala Likert 1-5)
        with st.container(border=True):
            st.markdown(
                clean_html(
                    """
                    <div class="card-header">
                      <span class="card-title">3. Tekanan Psikososial (Skala Likert 1-5)</span>
                      <span class="card-badge">4 DIMENSI PSIKOSOSIAL</span>
                    </div>
                    """
                ),
                unsafe_allow_html=True,
            )
            l1, l2 = st.columns(2, gap="medium")
            kecemasan_akd = l1.slider("Kecemasan Akademik (1-5)", 1, 5, key="in_skor_kecemasan_akademik")
            tek_finansial = l2.slider("Tekanan Finansial (1-5)", 1, 5, key="in_skor_tekanan_finansial")
            l3, l4 = st.columns(2, gap="medium")
            tek_karir = l3.slider("Tekanan Masa Depan & Karir (1-5)", 1, 5, key="in_skor_tekanan_masa_depan_karir")
            kesepian = l4.slider("Kesepian & Isolasi Sosial (1-5)", 1, 5, key="in_skor_kesepian_dan_isolasi_sosial")

    # Susun profil input & jalankan prediksi real-time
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

    label_list, probs_arr, _ = prediksi_dataframe(paket_model, pd.DataFrame([profil_input]))
    label_hasil = label_list[0]
    peluang_dict = {
        paket_model["nama_kelas"][i]: round(float(probs_arr[0][i]) * 100, 1)
        for i in range(len(paket_model["nama_kelas"]))
    }
    skor_yakin = peluang_dict.get(label_hasil, 0.0)
    info_rek = REKOMENDASI[label_hasil]
    w_utama, w_bg, w_border = token_kelas(T, label_hasil)
    df_indikator = buat_tabel_indikator(profil_input, ref_minimal)

    # KOLOM KANAN: ASYMMETRIC BENTO DIAGNOSTIC STUDIO (GABUNGAN OPSI 1 & OPSI 2)
    with col_kanan:
        # Bento Diagnostik 1: Verdict + Radial Arc Gauge + 4 Kartu Probabilitas
        with st.container(border=True):
            kartu_prob = []
            for kls in URUTAN_KELAS:
                p_val = peluang_dict.get(kls, 0.0)
                wk, wbg, wbd = token_kelas(T, kls)
                aktif = kls == label_hasil
                bg_box = wbg if aktif else T["surface_low"]
                bd_box = f"1.5px solid {wk}" if aktif else f"1px solid {T['border']}"
                kartu_prob.append(
                    f"""
                    <div style="background:{bg_box};border:{bd_box};border-radius:9px;padding:8px 10px;">
                      <div style="font-size:11.5px;color:{wk if aktif else T['text_muted']};font-weight:{'700' if aktif else '500'};">{html.escape(kls)}</div>
                      <div class="mono" style="font-size:14px;font-weight:600;color:{wk};margin:3px 0 5px 0;">{fmt_koma(p_val,1)}%</div>
                      <div style="height:4px;border-radius:99px;background:{T['track']};overflow:hidden;">
                        <div style="height:100%;width:{max(2.0, p_val):.1f}%;background:{wk};border-radius:99px;"></div>
                      </div>
                    </div>
                    """
                )

            gauge_html = svg_radial_gauge(skor_yakin, w_utama, T["track"], w_utama)
            st.markdown(
                clean_html(
                    f"""
                    <div style="display:flex;align-items:center;justify-content:space-between;gap:14px;background:{w_bg};border:1px solid {w_border};border-radius:11px;padding:13px 16px;">
                      <div>
                        <div class="mono" style="font-size:11px;color:{w_utama};font-weight:600;text-transform:uppercase;letter-spacing:0.04em;">Output Diagnostik SVM Langsung</div>
                        <div class="editorial-title" style="font-size:22px;font-weight:700;color:{w_utama};margin:2px 0;">Kategori Risiko: {html.escape(label_hasil)}</div>
                        <div style="font-size:12.5px;color:{T['text']};">{html.escape(info_rek['ringkasan'])}</div>
                      </div>
                      {gauge_html}
                    </div>
                    <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:11px;">
                      {''.join(kartu_prob)}
                    </div>
                    """
                ),
                unsafe_allow_html=True,
            )

        # Bento Diagnostik 2: 6-Axis Radar Chart (Opsi 2) + Dual Comparison Bars (Opsi 1)
        with st.container(border=True):
            radar_svg = svg_radar_6axis(profil_input, ref_minimal, T, w_utama)
            bars_svg = svg_dual_bars(profil_input, ref_minimal, T)
            st.markdown(
                clean_html(
                    f"""
                    <div class="card-header">
                      <span class="card-title">Indikator Utama vs Rata-rata Profil Stabil</span>
                      <span style="display:inline-flex;align-items:center;gap:10px;font-size:11.5px;">
                        <span style="color:{w_utama};font-weight:600;">● Profil Saat Ini</span>
                        <span style="color:{T['minimal']};font-weight:600;">● Profil Stabil</span>
                      </span>
                    </div>
                    <div style="display:grid;grid-template-columns:1.08fr 1fr;gap:12px;align-items:center;">
                      <div style="background:{T['surface_low']};border:1px solid {T['border']};border-radius:10px;padding:6px;">
                        {radar_svg}
                      </div>
                      <div>
                        {bars_svg}
                      </div>
                    </div>
                    """
                ),
                unsafe_allow_html=True,
            )

        # Bento Diagnostik 3: Rekomendasi Tindakan + Unduh Laporan + Disclaimer
        with st.container(border=True):
            aksi_items = "".join(
                f"""
                <div style="display:flex;align-items:flex-start;gap:9px;background:{T['surface_low']};border:1px solid {T['border']};border-radius:9px;padding:8px 11px;margin-bottom:7px;">
                  <span style="color:{w_utama};font-weight:700;font-size:13px;line-height:1.4;">▸</span>
                  <span style="font-size:12.5px;color:{T['text']};line-height:1.45;">{html.escape(poin)}</span>
                </div>
                """
                for poin in info_rek["aksi"]
            )
            st.markdown(
                clean_html(
                    f"""
                    <div class="card-header">
                      <span class="card-title">Rekomendasi Tindakan Terarah</span>
                      <span class="card-badge">TINDAK LANJUT</span>
                    </div>
                    {aksi_items}
                    """
                ),
                unsafe_allow_html=True,
            )

            df_manual_export = pd.DataFrame([profil_input])
            df_manual_export.insert(0, "prediksi_risiko", label_hasil)
            df_manual_export.insert(1, "keyakinan_persen", skor_yakin)
            for k in URUTAN_KELAS:
                df_manual_export[f"peluang_{k.lower().replace(' / ', '_').replace(' ', '_')}_persen"] = peluang_dict.get(k, 0.0)

            laporan_manual_html = buat_laporan_manual_html(profil_input, label_hasil, peluang_dict, df_indikator)
            dl1, dl2 = st.columns(2, gap="small")
            dl1.download_button(
                "Unduh Laporan (.html / PDF)",
                data=laporan_manual_html.encode("utf-8"),
                file_name="laporan_skrining_individu.html",
                mime="text/html",
                type="primary",
                width="stretch",
            )
            dl2.download_button(
                "Unduh Data (.csv)",
                data=df_manual_export.to_csv(index=False).encode("utf-8"),
                file_name="hasil_skrining_individu.csv",
                mime="text/csv",
                width="stretch",
            )
            st.markdown(
                f"<div style='font-size:11.5px;color:{T['text_muted']};text-align:center;margin-top:6px;'>Catatan: Alat skrining awal, bukan pengganti diagnosis medis profesional.</div>",
                unsafe_allow_html=True,
            )


# =============================================================================
# HALAMAN 2: INPUT FILE CSV (BATCH SCREENING BENTO STUDIO)
# =============================================================================
elif st.session_state.halaman == "csv":
    with st.container(border=True):
        st.markdown(
            clean_html(
                """
                <div class="card-header">
                  <span class="card-title">Pemrosesan Batch Data Mahasiswa (CSV)</span>
                  <span class="card-badge">AUTO-DETEKSI KOMA (,) &amp; TITIK KOMA (;)</span>
                </div>
                """
            ),
            unsafe_allow_html=True,
        )
        u1, u2, u3 = st.columns([2.2, 1.0, 1.0], vertical_alignment="bottom", gap="small")
        with u1:
            file_csv = st.file_uploader("Pilih file CSV data mahasiswa (17 fitur input)", type=["csv"])
        with u2:
            df_contoh = pd.DataFrame([PRESETS["stabil"], PRESETS["sedang"], PRESETS["kritis"]])[kol_wajib]
            st.download_button(
                "Unduh Template CSV",
                data=df_contoh.to_csv(index=False).encode("utf-8"),
                file_name="template_input_mahasiswa.csv",
                mime="text/csv",
                width="stretch",
            )
        with u3:
            ada_dummy = os.path.exists(DUMMY_100_PATH)
            if st.button(
                "Muat Contoh 100 Data" if not st.session_state.pakai_dummy_100 else "Tutup Contoh 100 Data",
                type="primary" if not st.session_state.pakai_dummy_100 else "secondary",
                width="stretch",
                disabled=not ada_dummy,
            ):
                st.session_state.pakai_dummy_100 = not st.session_state.pakai_dummy_100
                st.rerun()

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

    if df_upload is None:
        with st.container(border=True):
            st.markdown(
                clean_html(
                    f"""
                    <div style="padding:18px 8px;text-align:center;">
                      <div class="editorial-title" style="font-size:18px;color:{T['text']};font-weight:600;">Belum Ada File CSV yang Dimuat</div>
                      <div style="font-size:13px;color:{T['text_muted']};margin-top:4px;">
                        Unggah file CSV mahasiswa di atas, unduh template 3 baris, atau klik <b>Muat Contoh 100 Data</b> untuk simulasi langsung.
                      </div>
                    </div>
                    """
                ),
                unsafe_allow_html=True,
            )
    elif df_upload.empty:
        st.warning("File CSV kosong.")
    else:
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
        n_min = int(hitung_kelas.get("Minimal", 0))
        n_rin = int(hitung_kelas.get("Ringan", 0))
        n_sed = int(hitung_kelas.get("Sedang", 0))
        n_kri = int(hitung_kelas.get("Berat / Kritis", 0))

        # 4 Bento KPI Tiles
        st.markdown(
            clean_html(
                f"""
                <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:10px 0 12px 0;">
                  <div style="background:{T['surface']};border:1px solid {T['border']};border-radius:12px;padding:13px 16px;">
                    <div style="font-size:12px;color:{T['text_muted']};">Total Mahasiswa Diproses</div>
                    <div class="mono" style="font-size:24px;font-weight:600;color:{T['text']};margin-top:3px;">{total_n:,}</div>
                    <div style="font-size:11px;color:{T['text_muted']};">{html.escape(sumber_batch or '')}</div>
                  </div>
                  <div style="background:{T['surface']};border:1px solid {T['minimal_border']};border-radius:12px;padding:13px 16px;">
                    <div style="font-size:12px;color:{T['minimal']};font-weight:600;">Minimal &amp; Ringan</div>
                    <div class="mono" style="font-size:24px;font-weight:600;color:{T['minimal']};margin-top:3px;">{n_min + n_rin:,}</div>
                    <div style="font-size:11px;color:{T['text_muted']};">Minimal: {n_min} | Ringan: {n_rin}</div>
                  </div>
                  <div style="background:{T['surface']};border:1px solid {T['sedang_border']};border-radius:12px;padding:13px 16px;">
                    <div style="font-size:12px;color:{T['sedang']};font-weight:600;">Risiko Sedang</div>
                    <div class="mono" style="font-size:24px;font-weight:600;color:{T['sedang']};margin-top:3px;">{n_sed:,}</div>
                    <div style="font-size:11px;color:{T['text_muted']};">{fmt_koma(n_sed / total_n * 100, 1)}% dari populasi</div>
                  </div>
                  <div style="background:{T['kritis_bg']};border:1px solid {T['kritis_border']};border-radius:12px;padding:13px 16px;">
                    <div style="font-size:12px;color:{T['kritis']};font-weight:700;">Prioritas Berat / Kritis</div>
                    <div class="mono" style="font-size:24px;font-weight:600;color:{T['kritis']};margin-top:3px;">{n_kri:,}</div>
                    <div style="font-size:11px;color:{T['kritis']};">{fmt_koma(n_kri / total_n * 100, 1)}% butuh tindak lanjut</div>
                  </div>
                </div>
                """
            ),
            unsafe_allow_html=True,
        )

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

        c_dist1, c_dist2 = st.columns([1.05, 1.15], gap="medium")
        with c_dist1:
            with st.container(border=True):
                rows_rekap = []
                for _, r in df_rekap.iterrows():
                    wk, wbg, _ = token_kelas(T, r["Kategori Risiko"])
                    rows_rekap.append(
                        f"<tr>"
                        f"<td><span style='color:{wk};background:{wbg};padding:2px 9px;border-radius:99px;font-weight:600;font-size:12px;'>{html.escape(r['Kategori Risiko'])}</span></td>"
                        f"<td class='mono'>{r['Jumlah']}</td>"
                        f"<td class='mono'>{fmt_koma(r['Persentase (%)'],1)}%</td>"
                        f"</tr>"
                    )
                st.markdown(
                    clean_html(
                        f"""
                        <div class="card-header">
                          <span class="card-title">Tabel Rekap Distribusi Kelas</span>
                          <span class="card-badge">4 KELAS SVM</span>
                        </div>
                        <table class="bento-table">
                          <thead><tr><th>Kategori Risiko</th><th>Jumlah</th><th>Proporsi</th></tr></thead>
                          <tbody>{''.join(rows_rekap)}</tbody>
                        </table>
                        """
                    ),
                    unsafe_allow_html=True,
                )

        with c_dist2:
            with st.container(border=True):
                bar_items = [
                    (r["Kategori Risiko"], float(r["Persentase (%)"]), token_kelas(T, r["Kategori Risiko"])[0])
                    for _, r in df_rekap.iterrows()
                ]
                bars_html = svg_horizontal_bars(bar_items, 100.0, T, suffix="%")
                st.markdown(
                    clean_html(
                        f"""
                        <div class="card-header">
                          <span class="card-title">Visualisasi Proporsi Hasil Batch</span>
                          <span class="card-badge">PERSENTASE</span>
                        </div>
                        <div style="padding-top:6px;">{bars_html}</div>
                        """
                    ),
                    unsafe_allow_html=True,
                )

                laporan_batch_html = buat_laporan_batch_html(df_hasil, df_rekap)
                bd1, bd2 = st.columns(2, gap="small")
                bd1.download_button(
                    "Unduh Hasil Lengkap (.csv)",
                    data=df_hasil.to_csv(index=False).encode("utf-8"),
                    file_name="hasil_prediksi_batch.csv",
                    mime="text/csv",
                    type="primary",
                    width="stretch",
                )
                bd2.download_button(
                    "Unduh Laporan Rekap (.html / PDF)",
                    data=laporan_batch_html.encode("utf-8"),
                    file_name="laporan_skrining_batch.html",
                    mime="text/html",
                    width="stretch",
                )

        # Tabel Hasil Prediksi Kustom HTML (100% menyatu dengan Light & Dark Mode)
        with st.container(border=True):
            fh1, fh2 = st.columns([2.2, 1.0], vertical_alignment="center")
            fh1.markdown(
                f"<div class='card-title'>Daftar Hasil Prediksi Mahasiswa</div>",
                unsafe_allow_html=True,
            )
            filter_kat = fh2.selectbox("Filter Kategori Risiko", ["Semua Kategori"] + URUTAN_KELAS, label_visibility="collapsed")

            df_tampil = df_hasil if filter_kat == "Semua Kategori" else df_hasil[df_hasil["prediksi_risiko"] == filter_kat]
            kol_inti = [
                c for c in [
                    "prediksi_risiko",
                    "keyakinan_persen",
                    "jenjang_dan_rumpun_studi",
                    "semester_studi",
                    "indeks_prestasi_kumulatif_ipk",
                    "durasi_tidur_harian_jam",
                    "durasi_layar_harian_jam",
                    "frekuensi_keluhan_somatik_mingguan",
                    "skor_kecemasan_akademik",
                    "akses_layanan_konseling",
                ]
                if c in df_tampil.columns
            ]
            label_kol = {
                "prediksi_risiko": "Prediksi Risiko",
                "keyakinan_persen": "Keyakinan",
                "jenjang_dan_rumpun_studi": "Rumpun Studi",
                "semester_studi": "Sem",
                "indeks_prestasi_kumulatif_ipk": "IPK",
                "durasi_tidur_harian_jam": "Tidur (j)",
                "durasi_layar_harian_jam": "Layar (j)",
                "frekuensi_keluhan_somatik_mingguan": "Somatik",
                "skor_kecemasan_akademik": "Cemas",
                "akses_layanan_konseling": "Akses Konseling",
            }
            potong = df_tampil[kol_inti].head(100)
            ths = "".join(f"<th>{html.escape(label_kol.get(c, c))}</th>" for c in kol_inti)
            trs = []
            for _, row in potong.iterrows():
                tds = []
                for c in kol_inti:
                    v = row[c]
                    if c == "prediksi_risiko":
                        wk, wbg, _ = token_kelas(T, str(v))
                        tds.append(f"<td><span style='color:{wk};background:{wbg};padding:2px 9px;border-radius:99px;font-weight:600;font-size:11.5px;white-space:nowrap;'>{html.escape(str(v))}</span></td>")
                    elif c == "keyakinan_persen":
                        tds.append(f"<td class='mono'>{fmt_koma(float(v),1)}%</td>")
                    elif isinstance(v, float):
                        tds.append(f"<td class='mono'>{fmt_koma(v,2 if c=='indeks_prestasi_kumulatif_ipk' else 1)}</td>")
                    else:
                        tds.append(f"<td>{html.escape(str(v))}</td>")
                trs.append(f"<tr>{''.join(tds)}</tr>")

            st.markdown(
                clean_html(
                    f"""
                    <div style="max-height:420px;overflow:auto;border-radius:10px;margin-top:6px;">
                      <table class="bento-table">
                        <thead><tr>{ths}</tr></thead>
                        <tbody>{''.join(trs)}</tbody>
                      </table>
                    </div>
                    <div style="font-size:11.5px;color:{T['text_muted']};margin-top:7px;">
                      Menampilkan {len(potong)} dari {len(df_tampil):,} baris terfilter (unduh CSV untuk seluruh kolom &amp; baris lengkap).
                    </div>
                    """
                ),
                unsafe_allow_html=True,
            )


# =============================================================================
# HALAMAN 3: PERFORMA & OPTIMASI MODEL (UAS SHOWCASE BENTO STUDIO)
# =============================================================================
else:
    st.markdown(
        clean_html(
            f"""
            <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:4px 0 14px 0;">
              <div style="background:{T['surface']};border:1px solid {T['border']};border-radius:12px;padding:14px 16px;">
                <div style="font-size:12px;color:{T['text_muted']};">Skor CV 5-Fold (F1 Macro)</div>
                <div class="mono" style="font-size:25px;font-weight:600;color:{T['primary']};margin-top:3px;">91,5%</div>
                <div style="font-size:11.5px;color:{T['minimal']};font-weight:600;">+2,1% setelah tuning (±0,5%)</div>
              </div>
              <div style="background:{T['surface']};border:1px solid {T['border']};border-radius:12px;padding:14px 16px;">
                <div style="font-size:12px;color:{T['text_muted']};">Akurasi Data Uji (2.000 Data)</div>
                <div class="mono" style="font-size:25px;font-weight:600;color:{T['text']};margin-top:3px;">92,1%</div>
                <div style="font-size:11.5px;color:{T['text_muted']};">F1 Macro Uji: 91,1%</div>
              </div>
              <div style="background:{T['surface']};border:1px solid {T['border']};border-radius:12px;padding:14px 16px;">
                <div style="font-size:12px;color:{T['text_muted']};">Recall Kelas Berat / Kritis</div>
                <div class="mono" style="font-size:25px;font-weight:600;color:{T['minimal']};margin-top:3px;">93,7%</div>
                <div style="font-size:11.5px;color:{T['text_muted']};">Prioritas minimasi False Negative</div>
              </div>
              <div style="background:{T['surface']};border:1px solid {T['border']};border-radius:12px;padding:14px 16px;">
                <div style="font-size:12px;color:{T['text_muted']};">ROC AUC (One-vs-Rest)</div>
                <div class="mono" style="font-size:25px;font-weight:600;color:{T['text']};margin-top:3px;">0,991</div>
                <div style="font-size:11.5px;color:{T['minimal']};font-weight:600;">Diagnosis: WAJAR (Gap 0,066)</div>
              </div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )

    m_top1, m_top2 = st.columns([1.18, 1.0], gap="medium")
    with m_top1:
        with st.container(border=True):
            delta_rows = [
                ("SVM (RBF, C=10, gamma=0,03)", "0,894", "0,915", "+0,021", "0,053 -> 0,066", "WAJAR -> WAJAR"),
                ("Random Forest (depth=16, mf=0,4)", "0,881", "0,889", "+0,007", "0,099 -> 0,082", "WAJAR -> WAJAR"),
                ("Decision Tree (depth=12, leaf=5)", "0,820", "0,833", "+0,013", "0,166 -> 0,081", "OVERFITTING -> WAJAR"),
                ("Naive Bayes (smoothing=0,1)", "0,737", "0,780", "+0,043", "-0,005 -> -0,005", "WAJAR -> WAJAR"),
            ]
            tr_delta = "".join(
                f"<tr>"
                f"<td style='font-weight:600;'>{html.escape(m)}</td>"
                f"<td class='mono'>{b}</td>"
                f"<td class='mono' style='font-weight:600;'>{a}</td>"
                f"<td class='mono'><span style='color:{T['minimal']};background:{T['minimal_bg']};padding:2px 8px;border-radius:99px;font-weight:600;'>{d}</span></td>"
                f"<td class='mono' style='font-size:11.8px;'>{g}</td>"
                f"<td style='font-size:11.8px;'>{html.escape(s)}</td>"
                f"</tr>"
                for m, b, a, d, g, s in delta_rows
            )
            st.markdown(
                clean_html(
                    f"""
                    <div class="card-header">
                      <span class="card-title">Dampak Hyperparameter Tuning (Skor CV Sebelum vs Sesudah)</span>
                      <span class="card-badge">4/4 MODEL NAIK</span>
                    </div>
                    <table class="bento-table">
                      <thead><tr><th>Model &amp; Parameter Terbaik</th><th>CV Awal</th><th>CV Tuned</th><th>Delta</th><th>Gap Latih-Uji</th><th>Status</th></tr></thead>
                      <tbody>{tr_delta}</tbody>
                    </table>
                    """
                ),
                unsafe_allow_html=True,
            )

    with m_top2:
        with st.container(border=True):
            cv_pairs = [
                ("SVM", 89.4, 91.5, "+2,1%"),
                ("Random Forest", 88.1, 88.9, "+0,7%"),
                ("Decision Tree", 82.0, 83.3, "+1,3%"),
                ("Naive Bayes", 73.7, 78.0, "+4,3%"),
            ]
            bars_cv = []
            for nm, b_v, a_v, d_lbl in cv_pairs:
                bw = (b_v - 65.0) / 35.0 * 100.0
                aw = (a_v - 65.0) / 35.0 * 100.0
                bars_cv.append(
                    f"""
                    <div style="margin-bottom:12px;">
                      <div style="display:flex;justify-content:space-between;font-size:12.5px;margin-bottom:4px;">
                        <span style="font-weight:600;color:{T['text']};">{nm}</span>
                        <span class="mono" style="color:{T['minimal']};font-weight:600;">{fmt_koma(b_v,1)}% -> {fmt_koma(a_v,1)}% ({d_lbl})</span>
                      </div>
                      <div style="display:flex;flex-direction:column;gap:4px;">
                        <div style="height:6px;border-radius:99px;background:{T['track']};overflow:hidden;">
                          <div style="height:100%;width:{bw:.1f}%;background:{T['text_muted']};opacity:0.55;border-radius:99px;"></div>
                        </div>
                        <div style="height:7px;border-radius:99px;background:{T['track']};overflow:hidden;">
                          <div style="height:100%;width:{aw:.1f}%;background:{T['primary']};border-radius:99px;"></div>
                        </div>
                      </div>
                    </div>
                    """
                )
            st.markdown(
                clean_html(
                    f"""
                    <div class="card-header">
                      <span class="card-title">Visualisasi Kenaikan Skor CV (5-Fold)</span>
                      <span class="card-badge">ATAS: AWAL | BAWAH: TUNED</span>
                    </div>
                    {''.join(bars_cv)}
                    """
                ),
                unsafe_allow_html=True,
            )

    m_bot1, m_bot2 = st.columns([1.28, 1.0], gap="medium")
    with m_bot1:
        with st.container(border=True):
            eval_rows = [
                ("★ SVM (Tuned)", "0,915", "92,1%", "0,911", "93,7%", "0,991", "0,066", "WAJAR", True),
                ("SVM (Baseline)", "0,894", "90,0%", "0,892", "96,9%", "0,987", "0,053", "WAJAR", False),
                ("Random Forest (Tuned)", "0,889", "92,3%", "0,912", "92,3%", "0,990", "0,082", "WAJAR", False),
                ("Random Forest (Baseline)", "0,881", "91,3%", "0,900", "87,8%", "0,988", "0,099", "WAJAR", False),
                ("Decision Tree (Tuned)", "0,833", "86,2%", "0,839", "88,2%", "0,944", "0,081", "WAJAR", False),
                ("Decision Tree (Baseline)", "0,820", "86,3%", "0,834", "84,0%", "0,893", "0,166", "OVERFITTING", False),
                ("Naive Bayes (Tuned)", "0,780", "81,5%", "0,795", "79,4%", "0,939", "-0,005", "WAJAR", False),
                ("Naive Bayes (Baseline)", "0,737", "79,0%", "0,761", "77,4%", "0,922", "-0,005", "WAJAR", False),
            ]
            tr_eval = []
            for nm, cv_s, acc_s, f1_s, rec_s, auc_s, gap_s, diag, is_best in eval_rows:
                row_bg = f"background:{T['primary_soft']};" if is_best else ""
                d_col = T["kritis"] if diag == "OVERFITTING" else T["minimal"]
                d_bg = T["kritis_bg"] if diag == "OVERFITTING" else T["minimal_bg"]
                tr_eval.append(
                    f"<tr style='{row_bg}'>"
                    f"<td style='font-weight:{'700' if is_best else '500'};color:{T['primary'] if is_best else T['text']};'>{html.escape(nm)}</td>"
                    f"<td class='mono' style='font-weight:600;'>{cv_s}</td>"
                    f"<td class='mono'>{acc_s}</td>"
                    f"<td class='mono'>{f1_s}</td>"
                    f"<td class='mono'>{rec_s}</td>"
                    f"<td class='mono'>{auc_s}</td>"
                    f"<td class='mono'>{gap_s}</td>"
                    f"<td><span style='color:{d_col};background:{d_bg};padding:2px 8px;border-radius:99px;font-size:11px;font-weight:600;'>{diag}</span></td>"
                    f"</tr>"
                )
            st.markdown(
                clean_html(
                    f"""
                    <div class="card-header">
                      <span class="card-title">Komparasi Akhir 8 Varian Model (Seleksi Berbasis Skor CV Latih)</span>
                      <span class="card-badge">★ MODEL TERPILIH</span>
                    </div>
                    <table class="bento-table">
                      <thead><tr><th>Model</th><th>Skor CV</th><th>Akurasi</th><th>F1 Macro</th><th>Recall Kritis</th><th>ROC AUC</th><th>Gap</th><th>Diagnosis</th></tr></thead>
                      <tbody>{''.join(tr_eval)}</tbody>
                    </table>
                    """
                ),
                unsafe_allow_html=True,
            )

    with m_bot2:
        with st.container(border=True):
            fi_data = [
                ("Keluhan Somatik", 24.35, T["primary"]),
                ("Kecemasan Akademik", 16.18, T["primary"]),
                ("Durasi Tidur Harian", 6.83, T["primary"]),
                ("Kesepian & Isolasi", 5.33, T["ringan"]),
                ("Tekanan Finansial", 4.89, T["ringan"]),
                ("Tekanan Masa Depan Karir", 4.42, T["ringan"]),
                ("Semester Studi", 4.33, T["text_muted"]),
                ("IPK", 3.57, T["text_muted"]),
                ("Durasi Layar Harian", 3.41, T["text_muted"]),
                ("Pengeluaran Bulanan", 3.26, T["text_muted"]),
            ]
            fi_html = svg_horizontal_bars(fi_data, 26.0, T, suffix="%")
            st.markdown(
                clean_html(
                    f"""
                    <div class="card-header">
                      <span class="card-title">Top 10 Faktor Pemicu Dominan</span>
                      <span class="card-badge">FEATURE IMPORTANCE</span>
                    </div>
                    <div style="padding-top:4px;">{fi_html}</div>
                    """
                ),
                unsafe_allow_html=True,
            )
