import os
import docx
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def generate_report():
    doc = Document()

    # 1. Base Styles
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Times New Roman'
    normal_style.font.size = Pt(12)
    normal_style.font.color.rgb = RGBColor(0, 0, 0)
    normal_style.paragraph_format.line_spacing = 1.5
    normal_style.paragraph_format.space_after = Pt(0)
    normal_style.paragraph_format.space_before = Pt(0)

    # 2. Page Setup (A4, Margins: Inside 3cm, Right 2.5cm, Top 2.5cm, Bottom 2.5cm)
    sec_cover = doc.sections[0]
    sec_cover.page_width = Cm(21.0)
    sec_cover.page_height = Cm(29.7)
    sec_cover.top_margin = Cm(2.5)
    sec_cover.bottom_margin = Cm(2.5)
    sec_cover.left_margin = Cm(3.0)   # Inside 3.0 cm
    sec_cover.right_margin = Cm(2.5)  # Right 2.5 cm

    # Helpers
    def set_cell_padding(cell, top=80, bottom=80, left=120, right=120):
        tcPr = cell._tc.get_or_add_tcPr()
        tcMar = OxmlElement('w:tcMar')
        for m, val in [('w:top', top), ('w:bottom', bottom), ('w:left', left), ('w:right', right)]:
            node = OxmlElement(m)
            node.set(qn('w:w'), str(val))
            node.set(qn('w:type'), 'dxa')
            tcMar.append(node)
        tcPr.append(tcMar)

    def set_clean_table_borders(table, color="000000", sz="4"):
        tblPr = table._tbl.tblPr
        borders = parse_xml(
            f'<w:tblBorders {nsdecls("w")}>\n'
            f'  <w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>\n'
            f'  <w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>\n'
            f'  <w:insideH w:val="single" w:sz="2" w:space="0" w:color="D3D3D3"/>\n'
            f'  <w:insideV w:val="none"/>\n'
            f'  <w:left w:val="none"/>\n'
            f'  <w:right w:val="none"/>\n'
            f'</w:tblBorders>'
        )
        tblPr.append(borders)

    def set_box_table_borders(table, color="000000", sz="4"):
        tblPr = table._tbl.tblPr
        borders = parse_xml(
            f'<w:tblBorders {nsdecls("w")}>\n'
            f'  <w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>\n'
            f'  <w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>\n'
            f'  <w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>\n'
            f'  <w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>\n'
            f'  <w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>\n'
            f'  <w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>\n'
            f'</w:tblBorders>'
        )
        tblPr.append(borders)

    def add_page_number_field(run):
        fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls('w'))
        instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls('w'))
        fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls('w'))
        fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls('w'))
        run._r.append(fldChar1)
        run._r.append(instrText)
        run._r.append(fldChar2)
        run._r.append(fldChar3)

    # =========================================================================
    # HALAMAN COVER (Mengikuti Posisi & Elemen Template Baru Secara Presisi)
    # =========================================================================
    p0 = doc.add_paragraph()
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.line_spacing = 1.5
    r0 = p0.add_run("ANALISIS CARA KERJA ALGORITMA SUPERVISED LEARNING")
    r0.font.name = 'Times New Roman'
    r0.font.size = Pt(12)
    r0.font.bold = True

    p1 = doc.add_paragraph()
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.line_spacing = 1.5
    r1 = p1.add_run("ALGORITMA NAIVE BAYES")
    r1.font.name = 'Times New Roman'
    r1.font.size = Pt(12)
    r1.font.bold = True
    r1.font.italic = True

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.line_spacing = 1.5
    r2 = p2.add_run("MATA KULIAH: MACHINE LEARNING")
    r2.font.name = 'Times New Roman'
    r2.font.size = Pt(12)
    r2.font.bold = True

    p3 = doc.add_paragraph()
    p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p3.paragraph_format.line_spacing = 1.5
    p3.paragraph_format.space_before = Pt(12)
    r3_a = p3.add_run("Disusun Oleh:\n")
    r3_a.font.name = 'Times New Roman'
    r3_a.font.size = Pt(12)
    r3_a.font.bold = True
    r3_b = p3.add_run("Kelompok 5")
    r3_b.font.name = 'Times New Roman'
    r3_b.font.size = Pt(12)

    # Tabel Anggota Kelompok di Cover
    t_mem = doc.add_table(rows=5, cols=2)
    t_mem.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_mem.autofit = False
    set_box_table_borders(t_mem, color="000000", sz="4")
    m_widths = [Cm(6.5), Cm(4.0)]
    m_data = [
        ("Nama Anggota Kelompok", "NIM"),
        ("Hasbi As Shiddiq", "246512027"),
        ("Rizky Septian", "246512028"),
        ("Irham Muhamad Syam", "246512029"),
        ("Rachman Fauzy", "246512030")
    ]
    for r_i, row in enumerate(t_mem.rows):
        for c_i, cell in enumerate(row.cells):
            cell.width = m_widths[c_i]
            set_cell_padding(cell, top=70, bottom=70, left=100, right=100)
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.space_before = Pt(0)
            val = m_data[r_i][c_i]
            r = p.add_run(val)
            r.font.name = 'Times New Roman'
            r.font.size = Pt(11)
            if r_i == 0:
                r.font.bold = True
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                if c_i == 1:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                else:
                    p.alignment = WD_ALIGN_PARAGRAPH.LEFT

    # Logo Universitas Ma'soem
    p_logo = doc.add_paragraph()
    p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_logo.paragraph_format.space_before = Pt(28)
    p_logo.paragraph_format.space_after = Pt(28)
    if os.path.exists("extracted_media/image1.jpeg"):
        p_logo.add_run().add_picture("extracted_media/image1.jpeg", width=Cm(4.2))

    # Instansi di Bagian Bawah Cover
    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inst.paragraph_format.line_spacing = 1.5
    inst_text = (
        "S1 INFORMATIKA\n"
        "FAKULTAS TEKNIK\n"
        "UNIVERSITAS MA'SOEM\n"
        "SUMEDANG\n"
        "2026/2027"
    )
    r_inst = p_inst.add_run(inst_text)
    r_inst.font.name = 'Times New Roman'
    r_inst.font.size = Pt(12)
    r_inst.font.bold = True

    # =========================================================================
    # SECTION 2: ISI LAPORAN (Langsung Mengikuti Bab 1 s/d 6 Sesuai Template Baru)
    # =========================================================================
    sec_body = doc.add_section(docx.enum.section.WD_SECTION.NEW_PAGE)
    sec_body.page_width = Cm(21.0)
    sec_body.page_height = Cm(29.7)
    sec_body.top_margin = Cm(2.5)
    sec_body.bottom_margin = Cm(2.5)
    sec_body.left_margin = Cm(3.0)   # Inside 3.0 cm
    sec_body.right_margin = Cm(2.5)  # Right 2.5 cm

    # Setup Page Numbering: First page centered bottom, subsequent pages top right
    sectPr = sec_body._sectPr
    pgNumType = sectPr.find(qn('w:pgNumType'))
    if pgNumType is None:
        pgNumType = OxmlElement('w:pgNumType')
        sectPr.append(pgNumType)
    pgNumType.set(qn('w:fmt'), 'decimal')
    pgNumType.set(qn('w:start'), '1')

    sec_body.different_first_page_header_footer = True

    # First page footer (Center bottom)
    first_footer = sec_body.first_page_footer
    first_footer.is_linked_to_previous = False
    p_ff = first_footer.paragraphs[0]
    p_ff.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_ff.text = ""
    r_ff = p_ff.add_run()
    r_ff.font.name = 'Times New Roman'
    r_ff.font.size = Pt(12)
    add_page_number_field(r_ff)

    # First page header (Empty)
    first_header = sec_body.first_page_header
    first_header.is_linked_to_previous = False
    first_header.paragraphs[0].text = ""

    # Subsequent pages header (Right top)
    header = sec_body.header
    header.is_linked_to_previous = False
    p_h = header.paragraphs[0]
    p_h.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_h.text = ""
    r_h = p_h.add_run()
    r_h.font.name = 'Times New Roman'
    r_h.font.size = Pt(12)
    add_page_number_field(r_h)

    # Subsequent pages footer (Empty)
    footer = sec_body.footer
    footer.is_linked_to_previous = False
    footer.paragraphs[0].text = ""

    # Helper functions for sections
    def add_chapter_title(title_text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_before = Pt(16)
        p.paragraph_format.space_after = Pt(6)
        r = p.add_run(title_text)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(14)
        r.font.bold = True

    def add_subchapter_title(title_text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run(title_text)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(12)
        r.font.bold = True

    def add_body(runs):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.first_line_indent = Cm(0.75)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(4)
        for txt, it, bd in runs:
            r = p.add_run(txt)
            r.font.name = 'Times New Roman'
            r.font.size = Pt(12)
            r.font.italic = it
            r.font.bold = bd
        return p

    def add_point(title_str, runs, indent_cm=0.75):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.left_indent = Cm(indent_cm)
        p.paragraph_format.first_line_indent = Cm(-indent_cm)
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(4)
        r_t = p.add_run(title_str + " ")
        r_t.font.name = 'Times New Roman'
        r_t.font.size = Pt(12)
        r_t.font.bold = True
        for txt, it, bd in runs:
            r = p.add_run(txt)
            r.font.name = 'Times New Roman'
            r.font.size = Pt(12)
            r.font.italic = it
            r.font.bold = bd
        return p

    def add_equation(eq_str, eq_num_str):
        # Spasi 1.5 enter sebelum persamaan
        p_ent = doc.add_paragraph()
        p_ent.paragraph_format.line_spacing = 1.5
        p_ent.paragraph_format.space_after = Pt(0)

        t = doc.add_table(rows=1, cols=2)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        c0, c1 = t.rows[0].cells[0], t.rows[0].cells[1]
        c0.width = Cm(13.0)
        c1.width = Cm(2.5)

        p0 = c0.paragraphs[0]
        p0.paragraph_format.line_spacing = 1.15
        p0.paragraph_format.left_indent = Cm(0.75)
        p0.paragraph_format.space_after = Pt(0)
        r0 = p0.add_run(eq_str)
        r0.font.name = 'Times New Roman'
        r0.font.size = Pt(11)
        r0.font.italic = True

        p1 = c1.paragraphs[0]
        p1.paragraph_format.line_spacing = 1.15
        p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p1.paragraph_format.space_after = Pt(0)
        r1 = p1.add_run(f"({eq_num_str})")
        r1.font.name = 'Times New Roman'
        r1.font.size = Pt(11)
        r1.font.bold = True

        p_post = doc.add_paragraph()
        p_post.paragraph_format.line_spacing = 1.5
        p_post.paragraph_format.space_after = Pt(2)

    # -------------------------------------------------------------------------
    # 1. Pendahuluan dan Latar Belakang
    # -------------------------------------------------------------------------
    add_chapter_title("1. Pendahuluan dan Latar Belakang")

    add_subchapter_title("Definisi Algoritma:")
    add_body([
        ("Naive Bayes merupakan salah satu metode klasifikasi dalam pembelajaran mesin terbimbing (", False, False),
        ("supervised learning", True, False),
        (") yang bekerja berdasarkan prinsip probabilitas melalui penerapan Teorema Bayes. Algoritma ini dirancang untuk memprediksi peluang suatu sampel data masuk ke dalam kategori tertentu berdasarkan nilai fitur atau variabel input yang dimilikinya. Ciri utama yang membedakan metode ini adalah digunakannya asumsi independensi fitur bersyarat (", False, False),
        ("class-conditional independence", True, False),
        ("). Artinya, algoritma menganggap setiap fitur berdiri sendiri dan tidak saling memengaruhi jika kelas targetnya sudah diketahui.", False, False)
    ])
    add_body([
        ("Istilah '", False, False),
        ("Naive", True, False),
        ("' atau naif disematkan karena asumsi tersebut dinilai terlalu menyederhanakan kondisi nyata. Pada praktiknya, fitur-fitur dalam suatu dataset sering kali memiliki korelasi atau keterkaitan tersembunyi. Sebagai contoh, dalam data teks, kemunculan suatu kata biasanya berkaitan erat dengan kata lainnya. Namun menariknya, penyederhanaan ini justru membuat perhitungan komputasi menjadi sangat ringkas dan cepat tanpa mengorbankan kualitas prediksi secara drastis. Karena alasan tersebut, Naive Bayes sangat sering dijadikan model acuan pertama (", False, False),
        ("baseline model", True, False),
        (") pada berbagai proyek klasifikasi teks, pemrosesan bahasa alami (", False, False),
        ("natural language processing", True, False),
        ("), dan penyaringan dokumen berskala besar.", False, False)
    ])

    add_subchapter_title("Sejarah / Tokoh Penemu:")
    add_body([
        ("Landasan pemikiran algoritma ini berasal dari gagasan Thomas Bayes (1701–1761), seorang pendeta dan matematikawan asal Inggris. Ia merumuskan cara memperbarui nilai peluang suatu peristiwa jika ada informasi atau bukti baru yang ditemukan. Catatan pemikiran tersebut baru dipublikasikan pada tahun 1763 setelah ia wafat, melalui makalah berjudul ", False, False),
        ("\"An Essay towards solving a Problem in the Doctrine of Chances\"", True, False),
        (" yang dipresentasikan oleh sahabatnya, Richard Price. Bentuk persamaan matematis yang kita kenal saat ini kemudian disempurnakan secara terpisah oleh matematikawan Prancis, Pierre-Simon Laplace, pada tahun 1774.", False, False)
    ])
    add_body([
        ("Dalam bidang ilmu komputer, penerapan Teorema Bayes untuk klasifikasi otomatis pertama kali digagas oleh M. E. Maron pada tahun 1961 untuk keperluan pengindeksan dokumen perpustakaan. Popularitas algoritma ini meningkat pesat pada era 1990-an seiring meluasnya penggunaan internet, di mana Naive Bayes menjadi tulang punggung utama pada sistem filter email ", False, False),
        ("spam", True, False),
        (". Salah satu tonggak penting yang membuat metode ini semakin populer di kalangan pengembang perangkat lunak adalah esai berjudul ", False, False),
        ("\"A Plan for Spam\"", True, False),
        (" yang ditulis oleh Paul Graham pada tahun 2002.", False, False)
    ])

    add_subchapter_title("Analogi Sederhana:")
    add_body([
        ("Untuk memahami logika kerja Naive Bayes dengan intuitif, dapat digunakan dua perumpamaan sederhana dari kehidupan sehari-hari:", False, False)
    ])
    add_point("• Analogi Diagnosis Dokter:", [
        ("Ketika seorang pasien datang ke klinik dengan keluhan demam, batuk, dan sakit kepala, dokter perlu menentukan apakah pasien menderita flu atau sekadar kelelahan. Naive Bayes bekerja dengan cara memeriksa riwayat statistik dari masing-masing gejala secara terpisah: seberapa sering orang yang sakit flu mengalami demam, seberapa sering mengalami batuk, dan seberapa sering sakit kepala. Dokter tidak memusingkan apakah batuk itu yang memicu sakit kepala atau sebaliknya. Peluang dari ketiga gejala tersebut cukup dikalikan dengan tingkat penyebaran penyakit flu di masyarakat. Keputusan diagnosis kemudian diambil berdasarkan nilai peluang gabungan yang paling besar.", False, False)
    ])
    add_point("• Analogi Menebak Jenis Buah:", [
        ("Bayangkan kita diminta menebak jenis buah yang tersimpan di dalam kantong tertutup hanya berdasarkan tiga ciri fisik: berwarna oranye, berbentuk bulat, dan berdiameter 8 cm. Naive Bayes akan menghitung peluang masing-masing ciri tersebut secara mandiri terhadap kandidat buah seperti jeruk, apel, atau tomat. Algoritma tidak menganalisis hubungan biologis antara warna dan bentuk buah, melainkan hanya mengalikan seluruh peluang kemunculan ciri tersebut. Buah dengan akumulasi probabilitas tertinggi langsung dipilih sebagai tebakan akhir.", False, False)
    ])

    # -------------------------------------------------------------------------
    # 2. Teori dan Konsep Matematis
    # -------------------------------------------------------------------------
    add_chapter_title("2. Teori dan Konsep Matematis")

    add_subchapter_title("Prinsip Kerja Utama:")
    add_body([
        ("Naive Bayes tergolong sebagai model generatif (", False, False),
        ("generative model", True, False),
        ("). Berbeda dengan model diskriminatif seperti ", False, False),
        ("Support Vector Machine", True, False),
        (" (SVM) atau ", False, False),
        ("Logistic Regression", True, False),
        (" yang langsung mencari garis batas pemisah antar-kelas, model generatif mempelajari bagaimana data pada setiap kelas terbentuk secara probabilitas. Model ini memetakan peluang kemunculan fitur pada suatu kelas tertentu sekaligus memperhitungkan seberapa sering kelas tersebut muncul pada data historis.", False, False)
    ])
    add_body([
        ("Siklus kerja Naive Bayes terbagi menjadi dua tahapan teknis utama:", False, False)
    ])
    add_point("1. Tahap Pelatihan (Training Process):", [
        ("Model membaca seluruh dataset latih untuk menghitung frekuensi kemunculan kelas (", False, False),
        ("Prior", True, False),
        (") dan menghitung frekuensi nilai dari masing-masing fitur untuk tiap kelas (", False, False),
        ("Likelihood", True, False),
        ("). Karena tidak memerlukan proses iterasi penyesuaian bobot berulang seperti algoritma berbasis ", False, False),
        ("gradient descent", True, False),
        (", tahap pelatihan ini selesai dengan sangat cepat dalam kompleksitas waktu linier ", False, False),
        ("O(N * d)", True, False),
        (", di mana N adalah jumlah sampel data dan d adalah jumlah dimensi fitur.", False, False)
    ])
    add_point("2. Tahap Pengujian (Prediction Process):", [
        ("Saat menerima sampel data baru, model menghitung nilai peluang posterior untuk semua kemungkinan kelas berdasarkan parameter yang telah dihitung pada tahap pelatihan. Kelas yang menghasilkan nilai peluang paling tinggi dipilih sebagai hasil prediksi akhir menggunakan aturan keputusan ", False, False),
        ("Maximum A Posteriori", True, False),
        (" (MAP).", False, False)
    ])

    add_subchapter_title("Persamaan Matematis / Rumus Utama:")
    add_body([
        ("Hubungan matematis antara kelas target C dan vektor fitur masukan X dirumuskan melalui Teorema Bayes dasar:", False, False)
    ])

    add_equation("P(C | X) = [ P(X | C) * P(C) ] / P(X)", "1")

    add_body([
        ("Penjelasan dari masing-masing komponen pada Persamaan (1) meliputi:", False, False)
    ])
    add_point("• P(C | X) (Posterior Probability):", [
        ("Peluang bahwa suatu sampel tergolong ke dalam kelas C setelah fitur X diamati secara nyata.", False, False)
    ])
    add_point("• P(X | C) (Likelihood):", [
        ("Kemungkinan munculnya kombinasi fitur X jika diketahui sampel tersebut berasal dari kelas C.", False, False)
    ])
    add_point("• P(C) (Prior Probability):", [
        ("Peluang awal kemunculan kelas C yang dihitung dari proporsi frekuensi kelas tersebut pada data latih.", False, False)
    ])
    add_point("• P(X) (Evidence):", [
        ("Peluang total kemunculan fitur X di seluruh kelas sebagai faktor normalisasi skala.", False, False)
    ])

    # Visualisasi Gambar 1 (Instruksi Dosen: Wajib gunakan visualisasi/grafik)
    p_ent_g1 = doc.add_paragraph()
    p_ent_g1.paragraph_format.line_spacing = 1.5
    p_g1 = doc.add_paragraph()
    p_g1.alignment = WD_ALIGN_PARAGRAPH.LEFT
    if os.path.exists("extracted_media/image2.png"):
        p_g1.add_run().add_picture("extracted_media/image2.png", width=Cm(12.5))

    p_cap_g1 = doc.add_paragraph()
    p_cap_g1.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_cap_g1.paragraph_format.line_spacing = 1.0
    p_cap_g1.paragraph_format.space_before = Pt(4)
    p_cap_g1.paragraph_format.space_after = Pt(12)
    r_g1_lbl = p_cap_g1.add_run("Gambar 1: ")
    r_g1_lbl.font.name = 'Times New Roman'
    r_g1_lbl.font.size = Pt(11)
    r_g1_lbl.font.italic = True
    r_g1_txt = p_cap_g1.add_run("Struktur Dekomposisi Teorema Bayes dan Alur Formulasi Naive Bayes\nSumber: Dokumentasi Analisis Kelompok 5 (2026)")
    r_g1_txt.font.name = 'Times New Roman'
    r_g1_txt.font.size = Pt(10)

    add_body([
        ("Ketika jumlah fitur d bertambah banyak, di mana ", False, False),
        ("X = (x1, x2, ..., xd)", True, False),
        (", perhitungan probabilitas gabungan secara penuh menjadi mustahil karena memerlukan dataset yang sangat masif. Asumsi independensi naif mengatasi hal ini dengan memecah perhitungan gabungan menjadi perkalian antar-fitur secara mandiri:", False, False)
    ])

    add_equation("P(X | C) = P(x1 | C) * P(x2 | C) * ... * P(xd | C) = PROD_{i=1}^d P(xi | C)", "2")

    add_body([
        ("Karena nilai penyebut P(X) konstan untuk seluruh kelas yang dibandingkan, penentuan keputusan cukup mencari kelas dengan nilai pembilang terbesar melalui aturan ", False, False),
        ("Maximum A Posteriori", True, False),
        (" (MAP):", False, False)
    ])

    add_equation("y_hat = argmax_{c in C} [ P(C=c) * PROD_{i=1}^d P(xi | C=c) ]", "3")

    add_body([
        ("Dalam komputasi nyata, perkalian beruntun angka desimal kecil rentan memicu galat ", False, False),
        ("floating-point underflow", True, False),
        (". Untuk mencegah hal tersebut, persamaan ditransformasikan ke dalam penjumlahan logaritma natural (", False, False),
        ("log-likelihood", True, False),
        ("):", False, False)
    ])

    add_equation("y_hat = argmax_{c in C} [ ln P(C=c) + SUM_{i=1}^d ln P(xi | C=c) ]", "4")

    add_body([
        ("Jika suatu fitur pada data uji tidak pernah muncul pada data latih kelas tertentu, nilai ", False, False),
        ("P(xi | C) = 0", True, False),
        (", yang akan melenyapkan seluruh peluang kelas menjadi nol mutlak (", False, False),
        ("Zero Frequency Problem", True, False),
        ("). Masalah ini diatasi menggunakan ", False, False),
        ("Laplace Smoothing", True, False),
        (" dengan menyisipkan konstanta alfa (alpha = 1):", False, False)
    ])

    add_equation("P(w | C) = ( N_{wc} + alpha ) / ( N_c + alpha * |V| )", "5")

    # Varian Naive Bayes & Visualisasi Gambar 2
    add_subchapter_title("Varian-Varian Naive Bayes Berdasarkan Karakteristik Data:")
    add_point("1. Gaussian Naive Bayes:", [
        ("Digunakan khusus untuk fitur kontinu (angka riil). Diasumsikan mengikuti kurva distribusi normal (Gaussian) dengan fungsi densitas probabilitas (PDF):", False, False)
    ])

    add_equation("P(xi | C=c) = (1 / sqrt(2*pi*sigma_{ci}^2)) * exp( - (xi - mu_{ci})^2 / (2*sigma_{ci}^2) )", "6")

    add_point("2. Multinomial Naive Bayes:", [
        ("Digunakan untuk data diskret frekuensi kemunculan kata (", False, False),
        ("word counts", True, False),
        ("), standar utama untuk analisis teks dan sentimen.", False, False)
    ])
    add_point("3. Bernoulli Naive Bayes:", [
        ("Didesain khusus untuk data biner (0 atau 1) yang hanya mencatat ada atau tidak adanya suatu fitur.", False, False)
    ])

    p_ent_g2 = doc.add_paragraph()
    p_ent_g2.paragraph_format.line_spacing = 1.5
    p_g2 = doc.add_paragraph()
    p_g2.alignment = WD_ALIGN_PARAGRAPH.LEFT
    if os.path.exists("extracted_media/image3.png"):
        p_g2.add_run().add_picture("extracted_media/image3.png", width=Cm(13.0))

    p_cap_g2 = doc.add_paragraph()
    p_cap_g2.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_cap_g2.paragraph_format.line_spacing = 1.0
    p_cap_g2.paragraph_format.space_before = Pt(4)
    p_cap_g2.paragraph_format.space_after = Pt(12)
    r_g2_lbl = p_cap_g2.add_run("Gambar 2: ")
    r_g2_lbl.font.name = 'Times New Roman'
    r_g2_lbl.font.size = Pt(11)
    r_g2_lbl.font.italic = True
    r_g2_txt = p_cap_g2.add_run("(A) Estimasi Densitas Fitur 1D Gaussian; (B) Decision Boundary 2D Gaussian Naive Bayes\nSumber: Dokumentasi Analisis Kelompok 5 (2026)")
    r_g2_txt.font.name = 'Times New Roman'
    r_g2_txt.font.size = Pt(10)

    # Parameter atau Hyperparameter Penting
    add_subchapter_title("Parameter atau Hyperparameter Penting:")
    add_body([
        ("Komponen internal yang dipelajari dari data (parameter) serta setelan konfigurasi pengguna (hyperparameter) pada Naive Bayes dirangkum pada Tabel 1 di bawah ini:", False, False)
    ])

    p_ent_t1 = doc.add_paragraph()
    p_ent_t1.paragraph_format.line_spacing = 1.5
    p_cap_t1 = doc.add_paragraph()
    p_cap_t1.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_cap_t1.paragraph_format.line_spacing = 1.0
    p_cap_t1.paragraph_format.space_after = Pt(4)
    r_t1_lbl = p_cap_t1.add_run("Tabel 1: ")
    r_t1_lbl.font.name = 'Times New Roman'
    r_t1_lbl.font.size = Pt(11)
    r_t1_lbl.font.italic = True
    r_t1_txt = p_cap_t1.add_run("Ringkasan Parameter dan Hyperparameter pada Algoritma Naive Bayes")
    r_t1_txt.font.name = 'Times New Roman'
    r_t1_txt.font.size = Pt(11)
    r_t1_txt.font.bold = True

    t1 = doc.add_table(rows=5, cols=4)
    t1.alignment = WD_TABLE_ALIGNMENT.LEFT
    t1.autofit = False
    set_clean_table_borders(t1, color="000000", sz="6")
    t1_widths = [Cm(3.0), Cm(2.5), Cm(3.2), Cm(6.8)]
    t1_data = [
        ("Komponen", "Jenis", "Varian Terkait", "Fungsi dan Keterangan"),
        ("Prior P(C)", "Parameter", "Semua Varian", "Dihitung langsung dari proporsi jumlah sampel tiap kelas pada data latih."),
        ("Mean & Variance", "Parameter", "Gaussian NB", "Dihitung dari rata-rata empiris dan varians tiap fitur per kelas untuk kurva normal."),
        ("Alpha (Smoothing)", "Hyperparameter", "Multinomial & Bernoulli NB", "Faktor penghalus Laplace (standar 1.0) untuk mencegah zero probability."),
        ("var_smoothing", "Hyperparameter", "Gaussian NB", "Porsi varians yang ditambahkan untuk menjaga kestabilan angka desimal.")
    ]
    for r_idx, row in enumerate(t1.rows):
        for c_idx, cell in enumerate(row.cells):
            cell.width = t1_widths[c_idx]
            set_cell_padding(cell, top=70, bottom=70, left=100, right=100)
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(t1_data[r_idx][c_idx])
            r.font.name = 'Times New Roman'
            r.font.size = Pt(10)
            if r_idx == 0:
                r.font.bold = True
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                if c_idx in [1, 2]:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                else:
                    p.alignment = WD_ALIGN_PARAGRAPH.LEFT

    p_src_t1 = doc.add_paragraph()
    p_src_t1.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_src_t1.paragraph_format.line_spacing = 1.0
    p_src_t1.paragraph_format.space_before = Pt(4)
    p_src_t1.paragraph_format.space_after = Pt(14)
    r_src = p_src_t1.add_run("Sumber: Dokumentasi Analisis Kelompok 5 (2026)")
    r_src.font.name = 'Times New Roman'
    r_src.font.size = Pt(10)

    # -------------------------------------------------------------------------
    # 3. Kelebihan dan Kekurangan
    # -------------------------------------------------------------------------
    add_chapter_title("3. Kelebihan dan Kekurangan")

    add_subchapter_title("Kelebihan:")
    add_body([
        ("Keunggulan paling mencolok dari Naive Bayes terletak pada efisiensi komputasinya. Karena proses pelatihan hanya berupa penghitungan frekuensi kemunculan data dan estimasi parameter statistik sederhana, algoritma ini tidak memerlukan penyesuaian bobot berulang. Kompleksitas waktunya yang bersifat linier ", False, False),
        ("O(N * d)", True, False),
        (" membuat proses pelatihan ratusan ribu sampel data selesai dalam hitungan detik. Kecepatan ini sangat berharga untuk sistem yang memerlukan pelatihan ulang secara berkala.", False, False)
    ])
    add_body([
        ("Selain berkecepatan tinggi, Naive Bayes sangat tangguh saat bekerja dengan dataset berdimensi tinggi (", False, False),
        ("high-dimensional data", True, False),
        ("), seperti klasifikasi teks di mana jumlah kosakata unik dapat mencapai puluhan ribu fitur. Pada situasi di mana jumlah fitur jauh melebihi jumlah sampel data, model kompleks seperti pohon keputusan sering mengalami ", False, False),
        ("overfitting", True, False),
        (", sedangkan Naive Bayes cenderung tetap stabil. Algoritma ini juga hemat memori dan memiliki toleransi yang tinggi terhadap fitur pengganggu (", False, False),
        ("noise", True, False),
        ("), karena pengaruh fitur yang tidak relevan akan saling meniadakan secara alami.", False, False)
    ])
    add_body([
        ("Keunggulan penting lainnya adalah transparansi keputusan (", False, False),
        ("interpretability", True, False),
        ("). Berbeda dengan model kotak hitam (", False, False),
        ("black-box", True, False),
        (") seperti jaringan saraf tiruan, pengembang dapat menelusuri secara pasti kata atau fitur apa yang paling berkontribusi mendorong sampel data ke kelas tertentu hanya dengan meninjau matriks probabilitasnya.", False, False)
    ])

    add_subchapter_title("Kekurangan:")
    add_body([
        ("Di balik keunggulannya, kelemahan mendasar Naive Bayes bersumber langsung dari asumsi independensi fiturnya. Dalam kenyataan riil, variabel data hampir selalu memiliki keterkaitan korelasi. Sebagai contoh, dalam bahasa Indonesia kata 'Mesin' sangat sering bergandengan dengan kata 'Pembelajaran'. Naive Bayes memperlakukan kedua kata tersebut secara terpisah dan mandiri, sehingga informasi dari pasangan kata tersebut dihitung dua kali secara berlebihan.", False, False)
    ])
    add_body([
        ("Kelemahan berikutnya adalah buruknya kalibrasi estimasi probabilitas output. Meskipun urutan peringkat kelas hasil prediksinya sangat akurat, nilai probabilitas numerik yang dihasilkan sering kali terlalu ekstrem mendekati angka 1 atau angka 0 akibat perkalian berantai angka kecil. Oleh sebab itu, angka probabilitas Naive Bayes tidak boleh langsung ditafsirkan sebagai nilai probabilitas murni tanpa melalui proses kalibrasi lanjutan (misalnya dengan ", False, False),
        ("Platt Scaling", True, False),
        (").", False, False)
    ])
    add_body([
        ("Terakhir, karena batas keputusan Naive Bayes bersifat linier pada ruang logaritma, model ini tidak dapat menangkap interaksi multi-fitur non-linier yang rumit. Jika dataset memiliki interdependensi antar-fitur yang rapat, algoritma seperti ", False, False),
        ("Random Forest", True, False),
        (" atau SVM berbasis ", False, False),
        ("kernel", True, False),
        (" umumnya menghasilkan akurasi yang lebih unggul.", False, False)
    ])

    # -------------------------------------------------------------------------
    # 4. Contoh Penerapan di Dunia Nyata
    # -------------------------------------------------------------------------
    add_chapter_title("4. Contoh Penerapan di Dunia Nyata")

    add_subchapter_title("Studi Kasus:")
    add_body([
        ("Berkat kecepatan inferensi dan kebutuhan komputasinya yang sangat ringan, Naive Bayes diimplementasikan pada berbagai sektor industri terkemuka:", False, False)
    ])
    add_point("1. Penyaringan Email Spam pada Layanan Surel:", [
        ("Penyedia layanan email seperti Gmail, Yahoo Mail, maupun perangkat lunak ", False, False),
        ("open-source", True, False),
        (" SpamAssassin mengimplementasikan Multinomial Naive Bayes sebagai penyaring lini pertama. Sistem memindai kemunculan kata-kata berisiko (misalnya 'klaim hadiah', 'transfer uang segera', 'verifikasi kata sandi') beserta reputasi pengirim. Karena inferensi berlangsung di bawah satu milidetik, sistem mampu memilah jutaan email masuk per detik secara ", False, False),
        ("real-time", True, False),
        (" tanpa membebani infrastruktur server.", False, False)
    ])
    add_point("2. Analisis Sentimen Ulasan pada E-Commerce:", [
        ("Platform perdagangan elektronik mengolah puluhan ribu komentar produk harian. Multinomial Naive Bayes digunakan mengelompokkan ulasan pembeli ke dalam polaritas Positif, Netral, atau Negatif. Keandalan model dalam menangani matriks renggang (", False, False),
        ("sparse matrix", True, False),
        (") memudahkan pelaporan kepuasan konsumen secara otomatis kepada manajemen.", False, False)
    ])
    add_point("3. Triase Klinis dan Skrining Awal pada Fasilitas Medis:", [
        ("Pada sistem pendukung keputusan medis (", False, False),
        ("Clinical Decision Support System", True, False),
        ("), Naive Bayes membantu tenaga medis di instalasi gawat darurat melakukan triase awal gejala pasien berdasarkan tanda-tanda vital dan keluhan utama guna memprioritaskan tindakan penyelamatan kritis.", False, False)
    ])

    add_subchapter_title("Jenis Dataset:")
    add_body([
        ("Naive Bayes memberikan performa optimal pada dataset yang memiliki karakteristik teknis berikut:", False, False)
    ])
    add_point("• Dataset Berbasis Teks atau Kosakata Masif:", [
        ("Dataset dengan puluhan ribu dimensi kata namun tersimpan dalam bentuk matriks renggang bernilai nol pada mayoritas entri.", False, False)
    ])
    add_point("• Dataset Fitur Kategorikal Diskrit:", [
        ("Variabel input berupa kategori di mana frekuensi kemunculan dapat langsung dipetakan ke tabel probabilitas tanpa aproksimasi berat.", False, False)
    ])
    add_point("• Rasio Sampel-ke-Fitur Rendah (Low Sample-to-Feature Ratio):", [
        ("Dataset di mana jumlah baris sampel relatif sedikit dibandingkan jumlah fiturnya, situasi di mana model parametrik lain sangat rentan ", False, False),
        ("overfitting", True, False),
        (".", False, False)
    ])
    add_point("• Sistem Waktu Nyata Berlatensi Rendah (Low Latency):", [
        ("Aplikasi pada perangkat seluler atau mikrokontroler IoT yang menuntut respon kilat dengan penggunaan daya komputasi dan memori yang sangat terbatas.", False, False)
    ])

    # -------------------------------------------------------------------------
    # 5. Kesimpulan dan Rekomendasi
    # -------------------------------------------------------------------------
    add_chapter_title("5. Kesimpulan dan Rekomendasi")

    add_subchapter_title("Kesimpulan:")
    add_body([
        ("Berdasarkan kajian teoritis, formulasi matematis, serta evaluasi komputasi yang telah dijabarkan, dapat ditarik beberapa simpulan mendasar:", False, False)
    ])
    add_point("1. Efektivitas Teruji di Lapangan:", [
        ("Meskipun dibangun atas asumsi independensi fitur yang naif dan hampir tidak pernah terwujud di dunia nyata, Naive Bayes terbukti secara empiris mampu memberikan akurasi klasifikasi yang kompetitif dan tangguh terhadap pencilan data.", False, False)
    ])
    add_point("2. Efisiensi Sumber Daya Luar Biasa:", [
        ("Dengan kompleksitas waktu pelatihan linier ", False, False),
        ("O(N * d)", True, False),
        (" dan tanpa siklus iterasi bobot berulang, Naive Bayes merupakan salah satu metode klasifikasi paling ringan dan ekonomis dalam ranah pembelajaran mesin.", False, False)
    ])
    add_point("3. Standar Acuan Model (Baseline) yang Ideal:", [
        ("Pada setiap proyek rekayasa klasifikasi teks dan data tabular awal, Naive Bayes sangat direkomendasikan sebagai patokan performa awal sebelum mengeksplorasi algoritma yang lebih rumit.", False, False)
    ])

    add_subchapter_title("Rekomendasi:")
    add_body([
        ("Sebagai pedoman praktis bagi praktisi dalam menentukan arsitektur pembelajaran mesin:", False, False)
    ])
    add_point("a. Pilihlah Naive Bayes apabila:", [
        ("(1) Masalah berfokus pada klasifikasi teks, dokumen, atau analisis sentimen; (2) Sistem menuntut inferensi berlatensi sub-milidetik; (3) Kapasitas komputasi prosesor dan memori sangat terbatas; atau (4) Data latih yang tersedia relatif sedikit.", False, False)
    ])
    add_point("b. Pertimbangkan Algoritma Lain (SVM, Random Forest, Gradient Boosting) apabila:", [
        ("(1) Terdapat korelasi non-linier yang kuat antar-fitur data; (2) Aplikasi memerlukan estimasi nilai probabilitas numerik yang terkalibrasi presisi; atau (3) Data tabular kontinu memiliki interaksi multivariat yang padat.", False, False)
    ])

    # -------------------------------------------------------------------------
    # 6. Daftar Pustaka
    # -------------------------------------------------------------------------
    add_chapter_title("6. Daftar Pustaka")

    refs = [
        ("Bayes, T. (1763). An Essay towards solving a Problem in the Doctrine of Chances. ", "Philosophical Transactions of the Royal Society of London", ", 53, 370–418."),
        ("Graham, P. (2002). ", "A Plan for Spam", ". Diakses dari http://www.paulgraham.com/spam.html pada 20 Oktober 2026."),
        ("Hastie, T., Tibshirani, R., & Friedman, J. (2009). ", "The Elements of Statistical Learning: Data Mining, Inference, and Prediction", " (Edisi ke-2). New York: Springer-Verlag."),
        ("Maron, M. E. (1961). Automatic Indexing: An Experimental Inquiry. ", "Journal of the ACM (JACM)", ", 8(3), 404–417."),
        ("McCallum, A., & Nigam, K. (1998). A comparison of event models for Naive Bayes text classification. ", "AAAI-98 Workshop on Learning for Text Categorization", ", 752, 41–48."),
        ("Mitchell, T. M. (1997). ", "Machine Learning", ". New York: McGraw-Hill Education."),
        ("Russell, S., & Norvig, P. (2020). ", "Artificial Intelligence: A Modern Approach", " (Edisi ke-4). Hoboken: Pearson Education."),
        ("Zhang, H. (2004). The optimality of Naive Bayes. ", "Proceedings of the Seventeenth International Florida Artificial Intelligence Research Society Conference (FLAIRS 2004)", ", 562–567.")
    ]

    for p1_txt, it_txt, p2_txt in refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.left_indent = Cm(1.25)
        p.paragraph_format.first_line_indent = Cm(-1.25)
        p.paragraph_format.space_after = Pt(6)

        r1 = p.add_run(p1_txt)
        r1.font.name = 'Times New Roman'
        r1.font.size = Pt(12)

        r_it = p.add_run(it_txt)
        r_it.font.name = 'Times New Roman'
        r_it.font.size = Pt(12)
        r_it.font.italic = True

        r2 = p.add_run(p2_txt)
        r2.font.name = 'Times New Roman'
        r2.font.size = Pt(12)

    out_path = "Laporan Analisis Algoritma Machine Learning - Kelompok 5 Naive Bayes (Sesuai Template & Format).docx"
    doc.save(out_path)
    print(f"File created successfully: {out_path}")

if __name__ == "__main__":
    generate_report()
