# 📊 PROGRESS PERKULIAHAN MACHINE LEARNING

> **Catatan:** File ini mencatat seluruh rekam jejak progres materi, status tugas, dan praktikum agar sinkron saat berpindah perangkat.

---

## 📌 Status Terkini (Last Updated: 22 Desember 2026)
- **Pertemuan Terakhir:** Sesi 13-14: Analisis *Outlier* berbasis logika domain, *Feature Reduction*, dan kelengkapan pipeline ML (Tahap 0 sampai 11).
- **Tugas Besar (Tubes) ML:**
  - Pendekatan final: *Supervised Learning* (Klasifikasi 4 kelas) dengan target `kategori_keparahan_depresi_kecemasan`.
  - Dataset utama bersih: `05_Rencana Project Tubes ML/Dataset/indonesia_kesehatan_mental_gen_z_akademik_enriched_2026_2.csv` (10.000 baris x 29 kolom, 0 *missing values*).
  - Analisis *outlier* selesai: seluruh *outlier* IQR pada 6 fitur utama dipertahankan (`PENANGANAN_OUTLIER = "biarkan"`) karena masih dalam batas realita mahasiswa (`ATURAN_WAJAR`).
  - Notebook aktif di `05_Rencana Project Tubes ML/`:
    - `Proyek_ML_Deteksi_Kesehatan_Mental_Kelompok5_v2.ipynb` (Tahap 0-8 + Kurva ROC OvR + ToC rapi).
    - `Proyek_ML_Deteksi_Kesehatan_Mental_Kelompok5_v3_Lengkap.ipynb` (Lengkap Tahap 0-11: Optimasi GridSearchCV, Pemilihan Model Terbaik `SVM (Tuned)` dengan Akurasi 91,8% & Recall Kritis 95,1%, serta Deployment `.joblib` + simulasi prediksi mahasiswa baru).
  - Artefak model tersimpan: `05_Rencana Project Tubes ML/Model/model_kesehatan_mental_terbaik.joblib`.
  - **Link Colab/Drive Kelompok 5:** [Notebook Awal](https://drive.google.com/file/d/1blhm3E_PGfS-ea4wXVyL9KwPY3HJfl-2/view?usp=sharing) | [Notebook Rapi](https://drive.google.com/file/d/1dxlaLN_Qb-vdclMI_AZChHlcL6aXahK-/view?usp=sharing).
- **Fokus Selanjutnya:**
  1. Review visualisasi hasil akhir `v3_Lengkap.ipynb` di VS Code atau Google Colab.
  2. Jika diperlukan deployment antarmuka web (misalnya Streamlit/Gradio), tinggal panggil file `.joblib` yang sudah tersedia di folder `Model/`.

---

## 🗂️ Rekapitulasi Materi & Pertemuan

### 1. Sesi 1 — Pengantar Machine Learning
- **Status:** Selesai dipelajari.
- **Materi:** `01_Materi Perkuliahan/Sesi 1-Pengantar Machine_Learning.pptx`
- **Poin Kunci:** Definisi ML vs *rule-based programming*, 3 paradigma utama (Supervised, Unsupervised, Reinforcement Learning).

### 2. Sesi 2 — Machine Learning menggunakan Python (Bagian 1)
- **Status:** Selesai dipelajari & dipraktikkan.
- **Materi:** `01_Materi Perkuliahan/Sesi 2 Machine_Learning_Python_Bagian1.pdf`
- **Poin Kunci:** Google Colab, tipe data (List, Tuple, Dictionary), fungsi bawaan, modul `pandas`, dan visualisasi dasar `matplotlib`.

### 3. Sesi 3 & 4 — Data Preparation, EDA, Data Preprocessing & Lanjutan
- **Status:** Selesai dipelajari & dipraktikkan.
- **Materi:**
  - `01_Materi Perkuliahan/Data_Preparation_EDA_Preprocessing.pdf`
  - `01_Materi Perkuliahan/Materi_Lanjutan_Data_Preparation.pdf`
- **Dataset:** `02_Praktikum & Dataset/student_data_dirty.csv` & `nilai mahasiswa.csv`
- **Poin Kunci:**
  - **EDA:** Deteksi *missing values*, nilai tidak logis (umur/absensi negatif), dan inkonsistensi huruf/spasi (`.str.strip().str.upper()`).
  - **Cleansing:** Imputasi median/modus, pemotongan outlier (*capping*) berbasis IQR, dan `drop_duplicates()` di tahap akhir.
  - **Transformasi:** Min-Max Normalization ($[0, 1]$), Z-Score Standardization, Label vs One-Hot vs Target Encoding, dan PCA.
  - **Data Splitting:** Porsi ideal 70% Train, 15% Validation, 15% Test; Stratified Split & Time Series Split.

### 4. Sesi 6 — Supervised Learning: Decision Tree (Pohon Keputusan)
- **Status:** Selesai dipelajari.
- **Materi:** `01_Materi Perkuliahan/Sesi 6 -Decision Tree.pdf`
- **Poin Kunci:**
  - **Anatomi:** *Root Node*, *Decision Node*, *Leaf Node*, dan proses *Pruning*.
  - **Kriteria Splitting:** Gini Impurity ($G = 1 - \sum p_i^2$) & Entropy.
  - **Studi Kasus Kelayakan Kredit:**
    - Kasus Univariat (Gaji): Pencarian *threshold* terbaik di 12,5 jt dan 3,5 jt.
    - Kasus Multivariat (Aset, Gaji, Pinjaman, Tenor, Skor): Akar terbaik jatuh pada `skor <= 615` (Gini terendah = 0,13).
  - **Feature Importance:** Diukur dari besar penurunan Gini Impurity.
  - **Mitigasi Overfitting:** Pembatasan `max_depth`, `min_samples_split`, dan pruning.

### 5. Sesi 9 — Unsupervised Learning: K-Means Clustering
- **Status:** Selesai dipelajari.
- **Materi:** `01_Materi Perkuliahan/Sesi 9 -Unsupervised Learning K-Means Clustering.pdf`
- **Poin Kunci:**
  - **Konsep Inti:** Pembelajaran tanpa label (*unlabeled*), pengelompokan berbasis jarak kemiripan (*Euclidean distance*).
  - **Siklus 5 Langkah:** Inisialisasi $K$ centroid acak $\rightarrow$ asosiasi anggota $\rightarrow$ geser posisi centroid (rata-rata) $\rightarrow$ iterasi hingga konvergen.
  - **Evaluasi Nilai K:** *Elbow Method* (mencari siku penurunan inersia) dan *Silhouette Score* (kerapian dan keterpisahan antar-klaster).
  - **Studi Kasus Kredit Koperasi (250 data):** Terpilih $K = 3$ (Profil Kuat, Menengah, Berisiko), divisualisasikan menggunakan reduksi dimensi PCA 2D.
  - **Link Praktikum:** [Colab K-Means Sesi 9](https://colab.research.google.com/drive/1QU8qccHKObL4PDrdvWQE9COaXT01l-km?usp=sharing).

### 6. Sesi 12 — Membagi Data, Melatih Model, dan Mengevaluasi Model
- **Status:** Selesai dipelajari (teori & dataset lokal).
- **Materi:** `01_Materi Perkuliahan/Sesi12_Membagi_Data_Melatih_dan_Menilai_Model.pdf`
- **Dataset:** `02_Praktikum & Dataset/dataset_kelayakan_kredit.csv` (1.200 baris × 10 kolom, rasio kelas 70:30).
- **Link Praktikum:** [Colab Sesi 12 — praktikum_kelayakan_kredit (4).ipynb](https://colab.research.google.com/drive/1Zq1mMqmtmWIhsyuseIbuS1NCPVCfF3OM?usp=sharing).
- **Poin Kunci:**
  - **Train/Test Split:** Menghindari *Overfitting* dan *Data Leakage* (3 metode: Acak 80:20 / 60:20:20, Stratifikasi + 5-Fold Cross Validation, dan Time Series).
  - **3 Model Klasifikasi:** *Decision Tree* (*white-box*), *SVM* (wajib normalisasi/standarisasi fitur), dan *Naive Bayes*.
  - **Evaluasi Model:** *Confusion Matrix* (`TP`, `FP`, `FN`, `TN`), *Accuracy*, *Precision*, *Recall*, *F1-Score*, dan *ROC-AUC*.

### 7. Evaluasi & Kuis
- **Materi:** `SOAL KUIS MACHINE LEARNING.pdf`
- **Cakupan:** Klasifikasi Supermarket (*Unsupervised*), Prediksi Diabetes (*Supervised*), Lampu Lalu Lintas Pintar (*Reinforcement*), Manfaat EDA, dan Anatomi Node Decision Tree (Deteksi Spam).

---

## 📝 Status Tugas & Proyek

### Tugas Kelompok 5 — Analisis Algoritma Naive Bayes
- **Status:** **100% Rampung**
- **File Dokumen Final:**
  `03_Tugas Laporan Naive Bayes/Laporan Analisis Algoritma Machine Learning - Kelompok 5 Naive Bayes (Sesuai Template & Format).docx`
- **Kesesuaian Format:**
  - Mengikuti struktur template baru dosen (`1. Pendahuluan` s/d `6. Daftar Pustaka`).
  - Dilengkapi 2 gambar visualisasi (Dekomposisi Teorema Bayes & Grafik Distribusi 1D/2D Gaussian) + Tabel Parameter/Hyperparameter.
  - Memenuhi standar margin resmi kampus (Inside 3 cm, Kanan/Atas/Bawah 2.5 cm, TNR 12 pt, Spasi 1.5, Alenia 0.75 cm, Istilah asing *italic*).

### Tugas Besar (Tubes) — Rencana Project & Slide Presentasi
- **Status:** **Draf Materi & Slide Selesai Disusun (Arsip Siap)**
- **Folder Penyimpanan:** `05_Rencana Project Tubes ML/`
- **Topik Terpilih:** **Sistem Deteksi Dini Risiko Gangguan Kesehatan Mental Mahasiswa Berbasis Machine Learning**
- **Urgensi:** Isu kesehatan mental dan stres akademik di lingkungan kampus yang tinggi namun terhambat stigma sosial, membutuhkan sistem deteksi dini/pemetaan objektif dan privat.
- **Dataset:** Kaggle (*Student Mental Health Dataset* dipublikasikan oleh Shariful Islam, lisensi CC0: Public Domain).
- **Pendekatan:** *Supervised Learning* (Klasifikasi Biner & Multikelas).
  - *Model Utama:* Random Forest Classifier (tahan overfitting, menghasilkan feature importance).
  - *Model Pembanding:* Decision Tree (interpretable, transparan).
  - *Model Baseline:* Gaussian Naive Bayes (cepat, selaras dengan tugas sebelumnya).
- **Cakupan 6 Item Slide Wajib:**
  1. Latar Belakang Masalah (Stres akademik, stigma sosial, under-reporting, late intervention).
  2. Tujuan & Solusi (Screening mandiri, pemetaan faktor dominan, rekomendasi pencegahan).
  3. Sumber Dataset (Kaggle public repository - Shariful Islam).
  4. Penjelasan Dataset (Fitur demografi, akademik, psikologis, dan rencana data preprocessing).
  5. Algoritma (Supervised learning: Random Forest, Decision Tree, Naive Bayes).
  6. Hasil yang Diharapkan (Akurasi $\ge 85\%$, Recall kelas berisiko $\ge 90\%$, feature importance, prototype web screening).
- **Berkas yang Tersimpan:**
  - `05_Rencana Project Tubes ML/Materi_Presentasi_Tubes.md` (Dokumentasi teks & prompt AI).
  - `05_Rencana Project Tubes ML/Deteksi_Dini_Kesehatan_Mental_Mahasiswa.pptx`
  - `05_Rencana Project Tubes ML/Deteksi_Dini_Kesehatan_Mental_Mahasiswa_(2).pdf`
  - `05_Rencana Project Tubes ML/Presentasi Deteksi Dini Kesehatan Mental Mahasiswa.pptx`
  - `05_Rencana Project Tubes ML/Sistem Deteksi Dini Risiko Gangguan Kesehatan Mental Mahasiswa Berbasis Machine Learning.pptx`
- **Action Item Berikutnya (Lanjut di Rumah):**
  1. Review dan seleksi varian PPTX/PDF terbaik yang paling representatif.
  2. Pastikan urutan dan kedalaman slide memenuhi ekspektasi dosen pengampu (Bu Titik Wihayanti).
  3. Persiapan notebook & download dataset mentah untuk persiapan fase coding.

---

## 💻 Lingkungan Praktikum Lokal
- **Jupyter Notebook:** `02_Praktikum & Dataset/Praktikum Python Hasbi As Shiddiq.ipynb`
- **Python Version:** 3.14.x
- **Koneksi Remote Git:** Terhubung ke GitHub (`origin/main`).
