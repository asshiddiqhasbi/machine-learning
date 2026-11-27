# 📋 MATERI PRESENTASI RENCANA TUGAS BESAR MACHINE LEARNING

> **Topik:** Sistem Deteksi Dini Risiko Gangguan Kesehatan Mental Mahasiswa Berbasis *Machine Learning*  
> **Kelompok:** Kelompok 5 — S1 Informatika, Universitas Ma'soem  
> **Anggota:** Hasbi As Shiddiq (Ketua), Rizky Septian, Irham Muhamad Syam, Rachman Fauzy  
> **Mata Kuliah:** Machine Learning (Dosen: Titik Wihayanti, S.T., M.Kom.)  

---

## 🤖 Prompt AI Generator (Agnes AI / Gamma / ChatGPT)
```text
Buatkan slide presentasi PowerPoint (PPT) yang profesional, visual, modern, dan terstruktur rapi berdasarkan draf materi di bawah ini. 
Instruksi desain & penyusunan:
- Gunakan tata letak (layout) yang variatif antar-slide (gunakan kartu/grid, poin perbandingan, dan diagram alur).
- Hindari paragraf panjang; utamakan bullet points yang ringkas, tegas, dan berbobot.
- Gunakan palet warna modern bertema kesehatan & teknologi (nuansa teal/navy/emerald).
- Buat 1 slide khusus untuk masing-masing topik berikut:

[TEMPELKAN DRAFT MATERI DI BAWAH INI]
```

---

## 📑 Draf Materi Slide Lengkap

### Slide 1: Judul Rencana Project
* **Judul Project:** Sistem Deteksi Dini Risiko Gangguan Kesehatan Mental Mahasiswa Berbasis *Machine Learning*
* **Sub-judul:** Pendekatan *Supervised Learning* untuk Identifikasi Faktor Risiko Akademik dan Psikologis
* **Mata Kuliah:** Machine Learning
* **Penyusun:** Kelompok 5 – S1 Informatika, Universitas Ma'soem
  * Hasbi As Shiddiq (Ketua)
  * Rizky Septian
  * Irham Muhamad Syam
  * Rachman Fauzy

---

### Slide 2: 1. Latar Belakang Masalah
* **Tingginya Tekanan Mahasiswa:** Beban akademik (SKS, IPK, tugas akhir), adaptasi lingkungan, dan masalah sosio-finansial memicu lonjakan angka stres, kecemasan (*anxiety*), serta depresi.
* **Fenomena *Under-Reporting* & Stigma:** Mahasiswa enggan melapor atau berkonsultasi ke fasilitas konseling kampus karena stigma sosial dan minimnya saluran pelaporan yang privat.
* **Keterlambatan Penanganan (*Late Intervention*):** Gangguan psikologis umumnya baru teridentifikasi saat mencapai fase akut (*burnout* berat, penurunan prestasi drastis, hingga putus kuliah).
* **Urgensi Solusi Digital:** Diperlukan sistem deteksi dini (*early warning system*) yang objektif, aman, anonim, dan proaktif berbasis *Machine Learning* untuk menjangkau mahasiswa sebelum kondisi memburuk.

---

### Slide 3: 2. Tujuan & Solusi yang Ditawarkan
* **Solusi yang Diajukan:** Membangun model klasifikasi *Machine Learning* untuk memprediksi tingkat risiko gangguan kesehatan mental mahasiswa berdasarkan pola akademik dan kondisi psikologis.
* **Tujuan Khusus:**
  1. **Deteksi Mandiri (*Self-Assessment*):** Memberikan akses penyaringan awal (*screening*) yang cepat, mandiri, dan privat bagi mahasiswa.
  2. **Identifikasi Faktor Kunci:** Menemukan fitur akademik dan demografis yang paling berkorelasi kuat dengan indikasi depresi dan kecemasan.
  3. **Rekomendasi Tindakan Terarah:** Menghasilkan rekomendasi awal secara otomatis (panduan *coping mechanism*, teknik relaksasi, hingga rujukan konseling kampus jika berada pada kategori berisiko tinggi).

---

### Slide 4: 3. Sumber Dataset
* **Nama Dataset:** *Student Mental Health Dataset*
* **Platform Sumber:** Kaggle Repository (*Open-Source* / *CC0: Public Domain*)
* **Pengumpul Data:** Shariful Islam (survei terstruktur mahasiswa perguruan tinggi)
* **Karakteristik Data:**
  * Data tabular multivariat berbasis survei aktual.
  * Mencakup perpaduan variabel demografis, rekam jejak akademik, dan respons kondisi psikologis individu.

---

### Slide 5: 4. Penjelasan Dataset
* **Struktur & Tipe Fitur:**
  * **Fitur Demografi:** `Gender` (Jenis kelamin), `Age` (Usia), `Marital status` (Status pernikahan).
  * **Fitur Akademik:** `Course` (Jurusan/Program studi), `Your current year of Study` (Tingkat tahun perkuliahan), `What is your CGPA?` (Rentang Indeks Prestasi Kumulatif/IPK).
  * **Fitur Target/Indikator Psikologis:**
    * `Do you have Depression?` (Indikasi depresi: Ya/Tidak)
    * `Do you have Anxiety?` (Indikasi kecemasan: Ya/Tidak)
    * `Do you have Panic attack?` (Indikasi serangan panik: Ya/Tidak)
    * `Did you seek any specialist treatment?` (Riwayat konsultasi profesional: Ya/Tidak)
* **Rencana Pra-pemrosesan Data (*Preprocessing*):**
  * *Data Cleaning:* Pembersihan inkonsistensi teks dan standardisasi penulisan rentang IPK (*CGPA*).
  * *Encoding:* Mengubah fitur kategorikal ke representasi numerik menggunakan *Label Encoding* & *One-Hot Encoding*.
  * *Data Imbalance Handling:* Pengecekan distribusi kelas target; menerapkan metode seperti *SMOTE* jika ditemukan ketimpangan rasio data.

---

### Slide 6: 5. Algoritma yang Digunakan
* **Paradigma:** *Supervised Learning* (Klasifikasi Biner & Multikelas)
* **Model yang Digunakan & Perbandingannya:**
  1. **Random Forest Classifier (Model Utama):**
     * Algoritma *ensemble* berbasis *bagging* pohon keputusan.
     * **Alasan Pemilihan:** Sangat andal menangani fitur campuran (kategorikal & numerik), tahan terhadap *overfitting*, serta menghasilkan fitur *Feature Importance* untuk menganalisis variabel pemicu utama.
  2. **Decision Tree (Model Pembanding/Transparansi):**
     * Model berbasis pohon aturan keputusan (*white-box model*).
     * **Alasan Pemilihan:** Memberikan alur logika klasifikasi yang transparan dan mudah diinterpretasikan oleh pihak akademisi maupun psikolog.
  3. **Gaussian Naive Bayes (Model Baseline):**
     * Algoritma probabilistik berbasis Teorema Bayes dengan asumsi independensi fitur.
     * **Alasan Pemilihan:** Komputasi ringan, efektif sebagai tolak ukur (*baseline*), serta selaras dengan materi inti tugas kelompok sebelumnya.

---

### Slide 7: 6. Hasil yang Diharapkan (*Expected Outcome*)
* **Kinerja & Evaluasi Model:**
  * Target tingkat akurasi klasifikasi minimal **85%**.
  * Memprioritaskan nilai ***Recall* tinggi ($\ge 90\%$)** pada kategori berisiko (*High Risk* / *Positive Class*) guna meminimalkan *False Negative* (mencegah mahasiswa berisiko lolos tanpa terdeteksi).
  * Evaluasi komprehensif menggunakan metrik: *Confusion Matrix*, *Precision*, *Recall*, *F1-Score*, dan kurva *ROC-AUC*.
* **Luaran Analisis (*Actionable Insights*):**
  * Matriks *Feature Importance* yang memetakan faktor paling berpengaruh (misal: apakah beban IPK atau tahun studi yang lebih memicu depresi).
* **Dampak (*Impact*):**
  * Menghasilkan konsep dasar sistem deteksi dini (*early detection prototype*) yang siap diintegrasikan sebagai modul layanan mahasiswa berbasis data (*data-driven student care*).
