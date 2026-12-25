import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import nsdecls, qn

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'''
        <w:tcMar {nsdecls("w")}>
            <w:top w:w="{top}" w:type="dxa"/>
            <w:bottom w:w="{bottom}" w:type="dxa"/>
            <w:left w:w="{left}" w:type="dxa"/>
            <w:right w:w="{right}" w:type="dxa"/>
        </w:tcMar>
    ''')
    tcPr.append(tcMar)

def add_heading_with_spacing(doc, text, level=1):
    h = doc.add_paragraph()
    h.paragraph_format.keep_with_next = True
    run = h.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.bold = True
    run.font.color.rgb = RGBColor(0, 0, 0)
    
    if level == 1:
        run.font.size = Pt(13)
        h.paragraph_format.space_before = Pt(14)
        h.paragraph_format.space_after = Pt(6)
        h.alignment = WD_ALIGN_PARAGRAPH.LEFT
    elif level == 2:
        run.font.size = Pt(12)
        h.paragraph_format.space_before = Pt(10)
        h.paragraph_format.space_after = Pt(4)
        h.alignment = WD_ALIGN_PARAGRAPH.LEFT
    elif level == 3:
        run.font.size = Pt(12)
        run.font.italic = True
        h.paragraph_format.space_before = Pt(8)
        h.paragraph_format.space_after = Pt(3)
        h.alignment = WD_ALIGN_PARAGRAPH.LEFT
    return h

def add_body_paragraph(doc, text="", space_after=6, bold=False, italic=False):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_after = Pt(space_after)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if text:
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(12)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = RGBColor(0, 0, 0)
    return p

def add_bullet_point(doc, title, desc):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_after = Pt(4)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    
    r_title = p.add_run(title)
    r_title.font.name = 'Times New Roman'
    r_title.font.size = Pt(12)
    r_title.font.bold = True
    r_title.font.color.rgb = RGBColor(0, 0, 0)
    
    r_desc = p.add_run(f" {desc}")
    r_desc.font.name = 'Times New Roman'
    r_desc.font.size = Pt(12)
    r_desc.font.color.rgb = RGBColor(0, 0, 0)
    return p

def add_math_block(doc, formula_text, caption=""):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    
    run = p.add_run(formula_text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)
    run.font.bold = True
    run.font.italic = True
    run.font.color.rgb = RGBColor(20, 40, 80)
    
    if caption:
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_after = Pt(6)
        r_cap = p_cap.add_run(caption)
        r_cap.font.name = 'Times New Roman'
        r_cap.font.size = Pt(10)
        r_cap.font.italic = True
        r_cap.font.color.rgb = RGBColor(80, 80, 80)

def add_image_with_caption(doc, img_path, caption_text, width_inches=5.8):
    if os.path.exists(img_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(8)
        p_img.paragraph_format.space_after = Pt(4)
        run_img = p_img.add_run()
        run_img.add_picture(img_path, width=Inches(width_inches))
        
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(2)
        p_cap.paragraph_format.space_after = Pt(10)
        run_cap = p_cap.add_run(caption_text)
        run_cap.font.name = 'Times New Roman'
        run_cap.font.size = Pt(10.5)
        run_cap.font.italic = True
        run_cap.font.bold = True
        run_cap.font.color.rgb = RGBColor(50, 50, 50)

def build_report():
    doc = docx.Document()
    
    # Set standard margins (2.54 cm / 1 inch)
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        section.page_width = Inches(8.27)  # A4
        section.page_height = Inches(11.69)
        
    # ==========================
    # HALAMAN COVER
    # ==========================
    p_title1 = doc.add_paragraph()
    p_title1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title1.paragraph_format.space_before = Pt(20)
    p_title1.paragraph_format.space_after = Pt(4)
    r1 = p_title1.add_run("ANALISIS CARA KERJA ALGORITMA SUPERVISED LEARNING")
    r1.font.name = 'Times New Roman'
    r1.font.size = Pt(15)
    r1.font.bold = True

    p_title2 = doc.add_paragraph()
    p_title2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title2.paragraph_format.space_after = Pt(8)
    r2 = p_title2.add_run("ALGORITMA NAIVE BAYES")
    r2.font.name = 'Times New Roman'
    r2.font.size = Pt(16)
    r2.font.bold = True
    r2.font.color.rgb = RGBColor(27, 85, 155)

    p_mk = doc.add_paragraph()
    p_mk.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_mk.paragraph_format.space_after = Pt(80)
    r_mk = p_mk.add_run("MATA KULIAH: MACHINE LEARNING")
    r_mk.font.name = 'Times New Roman'
    r_mk.font.size = Pt(13)
    r_mk.font.bold = True

    p_oleh = doc.add_paragraph()
    p_oleh.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_oleh.paragraph_format.space_after = Pt(6)
    r_oleh = p_oleh.add_run("Disusun Oleh:")
    r_oleh.font.name = 'Times New Roman'
    r_oleh.font.size = Pt(12)

    p_kel = doc.add_paragraph()
    p_kel.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_kel.paragraph_format.space_after = Pt(16)
    r_kel = p_kel.add_run("Kelompok 5")
    r_kel.font.name = 'Times New Roman'
    r_kel.font.size = Pt(13)
    r_kel.font.bold = True

    members = [
        "Hasbi As Shiddiq\t(NIM: ....................)",
        "Rizky Septian\t(NIM: ....................)",
        "Irham Muhamad Syam\t(NIM: ....................)",
        "Rachman Fauzy\t(NIM: ....................)"
    ]
    for m in members:
        p_mem = doc.add_paragraph()
        p_mem.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_mem.paragraph_format.line_spacing = 1.15
        p_mem.paragraph_format.space_after = Pt(3)
        rm = p_mem.add_run(m)
        rm.font.name = 'Times New Roman'
        rm.font.size = Pt(12)

    # Empty spacing before footer
    p_space = doc.add_paragraph()
    p_space.paragraph_format.space_after = Pt(120)

    inst_lines = [
        ("PROGRAM STUDI S1 INFORMATIKA", 13, True),
        ("FAKULTAS TEKNIK", 13, True),
        ("UNIVERSITAS MA'SOEM", 14, True),
        ("SUMEDANG", 12, False),
        ("2026/2027", 12, False)
    ]
    for txt, sz, bld in inst_lines:
        p_inst = doc.add_paragraph()
        p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_inst.paragraph_format.line_spacing = 1.15
        p_inst.paragraph_format.space_after = Pt(2)
        r_inst = p_inst.add_run(txt)
        r_inst.font.name = 'Times New Roman'
        r_inst.font.size = Pt(sz)
        r_inst.font.bold = bld

    doc.add_page_break()

    # ==========================
    # 1. PENDAHULUAN DAN LATAR BELAKANG
    # ==========================
    add_heading_with_spacing(doc, "1. Pendahuluan dan Latar Belakang", level=1)
    
    add_heading_with_spacing(doc, "1.1 Definisi Algoritma", level=2)
    add_body_paragraph(doc, 
        "Naive Bayes merupakan salah satu algoritma fundamental dalam paradigma Supervised Learning (pembelajaran terbimbing) "
        "yang secara spesifik digunakan untuk tugas klasifikasi (Classification). Algoritma ini bekerja berdasarkan prinsip probabilitas "
        "dengan menerapkan Teorema Bayes (Bayes' Theorem). Landasan utama yang membedakan Naive Bayes dari pengklasifikasi probabilistik "
        "lainnya adalah penyematan asumsi independensi fitur bersyarat (class-conditional independence). Kata 'Naive' (naif/lugu) "
        "disematkan karena algoritma ini mengasumsikan secara mutlak bahwa setiap fitur atau prediktor dalam dataset bersifat independen "
        "(saling bebas) satu sama lain terhadap variabel target/kelas, meskipun dalam dunia nyata fitur-fitur tersebut sangat mungkin "
        "memiliki korelasi atau keterikatan tersembunyi.")
    
    add_body_paragraph(doc, 
        "Meskipun menggunakan asumsi independensi yang sangat sederhana dan sering kali tidak realistis dalam konteks empiris, Naive Bayes "
        "terbukti secara matematis dan praktis memiliki kinerja yang luar biasa handal, sangat cepat, dan akurat pada berbagai persoalan "
        "klasifikasi kompleks, khususnya pada pemrosesan teks berdimensi tinggi (high-dimensional text classification), penyaringan spam, "
        "analisis sentimen, hingga diagnosis medis awal.")

    add_heading_with_spacing(doc, "1.2 Sejarah dan Tokoh Penemu", level=2)
    add_body_paragraph(doc, 
        "Akar konseptual dari algoritma ini bertumpu pada Teorema Bayes, yang dirumuskan oleh Thomas Bayes (1701–1761), seorang "
        "filsuf dan pendeta Presbiterian asal Inggris. Makalah monumentalnya yang berjudul 'An Essay towards solving a Problem in the "
        "Doctrine of Chances' dipresentasikan secara anumerta kepada Royal Society pada tahun 1763 oleh sahabat karibnya, Richard Price. "
        "Formulasi matematis Teorema Bayes yang kita kenal dan gunakan secara universal hari ini disempurnakan dan diformalkan secara terpisah "
        "oleh matematikawan Prancis terkemuka, Pierre-Simon Laplace, pada tahun 1774.")
    
    add_body_paragraph(doc, 
        "Pemanfaatan Teorema Bayes dalam ranah komputasi dan klasifikasi otomatis dipelopori pada dekade 1960-an, terutama melalui karya "
        "M. E. Maron (1961) yang menerapkan penalaran probabilistik untuk klasifikasi dokumen teks dan temu balik informasi (information retrieval). "
        "Pada pertengahan era 1990-an hingga awal 2000-an, popularitas Naive Bayes melesat tajam seiring pesatnya perkembangan internet, "
        "di mana algoritma ini diadopsi secara massal sebagai fondasi utama filter anti-spam email generasi pertama (seperti sistem SpamAssassin "
        "dan filter email berbasis Naive Bayes yang dirancang oleh Paul Graham pada tahun 2002 melalui esainya 'A Plan for Spam').")

    add_heading_with_spacing(doc, "1.3 Analogi Sederhana dalam Kehidupan Sehari-hari", level=2)
    add_body_paragraph(doc, 
        "Agar konsep Naive Bayes mudah dipahami oleh masyarakat awam, cara kerjanya dapat diilustrasikan melalui dua analogi intuitif berikut:")
    
    add_bullet_point(doc, "Analogi Diagnosis Dokter:", 
        "Bayangkan seorang dokter yang memeriksa seorang pasien untuk menentukan apakah pasien menderita influenza atau sekadar kelelahan biasa. "
        "Pasien datang dengan membawa tiga keluhan (fitur): demam tinggi, batuk berdahak, dan sakit kepala. Cara berpikir Naive Bayes adalah "
        "dokter tersebut memeriksa seberapa besar peluang orang sakit flu mengalami demam tinggi, seberapa besar peluang orang flu batuk, "
        "dan seberapa besar peluang orang flu mengalami sakit kepala. Naive Bayes menganggap ketiga gejala tersebut memberikan petunjuk secara "
        "mandiri (independen). Dokter kemudian mengalikan peluang masing-masing gejala tersebut bersama dengan frekuensi penyakit flu di masyarakat "
        "(prior probability). Penyakit yang menghasilkan total nilai probabilitas gabungan tertinggi akan dipilih sebagai diagnosis akhir.")
    
    add_bullet_point(doc, "Analogi Mengidentifikasi Buah:", 
        "Misalkan kita diminta menebak jenis buah dalam sebuah wadah tertutup hanya berdasarkan tiga karakteristik: warna oranye, bentuk bulat, "
        "dan diameter 8 cm. Naive Bayes akan mengkaji: 'Seberapa besar kemungkinan buah jeruk berwarna oranye?', 'Seberapa besar kemungkinan jeruk berbentuk bulat?', "
        "dan 'Seberapa besar kemungkinan jeruk berdiameter 8 cm?'. Algoritma tidak memusingkan hubungan biologis antara bentuk bulat dengan warna oranye; "
        "ia hanya mengalikan probabilitas masing-masing karakteristik secara terpisah untuk setiap kandidat buah (misal: jeruk, apel, atau tomat) "
        "dan menetapkan bahwa buah tersebut adalah jeruk karena probabilitas posteriornya paling dominan.")

    # ==========================
    # 2. TEORI DAN KONSEP MATEMATIS
    # ==========================
    add_heading_with_spacing(doc, "2. Teori dan Konsep Matematis", level=1)
    
    add_heading_with_spacing(doc, "2.1 Prinsip Kerja Utama", level=2)
    add_body_paragraph(doc, 
        "Naive Bayes merupakan model klasifikasi generatif (generative model). Berbeda dengan model diskriminatif seperti Logistic Regression "
        "atau SVM yang secara langsung mencari garis pemisah antar kelas P(C|X), Naive Bayes memodelkan distribusi data gabungan P(X, C) "
        "dengan mempelajari bagaimana data fitur dihasilkan untuk setiap kelas P(X|C) serta frekuensi alami dari setiap kelas P(C).")
    
    add_body_paragraph(doc, 
        "Siklus kerja Naive Bayes terbagi menjadi dua tahapan utama:")
    add_bullet_point(doc, "Tahap Pelatihan (Training Process):", 
        "Model membaca seluruh dataset latih untuk menghitung frekuensi statistik dasar tanpa iterasi optimasi bobot (non-iterative). "
        "Model menghitung Prior Probability P(C) untuk setiap label target, serta parameter Likelihood P(xi|C) untuk setiap fitur xi terhadap "
        "masing-masing kelas C. Karena hanya berupa operasi penghitungan frekuensi atau estimasi mean dan varians, proses pelatihan Naive Bayes "
        "berjalan dalam kompleksitas linier O(N * d), di mana N adalah jumlah sampel dan d adalah jumlah fitur.")
    
    add_bullet_point(doc, "Tahap Prediksi (Prediction / Inference Process):", 
        "Ketika data pengujian baru X = (x1, x2, ..., xd) dimasukkan, model mengevaluasi probabilitas kemunculan fitur-fitur tersebut pada "
        "masing-masing kelas yang mungkin, mengalikannya dengan Prior kelas tersebut, dan menetapkan kelas yang menghasilkan nilai probabilitas "
        "tertinggi sebagai hasil prediksi akhir melalui aturan Maximum A Posteriori (MAP).")

    add_heading_with_spacing(doc, "2.2 Formulasi Teorema Bayes dan Asumsi Independensi Naif", level=2)
    add_body_paragraph(doc, 
        "Teorema Bayes menyatakan hubungan matematis fundamental antara probabilitas bersyarat dari dua kejadian acak C (kelas/kategori) "
        "dan X (vektor fitur data masukan):")
    
    add_math_block(doc, "P(C | X) = ( P(X | C) * P(C) ) / P(X)", 
                   "Persamaan 1: Teorema Bayes Dasar")

    add_body_paragraph(doc, "Di mana komponen-komponen persamaan di atas didefinisikan sebagai berikut:")
    add_bullet_point(doc, "P(C | X) - Posterior Probability:", 
        "Probabilitas bahwa sampel data tergolong ke dalam kelas C setelah mengamati sekumpulan nilai fitur X.")
    add_bullet_point(doc, "P(X | C) - Likelihood:", 
        "Probabilitas atau fungsi kemungkinan mengamati vektor fitur X jika diketahui kelas asalnya adalah C.")
    add_bullet_point(doc, "P(C) - Prior Probability:", 
        "Probabilitas awal kemunculan kelas C sebelum adanya informasi atau observasi fitur X, biasanya dihitung dari proporsi kelas C pada data latih.")
    add_bullet_point(doc, "P(X) - Marginal Probability / Evidence:", 
        "Probabilitas total mengamati fitur X di seluruh ruang kelas yang mungkin, dirumuskan sebagai sigma_k [P(X|Ck) * P(Ck)]. Nilai ini konstan "
        "untuk seluruh kelas sehingga berfungsi murni sebagai faktor normalisasi.")

    add_image_with_caption(doc, "visualisasi_konsep_bayes.png", 
                           "Gambar 1: Struktur Dekomposisi Teorema Bayes dan Alur Formulasi Naive Bayes", width_inches=6.0)

    add_body_paragraph(doc, 
        "Tantangan komputasi muncul pada pemodelan Likelihood P(X | C) ketika jumlah fitur d bertambah besar. Vektor fitur terdiri dari "
        "X = (x1, x2, ..., xd). Untuk menghitung probabilitas gabungan P(x1, x2, ..., xd | C) secara eksak, dibutuhkan dataset berukuran astronomis "
        "agar seluruh kombinasi nilai fitur terwakili (kutukan dimensionalitas / curse of dimensionality).")
    
    add_body_paragraph(doc, 
        "Di sinilah letak inovasi 'Naif' dari Naive Bayes. Algoritma ini memberlakukan asumsi independensi kondisional kelas, yang menyatakan "
        "bahwa keberadaan nilai suatu fitur xi tidak dipengaruhi oleh keberadaan fitur xj lainnya jika kelas C telah diketahui. Dengan asumsi ini, "
        "distribusi probabilitas bersama dapat difaktorkan secara sederhana menjadi perkalian probabilitas individu:")

    add_math_block(doc, "P(X | C) = P(x1, x2, ..., xd | C) = P(x1 | C) * P(x2 | C) * ... * P(xd | C) = PROD_{i=1}^d P(xi | C)", 
                   "Persamaan 2: Asumsi Independensi Bersyarat Naif")

    add_heading_with_spacing(doc, "2.3 Aturan Keputusan Maximum A Posteriori (MAP) dan Log-Likelihood", level=2)
    add_body_paragraph(doc, 
        "Dalam proses penentuan kelas target akhir (y_hat), nilai penyebut P(X) dapat diabaikan karena nilainya identik untuk semua kandidat kelas C. "
        "Dengan demikian, klasifikasi dilakukan dengan mencari kelas c yang memaksimalkan probabilitas posterior, yang dikenal sebagai prinsip "
        "Maximum A Posteriori (MAP):")

    add_math_block(doc, "y_hat = argmax_{c in C} [ P(C=c) * PROD_{i=1}^d P(xi | C=c) ]", 
                   "Persamaan 3: Aturan Keputusan MAP (Maximum A Posteriori)")

    add_body_paragraph(doc, 
        "Dalam implementasi komputer, pengalian beruntun dari puluhan atau ribuan nilai probabilitas bersyarat (yang bernilai antara 0 dan 1) "
        "akan mengakibatkan fenomena aritmetika berbahaya yang disebut floating-point underflow (angka probabilitas menjadi sangat mendekati nol "
        "hingga dibulatkan menjadi nol murni oleh prosesor komputer). Untuk mengatasi kendala ini, fungsi objektif selalu diubah ke dalam bentuk "
        "Log-Likelihood menggunakan sifat logaritma alami (ln atau log):")

    add_math_block(doc, "y_hat = argmax_{c in C} [ log P(C=c) + SUM_{i=1}^d log P(xi | C=c) ]", 
                   "Persamaan 4: Formulasi Log-Likelihood Naive Bayes")

    add_body_paragraph(doc, 
        "Transformasi logaritma ini memiliki sifat mempertahankan keterurutan monotonik (monotonic property), sehingga kelas yang memaksimalkan "
        "penjumlahan log-probabilitas dijamin persis sama dengan kelas yang memaksimalkan perkalian probabilitas aslinya, sembari secara efektif "
        "mengubah operasi perkalian yang berat dan rentan menjadi operasi penjumlahan numerik yang stabil dan cepat.")

    add_heading_with_spacing(doc, "2.4 Penanganan Zero Frequency Problem (Laplace Smoothing)", level=2)
    add_body_paragraph(doc, 
        "Kelemahan matematis fatal pada Naive Bayes muncul ketika sebuah kata atau nilai fitur tertentu dalam data uji belum pernah muncul pada "
        "data latih untuk kelas tertentu. Akibatnya, P(xi | C) bernilai 0. Karena rumus Teorema Bayes melibatkan perkalian beruntun, kemunculan satu saja "
        "nilai nol akan meruntuhkan seluruh perhitungan probabilitas kelas tersebut menjadi nol mutlak:")

    add_math_block(doc, "Jika terdapat satu P(xk | C) = 0, maka PROD P(xi | C) = 0", 
                   "Persamaan 5: Kasus Zero Probability")

    add_body_paragraph(doc, 
        "Untuk mencegah pembatalan mutlak ini, digunakan teknik regulasi probabilitas yang disebut Laplace Smoothing (atau Additive Smoothing). "
        "Teknik ini menambahkan konstanta penghalus alpha (umumnya alpha = 1) ke pembilang frekuensi dan alpha * |V| ke penyebut, di mana |V| adalah "
        "jumlah total fitur unik (ukuran kosakata):")

    add_math_block(doc, "P(w | C) = ( N_{wc} + alpha ) / ( N_c + alpha * |V| )", 
                   "Persamaan 6: Estimasi Probabilitas dengan Laplace Smoothing (alpha = 1)")

    add_body_paragraph(doc, 
        "Dengan Laplace Smoothing, setiap fitur memiliki probabilitas dasar yang sangat kecil namun tidak pernah bernilai nol murni, sehingga model "
        "tetap dapat mengevaluasi bukti-bukti dari fitur lainnya secara adil dan tangguh.")

    add_heading_with_spacing(doc, "2.5 Varian-Varian Naive Bayes Berdasarkan Karakteristik Data", level=2)
    add_body_paragraph(doc, 
        "Pemilihan model Naive Bayes sangat bergantung pada jenis distribusi data input yang digunakan. Terdapat tiga varian arsitektur utama:")

    add_bullet_point(doc, "1. Gaussian Naive Bayes:", 
        "Digunakan saat fitur data bersifat numerik kontinu (continuous real numbers), seperti suhu, tekanan darah, tinggi badan, atau harga. "
        "Model mengasumsikan bahwa fitur berdistribusi normal (Gaussian) pada setiap kelas. Probabilitas likelihood dihitung menggunakan fungsi "
        "densitas probabilitas Gaussian dengan parameter mean (mu) dan varians (sigma^2) yang dihitung dari data latih:")
    add_math_block(doc, "P(xi | C=c) = (1 / sqrt(2 * pi * sigma_{ci}^2)) * exp( - (xi - mu_{ci})^2 / (2 * sigma_{ci}^2) )", 
                   "Persamaan 7: Probability Density Function (PDF) Gaussian")

    add_bullet_point(doc, "2. Multinomial Naive Bayes:", 
        "Sangat ideal untuk data diskret yang merepresentasikan frekuensi kemunculan (word count / token frequency), seperti jumlah kemunculan "
        "kata dalam dokumen teks. Varian ini menjadi standar industri dalam klasifikasi teks dan Natural Language Processing (NLP).")

    add_bullet_point(doc, "3. Bernoulli Naive Bayes:", 
        "Didesain untuk data diskret biner (0 atau 1) yang merepresentasikan ada atau tidaknya suatu fitur (presence/absence), bukan frekuensinya. "
        "Sangat efektif pada analisis dokumen teks pendek di mana keberadaan suatu kata kunci tertentu lebih menentukan daripada jumlah kemunculannya.")

    add_image_with_caption(doc, "visualisasi_gaussian_nb.png", 
                           "Gambar 2: (A) Estimasi Densitas Fitur 1D Gaussian dan Titik Keputusan; (B) Decision Boundary 2D Gaussian Naive Bayes", width_inches=6.2)

    add_heading_with_spacing(doc, "2.6 Parameter dan Hyperparameter Penting", level=2)
    add_body_paragraph(doc, 
        "Salah satu keunggulan terbesar Naive Bayes adalah sifatnya yang tidak membutuhkan proses penyetelan hyperparameter yang rumit "
        "(minimal hyperparameter tuning). Parameter dan hyperparameter yang terlibat dirangkum pada Tabel 1 berikut:")

    # Table 1: Parameters and Hyperparameters
    table = doc.add_table(rows=5, cols=4)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    headers = ["Komponen", "Jenis", "Varian Terkait", "Fungsi dan Keterangan"]
    col_widths = [Inches(1.3), Inches(1.0), Inches(1.4), Inches(2.5)]

    hdr_cells = table.rows[0].cells
    for i, h_text in enumerate(headers):
        hdr_cells[i].text = h_text
        set_cell_background(hdr_cells[i], "1F497D")
        set_cell_margins(hdr_cells[i], top=120, bottom=120, left=150, right=150)
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in p.runs:
            run.font.name = 'Times New Roman'
            run.font.size = Pt(10.5)
            run.font.bold = True
            run.font.color.rgb = RGBColor(255, 255, 255)

    data_rows = [
        ("Prior P(C)", "Parameter Internal", "Semua Varian", "Dihitung otomatis dari rasio sampel tiap kelas pada data latih (atau diatur manual jika terdapat ketidakseimbangan kelas ekstrim)."),
        ("Mean (mu) & Var (sigma^2)", "Parameter Internal", "Gaussian NB", "Dihitung dari rata-rata dan dispersi empiris sampel data tiap kelas untuk membentuk kurva distribusi normal."),
        ("Alpha (Smoothing)", "Hyperparameter", "Multinomial & Bernoulli NB", "Faktor penghalusan Laplace (umumnya bernilai 1.0) untuk menghindari masalah zero probability pada fitur yang belum pernah diobservasi."),
        ("var_smoothing", "Hyperparameter", "Gaussian NB", "Porsi varians terbesar dari seluruh fitur yang ditambahkan ke varians untuk stabilitas kalkulasi numerik (mencegah pembagian nol).")
    ]

    for row_idx, data in enumerate(data_rows, start=1):
        row_cells = table.rows[row_idx].cells
        bg_col = "F2F5F9" if row_idx % 2 == 1 else "FFFFFF"
        for col_idx, cell_value in enumerate(data):
            row_cells[col_idx].text = cell_value
            set_cell_background(row_cells[col_idx], bg_col)
            set_cell_margins(row_cells[col_idx], top=100, bottom=100, left=120, right=120)
            p = row_cells[col_idx].paragraphs[0]
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_after = Pt(2)
            if col_idx in [0, 1]:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for run in p.runs:
                run.font.name = 'Times New Roman'
                run.font.size = Pt(10)
                if col_idx == 0:
                    run.font.bold = True

    p_tbl_cap = doc.add_paragraph()
    p_tbl_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_tbl_cap.paragraph_format.space_before = Pt(4)
    p_tbl_cap.paragraph_format.space_after = Pt(12)
    r_tcap = p_tbl_cap.add_run("Tabel 1: Ringkasan Parameter dan Hyperparameter pada Algoritma Naive Bayes")
    r_tcap.font.name = 'Times New Roman'
    r_tcap.font.size = Pt(10)
    r_tcap.font.italic = True
    r_tcap.font.bold = True

    # ==========================
    # 3. KELEBIHAN DAN KEKURANGAN
    # ==========================
    add_heading_with_spacing(doc, "3. Kelebihan dan Kekurangan", level=1)
    
    add_heading_with_spacing(doc, "3.1 Kelebihan Algoritma", level=2)
    add_body_paragraph(doc, 
        "Naive Bayes memiliki serangkaian keunggulan kompetitif yang membuatnya tetap relevan dan populer di era komputasi modern:")
    
    add_bullet_point(doc, "1. Efisiensi Komputasi Sangat Tinggi (Fast Training & Inference):", 
        "Karena tidak memerlukan optimasi numerik berulang (seperti gradient descent) melainkan hanya agregasi statistik langsung, waktu "
        "pelatihan Naive Bayes hanya membutuhkan kompleksitas linier O(N * d). Model ini dapat dilatih pada jutaan baris data dalam hitungan detik.")
    
    add_bullet_point(doc, "2. Performa Luar Biasa pada Data Berdimensi Tinggi:", 
        "Pada kasus klasifikasi teks di mana jumlah fitur (kata) dapat mencapai puluhan ribu dimensi (d >> N), Naive Bayes terbukti sangat kokoh "
        "dan tidak mudah mengalami overfitting jika dibandingkan dengan algoritma kompleks seperti Decision Tree atau Neural Network tanpa regularisasi ketat.")
    
    add_bullet_point(doc, "3. Kebutuhan Data Latih Relatif Sedikit (Sample Efficiency):", 
        "Sebagai model generatif, Naive Bayes konvergen secara asimptotik ke batas kesalahannya jauh lebih cepat daripada model diskriminatif "
        "seperti Logistic Regression. Artinya, dengan data latih yang sedikit, Naive Bayes sudah mampu menghasilkan pengklasifikasi yang stabil.")
    
    add_bullet_point(doc, "4. Tahan terhadap Fitur Tidak Relevan (Noise Tolerance):", 
        "Fitur-fitur acak yang tidak berhubungan dengan kelas sasaran akan memiliki distribusi probabilitas yang relatif merata di seluruh kelas, "
        "sehingga secara matematis pengaruhnya terhadap perkalian posterior saling meniadakan secara alami.")
    
    add_bullet_point(doc, "5. Kemudahan Interpretasi dan Debugging (White-Box Model):", 
        "Setiap keputusan prediksi dapat dilacak kembali ke nilai probabilitas bersyarat individual dari masing-masing fitur. Kita dapat dengan mudah "
        "mengetahui kata atau variabel mana yang paling berkontribusi mendorong sampel masuk ke dalam kelas tertentu.")

    add_heading_with_spacing(doc, "3.2 Kekurangan dan Kelemahan Fatal", level=2)
    add_body_paragraph(doc, 
        "Di samping keunggulannya, pengguna harus mewaspadai keterbatasan fundamental yang melekat pada algoritma ini:")
    
    add_bullet_point(doc, "1. Asumsi Independensi Bersyarat yang Sering Kali Keliru:", 
        "Dalam realitas empiris, fitur-fitur data hampir selalu saling berinteraksi dan berkorelasi. Misalnya, dalam pemrosesan teks, kemunculan kata "
        "'Machine' sangat berkorelasi dengan kata 'Learning'. Naive Bayes memperlakukan kedua kata tersebut seolah-olah muncul secara acak dan independen, "
        "sehingga melipatgandakan bobot bukti dari dua fitur yang sebenarnya membawa informasi yang redundan.")
    
    add_bullet_point(doc, "2. Kerentanan Masalah Zero Frequency:", 
        "Tanpa penerapan Laplace Smoothing yang tepat, nilai fitur baru yang tidak muncul pada fase pelatihan akan menyebabkan probabilitas keseluruhan "
        "runtuh menjadi nol murni, menghapus pertimbangan seluruh fitur lainnya yang ada pada sampel tersebut.")
    
    add_bullet_point(doc, "3. Kalibrasi Probabilitas yang Buruk (Poor Probability Calibration):", 
        "Meskipun keputusan kelas hasil prediksi (ranking) Naive Bayes sering kali sangat akurat, nilai probabilitas kuantitatif output-nya (misal: 0.9999 "
        "atau 0.0001) cenderung terdistorsi menjadi terlalu optimis atau terlalu ekstrim mendekati 0 atau 1 akibat efek perkalian probabilitas berulang. "
        "Oleh karena itu, output probabilitas Naive Bayes tidak boleh ditafsirkan sebagai nilai peluang absolut tanpa proses kalibrasi lanjutan (seperti Platt Scaling).")
    
    add_bullet_point(doc, "4. Keterbatasan dalam Menangkap Pola Non-Linier Kompleks:", 
        "Naive Bayes memisahkan kelas secara linier dalam ruang log-likelihood (atau kuadratik pada varian Gaussian dengan varians tak sama). Model ini "
        "tidak memiliki kemampuan untuk menangkap interaksi multi-fitur yang rumit seperti yang dapat dilakukan oleh Random Forest atau Deep Neural Networks.")

    # ==========================
    # 4. CONTOH PENERAPAN DI DUNIA NYATA
    # ==========================
    add_heading_with_spacing(doc, "4. Contoh Penerapan di Dunia Nyata", level=1)
    
    add_heading_with_spacing(doc, "4.1 Studi Kasus Industri Nyata", level=2)
    add_body_paragraph(doc, 
        "Algoritma Naive Bayes secara luas diimplementasikan pada infrastruktur teknologi global di berbagai domain industri kritikal:")
    
    add_bullet_point(doc, "Studi Kasus 1: Penyaringan Email Spam (Spam Filtering) di Industri Telekomunikasi & Email Service Provider:", 
        "Layanan email komersial berskala masif seperti Google Gmail, Yahoo Mail, dan piranti lunak open-source SpamAssassin secara historis "
        "mengandalkan Naive Bayes sebagai lini pertahanan pertama (first-line filter). Sistem menganalisis kemunculan kata kunci berisiko tinggi "
        "(seperti 'promo', 'gratis', 'transfer dana', 'klik link ini', 'viagra') bersamaan dengan header email. Berkat kecepatan inferensinya "
        "yang berorde sub-milidetik, sistem mampu menyaring miliaran email harian yang masuk secara real-time tanpa membebani latensi server.")
    
    add_bullet_point(doc, "Studi Kasus 2: Analisis Sentimen Konsumen dan Monitoring Media Sosial (E-Commerce & Branding):", 
        "Platform e-commerce (seperti Tokopedia, Shopee, Amazon) dan agensi analitik media sosial memproses jutaan ulasan produk atau cuitan Twitter/X "
        "secara otomatis. Multinomial Naive Bayes digunakan untuk mengklasifikasikan opini publik ke dalam sentimen Positif, Netral, atau Negatif. "
        "Kemampuannya mengatasi representasi sparse matrix (TF-IDF atau bag-of-words) yang sangat besar memungkinkan perusahaan memantau kepuasan "
        "pelanggan terhadap peluncuran produk baru secara cepat.")
    
    add_bullet_point(doc, "Studi Kasus 3: Triase Medis Cepat dan Diagnosis Pendukung di Layanan Kesehatan:", 
        "Dalam sistem pendukung keputusan klinis (Clinical Decision Support System / CDSS), Naive Bayes dimanfaatkan untuk melakukan triase awal "
        "terhadap riwayat gejala pasien gawat darurat. Model mengevaluasi catatan rekam medis (tanda vital, hasil lab, gejala klinis) untuk menghitung "
        "peluang penyakit menular secara cepat sehingga dokter dapat memprioritaskan pasien berisiko tinggi sebelum hasil laboratorium lanjutan selesai.")

    add_heading_with_spacing(doc, "4.2 Karakteristik Dataset yang Ideal untuk Naive Bayes", level=2)
    add_body_paragraph(doc, 
        "Naive Bayes menunjukkan efektivitas maksimum saat diaplikasikan pada dataset dengan profil karakteristik berikut:")
    
    add_bullet_point(doc, "Data Berbasis Teks atau Kosakata Tinggi (High-Dimensional Bag-of-Words):", 
        "Dataset di mana jumlah fitur (d) ribuan hingga puluhan ribu namun sebagian besar bernilai nol (sparse matrix), seperti teks dokumen, ulasan, atau artikel.")
    add_bullet_point(doc, "Data Kategorikal dengan Multi-Kelas (Categorical Features):", 
        "Fitur diskret yang memiliki banyak tingkat kategori, di mana penghitungan probabilitas frekuensi kemunculan relatif mudah dan presisi.")
    add_bullet_point(doc, "Dataset dengan Keterbatasan Sampel Latih (Low Sample-to-Feature Ratio):", 
        "Kondisi di mana jumlah sampel N terbatas namun dimensi d sangat tinggi, di mana algoritma diskriminatif yang rumit cenderung mengalami overfitting.")
    add_bullet_point(doc, "Lingkungan Sistem Real-Time dan Resource-Constrained:", 
        "Aplikasi yang menuntut latensi inferensi super rendah pada perangkat mobile, sistem embedded, atau pemrosesan streaming data masif.")

    # ==========================
    # 5. KESIMPULAN DAN REKOMENDASI
    # ==========================
    add_heading_with_spacing(doc, "5. Kesimpulan dan Rekomendasi", level=1)
    
    add_heading_with_spacing(doc, "5.1 Kesimpulan", level=2)
    add_body_paragraph(doc, 
        "Berdasarkan analisis teoritis, formulasi matematis, dan studi empiris yang telah diuraikan, dapat disimpulkan bahwa:")
    add_bullet_point(doc, "Kesederhanaan yang Tangguh:", 
        "Meskipun dibangun atas dasar asumsi independensi fitur yang naif dan jarang terpenuhi secara sempurna di alam nyata, Naive Bayes terbukti "
        "mampu memberikan performa klasifikasi yang sangat kompetitif, stabil, dan tangguh terhadap noise.")
    add_bullet_point(doc, "Efisiensi Operasional Tanpa Tanding:", 
        "Dengan kompleksitas waktu O(N * d) dan komputasi tanpa optimasi gradien, Naive Bayes merupakan salah satu algoritma tercepat di dunia "
        "Machine Learning, baik dalam fase pelatihan maupun inferensi.")
    add_bullet_point(doc, "Baseline Klasifikasi Terbaik:", 
        "Naive Bayes berfungsi sebagai gold standard untuk model baseline dalam setiap proyek klasifikasi teks, NLP, atau data berdimensi tinggi "
        "sebelum praktisi memutuskan untuk beralih ke model yang lebih rumit dan boros daya komputasi.")

    add_heading_with_spacing(doc, "5.2 Rekomendasi Pemilihan Algoritma", level=2)
    add_body_paragraph(doc, 
        "Dalam menentukan strategi pemilihan model pada permasalahan machine learning, praktisi direkomendasikan untuk:")
    add_bullet_point(doc, "Pilihlah Naive Bayes apabila:", 
        "(1) Anda bekerja dengan data teks, pemrosesan bahasa alami (NLP), atau data kategorikal berdimensi tinggi; "
        "(2) Waktu pelatihan dan respon inferensi dituntut terjadi secara instan (real-time streaming); "
        "(3) Sumber daya komputasi memori dan CPU sangat terbatas; atau "
        "(4) Jumlah sampel data latih yang tersedia relatif kecil.")
    add_bullet_point(doc, "Pertimbangkan Algoritma Lain (seperti SVM, Random Forest, atau Gradient Boosting) apabila:", 
        "(1) Terdapat korelasi atau interaksi non-linier yang sangat erat dan kompleks antar fitur yang menentukan hasil klasifikasi; "
        "(2) Anda memerlukan kalibrasi estimasi probabilitas yang sangat presisi (bukan sekadar prediksi ranking label terbaik); atau "
        "(3) Skala dataset numerik tabular kontinu sangat besar dengan interaksi multivariat yang mendalam.")

    # ==========================
    # 6. DAFTAR PUSTAKA
    # ==========================
    add_heading_with_spacing(doc, "6. Daftar Pustaka", level=1)
    
    references = [
        "Bayes, T. (1763). 'An Essay towards solving a Problem in the Doctrine of Chances.' Philosophical Transactions of the Royal Society of London, 53, 370–418.",
        "Hastie, T., Tibshirani, R., & Friedman, J. (2009). The Elements of Statistical Learning: Data Mining, Inference, and Prediction (2nd ed.). New York: Springer-Verlag.",
        "Maron, M. E. (1961). 'Automatic Indexing: An Experimental Inquiry.' Journal of the ACM (JACM), 8(3), 404–417.",
        "McCallum, A., & Nigam, K. (1998). 'A comparison of event models for Naive Bayes text classification.' AAAI-98 Workshop on Learning for Text Categorization, 752, 41–48.",
        "Mitchell, T. M. (1997). Machine Learning. New York: McGraw-Hill Education.",
        "Russell, S., & Norvig, P. (2020). Artificial Intelligence: A Modern Approach (4th ed.). Hoboken: Pearson Education.",
        "Zhang, H. (2004). 'The optimality of Naive Bayes.' Proceedings of the Seventeenth International Florida Artificial Intelligence Research Society Conference (FLAIRS 2004), 562–567."
    ]
    
    for ref in references:
        p_ref = doc.add_paragraph()
        p_ref.paragraph_format.line_spacing = 1.15
        p_ref.paragraph_format.space_after = Pt(6)
        p_ref.paragraph_format.left_indent = Inches(0.5)
        p_ref.paragraph_format.first_line_indent = Inches(-0.5)
        p_ref.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        r_ref = p_ref.add_run(ref)
        r_ref.font.name = 'Times New Roman'
        r_ref.font.size = Pt(11)

    output_filename = "Laporan Analisis Algoritma Machine Learning - Kelompok 5 Naive Bayes.docx"
    doc.save(output_filename)
    print(f"Report successfully generated and saved to: {output_filename}")

if __name__ == '__main__':
    build_report()
