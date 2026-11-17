# 📊 PROGRESS PERKULIAHAN MACHINE LEARNING

> **Catatan:** File ini mencatat seluruh rekam jejak progres materi, status tugas, dan praktikum agar sinkron saat berpindah perangkat.

---

## 📌 Status Terkini (Last Updated: 17 November 2026)
- **Pertemuan Terakhir:** Sesi 9 — *Unsupervised Learning: K-Means Clustering*.
- **Kuis Machine Learning:** Ada file `SOAL KUIS MACHINE LEARNING.pdf` (5 butir soal mencakup tipe ML, EDA, dan Decision Tree).
- **Tugas Kelompok 5 (Naive Bayes):** **SELESAI (Final siap kumpul/cetak)**.
- **Fokus Selanjutnya:** Penyelesaian Kuis Machine Learning & Praktikum K-Means Clustering Sesi 9.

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

### 6. Evaluasi & Kuis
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

---

## 💻 Lingkungan Praktikum Lokal
- **Jupyter Notebook:** `02_Praktikum & Dataset/Praktikum Python Hasbi As Shiddiq.ipynb`
- **Python Version:** 3.14.x
- **Koneksi Remote Git:** Terhubung ke GitHub (`origin/main`).
