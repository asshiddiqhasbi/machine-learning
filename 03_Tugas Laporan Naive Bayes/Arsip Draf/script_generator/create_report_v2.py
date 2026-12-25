import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import nsdecls, qn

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
    """Applies classic APA / IEEE academic table styling: top, bottom, and header bottom border only."""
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
    
    # Bottom border for header row cells
    for cell in table.rows[0].cells:
        tcPr = cell._tc.get_or_add_tcPr()
        tcBorders = parse_xml(f'''
            <w:tcBorders {nsdecls("w")}>
                <w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/>
            </w:tcBorders>
        ''')
        tcPr.append(tcBorders)

def apply_formal_box_borders(table):
    """Applies a clean, subtle formal box border for the cover table."""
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

def build_polished_report():
    doc = docx.Document()
    
    # Page setup: A4, 1 inch (2.54 cm) margins
    section = doc.sections[0]
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    
    # Different first page for cover (cover has no page number)
    section.different_first_page_header_footer = True
    
    # Ensure cover page footer is completely blank
    first_page_footer = section.first_page_footer
    if first_page_footer.paragraphs:
        first_page_footer.paragraphs[0].text = ""
    
    # Setup clean, simple page numbering in normal footer (pure number, centered, black)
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

    # Tabel Anggota 2 Kolom (Nama Anggota | NIM) - Tanpa Nomor
    cover_table = doc.add_table(rows=5, cols=2)
    cover_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cover_table.autofit = False

    cover_col_widths = [Inches(3.3), Inches(2.2)]
    
    # Header Tabel Cover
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

    # Set column widths
    for row in cover_table.rows:
        for idx, w in enumerate(cover_col_widths):
            row.cells[idx].width = w

    apply_formal_box_borders(cover_table)

    # Space before campus logo
    p_sp_logo = doc.add_paragraph()
    p_sp_logo.paragraph_format.space_before = Pt(28)
    p_sp_logo.paragraph_format.space_after = Pt(4)
    p_sp_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Insert University Logo from template
    logo_path = os.path.join("extracted_template_media", "image1.jpeg")
    if os.path.exists(logo_path):
        r_logo = p_sp_logo.add_run()
        r_logo.add_picture(logo_path, width=Inches(2.1))

    # Space after campus logo before institution footer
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
        "Naive Bayes merupakan salah satu algoritma pengklasifikasi fundamental dalam paradigma Supervised Learning "
        "(pembelajaran mesin terbimbing) yang beroperasi berlandaskan teori probabilitas klasik melalui penerapan Teorema Bayes "
        "(Bayes' Theorem). Tujuan utama dari algoritma ini adalah memprediksi probabilitas bahwa suatu sampel data tertentu tergolong "
        "ke dalam kelas atau label sasaran yang telah ditentukan sebelumnya. Ciri pembeda paling esensial dari Naive Bayes terletak pada "
        "penyematan asumsi independensi fitur bersyarat (class-conditional independence assumption). Disebut 'Naive' (naif atau lugu) "
        "karena model ini secara tegas mengasumsikan bahwa keberadaan atau ketiadaan suatu fitur tertentu tidak berhubungan sama sekali "
        "dengan keberadaan fitur lainnya apabila kelas sasarannya telah diketahui, terlepas dari kenyataan bahwa dalam fenomena dunia nyata "
        "antarfitur sering kali saling berkaitan.")
    
    add_body_paragraph(doc, 
        "Meskipun asumsi ini tampak menyederhanakan realitas secara ekstrim, Naive Bayes terbukti secara matematis dan empiris sangat tangguh "
        "(robust). Algoritma ini memiliki kecepatan komputasi yang sulit ditandingi, membutuhkan kebutuhan memori yang sangat rendah, dan "
        "mampu memberikan performa klasifikasi yang sangat presisi, khususnya pada dataset dengan dimensi fitur yang sangat besar seperti "
        "pemrosesan teks alami, analisis sentimen media sosial, hingga penyaringan surat elektronik sampah (spam).")

    add_heading_styled(doc, "1.2 Sejarah dan Tokoh Penemu", level=2)
    add_body_paragraph(doc, 
        "Fondasi filosofis dan matematis Naive Bayes berakar dari karya Reverend Thomas Bayes (1701–1761), seorang matematikawan dan pendeta "
        "Presbiterian asal Inggris. Gagasannya mengenai cara memperbarui keyakinan probabilitas berdasarkan bukti-bukti empiris baru dituangkan "
        "dalam risalah ilmiahnya yang berjudul 'An Essay towards solving a Problem in the Doctrine of Chances'. Naskah monumental tersebut "
        "kemudian disempurnakan dan dibacakan secara anumerta kepada Royal Society London pada tahun 1763 oleh sahabat karibnya, Richard Price. "
        "Formulasi aljabar formal dari Teorema Bayes yang kita gunakan saat ini dirumuskan secara mandiri dan disempurnakan oleh matematikawan "
        "besar Prancis, Pierre-Simon Laplace, pada tahun 1774.")
    
    add_body_paragraph(doc, 
        "Penerapan Teorema Bayes ke dalam sistem komputasi otomatis dan temu balik informasi (information retrieval) pertama kali dipelopori "
        "oleh M. E. Maron pada tahun 1961 untuk pengindeksan dokumen otomatis. Popularitas Naive Bayes melonjak pesat di kancah Machine Learning "
        "pada dekade 1990-an dan awal 2000-an. Algoritma ini menjadi standar de facto untuk arsitektur pertahanan anti-spam email global, "
        "diperkuat oleh keberhasilan piranti lunak open-source SpamAssassin serta esai revolusioner 'A Plan for Spam' yang dipublikasikan oleh "
        "ilmuwan komputer Paul Graham pada tahun 2002.")

    add_heading_styled(doc, "1.3 Analogi Sederhana dalam Kehidupan Sehari-hari", level=2)
    add_body_paragraph(doc, 
        "Untuk mempermudah pemahaman intuitif bagi pembaca awam, mekanisme inferensi probabilistik Naive Bayes dapat dipahami melalui dua analogi "
        "kehidupan nyata berikut:")
    
    add_bullet_point(doc, "Analogi Diagnosis Medis oleh Dokter:", 
        "Bayangkan seorang dokter spesialis yang sedang memeriksa seorang pasien untuk menentukan apakah pasien tersebut mengidap Influenza "
        "atau sekadar Kelelahan Biasa. Pasien datang membawa tiga gejala klinis: demam tinggi, batuk kering, dan sakit tenggorokan. "
        "Pola pikir Naive Bayes adalah: dokter mengevaluasi peluang munculnya demam pada penderita flu, peluang batuk pada penderita flu, "
        "dan peluang sakit tenggorokan pada penderita flu secara terpisah dan mandiri. Dokter tidak memperhitungkan apakah batuk tersebut "
        "yang menyebabkan sakit tenggorokan; ia hanya mengalikan probabilitas masing-masing gejala tersebut bersama dengan frekuensi umum "
        "penyakit flu di masyarakat. Diagnosis akhir dijatuhkan pada jenis penyakit yang menghasilkan akumulasi probabilitas paling dominan.")
    
    add_bullet_point(doc, "Analogi Menebak Karakteristik Buah:", 
        "Misalkan kita diminta mengidentifikasi jenis buah di dalam kotak tertutup hanya berdasarkan tiga atribut: berwarna oranye, berbentuk bulat, "
        "dan berdiameter 8 cm. Naive Bayes akan mengkalkulasi seberapa mungkin buah jeruk berwarna oranye, seberapa mungkin jeruk berbentuk bulat, "
        "dan seberapa mungkin jeruk berdiameter 8 cm. Model tidak memedulikan hubungan fungsional antara warna dan bentuk; model cukup mengalikan "
        "seluruh kemungkinan karakteristik tersebut secara mandiri untuk setiap kandidat buah (jeruk, apel, atau tomat). Buah dengan nilai gabungan "
        "tertinggi akan langsung diputuskan sebagai label klasifikasi.")

    # PAGE BREAK SETELAH BAB 1
    doc.add_page_break()

    # ==========================
    # 2. TEORI DAN KONSEP MATEMATIS
    # ==========================
    add_heading_styled(doc, "2. Teori dan Konsep Matematis", level=1)
    
    add_heading_styled(doc, "2.1 Prinsip Kerja Utama", level=2)
    add_body_paragraph(doc, 
        "Naive Bayes digolongkan ke dalam model klasifikasi generatif (generative classifier). Berbeda dengan model diskriminatif "
        "(seperti Support Vector Machine atau Logistic Regression) yang langsung memetakan batas pemisah antar kelas P(C|X), Naive Bayes "
        "terlebih dahulu mempelajari distribusi probabilitas gabungan P(X, C) dengan memodelkan bagaimana data fitur dihasilkan dari setiap "
        "kelas P(X|C) serta menghitung frekuensi alami kemunculan kelas itu sendiri P(C).")
    
    add_body_paragraph(doc, 
        "Mekanisme kerja Naive Bayes terbagi menjadi dua siklus operasional yang sangat efisien:")
    add_bullet_point(doc, "Tahap Pelatihan (Training Phase):", 
        "Model mengekstrak informasi statistik dari dataset latih tanpa melibatkan proses iterasi penyesuaian bobot (non-iterative matrix operations). "
        "Model menghitung Prior Probability P(C) untuk setiap label sasaran serta mengestimasi parameter Likelihood P(xi|C) untuk setiap atribut fitur. "
        "Karena hanya melibatkan operasi penghitungan frekuensi kemunculan (tallying) atau estimasi mean dan varians, proses pelatihan berjalan "
        "dalam waktu linier O(N * d), dengan N merepresentasikan jumlah observasi dan d adalah jumlah atribut fitur.")
    add_bullet_point(doc, "Tahap Inferensi / Prediksi (Prediction Phase):", 
        "Saat dihadapkan pada sampel pengujian baru X = (x1, x2, ..., xd), model menghitung probabilitas posterior dari seluruh kandidat kelas "
        "berdasarkan parameter yang telah dipelajari, kemudian memilih kelas dengan nilai posterior tertinggi menggunakan prinsip Maximum "
        "A Posteriori (MAP).")

    add_heading_styled(doc, "2.2 Formulasi Teorema Bayes dan Asumsi Independensi Naif", level=2)
    add_body_paragraph(doc, 
        "Teorema Bayes menyatakan relasi matematis fundamental antara probabilitas bersyarat dari variabel kelas sasaran C dengan vektor "
        "fitur observasi X:")
    
    add_math_block(doc, "P(C | X) = [ P(X | C) * P(C) ] / P(X)", 
                   "Persamaan 1: Teorema Bayes Fundamental")

    add_body_paragraph(doc, "Komponen-komponen matematis di atas didefinisikan sebagai berikut:")
    add_bullet_point(doc, "P(C | X) - Posterior Probability:", 
        "Probabilitas bahwa sampel data tergolong ke dalam kelas sasaran C setelah informasi sekumpulan fitur X diobservasi secara nyata.")
    add_bullet_point(doc, "P(X | C) - Likelihood:", 
        "Probabilitas atau fungsi kemungkinan mengamati vektor fitur X jika telah diketahui sebelumnya bahwa sampel berasal dari kelas C.")
    add_bullet_point(doc, "P(C) - Prior Probability:", 
        "Probabilitas dasar kemunculan kelas C sebelum adanya informasi atau bukti fitur tambahan, dihitung dari proporsi kelas C pada data latih.")
    add_bullet_point(doc, "P(X) - Marginal Probability / Evidence:", 
        "Probabilitas total mengamati fitur X di seluruh ruang probabilitas kelas yang mungkin, dirumuskan sebagai sum_k [P(X|Ck) * P(Ck)]. Nilai ini "
        "bersifat konstan untuk seluruh kelas sehingga murni berperan sebagai faktor normalisasi skala.")

    add_image_with_caption(doc, "visualisasi_konsep_bayes.png", 
                           "Gambar 1: Struktur Dekomposisi Teorema Bayes dan Alur Formulasi Naive Bayes", width_inches=5.8)

    add_body_paragraph(doc, 
        "Dalam aplikasi praktis, vektor masukan tersusun atas d dimensi fitur: X = (x1, x2, ..., xd). Untuk menghitung probabilitas bersama "
        "P(x1, x2, ..., xd | C) secara eksak, dibutuhkan jumlah kombinasi data yang sangat masif guna mencegah kendala kelangkaan data "
        "(curse of dimensionality). Di sinilah asumsi independensi bersyarat naif diterapkan: model mengasumsikan bahwa seluruh fitur bersifat "
        "saling bebas jika diberikan kelas C. Konsekuensinya, Likelihood gabungan dapat difaktorkan menjadi perkalian sederhana antar-fitur:")

    add_math_block(doc, "P(X | C) = P(x1, x2, ..., xd | C) = PROD_{i=1}^d P(xi | C)", 
                   "Persamaan 2: Faktorisasi Asumsi Independensi Bersyarat Naif")

    add_heading_styled(doc, "2.3 Aturan Keputusan Maximum A Posteriori (MAP) dan Log-Likelihood", level=2)
    add_body_paragraph(doc, 
        "Karena penyebut P(X) bernilai identik untuk setiap kelas C yang sedang dibandingkan, proses optimasi penentuan kelas target (y_hat) "
        "dapat menyederhanakan perhitungan dengan mengabaikan penyebut tersebut. Keputusan klasifikasi didasarkan pada aturan Maximum "
        "A Posteriori (MAP):")

    add_math_block(doc, "y_hat = argmax_{c in C} [ P(C=c) * PROD_{i=1}^d P(xi | C=c) ]", 
                   "Persamaan 3: Aturan Keputusan Maximum A Posteriori (MAP)")

    add_body_paragraph(doc, 
        "Dalam eksekusi perangkat lunak komputer, operasi perkalian beruntun dari ratusan nilai probabilitas kecil (antara 0 hingga 1) rentan "
        "memicu kegagalan aritmetika numerik berupa floating-point underflow (pembulatan angka desimal sangat kecil menjadi nol mutlak oleh prosesor). "
        "Untuk menjaga stabilitas kalkulasi numerik, formula MAP ditransformasikan ke dalam domain logaritma natural (Log-Likelihood):")

    add_math_block(doc, "y_hat = argmax_{c in C} [ ln P(C=c) + SUM_{i=1}^d ln P(xi | C=c) ]", 
                   "Persamaan 4: Formulasi Log-Likelihood Naive Bayes")

    add_body_paragraph(doc, 
        "Karena fungsi logaritma bersifat monotonik meningkat secara ketat (strictly monotonic), nilai argumen maksimum yang dihasilkan dari "
        "penjumlahan log-probabilitas dijamin identik secara matematis dengan perkalian aslinya, sembari secara signifikan mempercepat kecepatan "
        "komputasi dari operasi perkalian menjadi penjumlahan linier.")

    add_heading_styled(doc, "2.4 Penanganan Zero Frequency Problem (Laplace Smoothing)", level=2)
    add_body_paragraph(doc, 
        "Kelemahan matematis paling kritis dari Naive Bayes terjadi apabila suatu nilai fitur tertentu belum pernah muncul sama sekali pada data latih "
        "untuk kelas tertentu. Kondisi ini menghasilkan nilai P(xi | C) = 0. Mengingat Teorema Bayes melibatkan perkalian beruntun, kemunculan satu saja "
        "angka nol akan menghapuskan seluruh pertimbangan bukti fitur lainnya:")

    add_math_block(doc, "Jika terdapat satu P(xk | C) = 0, maka P(C) * PROD P(xi | C) = 0", 
                   "Persamaan 5: Kendala Zero Probability")

    add_body_paragraph(doc, 
        "Guna mengantisipasi pembatalan mutlak ini, digunakan teknik regulasi probabilitas yang dikenal sebagai Laplace Smoothing (Additive Smoothing). "
        "Teknik ini menambahkan konstanta penghalus alpha (standar alpha = 1.0) pada pembilang frekuensi serta menambahkan alpha * |V| pada penyebut, "
        "di mana |V| adalah jumlah total fitur unik dalam kosakata:")

    add_math_block(doc, "P(w | C) = ( N_{wc} + alpha ) / ( N_c + alpha * |V| )", 
                   "Persamaan 6: Estimasi Probabilitas dengan Laplace Smoothing (alpha = 1)")

    add_body_paragraph(doc, 
        "Melalui penambahan Laplace Smoothing, setiap fitur yang belum pernah diobservasi tetap memperoleh nilai probabilitas dasar yang sangat kecil "
        "namun bukan nol, sehingga model tetap dapat mengevaluasi informasi fitur-fitur lainnya secara adil dan objektif.")

    add_heading_styled(doc, "2.5 Varian-Varian Naive Bayes Berdasarkan Karakteristik Data", level=2)
    add_body_paragraph(doc, 
        "Dalam penerapannya, arsitektur Naive Bayes terbagi menjadi tiga varian utama yang disesuaikan dengan tipe distribusi data masukan:")
    
    add_bullet_point(doc, "1. Gaussian Naive Bayes:", 
        "Didesain khusus untuk menangani fitur numerik kontinu (seperti suhu, berat, pendapatan, atau tekanan darah). Varian ini mengasumsikan bahwa "
        "data kontinu pada tiap kelas mengikuti kurva distribusi normal (Gaussian). Nilai Likelihood dihitung melalui Probability Density Function (PDF) "
        "dengan parameter mean (mu) dan varians (sigma^2) yang dihitung dari data latih:")
    add_math_block(doc, "P(xi | C=c) = (1 / sqrt(2 * pi * sigma_{ci}^2)) * exp( - (xi - mu_{ci})^2 / (2 * sigma_{ci}^2) )", 
                   "Persamaan 7: Probability Density Function (PDF) Gaussian")

    add_bullet_point(doc, "2. Multinomial Naive Bayes:", 
        "Sangat ideal untuk data diskret yang merepresentasikan frekuensi kemunculan (word count / token frequency). Varian ini menjadi standar emas "
        "dalam pemrosesan teks, penambangan data dokumen, dan Natural Language Processing (NLP).")

    add_bullet_point(doc, "3. Bernoulli Naive Bayes:", 
        "Dikhususkan untuk data biner (0 atau 1) yang mengindikasikan keberadaan atau ketiadaan fitur (presence/absence), sangat efektif untuk teks pendek "
        "di mana kemunculan kata kunci tertentu lebih bernilai daripada kuantitas frekuensinya.")

    add_image_with_caption(doc, "visualisasi_gaussian_nb.png", 
                           "Gambar 2: (A) Estimasi Densitas Fitur 1D Gaussian dan Titik Batas Keputusan; (B) Decision Boundary 2D Gaussian Naive Bayes", width_inches=6.0)

    add_heading_styled(doc, "2.6 Parameter dan Hyperparameter Penting", level=2)
    add_body_paragraph(doc, 
        "Salah satu daya tarik terbesar Naive Bayes dalam rekayasa sistem machine learning adalah kesederhanaan konfigurasinya. Algoritma ini "
        "memiliki jumlah hyperparameter yang sangat minimal sehingga tidak memerlukan proses penyesuaian (hyperparameter tuning) yang melelahkan. "
        "Rincian parameter internal dan hyperparameter disajikan pada Tabel 1:")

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
        ("Prior P(C)", "Parameter", "Semua Varian", "Dihitung dari proporsi kemunculan sampel tiap kelas pada data latih (dapat diatur manual untuk kasus data tidak seimbang)."),
        ("Mean (mu) & Var (sigma^2)", "Parameter", "Gaussian NB", "Dihitung dari rata-rata dan varians empiris tiap fitur pada masing-masing kelas untuk membentuk kurva normal."),
        ("Alpha (Smoothing)", "Hyperparameter", "Multinomial & Bernoulli NB", "Konstanta penghalusan Laplace (umumnya 1.0) untuk mengeliminasi zero probability pada data baru."),
        ("var_smoothing", "Hyperparameter", "Gaussian NB", "Fraksi varians terbesar yang ditambahkan ke varians perhitungan guna menjaga stabilitas numerik.")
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
        "Naive Bayes memiliki sekumpulan keunggulan kompetitif yang membuatnya tetap menjadi salah satu algoritma paling banyak digunakan "
        "dalam lanskap industri kecerdasan buatan modern:")
    
    add_bullet_point(doc, "1. Kecepatan Komputasi yang Sangat Ekstrim (Linear Time Complexity):", 
        "Karena tidak mengandalkan prosedur optimasi bertahap yang lambat (seperti algoritma backpropagation atau gradient descent) melainkan "
        "hanya kalkulasi agregasi statistik langsung, fase pelatihan model hanya membutuhkan kompleksitas O(N * d). Model ini sanggup memproses "
        "jutaan baris dokumen dalam hitungan detik.")
    
    add_bullet_point(doc, "2. Performa Unggul pada Ruang Fitur Berdimensi Sangat Tinggi:", 
        "Pada domain Natural Language Processing (NLP) di mana dimensi fitur kosakata dapat mencapai puluhan ribu (d >> N), Naive Bayes terbukti "
        "kebal terhadap ancaman overfitting jika dikomparasikan dengan model non-linier kompleks seperti Decision Tree atau Jaringan Saraf Tiruan "
        "yang tidak teregulasi ketat.")
    
    add_bullet_point(doc, "3. Efisiensi Penggunaan Sampel Data Latih (Sample Efficiency):", 
        "Sebagai model probabilistik generatif, Naive Bayes mampu mencapai ambang konvergensi kesalahan asimptotik dengan jumlah sampel pelatihan "
        "yang jauh lebih kecil dibandingkan model diskriminatif seperti Logistic Regression.")
    
    add_bullet_point(doc, "4. Ketahanan Alami terhadap Fitur yang Tidak Relevan (Noise Tolerance):", 
        "Fitur atau kata acak yang tidak mengandung korelasi prediktif terhadap kelas target akan memiliki distribusi probabilitas yang relatif "
        "seragam di seluruh kelas, sehingga kontribusinya dalam perkalian posterior saling meniadakan secara alami.")
    
    add_bullet_point(doc, "5. Kemudahan Penjelasan Keputusan (White-Box Model & Interpretability):", 
        "Setiap hasil prediksi dapat diaudit dan ditelusuri secara transparan ke probabilitas log-likelihood masing-masing fitur, memudahkan "
        "insinyur machine learning melakukan penelusuran galat (debugging) dan audit etika algoritma.")

    add_heading_styled(doc, "3.2 Kekurangan dan Kelemahan Fatal", level=2)
    add_body_paragraph(doc, 
        "Di balik berbagai keunggulannya, pengembang sistem harus memperhatikan beberapa keterbatasan fundamental yang melekat pada Naive Bayes:")
    
    add_bullet_point(doc, "1. Pelanggaran Asumsi Independensi Bersyarat di Dunia Nyata:", 
        "Fitur-fitur empiris hampir selalu memiliki keterkaitan korelasi yang nyata. Sebagai contoh, dalam analisis teks bahasa Indonesia, kata "
        "'Kecerdasan' sangat terikat erat dengan kata 'Buatan'. Naive Bayes memperlakukan kemunculan kedua kata ini sebagai dua peristiwa independen, "
        "sehingga menghasilkan pembobotan bukti ganda (over-counting) yang dapat mendistorsi margin keyakinan.")
    
    add_bullet_point(doc, "2. Masalah Zero Frequency pada Data Baru:", 
        "Tanpa penyertaan parameter Laplace Smoothing, fitur yang belum pernah diobservasi pada salah satu kelas selama pelatihan akan "
        "menyebabkan probabilitas posterior kelas tersebut langsung jatuh ke angka nol mutlak, mengabaikan seluruh sinyal fitur lain yang ada.")
    
    add_bullet_point(doc, "3. Estimasi Probabilitas Terdistorsi (Poorly Calibrated Probabilities):", 
        "Meskipun urutan peringkat (ranking) prediksi kelas Naive Bayes sangat akurat, nilai probabilitas numerik output-nya kerap kali terdistorsi "
        "menjadi nilai ekstrim (sangat mendekati 1.0 atau 0.0) akibat akumulasi perkalian probabilitas berulang. Nilai posterior Naive Bayes tidak "
        "boleh digunakan langsung sebagai estimasi risiko peluang tanpa melewati kalibrasi lanjutan (seperti Isotonic Regression atau Platt Scaling).")
    
    add_bullet_point(doc, "4. Ketidakmampuan Memodelkan Hubungan Non-Linier Kompleks:", 
        "Garis pemisah keputusan Naive Bayes bersifat linier pada ruang logaritmik (atau kuadratik pada varian Gaussian). Model ini tidak dirancang "
        "untuk menangkap interaksi multi-fitur yang rumit sebagaimana yang dapat dieksekusi dengan baik oleh Random Forest atau Deep Learning.")

    # PAGE BREAK SETELAH BAB 3
    doc.add_page_break()

    # ==========================
    # 4. CONTOH PENERAPAN DI DUNIA NYATA
    # ==========================
    add_heading_styled(doc, "4. Contoh Penerapan di Dunia Nyata", level=1)
    
    add_heading_styled(doc, "4.1 Studi Kasus Industri Nyata", level=2)
    add_body_paragraph(doc, 
        "Algoritma Naive Bayes telah lama membuktikan kehandalannya dalam infrastruktur komputasi komersial berskala global di berbagai domain industri:")
    
    add_bullet_point(doc, "Studi Kasus 1: Penyaringan Email Spam (Anti-Spam Filtering) di Industri Layanan Email:", 
        "Penyedia surat elektronik terkemuka seperti Google Gmail, Microsoft Outlook, dan SpamAssassin memanfaatkan Multinomial Naive Bayes "
        "sebagai gerbang pertahanan pertama (first-line defense). Algoritma ini mengevaluasi kemunculan kata-kata berisiko (misal: 'hadiah gratis', "
        "'klaim sekarang', 'transfer bank', 'investasi kilat') bersamaan dengan informasi header pengirim. Dengan latensi inferensi di bawah "
        "satu milidetik, arsitektur ini sanggup memfilter miliaran email yang masuk setiap harinya tanpa menurunkan performa server pengiriman.")
    
    add_bullet_point(doc, "Studi Kasus 2: Analisis Sentimen Konsumen dan Monitoring Opini Publik (E-Commerce & Media Sosial):", 
        "Raksasa e-commerce dan agensi analitik media memproses ratusan ribu ulasan produk atau kiriman media sosial setiap menitnya. "
        "Multinomial Naive Bayes digunakan untuk mengelompokkan ulasan pelanggan secara otomatis ke dalam kategori Positif, Netral, atau Negatif. "
        "Kemampuannya mengolah representasi matriks renggang (sparse matrix TF-IDF) yang masif memungkinkan bisnis mendeteksi isu ketidakpuasan "
        "konsumen terhadap produk secara real-time.")
    
    add_bullet_point(doc, "Studi Kasus 3: Triase Medis Cepat dan Skrining Klinis di Sektor Pelayanan Kesehatan:", 
        "Dalam Clinical Decision Support System (CDSS), Naive Bayes diimplementasikan untuk melakukan triase awal terhadap rekam medis elektronik "
        "pasien instalasi gawat darurat (IGD). Model menganalisis kumpulan tanda vital, riwayat klinis, dan keluhan utama guna memprediksi "
        "tingkat keparahan atau potensi penyakit infeksi, sehingga dokter jaga dapat memprioritaskan penanganan medis bagi pasien berisiko kritis.")

    add_heading_styled(doc, "4.2 Karakteristik Dataset yang Ideal untuk Naive Bayes", level=2)
    add_body_paragraph(doc, 
        "Berdasarkan karakteristik operasionalnya, Naive Bayes akan memberikan performa puncak apabila diaplikasikan pada dataset dengan profil berikut:")
    add_bullet_point(doc, "Dataset Berbasis Teks dan Representasi Bag-of-Words:", 
        "Data dengan ribuan dimensi kata unik namun memiliki matriks renggang (sparse), di mana mayoritas fitur bernilai nol pada tiap observasi.")
    add_bullet_point(doc, "Dataset Kategorikal Diskrit Multi-Kelas:", 
        "Data yang tersusun atas fitur-fitur kategori diskret yang memerlukan pemetaan frekuensi probabilitas langsung.")
    add_bullet_point(doc, "Kondisi Rasio Sampel-ke-Fitur yang Rendah (Small Data, High Dimension):", 
        "Situasi di mana jumlah baris sampel latih N terbatas sementara jumlah variabel prediktor d sangat banyak, di mana model diskriminatif "
        "cenderung mengalami kendala overfitting.")
    add_bullet_point(doc, "Sistem Komputasi Streaming Berlatensi Rendah (Real-Time Systems):", 
        "Sistem cerdas pada edge devices, mikrokontroler, atau arsitektur server mikro yang menuntut respons inferensi seketika dengan konsumsi CPU minimal.")

    # PAGE BREAK SETELAH BAB 4
    doc.add_page_break()

    # ==========================
    # 5. KESIMPULAN DAN REKOMENDASI
    # ==========================
    add_heading_styled(doc, "5. Kesimpulan dan Rekomendasi", level=1)
    
    add_heading_styled(doc, "5.1 Kesimpulan", level=2)
    add_body_paragraph(doc, 
        "Berdasarkan kajian teoritis, formulasi matematis, dan analisis komparasi penerapan yang telah dipaparkan, dapat diambil beberapa poin kesimpulan penting:")
    add_bullet_point(doc, "Efektivitas Paradoksikal yang Kuat:", 
        "Meskipun dibangun atas asumsi independensi fitur yang naif dan secara teoritis tidak realistis, Naive Bayes tetap menghasilkan performa "
        "klasifikasi yang sangat kompetitif dan akurat berkat ketahanannya terhadap derau data (noise).")
    add_bullet_point(doc, "Keunggulan Kecepatan dan Efisiensi Daya:", 
        "Dengan kompleksitas waktu linier O(N * d) serta bebas dari komputasi optimasi gradien yang iteratif, Naive Bayes merupakan salah satu "
        "algoritma pembelajaran mesin paling hemat sumber daya di dunia kecerdasan buatan.")
    add_bullet_point(doc, "Model Acuan Standar (Gold Baseline):", 
        "Dalam setiap proyek rekayasa klasifikasi teks dan NLP, Naive Bayes wajib dijadikan model baseline pertama untuk menetapkan batas dasar performa "
        "sebelum menginvestasikan sumber daya pada model jaringan saraf tiruan yang lebih kompleks.")

    add_heading_styled(doc, "5.2 Rekomendasi Pemilihan Algoritma", level=2)
    add_body_paragraph(doc, 
        "Sebagai pedoman implementasi praktis bagi praktisi data dan insinyur machine learning, berikut rekomendasi strategis dalam pemilihan algoritma:")
    add_bullet_point(doc, "Pilihlah Naive Bayes apabila:", 
        "(1) Permasalahan Anda berfokus pada klasifikasi teks, penambangan data dokumen, atau analisis sentimen berskala besar; "
        "(2) Kebutuhan aplikasi menuntut proses pelatihan ulang (retraining) dan prediksi secara instan dalam sistem streaming data; "
        "(3) Infrastruktur komputasi memiliki keterbatasan memori RAM dan daya pemrosesan CPU; atau "
        "(4) Volume data latih berlabel yang tersedia sangat terbatas.")
    add_bullet_point(doc, "Pertimbangkan Algoritma Lain (seperti SVM, Random Forest, atau XGBoost) apabila:", 
        "(1) Terdapat interaksi ketergantungan non-linier yang sangat kuat dan kompleks antar-fitur data; "
        "(2) Anda memerlukan estimasi probabilitas numerik terkalibrasi yang sangat akurat (bukan sekadar prediksi kelas biner atau ranking); atau "
        "(3) Dataset bertipe numerik tabular kontinu dengan relasi multivariat yang padat.")

    # PAGE BREAK SETELAH BAB 5
    doc.add_page_break()

    # ==========================
    # 6. DAFTAR PUSTAKA
    # ==========================
    add_heading_styled(doc, "6. Daftar Pustaka", level=1)
    
    references = [
        "Bayes, T. (1763). 'An Essay towards solving a Problem in the Doctrine of Chances.' Philosophical Transactions of the Royal Society of London, 53, 370–418.",
        "Graham, P. (2002). 'A Plan for Spam.' On Lisp, MIT Press / paulgraham.com.",
        "Hastie, T., Tibshirani, R., & Friedman, J. (2009). The Elements of Statistical Learning: Data Mining, Inference, and Prediction (2nd ed.). New York: Springer-Verlag.",
        "Maron, M. E. (1961). 'Automatic Indexing: An Experimental Inquiry.' Journal of the ACM (JACM), 8(3), 404–417.",
        "McCallum, A., & Nigam, K. (1998). 'A comparison of event models for Naive Bayes text classification.' AAAI-98 Workshop on Learning for Text Categorization, 752, 41–48.",
        "Mitchell, T. M. (1997). Machine Learning. New York: McGraw-Hill Education.",
        "Russell, S., & Norvig, P. (2020). Artificial Intelligence: A Modern Approach (4th ed.). Hoboken: Pearson Education.",
        "Zhang, H. (2004). 'The optimality of Naive Bayes.' Proceedings of the Seventeenth International Florida Artificial Intelligence Research Society Conference (FLAIRS 2004), 562–567."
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
    print(f"Report successfully generated and saved to: {output_filename}")

if __name__ == '__main__':
    build_polished_report()
