# 📋 MATERI PRESENTASI RENCANA TUGAS BESAR MACHINE LEARNING (REVISI UNSUPERVISED)

> **Topik:** Pemetaan Profil Kerentanan & Deteksi Dini Risiko Kesehatan Mental Mahasiswa Berbasis *Unsupervised Learning*  
> **Kelompok:** Kelompok 5 — S1 Informatika, Universitas Ma'soem  
> **Anggota:** Hasbi As Shiddiq, Rizky Septian, Irham Muhamad Syam, Rachman Fauzy  
> **Mata Kuliah:** Machine Learning (Dosen: Titik Wihayanti, S.T., M.Kom.)  

---

## 🤖 Prompt Khusus NotebookLM (Untuk Generate Slide Deck Revisi)
*Cara pakai: Upload file `Materi_Presentasi_Tubes.md` ini sebagai **Source** di NotebookLM, lalu gunakan instruksi di bawah ini pada fitur **Slide Deck** / **Chat**:*

```text
Buatkan rancangan slide presentasi (Slide Deck) yang profesional, tajam, terstruktur, dan mudah dipahami audiens akademis berdasarkan sumber materi ini.
Susun mulai dari Slide Pembuka (Judul & Daftar Anggota tanpa label ketua), 6 slide inti (Latar Belakang, Tujuan & Solusi Dua Sisi [Mikro & Makro], Sumber Dataset Indonesia 10.000 baris, Penjelasan Dataset & Preprocessing, Algoritma Unsupervised Learning: K-Means Clustering + PCA, dan Hasil yang Diharapkan: Elbow Method & Silhouette Score), hingga Slide Penutup (Kesimpulan singkat & Terima Kasih / Sesi Tanya Jawab).
Tonjolkan nilai tambah strategisnya: pendekatan Unsupervised Learning dipilih karena lebih etis (tidak mendiagnosis klinis tanpa label baku, melainkan memetakan profil kerentanan), serta menghasilkan data agregat anonim (privacy-preserving analytics) bagi Universitas, Fakultas, Prodi, dan BK sebagai dasar evaluasi akademik serta perancangan seminar/edukasi tepat sasaran.
```

---

## 📑 Draf Materi Slide Lengkap

### Slide 1: Judul Rencana Project
* **Judul Project:** Pemetaan Profil Kerentanan & Deteksi Dini Risiko Kesehatan Mental Mahasiswa Berbasis *Unsupervised Learning*
* **Sub-judul:** Pendekatan *K-Means Clustering* untuk Segmentasi Risiko Mahasiswa & Dukungan Keputusan Institusi Kampus
* **Mata Kuliah:** Machine Learning — Universitas Ma'soem
* **Penyusun:** Kelompok 5 (Hasbi As Shiddiq, Rizky Septian, Irham Muhamad Syam, Rachman Fauzy)

---

### Slide 2: 1. Latar Belakang Masalah
* **Tingginya Tekanan Mahasiswa di Indonesia:** Beban akademik (SKS, IPK, skripsi), biaya hidup/UKT, *screen time* berlebih, dan defisit tidur memicu lonjakan stres, kecemasan (*anxiety*), hingga *burnout*.
* **Fenomena *Under-Reporting* & Stigma:** Lebih dari 56% mahasiswa yang mengalami distres belum pernah mengakses konseling profesional karena malu, takut stigma sosial, atau kendala biaya.
* **Keterlambatan Penanganan (*Late Intervention*):** Masalah psikologis umumnya baru terdeteksi saat sudah fase akut (*burnout* berat, IPK anjlok, hingga *drop-out*).
* **Ketiadaan Pemetaan Berbasis Data & Etika Non-Diagnosis:** Kampus membutuhkan alat pemetaan kerentanan yang objektif tanpa melakukan "diagnosis medis sepihak" terhadap mahasiswa.

---

### Slide 3: 2. Tujuan, Solusi & Manfaat Strategis (2 Level Dampak)
* **Solusi Inti:** Membangun sistem *clustering* (*Unsupervised Learning*) untuk mengelompokkan profil kerentanan kesehatan mental mahasiswa secara objektif, anonim, dan *data-driven*.
* **A. Manfaat bagi Mahasiswa (Level Individu / Mikro):**
  1. **Deteksi Mandiri (*Self-Screening*):** Mahasiswa dapat mengetahui posisi profil risikonya secara privat dan bebas stigma.
  2. **Rekomendasi Terarah:** Panduan manajemen stres, perbaikan pola tidur/*screen time*, hingga rujukan konseling kampus jika masuk klaster risiko tinggi.
* **B. Manfaat bagi Universitas, Fakultas, Prodi, & BK (Level Institusi / Makro):**
  1. **Evaluasi Akademik & Kurikulum:** Memetakan semester, beban SKS, atau rumpun ilmu mana yang paling banyak masuk klaster rentan sebagai bahan evaluasi dosen wali.
  2. **Program Edukasi & Seminar Tepat Sasaran:** BK dan kemahasiswaan dapat merancang seminar atau *workshop* spesifik berdasarkan karakteristik pemicu tiap klaster.
  3. **Jaminan Privasi (*Privacy-Preserving Analytics*):** Kampus hanya menerima **data statistik agregat secara anonim**, sehingga identitas pribadi mahasiswa tetap aman.

---

### Slide 4: 3. Sumber Dataset
* **Nama Dataset:** *Kesehatan Mental Mahasiswa Gen-Z Indonesia 2026* (`indonesia_kesehatan_mental_gen_z_akademik_enriched_2026.csv`)
* **Platform Sumber:** Kaggle Repository (*Open-Source* / *CC0-1.0 Universal*)
* **Pengumpul Data:** Luthfi Muthathohirin
* **Skala & Cakupan:** **10.000 baris observasi mahasiswa aktif** lintas **38 provinsi di Indonesia** dan berbagai rumpun ilmu (IT, Teknik, Ekonomi, Kedokteran, dll.), dengan **0 *missing values***.

---

### Slide 5: 4. Penjelasan Dataset & Rencana *Preprocessing*
* **Fitur Input yang Digunakan (Tanpa Label Target):**
  * **Akademik & Finansial:** `semester_studi`, `indeks_prestasi_kumulatif_ipk`, `beban_sks_semester_ini`, `skor_tekanan_finansial` (1–5), `skor_kecemasan_akademik` (1–5).
  * **Gaya Hidup & Psikososial:** `durasi_layar_harian_jam`, `durasi_tidur_harian_jam`, `skor_tekanan_masa_depan_karir` (1–5), `skor_kesepian_dan_isolasi_sosial` (1–5), `frekuensi_keluhan_somatik_mingguan` (0–7 hari).
* **Tahapan Pra-pemrosesan (*Preprocessing*):**
  * *Feature Selection & Drop Label:* Menghapus kolom ID, teks naratif, serta kolom label/turunan (`kategori_keparahan_depresi_kecemasan`, `penalaran_psikologis_cot`, `posterior_confidence`) agar data murni *unlabeled*.
  * *Encoding:* Mengubah fitur kategorikal (jika diikutsertakan) ke bentuk numerik.
  * *Feature Scaling (*StandardScaler*):* Menyamakan skala seluruh fitur numerik (karena satuan berbeda: jam, SKS, IPK, skor Likert) agar jarak *Euclidean* pada *K-Means* akurat.

---

### Slide 6: 5. Algoritma yang Digunakan
* **Paradigma:** ***Unsupervised Learning*** (*Clustering* — mengelompokkan data berdasarkan kemiripan pola tanpa label target baku).
* **Mengapa *Unsupervised Learning*?** Lebih etis dan natural untuk kasus *screening* awal karena tidak langsung memvonis/mendiagnosis klinis, melainkan memetakan **profil kerentanan** mahasiswa.
* **Algoritma Utama:**
  1. ***K-Means Clustering*:** Mengelompokkan 10.000 mahasiswa berbasis jarak kemiripan (*Euclidean distance*) ke dalam $K$ klaster (misal: *Klaster Aman*, *Klaster Waspada*, *Klaster Berisiko Tinggi*).
  2. ***Principal Component Analysis* (PCA):** Mereduksi dimensi fitur menjadi 2D untuk memvisualisasikan sebaran dan keterpisahan antar-klaster secara jelas.

---

### Slide 7: 6. Hasil yang Diharapkan (*Expected Outcome* & *Impact*)
* **Evaluasi Kualitas Klaster:**
  * Menentukan jumlah klaster optimal ($K$) menggunakan ***Elbow Method*** (penurunan inersia/WCSS) dan ***Silhouette Score*** (kerapian serta keterpisahan antar-klaster).
  * Menghasilkan visualisasi **PCA 2D** yang memperlihatkan batas antar-klaster secara jelas.
* **Profil Karakteristik & Dampak Institusi:**
  * Terbentuknya profil jelas tiap klaster (misalnya: Klaster Risiko Tinggi ditandai oleh *screen time* > 9 jam, tidur < 5,5 jam, dan tekanan akademik/finansial tinggi).
  * Konsep purwarupa (*prototype*) sistem pemetaan mandiri mahasiswa sekaligus *dashboard* analitik anonim bagi Universitas, Fakultas, Prodi, dan BK untuk evaluasi akademik serta perancangan seminar edukasi.

---

### Slide 8: Penutup
* **Kesimpulan Singkat:**
  * Penerapan ***Unsupervised Learning* (*K-Means Clustering*)** pada 10.000 data mahasiswa Indonesia memungkinkan pemetaan profil kerentanan kesehatan mental secara objektif, etis, dan anonim.
  * Sinergi manfaat di level **individu** (*self-screening*) dan **institusi** (evaluasi Prodi/Fakultas/BK berbasis data agregat anonim) mewujudkan perlindungan mahasiswa yang proaktif dan berbasis data (*Data-Driven Student Care*).
* **Penutup:**
  * **Terima Kasih** atas perhatiannya.
  * **Sesi Diskusi & Tanya Jawab** (Kelompok 5 — S1 Informatika, Universitas Ma'soem).
