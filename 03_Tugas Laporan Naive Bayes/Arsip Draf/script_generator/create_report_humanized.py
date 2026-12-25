import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

def set_cell_margins(cell, top=120, bottom=120, left=160, right=160):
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

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def apply_apa_table_borders(table):
    """Garis formal akademik standar APA: garis atas, batas bawah header, dan garis penutup bawah."""
    tblPr = table._tbl.tblPr
    borders = parse_xml(f'''
        <w:tblBorders {nsdecls("w")}>
            <w:top w:val="single" w:sz="10" w:space="0" w:color="000000"/>
            <w:bottom w:val="single" w:sz="10" w:space="0" w:color="000000"/>
            <w:left w:val="none"/>
            <w:right w:val="none"/>
            <w:insideH w:val="none"/>
            <w:insideV w:val="none"/>
        </w:tblBorders>
    ''')
    tblPr.append(borders)
    
    for cell in table.rows[0].cells:
        tcPr = cell._tc.get_or_add_tcPr()
        tcBorders = parse_xml(f'''
            <w:tcBorders {nsdecls("w")}>
                <w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/>
            </w:tcBorders>
        ''')
        tcPr.append(tcBorders)

def apply_formal_box_borders(table):
    """Kotak batas rapi dan proporsional untuk tabel nama di cover."""
    tblPr = table._tbl.tblPr
    borders = parse_xml(f'''
        <w:tblBorders {nsdecls("w")}>
            <w:top w:val="single" w:sz="6" w:space="0" w:color="333333"/>
            <w:bottom w:val="single" w:sz="6" w:space="0" w:color="333333"/>
            <w:left w:val="single" w:sz="6" w:space="0" w:color="333333"/>
            <w:right w:val="single" w:sz="6" w:space="0" w:color="333333"/>
            <w:insideH w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>
            <w:insideV w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>
        </w:tblBorders>
    ''')
    tblPr.append(borders)

def add_heading_styled(doc, text, level=1):
    h = doc.add_paragraph()
    h.paragraph_format.keep_with_next = True
    run = h.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.bold = True
    run.font.color.rgb = RGBColor(0, 0, 0)
    
    if level == 1:
        run.font.size = Pt(14)
        h.paragraph_format.space_before = Pt(16)
        h.paragraph_format.space_after = Pt(8)
        h.alignment = WD_ALIGN_PARAGRAPH.LEFT
    elif level == 2:
        run.font.size = Pt(12)
        h.paragraph_format.space_before = Pt(12)
        h.paragraph_format.space_after = Pt(4)
        h.alignment = WD_ALIGN_PARAGRAPH.LEFT
    elif level == 3:
        run.font.size = Pt(12)
        run.font.italic = True
        h.paragraph_format.space_before = Pt(8)
        h.paragraph_format.space_after = Pt(3)
        h.alignment = WD_ALIGN_PARAGRAPH.LEFT
    return h

def add_body_paragraph(doc, text="", space_after=6, line_spacing=1.5, bold=False, italic=False):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = line_spacing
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
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(5)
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
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(6)
    
    run = p.add_run(formula_text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)
    run.font.bold = True
    run.font.italic = True
    run.font.color.rgb = RGBColor(20, 35, 75)
    
    if caption:
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_after = Pt(8)
        r_cap = p_cap.add_run(caption)
        r_cap.font.name = 'Times New Roman'
        r_cap.font.size = Pt(10)
        r_cap.font.italic = True
        r_cap.font.color.rgb = RGBColor(80, 80, 80)

def add_image_with_caption(doc, img_path, caption_text, width_inches=5.8):
    if os.path.exists(img_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(10)
        p_img.paragraph_format.space_after = Pt(4)
        run_img = p_img.add_run()
        run_img.add_picture(img_path, width=Inches(width_inches))
        
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(2)
        p_cap.paragraph_format.space_after = Pt(12)
        run_cap = p_cap.add_run(caption_text)
        run_cap.font.name = 'Times New Roman'
        run_cap.font.size = Pt(10.5)
        run_cap.font.italic = True
        run_cap.font.bold = True
        run_cap.font.color.rgb = RGBColor(50, 50, 50)

def build_humanized_report():
    doc = docx.Document()
    
    # Pengaturan Halaman: Ukuran A4, margin standar 1 inci (2.54 cm)
    section = doc.sections[0]
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    
    # Cover tanpa nomor halaman
    section.different_first_page_header_footer = True
    
    # Bersihkan footer cover
    first_page_footer = section.first_page_footer
    if first_page_footer.paragraphs:
        first_page_footer.paragraphs[0].text = ""
        
    # Footer simpel: hanya nomor halaman di tengah bawah, font hitam 11 pt
    footer = section.footer
    p_ftr = footer.paragraphs[0]
    p_ftr.text = ""
    p_ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    r_fld = p_ftr.add_run()
    fld1 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="begin"/>')
    instr = parse_xml(f'<w:instrText {nsdecls("w")} xml:space="preserve"> PAGE </w:instrText>')
    fld2 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="separate"/>')
    fld3 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="end"/>')
    r_fld._r.append(fld1)
    r_fld._r.append(instr)
    r_fld._r.append(fld2)
    r_fld._r.append(fld3)
    r_fld.font.name = 'Times New Roman'
    r_fld.font.size = Pt(11)
    r_fld.font.color.rgb = RGBColor(0, 0, 0)

    # ==========================
    # HALAMAN COVER
    # ==========================
    p_t1 = doc.add_paragraph()
    p_t1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t1.paragraph_format.space_before = Pt(10)
    p_t1.paragraph_format.space_after = Pt(4)
    r1 = p_t1.add_run("ANALISIS CARA KERJA ALGORITMA SUPERVISED LEARNING")
    r1.font.name = 'Times New Roman'
    r1.font.size = Pt(14)
    r1.font.bold = True

    p_t2 = doc.add_paragraph()
    p_t2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t2.paragraph_format.space_after = Pt(4)
    r2 = p_t2.add_run("ALGORITMA NAIVE BAYES")
    r2.font.name = 'Times New Roman'
    r2.font.size = Pt(16)
    r2.font.bold = True
    r2.font.color.rgb = RGBColor(27, 85, 155)

    p_mk = doc.add_paragraph()
    p_mk.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_mk.paragraph_format.space_after = Pt(24)
    r_mk = p_mk.add_run("MATA KULIAH: MACHINE LEARNING")
    r_mk.font.name = 'Times New Roman'
    r_mk.font.size = Pt(12)
    r_mk.font.bold = True

    p_oleh = doc.add_paragraph()
    p_oleh.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_oleh.paragraph_format.space_after = Pt(2)
    r_oleh = p_oleh.add_run("Disusun Oleh:")
    r_oleh.font.name = 'Times New Roman'
    r_oleh.font.size = Pt(12)

    p_kel = doc.add_paragraph()
    p_kel.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_kel.paragraph_format.space_after = Pt(10)
    r_kel = p_kel.add_run("Kelompok 5")
    r_kel.font.name = 'Times New Roman'
    r_kel.font.size = Pt(12.5)
    r_kel.font.bold = True

    # Tabel Anggota 2 Kolom (Nama Anggota | NIM) tanpa penomoran
    cover_table = doc.add_table(rows=5, cols=2)
    cover_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cover_table.autofit = False

    cover_col_widths = [Inches(3.3), Inches(2.2)]
    
    c_hdr = cover_table.rows[0].cells
    c_hdr[0].text = "Nama Anggota"
    c_hdr[1].text = "NIM"
    set_cell_background(c_hdr[0], "F2F2F2")
    set_cell_background(c_hdr[1], "F2F2F2")
    set_cell_margins(c_hdr[0], top=100, bottom=100, left=140, right=140)
    set_cell_margins(c_hdr[1], top=100, bottom=100, left=140, right=140)
    
    p0 = c_hdr[0].paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_h0 = p0.runs[0]
    r_h0.font.name = 'Times New Roman'
    r_h0.font.size = Pt(11)
    r_h0.font.bold = True

    p1 = c_hdr[1].paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_h1 = p1.runs[0]
    r_h1.font.name = 'Times New Roman'
    r_h1.font.size = Pt(11)
    r_h1.font.bold = True

    members_data = [
        ("Hasbi As Shiddiq", "...................."),
        ("Rizky Septian", "...................."),
        ("Irham Muhamad Syam", "...................."),
        ("Rachman Fauzy", "....................")
    ]

    for r_idx, (name, nim) in enumerate(members_data, start=1):
        row_cells = cover_table.rows[r_idx].cells
        row_cells[0].text = name
        row_cells[1].text = nim
        set_cell_margins(row_cells[0], top=90, bottom=90, left=140, right=140)
        set_cell_margins(row_cells[1], top=90, bottom=90, left=140, right=140)
        
        pn = row_cells[0].paragraphs[0]
        pn.alignment = WD_ALIGN_PARAGRAPH.LEFT
        rn = pn.runs[0]
        rn.font.name = 'Times New Roman'
        rn.font.size = Pt(11)

        p_nim = row_cells[1].paragraphs[0]
        p_nim.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r_nim = p_nim.runs[0]
        r_nim.font.name = 'Times New Roman'
        r_nim.font.size = Pt(11)

    for row in cover_table.rows:
        for idx, w in enumerate(cover_col_widths):
            row.cells[idx].width = w

    apply_formal_box_borders(cover_table)

    # Jarak sebelum logo kampus
    p_sp_logo = doc.add_paragraph()
    p_sp_logo.paragraph_format.space_before = Pt(28)
    p_sp_logo.paragraph_format.space_after = Pt(4)
    p_sp_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Logo Universitas Ma'soem
    logo_path = os.path.join("extracted_template_media", "image1.jpeg")
    if os.path.exists(logo_path):
        r_logo = p_sp_logo.add_run()
        r_logo.add_picture(logo_path, width=Inches(2.1))

    # Jarak sebelum identitas kampus
    p_sp_inst = doc.add_paragraph()
    p_sp_inst.paragraph_format.space_before = Pt(28)
    p_sp_inst.paragraph_format.space_after = Pt(2)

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

    # PAGE BREAK SETELAH COVER
    doc.add_page_break()

    # ==========================
    # 1. PENDAHULUAN DAN LATAR BELAKANG
    # ==========================
    add_heading_styled(doc, "1. Pendahuluan dan Latar Belakang", level=1)
    
    add_heading_styled(doc, "1.1 Definisi Algoritma", level=2)
    add_body_paragraph(doc, 
        "Naive Bayes merupakan salah satu metode klasifikasi dalam pembelajaran mesin terbimbing (supervised learning) "
        "yang bekerja berdasarkan prinsip probabilitas melalui penerapan Teorema Bayes. Algoritma ini dirancang untuk memprediksi "
        "peluang suatu sampel data masuk ke dalam kategori tertentu berdasarkan nilai fitur atau variabel input yang dimilikinya. "
        "Ciri utama yang membedakan metode ini adalah digunakannya asumsi independensi fitur bersyarat (class-conditional independence). "
        "Artinya, algoritma menganggap setiap fitur berdiri sendiri dan tidak saling memengaruhi jika kelas targetnya sudah diketahui.")
    
    add_body_paragraph(doc, 
        "Istilah 'Naive' atau naif diberikan karena asumsi tersebut dinilai terlalu menyederhanakan kenyataan. Pada kondisi nyata, "
        "fitur-fitur dalam suatu dataset sering kali memiliki korelasi atau keterkaitan tersembunyi. Sebagai contoh, dalam data teks, "
        "kemunculan suatu kata biasanya berkaitan erat dengan kata lainnya. Namun menariknya, penyederhanaan ini justru membuat "
        "perhitungan menjadi sangat ringkas tanpa mengorbankan kualitas prediksi secara drastis. Karena alasan tersebut, Naive Bayes "
        "sangat sering dijadikan model acuan pertama (baseline) pada berbagai kasus klasifikasi, terutama pemrosesan bahasa alami "
        "dan penyaringan dokumen berskala besar.")

    add_heading_styled(doc, "1.2 Sejarah dan Tokoh Penemu", level=2)
    add_body_paragraph(doc, 
        "Landasan pemikiran algoritma ini berasal dari gagasan Thomas Bayes (1701-1761), seorang pendeta dan matematikawan asal Inggris. "
        "Ia merumuskan cara memperbarui nilai peluang suatu peristiwa jika ada informasi atau bukti baru yang ditemukan. Catatan pemikiran "
        "tersebut baru dipublikasikan pada tahun 1763 setelah ia meninggal dunia, melalui makalah berjudul 'An Essay towards solving a "
        "Problem in the Doctrine of Chances' yang dipresentasikan oleh sahabatnya, Richard Price. Bentuk persamaan matematis yang kita "
        "kenal saat ini kemudian disempurnakan secara terpisah oleh matematikawan Prancis, Pierre-Simon Laplace, pada tahun 1774.")
    
    add_body_paragraph(doc, 
        "Dalam bidang ilmu komputer, penerapan Teorema Bayes untuk klasifikasi otomatis pertama kali digagas oleh M. E. Maron pada "
        "tahun 1961 untuk keperluan pengindeksan dokumen perpustakaan. Popularitas algoritma ini meningkat pesat pada era 1990-an "
        "seiring meluasnya penggunaan internet, di mana Naive Bayes menjadi komponen utama pada sistem filter email spam. Salah satu "
        "tonggak penting yang membuat metode ini semakin populer di kalangan pengembang perangkat lunak adalah esai berjudul "
        "'A Plan for Spam' yang ditulis oleh Paul Graham pada tahun 2002.")

    add_heading_styled(doc, "1.3 Analogi Sederhana dalam Kehidupan Sehari-hari", level=2)
    add_body_paragraph(doc, 
        "Untuk memahami logika kerja Naive Bayes dengan mudah, kita bisa menggunakan analogi pemeriksaan kesehatan oleh dokter umum:")
    
    add_bullet_point(doc, "Analogi Diagnosis Dokter:", 
        "Ketika seorang pasien datang ke klinik dengan keluhan demam, batuk, dan sakit kepala, dokter perlu menentukan apakah pasien "
        "menderita flu atau sekadar kelelahan. Naive Bayes bekerja dengan cara memeriksa riwayat statistik dari masing-masing gejala secara terpisah: "
        "seberapa sering orang yang sakit flu mengalami demam, seberapa sering mengalami batuk, dan seberapa sering sakit kepala. Dokter tidak "
        "memusingkan apakah batuk itu yang memicu sakit kepala atau sebaliknya. Peluang dari ketiga gejala tersebut cukup dikalikan dengan tingkat "
        "penyebaran penyakit flu di masyarakat. Keputusan diagnosis kemudian diambil berdasarkan nilai peluang gabungan yang paling besar.")
    
    add_bullet_point(doc, "Analogi Menebak Jenis Buah:", 
        "Bayangkan kita diminta menebak jenis buah yang tersimpan di dalam kantong tertutup hanya berdasarkan tiga ciri fisik: berwarna oranye, "
        "berbentuk bulat, dan berdiameter 8 cm. Naive Bayes akan menghitung peluang masing-masing ciri tersebut secara mandiri terhadap kandidat buah "
        "seperti jeruk, apel, atau tomat. Algoritma tidak menganalisis hubungan biologis antara warna dan bentuk buah, melainkan hanya mengalikan "
        "seluruh peluang kemunculan ciri tersebut. Buah dengan akumulasi probabilitas tertinggi langsung dipilih sebagai tebakan akhir.")

    # PAGE BREAK SETELAH BAB 1
    doc.add_page_break()

    # ==========================
    # 2. TEORI DAN KONSEP MATEMATIS
    # ==========================
    add_heading_styled(doc, "2. Teori dan Konsep Matematis", level=1)
    
    add_heading_styled(doc, "2.1 Prinsip Kerja Utama", level=2)
    add_body_paragraph(doc, 
        "Naive Bayes tergolong sebagai model generatif. Berbeda dengan model diskriminatif seperti Support Vector Machine (SVM) atau "
        "Logistic Regression yang langsung mencari garis batas pemisah antar-kelas, model generatif mempelajari bagaimana data pada setiap "
        "kelas terbentuk secara probabilitas. Model ini memetakan peluang kemunculan fitur pada suatu kelas tertentu sekaligus memperhitungkan "
        "seberapa sering kelas tersebut muncul pada data historis.")
    
    add_body_paragraph(doc, 
        "Siklus kerja Naive Bayes terbagi menjadi dua tahapan teknis:")
    add_bullet_point(doc, "Tahap Pelatihan (Training):", 
        "Model membaca seluruh dataset latih untuk menghitung frekuensi kemunculan kelas (Prior) dan menghitung frekuensi nilai dari masing-masing "
        "fitur untuk tiap kelas (Likelihood). Karena tidak memerlukan proses iterasi penyesuaian bobot seperti algoritma berbasis gradient descent, "
        "tahap pelatihan ini selesai dengan sangat cepat dalam kompleksitas linier O(N * d), dengan N adalah jumlah sampel data dan d adalah jumlah fitur.")
    add_bullet_point(doc, "Tahap Pengujian (Prediction):", 
        "Saat menerima sampel data baru, model menghitung nilai peluang posterior untuk semua kemungkinan kelas berdasarkan parameter yang "
        "telah dihitung pada tahap pelatihan. Kelas yang menghasilkan nilai peluang paling tinggi dipilih sebagai hasil prediksi akhir menggunakan "
        "prinsip Maximum A Posteriori (MAP).")

    add_heading_styled(doc, "2.2 Formulasi Teorema Bayes dan Asumsi Independensi Naif", level=2)
    add_body_paragraph(doc, 
        "Hubungan matematis antara kelas target C dan vektor fitur masukan X dirumuskan melalui Teorema Bayes sebagai berikut:")
    
    add_math_block(doc, "P(C | X) = [ P(X | C) * P(C) ] / P(X)", 
                   "Persamaan 1: Teorema Bayes Dasar")

    add_body_paragraph(doc, "Penjelasan dari masing-masing komponen rumus di atas meliputi:")
    add_bullet_point(doc, "P(C | X) (Posterior):", 
        "Peluang suatu sampel tergolong ke dalam kelas C setelah fitur X diamati secara nyata.")
    add_bullet_point(doc, "P(X | C) (Likelihood):", 
        "Kemungkinan munculnya kombinasi fitur X jika diketahui sampel tersebut berasal dari kelas C.")
    add_bullet_point(doc, "P(C) (Prior):", 
        "Peluang awal kemunculan kelas C yang dihitung dari perbandingan jumlah data kelas tersebut terhadap total seluruh data latih.")
    add_bullet_point(doc, "P(X) (Evidence):", 
        "Peluang total kemunculan fitur X di semua kelas. Karena nilainya sama untuk setiap kandidat kelas yang dibandingkan, komponen ini "
        "hanya berfungsi sebagai faktor normalisasi skala.")

    add_image_with_caption(doc, "visualisasi_konsep_bayes.png", 
                           "Gambar 1: Struktur Dekomposisi Teorema Bayes dan Alur Formulasi Naive Bayes", width_inches=5.8)

    add_body_paragraph(doc, 
        "Kendala komputasi muncul ketika jumlah fitur d bertambah banyak, di mana X = (x1, x2, ..., xd). Untuk menghitung nilai probabilitas "
        "gabungan P(x1, x2, ..., xd | C) secara persis, dibutuhkan volume dataset yang luar biasa masif agar seluruh kombinasi fitur terwakili. "
        "Jika data terbatas, nilai probabilitas gabungan ini sebagian besar akan bernilai nol. Asumsi independensi naif mengatasi kendala ini "
        "dengan memecah perhitungan gabungan menjadi perkalian antar-fitur secara mandiri:")

    add_math_block(doc, "P(X | C) = P(x1 | C) * P(x2 | C) * ... * P(xd | C) = PROD_{i=1}^d P(xi | C)", 
                   "Persamaan 2: Faktorisasi Berdasarkan Asumsi Independensi Bersyarat")

    add_heading_styled(doc, "2.3 Aturan Keputusan Maximum A Posteriori (MAP) dan Log-Likelihood", level=2)
    add_body_paragraph(doc, 
        "Karena nilai penyebut P(X) selalu bernilai tetap untuk seluruh kelas yang sedang dievaluasi, proses klasifikasi cukup berfokus pada "
        "pencarian kelas yang menghasilkan nilai pembilang terbesar. Pendekatan ini dikenal dengan aturan Maximum A Posteriori (MAP):")

    add_math_block(doc, "y_hat = argmax_{c in C} [ P(C=c) * PROD_{i=1}^d P(xi | C=c) ]", 
                   "Persamaan 3: Aturan Keputusan Maximum A Posteriori (MAP)")

    add_body_paragraph(doc, 
        "Dalam implementasi program komputer, operasi perkalian dari puluhan nilai probabilitas kecil (berkisar antara 0 sampai 1) rentan "
        "memicu masalah pembulatan sistem atau floating-point underflow. Masalah ini terjadi ketika angka hasil perkalian menjadi sangat kecil "
        "sehingga prosesor komputer menganggapnya sebagai angka nol murni. Untuk mencegah galat tersebut, persamaan diubah ke dalam bentuk "
        "penjumlahan logaritma natural (log-likelihood):")

    add_math_block(doc, "y_hat = argmax_{c in C} [ ln P(C=c) + SUM_{i=1}^d ln P(xi | C=c) ]", 
                   "Persamaan 4: Formulasi Log-Likelihood Naive Bayes")

    add_body_paragraph(doc, 
        "Karena fungsi logaritma bersifat meningkat secara konsisten (monotonik), kelas yang menghasilkan nilai penjumlahan logaritma tertinggi "
        "dipastikan sama persis dengan kelas hasil perkalian probabilitas biasa. Selain menjaga ketelitian angka desimal, operasi penjumlahan "
        "jauh lebih cepat dieksekusi oleh komputer daripada perkalian bertingkat.")

    add_heading_styled(doc, "2.4 Penanganan Zero Frequency Problem (Laplace Smoothing)", level=2)
    add_body_paragraph(doc, 
        "Masalah serius pada Naive Bayes muncul jika suatu nilai fitur pada data uji belum pernah ditemukan pada data latih untuk kelas tertentu. "
        "Kondisi ini membuat nilai P(xi | C) bernilai 0. Karena rumus Teorema Bayes melibatkan perkalian beruntun, keberadaan satu saja nilai nol "
        "akan menyebabkan seluruh total probabilitas kelas tersebut langsung menjadi nol:")

    add_math_block(doc, "Jika terdapat satu P(xk | C) = 0, maka P(C) * PROD P(xi | C) = 0", 
                   "Persamaan 5: Kasus Terjadinya Zero Probability")

    add_body_paragraph(doc, 
        "Untuk mencegah terhapusnya peluang suatu kelas hanya karena satu fitur baru, digunakan teknik penghalusan yang disebut Laplace Smoothing "
        "(atau Additive Smoothing). Teknik ini menambahkan konstanta kecil alpha (standarnya bernilai 1.0) pada pembilang frekuensi serta menambahkan "
        "alpha * |V| pada penyebut, di mana |V| adalah total jumlah fitur unik dalam kosakata:")

    add_math_block(doc, "P(w | C) = ( N_{wc} + alpha ) / ( N_c + alpha * |V| )", 
                   "Persamaan 6: Perhitungan Probabilitas dengan Laplace Smoothing (alpha = 1)")

    add_body_paragraph(doc, 
        "Melalui penambahan Laplace Smoothing, setiap fitur baru tetap memiliki nilai peluang dasar yang sangat kecil dan tidak nol mutlak, "
        "sehingga informasi dari fitur-fitur lainnya tetap dapat dipertimbangkan secara adil oleh model.")

    add_heading_styled(doc, "2.5 Varian-Varian Naive Bayes Berdasarkan Karakteristik Data", level=2)
    add_body_paragraph(doc, 
        "Dalam praktiknya, Naive Bayes dibagi menjadi tiga varian utama agar sesuai dengan bentuk data yang digunakan:")
    
    add_bullet_point(doc, "1. Gaussian Naive Bayes:", 
        "Digunakan khusus untuk fitur berupa angka kontinu seperti berat badan, tekanan darah, atau suhu. Varian ini mengasumsikan data kontinu "
        "pada tiap kelas mengikuti kurva distribusi normal (Gaussian). Nilai peluang dihitung melalui fungsi kepekatan probabilitas (PDF) menggunakan "
        "nilai rata-rata (mean) dan varians yang dihitung langsung dari data latih:")
    add_math_block(doc, "P(xi | C=c) = (1 / sqrt(2 * pi * sigma_{ci}^2)) * exp( - (xi - mu_{ci})^2 / (2 * sigma_{ci}^2) )", 
                   "Persamaan 7: Probability Density Function (PDF) Gaussian")

    add_bullet_point(doc, "2. Multinomial Naive Bayes:", 
        "Sangat cocok untuk data diskret yang menunjukkan jumlah frekuensi kemunculan kata atau token (word counts), seperti pada representasi "
        "teks Bag-of-Words dan pembobotan TF-IDF. Varian ini merupakan standar utama dalam klasifikasi teks dan analisis sentimen.")

    add_bullet_point(doc, "3. Bernoulli Naive Bayes:", 
        "Didesain untuk data biner (0 atau 1) yang hanya mencatat ada atau tidak adanya suatu fitur, tanpa menghitung berapa kali fitur tersebut muncul. "
        "Model ini efektif untuk dokumen teks pendek di mana keberadaan kata kunci tertentu menjadi faktor penentu utama.")

    add_image_with_caption(doc, "visualisasi_gaussian_nb.png", 
                           "Gambar 2: (A) Estimasi Densitas Fitur 1D Gaussian dan Titik Batas Keputusan; (B) Decision Boundary 2D Gaussian Naive Bayes", width_inches=6.0)

    add_heading_styled(doc, "2.6 Parameter dan Hyperparameter Penting", level=2)
    add_body_paragraph(doc, 
        "Salah satu kelebihan praktis dari Naive Bayes adalah konfigurasinya yang sederhana. Berbeda dengan model deep learning yang memiliki "
        "banyak hyperparameter rumit, Naive Bayes hanya membutuhkan sedikit pengaturan dasar sebagaimana dirangkum pada Tabel 1:")

    # TABEL 1: Formal APA Style Table (Parameter & Hyperparameter)
    apa_table = doc.add_table(rows=5, cols=4)
    apa_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    apa_table.autofit = False

    apa_col_widths = [Inches(1.4), Inches(1.1), Inches(1.4), Inches(2.3)]
    apa_headers = ["Komponen", "Jenis", "Varian Terkait", "Fungsi dan Keterangan"]

    h_cells = apa_table.rows[0].cells
    for i, h_txt in enumerate(apa_headers):
        h_cells[i].text = h_txt
        set_cell_margins(h_cells[i], top=120, bottom=120, left=140, right=140)
        p = h_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.runs[0]
        run.font.name = 'Times New Roman'
        run.font.size = Pt(10.5)
        run.font.bold = True

    apa_data = [
        ("Prior P(C)", "Parameter", "Semua Varian", "Dihitung dari proporsi jumlah sampel tiap kelas pada data latih (dapat disesuaikan jika data tidak seimbang)."),
        ("Mean (mu) & Var (sigma^2)", "Parameter", "Gaussian NB", "Dihitung dari rata-rata dan varians empiris tiap fitur pada masing-masing kelas untuk kurva normal."),
        ("Alpha (Smoothing)", "Hyperparameter", "Multinomial & Bernoulli NB", "Faktor penghalus Laplace (standar 1.0) untuk menghindari masalah zero probability."),
        ("var_smoothing", "Hyperparameter", "Gaussian NB", "Porsi varians yang ditambahkan ke perhitungan untuk menjaga kestabilan angka desimal.")
    ]

    for r_idx, row_data in enumerate(apa_data, start=1):
        r_cells = apa_table.rows[r_idx].cells
        for c_idx, cell_txt in enumerate(row_data):
            r_cells[c_idx].text = cell_txt
            set_cell_margins(r_cells[c_idx], top=100, bottom=100, left=120, right=120)
            p = r_cells[c_idx].paragraphs[0]
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_after = Pt(2)
            if c_idx in [0, 1]:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            run = p.runs[0]
            run.font.name = 'Times New Roman'
            run.font.size = Pt(10)
            if c_idx == 0:
                run.font.bold = True

    for row in apa_table.rows:
        for idx, w in enumerate(apa_col_widths):
            row.cells[idx].width = w

    apply_apa_table_borders(apa_table)

    p_apa_cap = doc.add_paragraph()
    p_apa_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_apa_cap.paragraph_format.space_before = Pt(6)
    p_apa_cap.paragraph_format.space_after = Pt(10)
    r_acap = p_apa_cap.add_run("Tabel 1: Ringkasan Parameter dan Hyperparameter pada Algoritma Naive Bayes (Standar APA)")
    r_acap.font.name = 'Times New Roman'
    r_acap.font.size = Pt(10)
    r_acap.font.italic = True
    r_acap.font.bold = True

    # PAGE BREAK SETELAH BAB 2
    doc.add_page_break()

    # ==========================
    # 3. KELEBIHAN DAN KEKURANGAN
    # ==========================
    add_heading_styled(doc, "3. Kelebihan dan Kekurangan", level=1)
    
    add_heading_styled(doc, "3.1 Kelebihan Algoritma", level=2)
    add_body_paragraph(doc, 
        "Ditinjau dari segi efisiensi komputasi, keunggulan utama Naive Bayes terletak pada kecepatannya. Karena proses pelatihan hanya "
        "berupa penghitungan frekuensi kemunculan data dan estimasi parameter statistik dasar, algoritma ini tidak memerlukan penyesuaian bobot "
        "secara bertahap. Kompleksitas waktunya yang bersifat linier O(N * d) membuat proses pelatihan data berukuran puluhan hingga ratusan ribu "
        "baris dapat selesai dalam hitungan detik. Kecepatan ini sangat membantu ketika model perlu diperbarui secara berkala pada sistem yang berjalan.")
    
    add_body_paragraph(doc, 
        "Selain cepat, Naive Bayes sangat tangguh saat bekerja dengan dataset berdimensi tinggi, seperti pada klasifikasi teks di mana jumlah "
        "kosakata unik dapat mencapai puluhan ribu fitur. Pada kondisi di mana dimensi fitur jauh lebih banyak daripada jumlah data sampelnya, "
        "algoritma kompleks seperti pohon keputusan sering kali mengalami overfitting, sedangkan Naive Bayes cenderung tetap stabil. "
        "Algoritma ini juga hemat memori dan tahan terhadap fitur pengganggu (noise), karena fitur yang tidak relevan biasanya memiliki sebaran "
        "peluang yang merata sehingga pengaruhnya akan saling meniadakan secara alami.")
    
    add_body_paragraph(doc, 
        "Keunggulan lainnya adalah kemudahan dalam membaca hasil keputusan (interpretability). Tidak seperti model kotak hitam (black-box), "
        "pada Naive Bayes kita dapat menelusuri secara pasti kata atau fitur apa yang paling berkontribusi mendorong suatu data ke kelas tertentu "
        "hanya dengan melihat tabel probabilitasnya. Hal ini mempermudah proses evaluasi dan perbaikan sistem jika terjadi kesalahan prediksi.")

    add_heading_styled(doc, "3.2 Kekurangan dan Kelemahan Fatal", level=2)
    add_body_paragraph(doc, 
        "Meskipun memiliki banyak kelebihan, kelemahan mendasar dari Naive Bayes tetap bertumpu pada asumsi independensi fiturnya sendiri. "
        "Dalam kondisi nyata, fitur-fitur data hampir selalu memiliki keterkaitan. Sebagai contoh, dalam bahasa Indonesia, kata 'Mesin' "
        "sangat sering muncul bersama kata 'Pembelajaran'. Naive Bayes memperlakukan kedua kata ini seolah-olah muncul secara terpisah dan mandiri, "
        "sehingga informasi dari kata-kata yang saling berpasangan dihitung dua kali secara berlebihan.")
    
    add_body_paragraph(doc, 
        "Kekurangan berikutnya berkaitan dengan kalibrasi nilai probabilitas output. Meskipun urutan peringkat kelas hasil prediksinya "
        "cukup tepat, nilai probabilitas numerik yang keluar sering kali terlalu ekstrem, yaitu sangat mendekati angka 1 atau mendekati angka 0. "
        "Hal ini terjadi akibat akumulasi pengalian banyak angka probabilitas kecil secara berulang. Oleh sebab itu, jika sistem membutuhkan "
        "nilai estimasi peluang yang benar-benar akurat (misalnya pada sistem penentuan risiko keuangan di perbankan), angka probabilitas "
        "Naive Bayes tidak boleh langsung dipakai tanpa dikalibrasi terlebih dahulu melalui metode lanjutan seperti Platt Scaling.")
    
    add_body_paragraph(doc, 
        "Terakhir, karena garis batas keputusan Naive Bayes bersifat linier pada ruang logaritma, model ini memiliki keterbatasan dalam "
        "mengenali pola hubungan non-linier yang rumit antar-variabel. Jika suatu dataset memiliki interaksi multi-fitur yang saling tergantung "
        "secara kompleks, model seperti Random Forest atau Support Vector Machine berbasis kernel umumnya akan memberikan performa yang lebih baik.")

    # PAGE BREAK SETELAH BAB 3
    doc.add_page_break()

    # ==========================
    # 4. CONTOH PENERAPAN DI DUNIA NYATA
    # ==========================
    add_heading_styled(doc, "4. Contoh Penerapan di Dunia Nyata", level=1)
    
    add_heading_styled(doc, "4.1 Studi Kasus Industri Nyata", level=2)
    add_body_paragraph(doc, 
        "Dalam industri teknologi informasi, efisiensi dan kecepatan Naive Bayes membuatnya banyak digunakan pada berbagai aplikasi praktis:")
    
    add_bullet_point(doc, "1. Penyaringan Email Spam pada Layanan Surat Elektronik:", 
        "Layanan email seperti Gmail, Yahoo Mail, maupun perangkat lunak open-source SpamAssassin memanfaatkan Multinomial Naive Bayes sebagai "
        "penyaring lini pertama. Sistem memindai kemunculan kata-kata berisiko (misalnya 'hadiah gratis', 'transfer uang', 'verifikasi akun segera') "
        "bersama dengan informasi pengirim. Karena proses inferensinya berlangsung di bawah satu milidetik, sistem mampu menyortir jutaan pesan "
        "yang masuk setiap hari secara real-time tanpa membebani kinerja server.")
    
    add_bullet_point(doc, "2. Analisis Sentimen Ulasan Pengguna pada Platform E-Commerce:", 
        "Perusahaan perdagangan elektronik dan pemantau media sosial mengolah ribuan ulasan produk setiap harinya. Multinomial Naive Bayes "
        "digunakan untuk mengelompokkan komentar pembeli ke dalam kategori Positif, Netral, atau Negatif. Kemampuan model dalam menangani matriks "
        "teks yang renggang (sparse matrix) memudahkan tim manajemen memantau tingkat kepuasan pelanggan terhadap layanan atau produk baru secara cepat.")
    
    add_bullet_point(doc, "3. Triase Pasien dan Skrining Awal pada Fasilitas Kesehatan:", 
        "Pada sistem pendukung keputusan klinis (Clinical Decision Support System), Naive Bayes dimanfaatkan untuk membantu tenaga medis melakukan "
        "pemilahan awal terhadap data riwayat gejala pasien instalasi gawat darurat. Model mengevaluasi tanda-tanda vital, hasil uji laboratorium dasar, "
        "dan keluhan utama guna memprediksi potensi penyakit infeksi, sehingga dokter dapat memprioritaskan penanganan bagi pasien yang berada dalam kondisi kritis.")

    add_heading_styled(doc, "4.2 Karakteristik Dataset yang Ideal untuk Naive Bayes", level=2)
    add_body_paragraph(doc, 
        "Naive Bayes menunjukkan kinerja terbaik apabila diterapkan pada dataset dengan ciri-ciri sebagai berikut:")
    add_bullet_point(doc, "Dataset Berbasis Teks atau Kosakata Banyak:", 
        "Data yang memiliki ribuan dimensi kata unik namun tersimpan dalam bentuk matriks renggang, di mana sebagian besar nilainya adalah nol pada tiap baris.")
    add_bullet_point(doc, "Dataset dengan Fitur Kategorikal Diskrit:", 
        "Data yang tersusun atas variabel kategori dengan banyak tingkatan kelas, di mana pemetaan probabilitas frekuensi dapat dihitung langsung.")
    add_bullet_point(doc, "Kondisi Data Latih yang Terbatas (Low Sample-to-Feature Ratio):", 
        "Kondisi di mana jumlah sampel data relatif sedikit dibandingkan jumlah fiturnya, situasi di mana model diskriminatif yang rumit cenderung mengalami overfitting.")
    add_bullet_point(doc, "Kebutuhan Sistem Waktu Nyata (Real-Time dan Low Latency):", 
        "Sistem cerdas pada perangkat mobile atau perangkat IoT yang membutuhkan respon komputasi seketika dengan konsumsi daya baterai dan memori yang minimal.")

    # PAGE BREAK SETELAH BAB 4
    doc.add_page_break()

    # ==========================
    # 5. KESIMPULAN DAN REKOMENDASI
    # ==========================
    add_heading_styled(doc, "5. Kesimpulan dan Rekomendasi", level=1)
    
    add_heading_styled(doc, "5.1 Kesimpulan", level=2)
    add_body_paragraph(doc, 
        "Berdasarkan pembahasan teori, rumus matematis, serta studi penerapannya, dapat ditarik beberapa kesimpulan penting:")
    add_bullet_point(doc, "Efektivitas yang Terbukti Nyata:", 
        "Meskipun dibangun atas dasar asumsi independensi fitur yang naif dan jarang terpenuhi secara sempurna di dunia nyata, Naive Bayes terbukti "
        "mampu memberikan hasil klasifikasi yang stabil, memuaskan, dan tahan terhadap gangguan data.")
    add_bullet_point(doc, "Efisiensi Sumber Daya Komputasi:", 
        "Dengan kompleksitas waktu linier O(N * d) serta tidak memerlukan proses optimasi gradien berulang, Naive Bayes merupakan salah satu metode "
        "paling ringan dan cepat dalam rumpun algoritma pembelajaran mesin.")
    add_bullet_point(doc, "Model Acuan Dasar (Baseline) yang Ideal:", 
        "Pada setiap proyek klasifikasi teks atau data kategorikal, Naive Bayes sangat cocok dijadikan model acuan pertama untuk menetapkan "
        "standar performa awal sebelum mencoba algoritma yang lebih rumit.")

    add_heading_styled(doc, "5.2 Rekomendasi Pemilihan Algoritma", level=2)
    add_body_paragraph(doc, 
        "Sebagai panduan praktis dalam memilih algoritma untuk tugas klasifikasi data:")
    add_bullet_point(doc, "Pilihlah Naive Bayes apabila:", 
        "(1) Permasalahan yang dihadapi berkaitan dengan pemrosesan teks, penyaringan dokumen, atau analisis sentimen; "
        "(2) Kebutuhan aplikasi menuntut proses pelatihan ulang dan prediksi yang berlangsung seketika; "
        "(3) Kapasitas komputasi prosesor dan memori RAM pada perangkat sangat terbatas; atau "
        "(4) Jumlah sampel data latih yang tersedia relatif sedikit.")
    add_bullet_point(doc, "Pertimbangkan Algoritma Lain (seperti SVM, Random Forest, atau Gradient Boosting) apabila:", 
        "(1) Terdapat korelasi atau ketergantungan non-linier yang kuat antar-fitur data; "
        "(2) Sistem menuntut nilai estimasi peluang probabilitas yang benar-benar presisi; atau "
        "(3) Dataset berupa data angka tabular kontinu dengan interaksi multivariat yang padat.")

    # PAGE BREAK SETELAH BAB 5
    doc.add_page_break()

    # ==========================
    # 6. DAFTAR PUSTAKA
    # ==========================
    add_heading_styled(doc, "6. Daftar Pustaka", level=1)
    
    references = [
        "Bayes, T. (1763). An Essay towards solving a Problem in the Doctrine of Chances. Philosophical Transactions of the Royal Society of London, 53, 370-418.",
        "Graham, P. (2002). A Plan for Spam. Diakses dari http://www.paulgraham.com/spam.html.",
        "Hastie, T., Tibshirani, R., & Friedman, J. (2009). The Elements of Statistical Learning: Data Mining, Inference, and Prediction (Edisi ke-2). New York: Springer-Verlag.",
        "Maron, M. E. (1961). Automatic Indexing: An Experimental Inquiry. Journal of the ACM (JACM), 8(3), 404-417.",
        "McCallum, A., & Nigam, K. (1998). A comparison of event models for Naive Bayes text classification. AAAI-98 Workshop on Learning for Text Categorization, 752, 41-48.",
        "Mitchell, T. M. (1997). Machine Learning. New York: McGraw-Hill Education.",
        "Russell, S., & Norvig, P. (2020). Artificial Intelligence: A Modern Approach (Edisi ke-4). Hoboken: Pearson Education.",
        "Zhang, H. (2004). The optimality of Naive Bayes. Proceedings of the Seventeenth International Florida Artificial Intelligence Research Society Conference (FLAIRS 2004), 562-567."
    ]
    
    for ref in references:
        p_ref = doc.add_paragraph()
        p_ref.paragraph_format.line_spacing = 1.5
        p_ref.paragraph_format.space_after = Pt(8)
        p_ref.paragraph_format.left_indent = Inches(0.5)
        p_ref.paragraph_format.first_line_indent = Inches(-0.5)
        p_ref.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        r_ref = p_ref.add_run(ref)
        r_ref.font.name = 'Times New Roman'
        r_ref.font.size = Pt(11)

    output_filename = "Laporan Analisis Algoritma Machine Learning - Kelompok 5 Naive Bayes.docx"
    doc.save(output_filename)
    print(f"Humanized report successfully generated and saved to: {output_filename}")

if __name__ == '__main__':
    build_humanized_report()
