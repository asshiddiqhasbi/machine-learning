# 📊 PROGRESS PERKULIAHAN MACHINE LEARNING

> **Catatan:** File ini mencatat seluruh rekam jejak progres materi, status tugas, dan praktikum agar sinkron saat berpindah perangkat.

---

## 📌 Status Terkini (Last Updated: 29 Desember 2026)
- **Pertemuan Terakhir:** Persiapan Sesi Akhir Offline (Finishing Tugas Kelompok ML & Praktikum Persiapan UAS).
- **Perapihan Repositori:** Seluruh struktur folder dan penamaan file telah diseragamkan (`01_Materi_Perkuliahan/`, `02_Praktikum_dan_Dataset/`, `03_Tugas_Laporan_Naive_Bayes/`, `04_Proyek_Tubes_ML/`) serta arsip lama yang tidak terpakai telah dibersihkan.
- **Tugas Besar (Tubes) ML - Status: SIAP DEMO & FINISHING (100% Teknis):**
  - **Topik Final:** Sistem Deteksi Dini Risiko Gangguan Kesehatan Mental Mahasiswa Indonesia Berbasis *Supervised Machine Learning* (Klasifikasi 4 kelas: `Minimal`, `Ringan`, `Sedang`, `Berat / Kritis`).
  - **Dataset Utama:** `04_Proyek_Tubes_ML/Dataset/indonesia_kesehatan_mental_gen_z_akademik_enriched_2026_2.csv` (10.000 baris x 29 kolom, 0 *missing values*, 0 duplikat).
  - **Kebijakan *Outlier*:** Seluruh *outlier* IQR pada 6 kolom dipertahankan (`PENANGANAN_OUTLIER = "biarkan"`) karena valid secara realita mahasiswa dan menjadi sinyal penting kelas kritis; 0 nilai melanggar `ATURAN_WAJAR`.
  - **Notebook Final (Tahap 0-11):** `04_Proyek_Tubes_ML/Proyek_ML_Kesehatan_Mental_Kelompok5_Final.ipynb` (28/28 sel kode tereksekusi bersih, 0 error; selaras template dosen Sesi 15 + grid optimasi matang + Tabel & Grafik Delta Skor CV + percepatan CV Colab).
  - **Model Terbaik:** `SVM (Tuned, C=10.0, gamma=0.03)` dengan **Skor CV (5-Fold) 91,5% (+2,1%)**, **Akurasi Uji 92,1%**, **F1 Macro Uji 91,1%**, **Recall Kelas `Berat / Kritis` 93,7%**, **ROC AUC 0,991**, dan status **WAJAR** (selisih latih-uji 0,066). Seluruh 4 model mengalami kenaikan CV pasca-*tuning* dan berstatus `WAJAR`.
  - **Artefak Model:** `04_Proyek_Tubes_ML/Model/model_kesehatan_mental_terbaik.joblib` (188,7 KB terkompresi `compress=3`, memuat model + resep preprocessing lengkap + `profil` 1.200 sampel referensi).
  - **Dokumen Informasi Komprehensif (Format Kampus):** `04_Proyek_Tubes_ML/Informasi_Lengkap_Proyek_ML_Kelompok5.docx` (Dokumen tunggal 8 Bab lengkap dari titik 0, *EDA*, *outlier*, komparasi model, Sesi 15 *Deployment*, link *live*, pembagian peran tim, hingga 6 Q&A dosen; arsip draf lama `Dokumen/` sudah dihapus).
  - **Aplikasi Web Demo Interaktif (*Streamlit*):** `04_Proyek_Tubes_ML/app.py` (UI bersih & modern 3 Tab: Input Manual + 3 preset + perbandingan rata-rata profil stabil + grafik intensitas risiko, Input File CSV *batch* auto-deteksi `,`/`;` + tombol muat contoh 100 data + filter & *color highlight*, dan Tab Performa & Optimasi Delta CV 8 model; dilengkapi unduh laporan `.html` siap cetak PDF & `.csv`) - **LIVE:** https://deteksi-mental-mahasiswa-kel5.streamlit.app/
    - Cara menjalankan lokal: klik 2x `04_Proyek_Tubes_ML/jalankan_demo.bat` atau `python -m streamlit run app.py`.
- **Fokus Selanjutnya (Sesi Offline Besok):**
  1. Demonstrasikan notebook final dan aplikasi web *Streamlit* (live: https://deteksi-mental-mahasiswa-kel5.streamlit.app/ atau lokal via `jalankan_demo.bat`) di kelas.
  2. Gunakan `Informasi_Lengkap_Proyek_ML_Kelompok5.docx` sebagai pegangan tunggal pembagian peran 4 anggota dan tanya jawab (Q&A) dosen.

---

## 🗂️ Rekapitulasi Materi & Pertemuan

### 1. Sesi 01 - Pengantar Machine Learning
- **Status:** Selesai dipelajari.
- **Materi:** `01_Materi_Perkuliahan/Sesi_01_Pengantar_Machine_Learning.pptx` & `.pdf`
- **Poin Kunci:** Definisi ML vs *rule-based programming*, 3 paradigma utama (*Supervised*, *Unsupervised*, *Reinforcement Learning*).

### 2. Sesi 02 - Machine Learning menggunakan Python (Bagian 1)
- **Status:** Selesai dipelajari & dipraktikkan.
- **Materi:** `01_Materi_Perkuliahan/Sesi_02_Python_untuk_Machine_Learning_Bagian1.pdf`
- **Poin Kunci:** Google Colab, struktur data (*List*, *Tuple*, *Dictionary*), fungsi bawaan, `pandas`, dan `matplotlib`.

### 3. Sesi 03 & 04 - Data Preparation, EDA, & Preprocessing Lanjutan
- **Status:** Selesai dipelajari & dipraktikkan.
- **Materi:**
  - `01_Materi_Perkuliahan/Sesi_03_Data_Preparation_EDA_Preprocessing.pdf`
  - `01_Materi_Perkuliahan/Sesi_04_Materi_Lanjutan_Data_Preparation.pdf`
- **Dataset:** `02_Praktikum_dan_Dataset/student_data_dirty.csv`, `student_data_dirty.xlsx`, & `nilai_mahasiswa.csv`
- **Poin Kunci:** EDA, *cleansing* (imputasi, IQR *capping*, `drop_duplicates`), Min-Max vs Z-Score, Label/One-Hot/Target Encoding, PCA, dan *Stratified/Time-Series Split*.

### 4. Sesi 06 - Supervised Learning: Decision Tree
- **Status:** Selesai dipelajari.
- **Materi:** `01_Materi_Perkuliahan/Sesi_06_Supervised_Learning_Decision_Tree.pdf`
- **Poin Kunci:** *Root/Decision/Leaf Node*, *Pruning*, *Gini Impurity* ($G = 1 - \sum p_i^2$), *Entropy*, *Feature Importance*, dan mitigasi *overfitting*.

### 5. Sesi 09 - Unsupervised Learning: K-Means Clustering
- **Status:** Selesai dipelajari.
- **Materi:** `01_Materi_Perkuliahan/Sesi_09_Unsupervised_Learning_KMeans_Clustering.pdf` & simulasi di `01_Materi_Perkuliahan/Simulasi_dan_Diagram/`
- **Poin Kunci:** *Euclidean distance*, siklus centroid, *Elbow Method*, *Silhouette Score*, dan PCA 2D.
- **Link Praktikum:** [Colab K-Means Sesi 9](https://colab.research.google.com/drive/1QU8qccHKObL4PDrdvWQE9COaXT01l-km?usp=sharing).

### 6. Sesi 12 - Membagi Data, Melatih Model, dan Mengevaluasi Model
- **Status:** Selesai dipelajari.
- **Materi:** `01_Materi_Perkuliahan/Sesi_12_Membagi_Data_Melatih_dan_Menilai_Model.pdf`
- **Dataset:** `02_Praktikum_dan_Dataset/dataset_kelayakan_kredit.csv`
- **Link Praktikum:** [Colab Sesi 12](https://colab.research.google.com/drive/1Zq1mMqmtmWIhsyuseIbuS1NCPVCfF3OM?usp=sharing).

### 7. Sesi 13-15 - Template Proyek ML, Optimasi & Deployment Model
- **Materi:**
  - `01_Materi_Perkuliahan/Sesi_13_Template_Proyek_ML.ipynb`
  - `01_Materi_Perkuliahan/Sesi_15_Optimasi_dan_Deployment_Model.pdf`
  - `01_Materi_Perkuliahan/Simulasi_dan_Diagram/Data_Pipeline_Pengembangan_Model_ML.jpeg`
- **Catatan & Evaluasi:** `01_Materi_Perkuliahan/Catatan_dan_Evaluasi/` (`Ringkasan_Catatan_Kuliah_ML_Hasbi.docx`, `Soal_Kuis_Machine_Learning.pdf`, `Catatan_Foto_Kuliah_2026-10-06.jpeg`).

---

## 📝 Status Tugas & Proyek

### 1. Tugas Kelompok 5 - Analisis Algoritma Naive Bayes
- **Status:** **100% Rampung**
- **File Final:** `03_Tugas_Laporan_Naive_Bayes/Laporan_Final_Kelompok5_Naive_Bayes.docx`

### 2. Tugas Besar (Tubes) ML - Deteksi Dini Risiko Kesehatan Mental Mahasiswa
- **Status:** **100% Siap Demo & Finishing**
- **Folder Utama:** `04_Proyek_Tubes_ML/`
- **Berkas Utama:**
  - `Proyek_ML_Kesehatan_Mental_Kelompok5_Final.ipynb` (Notebook Tahap 0-11, 0 error)
  - `Informasi_Lengkap_Proyek_ML_Kelompok5.docx` (Dokumentasi komprehensif format kampus)
  - `app.py` & `requirements.txt` (Aplikasi web demo *Streamlit*)
  - `cek_dataset.py` (Utilitas verifikasi dataset)
  - `Model/model_kesehatan_mental_terbaik.joblib` (Artefak model `SVM Tuned`)
  - `Dataset/indonesia_kesehatan_mental_gen_z_akademik_enriched_2026_2.csv` (Dataset utama 10.000 baris)

---

## 💻 Lingkungan Praktikum Lokal
- **Jupyter Notebook Praktikum:** `02_Praktikum_dan_Dataset/Praktikum_Python_Hasbi.ipynb`
- **Python Version:** 3.14.x (`scikit-learn 1.10.0`, `streamlit 1.69.0`, `pandas 3.0.5`, `python-docx 1.2.0`)
- **Koneksi Remote Git:** Terhubung ke GitHub (`origin/main`).
