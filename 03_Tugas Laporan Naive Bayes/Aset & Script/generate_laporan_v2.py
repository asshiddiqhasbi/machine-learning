import os
import docx
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def create_report():
    doc = Document()

    # Define color black
    BLACK = RGBColor(0, 0, 0)

    # Base Normal Style setup
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Times New Roman'
    normal_style.font.size = Pt(12)
    normal_style.font.color.rgb = BLACK
    normal_style.paragraph_format.line_spacing = 1.5
    normal_style.paragraph_format.space_after = Pt(0)
    normal_style.paragraph_format.space_before = Pt(0)

    # Configure Default Section (Section 1: Cover)
    cover_sec = doc.sections[0]
    cover_sec.page_width = Cm(21.0)
    cover_sec.page_height = Cm(29.7)
    cover_sec.top_margin = Cm(2.5)
    cover_sec.bottom_margin = Cm(2.5)
    cover_sec.left_margin = Cm(3.0)   # inside 3 cm
    cover_sec.right_margin = Cm(2.5)  # right 2.5 cm

    # Helper function for setting cell margins
    def set_cell_padding(cell, top=100, bottom=100, left=150, right=150):
        tcPr = cell._tc.get_or_add_tcPr()
        tcMar = OxmlElement('w:tcMar')
        for m, val in [('w:top', top), ('w:bottom', bottom), ('w:left', left), ('w:right', right)]:
            node = OxmlElement(m)
            node.set(qn('w:w'), str(val))
            node.set(qn('w:type'), 'dxa')
            tcMar.append(node)
        tcPr.append(tcMar)

    # Helper function for table borders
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

    def setup_section_numbering(section, fmt="decimal", start=1, is_first_page_centered=True):
        sectPr = section._sectPr
        pgNumType = sectPr.find(qn('w:pgNumType'))
        if pgNumType is None:
            pgNumType = OxmlElement('w:pgNumType')
            sectPr.append(pgNumType)
        pgNumType.set(qn('w:fmt'), fmt)
        if start is not None:
            pgNumType.set(qn('w:start'), str(start))

        section.different_first_page_header_footer = is_first_page_centered
        
        # If roman/preliminary, footer center on all pages
        if fmt == "lowerRoman":
            section.different_first_page_header_footer = False
            footer = section.footer
            footer.is_linked_to_previous = False
            p = footer.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.text = ""
            r = p.add_run()
            r.font.name = 'Times New Roman'
            r.font.size = Pt(12)
            add_page_number_field(r)
        else:
            # Main section: first page center bottom, subsequent pages top right
            first_footer = section.first_page_footer
            first_footer.is_linked_to_previous = False
            p_ff = first_footer.paragraphs[0]
            p_ff.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_ff.text = ""
            r_ff = p_ff.add_run()
            r_ff.font.name = 'Times New Roman'
            r_ff.font.size = Pt(12)
            add_page_number_field(r_ff)

            # Normal header (for subsequent pages in this section)
            header = section.header
            header.is_linked_to_previous = False
            p_h = header.paragraphs[0]
            p_h.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            p_h.text = ""
            r_h = p_h.add_run()
            r_h.font.name = 'Times New Roman'
            r_h.font.size = Pt(12)
            add_page_number_field(r_h)

            # Normal footer (empty)
            footer = section.footer
            footer.is_linked_to_previous = False
            footer.paragraphs[0].text = ""

    # =========================================================================
    # 1. HALAMAN JUDUL (COVER)
    # =========================================================================
    p_cov_type = doc.add_paragraph()
    p_cov_type.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cov_type.paragraph_format.line_spacing = 1.15
    r = p_cov_type.add_run("LAPORAN PRAKTIKUM ANALISIS ALGORITMA")
    r.font.name = 'Times New Roman'
    r.font.size = Pt(14)
    r.font.bold = True

    p_cov_title = doc.add_paragraph()
    p_cov_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cov_title.paragraph_format.line_spacing = 1.15
    p_cov_title.paragraph_format.space_before = Pt(8)
    r = p_cov_title.add_run("ANALISIS CARA KERJA ALGORITMA SUPERVISED LEARNING:\nALGORITMA NAIVE BAYES")
    r.font.name = 'Times New Roman'
    r.font.size = Pt(14)
    r.font.bold = True

    p_cov_sub = doc.add_paragraph()
    p_cov_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cov_sub.paragraph_format.space_before = Pt(6)
    r = p_cov_sub.add_run("Mata Kuliah: Machine Learning")
    r.font.name = 'Times New Roman'
    r.font.size = Pt(12)
    r.font.bold = True

    # Logo
    p_logo = doc.add_paragraph()
    p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_logo.paragraph_format.space_before = Pt(24)
    p_logo.paragraph_format.space_after = Pt(24)
    if os.path.exists("extracted_media/image1.jpeg"):
        p_logo.add_run().add_picture("extracted_media/image1.jpeg", width=Cm(4.5))

    p_by = doc.add_paragraph()
    p_by.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p_by.add_run("Disusun Oleh:\nKELOMPOK 5")
    r.font.name = 'Times New Roman'
    r.font.size = Pt(12)
    r.font.bold = True

    # Member Table on Cover
    table_cov = doc.add_table(rows=5, cols=2)
    table_cov.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_cov.autofit = False

    members = [
        ("Nama Anggota", "NIM"),
        ("Hasbi As Shiddiq", "246512027"),
        ("Rizky Septian", "246512028"),
        ("Irham Muhamad Syam", "246512029"),
        ("Rachman Fauzy", "246512030")
    ]
    set_box_table_borders(table_cov, color="000000", sz="4")
    col_widths = [Cm(7.0), Cm(4.5)]
    for row_idx, row in enumerate(table_cov.rows):
        for col_idx, cell in enumerate(row.cells):
            cell.width = col_widths[col_idx]
            set_cell_padding(cell, top=80, bottom=80, left=120, right=120)
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.space_before = Pt(0)
            val = members[row_idx][col_idx]
            r = p.add_run(val)
            r.font.name = 'Times New Roman'
            r.font.size = Pt(11)
            if row_idx == 0:
                r.font.bold = True
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                if col_idx == 1:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                else:
                    p.alignment = WD_ALIGN_PARAGRAPH.LEFT

    # Affiliation footer on cover
    p_aff = doc.add_paragraph()
    p_aff.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_aff.paragraph_format.space_before = Pt(36)
    p_aff.paragraph_format.line_spacing = 1.15
    aff_text = (
        "PROGRAM STUDI S1 INFORMATIKA\n"
        "FAKULTAS TEKNIK\n"
        "UNIVERSITAS MA'SOEM\n"
        "SUMEDANG\n"
        "2026/2027"
    )
    r = p_aff.add_run(aff_text)
    r.font.name = 'Times New Roman'
    r.font.size = Pt(12)
    r.font.bold = True

    # =========================================================================
    # SECTION 2: LEMBAR PENGESAHAN, KATA PENGANTAR, DAFTAR ISI, DAFTAR TABEL/GAMBAR
    # (Penomoran Romawi Kecil i, ii, iii... di tengah bawah)
    # =========================================================================
    sec_prelim = doc.add_section(docx.enum.section.WD_SECTION.NEW_PAGE)
    sec_prelim.page_width = Cm(21.0)
    sec_prelim.page_height = Cm(29.7)
    sec_prelim.top_margin = Cm(2.5)
    sec_prelim.bottom_margin = Cm(2.5)
    sec_prelim.left_margin = Cm(3.0)
    sec_prelim.right_margin = Cm(2.5)
    setup_section_numbering(sec_prelim, fmt="lowerRoman", start=1, is_first_page_centered=True)

    # ----------------- LEMBAR PENGESAHAN -----------------
    p_peng_h = doc.add_paragraph()
    p_peng_h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_peng_h.paragraph_format.space_after = Pt(18)
    r = p_peng_h.add_run("LEMBAR PENGESAHAN")
    r.font.name = 'Times New Roman'
    r.font.size = Pt(14)
    r.font.bold = True

    p_peng_desc = doc.add_paragraph()
    p_peng_desc.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_peng_desc.paragraph_format.line_spacing = 1.5
    p_peng_desc.paragraph_format.first_line_indent = Cm(0.75)
    r = p_peng_desc.add_run(
        "Laporan praktikum mata kuliah Machine Learning dengan judul \"Analisis Cara Kerja Algoritma Supervised Learning: "
        "Algoritma Naive Bayes\" telah diselesaikan dan diperiksa dengan seksama oleh dosen pengampu dan tim penyusun sebagai "
        "salah satu komponen pemenuhan tugas akademik pada Semester Ganjil Tahun Akademik 2026/2027."
    )
    r.font.name = 'Times New Roman'
    r.font.size = Pt(12)

    # Table Pengesahan
    p_space = doc.add_paragraph()
    p_space.paragraph_format.line_spacing = 1.5

    t_sign = doc.add_table(rows=4, cols=2)
    t_sign.alignment = WD_TABLE_ALIGNMENT.CENTER
    col_w_sign = [Cm(7.5), Cm(8.0)]
    sign_data = [
        ("Mengetahui,\nKetua Kelompok 5", "Sumedang, 26 Oktober 2026\nMenyetujui,\nDosen Pengampu"),
        ("\n\n\n\n___________________________\nHASBI AS SHIDDIQ\nNIM. 246512027",
         "\n\n\n\n___________________________\nTITIK WIHAYANTI, S.T., M.Kom.\nNIDN. ........................."),
        ("", ""),
        ("", "")
    ]
    for r_i, row in enumerate(t_sign.rows[:2]):
        for c_i, cell in enumerate(row.cells):
            cell.width = col_w_sign[c_i]
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.line_spacing = 1.15
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(sign_data[r_i][c_i])
            r.font.name = 'Times New Roman'
            r.font.size = Pt(11)

    # ----------------- KATA PENGANTAR -----------------
    doc.add_page_break()
    p_kp_h = doc.add_paragraph()
    p_kp_h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_kp_h.paragraph_format.space_after = Pt(18)
    r = p_kp_h.add_run("KATA PENGANTAR")
    r.font.name = 'Times New Roman'
    r.font.size = Pt(14)
    r.font.bold = True

    kp_texts = [
        "Puji dan syukur ke hadirat Tuhan Yang Maha Esa atas limpahan rahmat, taufik, serta karunia-Nya sehingga tim penyusun dapat menuntaskan laporan praktikum berjudul \"Analisis Cara Kerja Algoritma Supervised Learning: Algoritma Naive Bayes\" tepat pada waktu yang telah ditetapkan. Laporan ini disusun guna memenuhi tugas akademik mata kuliah Machine Learning pada Program Studi S1 Informatika, Fakultas Teknik, Universitas Ma'soem.",
        "Penyusunan laporan ini tidak lepas dari bimbingan, dorongan, serta bantuan materiil maupun moril dari berbagai pihak. Oleh karena itu, melalui lembar ini tim penyusun ingin menyampaikan rasa terima kasih dan apresiasi yang setinggi-tingginya kepada:",
        "1.  Ibu Titik Wihayanti, S.T., M.Kom., selaku Dosen Pengampu mata kuliah Machine Learning yang senantiasa meluangkan waktu memberikan bimbingan teori, panduan metodologi, serta telaah konstruktif terhadap penyelesaian materi ini.",
        "2.  Bapak Dekan Fakultas Teknik dan segenap jajaran Ketua Program Studi S1 Informatika Universitas Ma'soem atas tersedianya sarana perkuliahan yang representatif.",
        "3.  Rekan-rekan mahasiswa Kelompok 5 yang telah bekerja sama dengan solid, penuh dedikasi, serta bertanggung jawab dalam menyelesaikan studi pustaka dan analisis materi.",
        "Tim penyusun menyadari sepenuhnya bahwa laporan ini masih memiliki kekurangan baik dari segi kedalaman analisis maupun sistematika penyajian. Oleh sebab itu, kritik dan saran yang membangun dari para pembaca sangat kami harapkan guna penyempurnaan karya ilmiah berikutnya. Semoga laporan ini dapat memberikan manfaat edukatif dan memperluas wawasan mengenai implementasi algoritma pembelajaran mesin berbasis probabilitas."
    ]

    for idx, txt in enumerate(kp_texts):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        if idx in [0, 1, 5]:
            p.paragraph_format.first_line_indent = Cm(0.75)
        else:
            p.paragraph_format.left_indent = Cm(0.75)
            p.paragraph_format.first_line_indent = Cm(-0.75)
        r = p.add_run(txt)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(12)

    p_kp_sign = doc.add_paragraph()
    p_kp_sign.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_kp_sign.paragraph_format.space_before = Pt(18)
    p_kp_sign.paragraph_format.line_spacing = 1.15
    r = p_kp_sign.add_run("Sumedang, 26 Oktober 2026\n\n\n\nTim Penyusun (Kelompok 5)")
    r.font.name = 'Times New Roman'
    r.font.size = Pt(12)

    # ----------------- DAFTAR ISI -----------------
    doc.add_page_break()
    p_di_h = doc.add_paragraph()
    p_di_h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_di_h.paragraph_format.space_after = Pt(18)
    r = p_di_h.add_run("DAFTAR ISI")
    r.font.name = 'Times New Roman'
    r.font.size = Pt(14)
    r.font.bold = True

    toc_entries = [
        ("LEMBAR JUDUL", "i", True, 0),
        ("LEMBAR PENGESAHAN", "ii", True, 0),
        ("KATA PENGANTAR", "iii", True, 0),
        ("DAFTAR ISI", "iv", True, 0),
        ("DAFTAR TABEL", "v", True, 0),
        ("DAFTAR GAMBAR", "vi", True, 0),
        ("BAB I PENDAHULUAN", "1", True, 0),
        ("    1.1 Definisi Algoritma", "1", False, 1),
        ("    1.2 Sejarah dan Tokoh Penemu", "1", False, 1),
        ("    1.3 Analogi Sederhana dalam Kehidupan Sehari-hari", "2", False, 1),
        ("BAB II TEORI DAN KONSEP MATEMATIS", "3", True, 0),
        ("    2.1 Prinsip Kerja Utama", "3", False, 1),
        ("    2.2 Formulasi Teorema Bayes dan Asumsi Independensi Naif", "3", False, 1),
        ("    2.3 Aturan Keputusan Maximum A Posteriori (MAP) dan Log-Likelihood", "4", False, 1),
        ("    2.4 Penanganan Zero Frequency Problem (Laplace Smoothing)", "5", False, 1),
        ("    2.5 Varian-Varian Naive Bayes Berdasarkan Karakteristik Data", "6", False, 1),
        ("    2.6 Parameter dan Hyperparameter Penting", "8", False, 1),
        ("BAB III KELEBIHAN DAN KEKURANGAN", "9", True, 0),
        ("    3.1 Kelebihan Algoritma", "9", False, 1),
        ("    3.2 Kekurangan dan Kelemahan Fatal", "9", False, 1),
        ("BAB IV CONTOH PENERAPAN DI DUNIA NYATA", "11", True, 0),
        ("    4.1 Studi Kasus Industri Nyata", "11", False, 1),
        ("    4.2 Karakteristik Dataset yang Ideal untuk Naive Bayes", "12", False, 1),
        ("BAB V KESIMPULAN DAN REKOMENDASI", "13", True, 0),
        ("    5.1 Kesimpulan", "13", False, 1),
        ("    5.2 Rekomendasi Pemilihan Algoritma", "13", False, 1),
        ("DAFTAR PUSTAKA", "15", True, 0),
        ("LAMPIRAN", "16", True, 0),
    ]

    t_toc = doc.add_table(rows=len(toc_entries), cols=2)
    t_toc.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, (title, page, is_bold, lvl) in enumerate(toc_entries):
        row = t_toc.rows[i]
        c0, c1 = row.cells[0], row.cells[1]
        c0.width = Cm(13.5)
        c1.width = Cm(2.0)
        p0 = c0.paragraphs[0]
        p1 = c1.paragraphs[0]
        p0.paragraph_format.line_spacing = 1.15
        p1.paragraph_format.line_spacing = 1.15
        p0.paragraph_format.space_after = Pt(2)
        p1.paragraph_format.space_after = Pt(2)
        p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT

        # Leader dots
        clean_title = title.strip()
        pad_dots = " " + "." * max(5, 75 - len(clean_title) - (lvl * 4))
        r0 = p0.add_run(title + pad_dots)
        r0.font.name = 'Times New Roman'
        r0.font.size = Pt(11)
        r0.font.bold = is_bold

        r1 = p1.add_run(page)
        r1.font.name = 'Times New Roman'
        r1.font.size = Pt(11)
        r1.font.bold = is_bold

    # ----------------- DAFTAR TABEL & GAMBAR -----------------
    doc.add_page_break()
    p_dt_h = doc.add_paragraph()
    p_dt_h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_dt_h.paragraph_format.space_after = Pt(18)
    r = p_dt_h.add_run("DAFTAR TABEL")
    r.font.name = 'Times New Roman'
    r.font.size = Pt(14)
    r.font.bold = True

    tables_list = [
        ("Tabel 2.1  Ringkasan Parameter dan Hyperparameter pada Naive Bayes", "8")
    ]
    t_tab = doc.add_table(rows=len(tables_list), cols=2)
    t_tab.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, (ttl, pg) in enumerate(tables_list):
        row = t_tab.rows[i]
        c0, c1 = row.cells[0], row.cells[1]
        c0.width = Cm(13.5)
        c1.width = Cm(2.0)
        p0 = c0.paragraphs[0]
        p1 = c1.paragraphs[0]
        p0.paragraph_format.line_spacing = 1.15
        p1.paragraph_format.line_spacing = 1.15
        p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        r0 = p0.add_run(ttl + " " + "." * (72 - len(ttl)))
        r0.font.name = 'Times New Roman'
        r0.font.size = Pt(11)
        r1 = p1.add_run(pg)
        r1.font.name = 'Times New Roman'
        r1.font.size = Pt(11)

    p_dg_h = doc.add_paragraph()
    p_dg_h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_dg_h.paragraph_format.space_before = Pt(28)
    p_dg_h.paragraph_format.space_after = Pt(18)
    r = p_dg_h.add_run("DAFTAR GAMBAR")
    r.font.name = 'Times New Roman'
    r.font.size = Pt(14)
    r.font.bold = True

    figs_list = [
        ("Gambar 2.1  Struktur Dekomposisi Teorema Bayes dan Alur Formulasi", "4"),
        ("Gambar 2.2  Estimasi Densitas 1D Gaussian dan Decision Boundary 2D", "7")
    ]
    t_fig = doc.add_table(rows=len(figs_list), cols=2)
    t_fig.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, (ttl, pg) in enumerate(figs_list):
        row = t_fig.rows[i]
        c0, c1 = row.cells[0], row.cells[1]
        c0.width = Cm(13.5)
        c1.width = Cm(2.0)
        p0 = c0.paragraphs[0]
        p1 = c1.paragraphs[0]
        p0.paragraph_format.line_spacing = 1.15
        p1.paragraph_format.line_spacing = 1.15
        p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        r0 = p0.add_run(ttl + " " + "." * (72 - len(ttl)))
        r0.font.name = 'Times New Roman'
        r0.font.size = Pt(11)
        r1 = p1.add_run(pg)
        r1.font.name = 'Times New Roman'
        r1.font.size = Pt(11)

    # =========================================================================
    # SECTION 3: ISI UTAMA LAPORAN (BAB I - BAB V, DAFTAR PUSTAKA, LAMPIRAN)
    # Penomoran Arab (1, 2, 3...) sisi kanan atas, BAB BARU di tengah bawah
    # =========================================================================
    sec_main = doc.add_section(docx.enum.section.WD_SECTION.NEW_PAGE)
    sec_main.page_width = Cm(21.0)
    sec_main.page_height = Cm(29.7)
    sec_main.top_margin = Cm(2.5)
    sec_main.bottom_margin = Cm(2.5)
    sec_main.left_margin = Cm(3.0)   # inside 3 cm
    sec_main.right_margin = Cm(2.5)  # right 2.5 cm
    setup_section_numbering(sec_main, fmt="decimal", start=1, is_first_page_centered=True)

    # Helper functions for main content
    def add_chapter_header(bab_num, bab_title):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(18)
        r = p.add_run(f"BAB {bab_num}\n{bab_title.upper()}")
        r.font.name = 'Times New Roman'
        r.font.size = Pt(14)
        r.font.bold = True

    def add_subchapter_header(num_title):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(6)
        r = p.add_run(num_title)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(12)
        r.font.bold = True

    def add_body_paragraph(runs_data):
        """
        runs_data is a list of tuples: (text, is_italic, is_bold)
        """
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.first_line_indent = Cm(0.75)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(4)
        for text, it, bd in runs_data:
            r = p.add_run(text)
            r.font.name = 'Times New Roman'
            r.font.size = Pt(12)
            r.font.italic = it
            r.font.bold = bd
        return p

    def add_point_paragraph(title_point, runs_data, indent_cm=0.75):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.left_indent = Cm(indent_cm)
        p.paragraph_format.first_line_indent = Cm(-indent_cm)
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(4)
        
        r_title = p.add_run(title_point + " ")
        r_title.font.name = 'Times New Roman'
        r_title.font.size = Pt(12)
        r_title.font.bold = True
        
        for text, it, bd in runs_data:
            r = p.add_run(text)
            r.font.name = 'Times New Roman'
            r.font.size = Pt(12)
            r.font.italic = it
            r.font.bold = bd
        return p

    def add_equation_box(eq_text, eq_num):
        # Format rule 15: Huruf pertama dimulai setelah sepuluh ketikan spasi dari batas kiri.
        # Nomor persamaan dituliskan di kanan persamaan menempel pada batas kanan halaman dalam tanda kurung (Bab-Nomor).
        p_enter = doc.add_paragraph()
        p_enter.paragraph_format.line_spacing = 1.5
        p_enter.paragraph_format.space_after = Pt(0)

        t = doc.add_table(rows=1, cols=2)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        c0, c1 = t.rows[0].cells[0], t.rows[0].cells[1]
        c0.width = Cm(13.0)
        c1.width = Cm(2.5)

        p0 = c0.paragraphs[0]
        p0.paragraph_format.line_spacing = 1.15
        p0.paragraph_format.left_indent = Cm(0.75) # 10 spaces approx
        p0.paragraph_format.space_after = Pt(0)
        r0 = p0.add_run(eq_text)
        r0.font.name = 'Times New Roman'
        r0.font.size = Pt(11)
        r0.font.italic = True

        p1 = c1.paragraphs[0]
        p1.paragraph_format.line_spacing = 1.15
        p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p1.paragraph_format.space_after = Pt(0)
        r1 = p1.add_run(f"({eq_num})")
        r1.font.name = 'Times New Roman'
        r1.font.size = Pt(11)
        r1.font.bold = True

        p_after = doc.add_paragraph()
        p_after.paragraph_format.line_spacing = 1.5
        p_after.paragraph_format.space_after = Pt(2)

    # -------------------------------------------------------------------------
    # BAB I PENDAHULUAN
    # -------------------------------------------------------------------------
    add_chapter_header("I", "PENDAHULUAN")

    add_subchapter_header("1.1 Definisi Algoritma")
    add_body_paragraph([
        ("Naive Bayes merupakan salah satu metode klasifikasi dalam pembelajaran mesin terbimbing (", False, False),
        ("supervised learning", True, False),
        (") yang bekerja berdasarkan prinsip probabilitas melalui penerapan Teorema Bayes. Algoritma ini dirancang untuk memprediksi peluang suatu sampel data masuk ke dalam kategori tertentu berdasarkan nilai fitur atau variabel input yang dimilikinya. Ciri utama yang membedakan metode ini adalah digunakannya asumsi independensi fitur bersyarat (", False, False),
        ("class-conditional independence", True, False),
        ("). Artinya, algoritma menganggap setiap fitur berdiri sendiri dan tidak saling memengaruhi jika kelas targetnya sudah diketahui.", False, False)
    ])
    add_body_paragraph([
        ("Istilah '", False, False),
        ("Naive", True, False),
        ("' atau naif diberikan karena asumsi tersebut dinilai terlalu menyederhanakan kenyataan. Pada kondisi nyata, fitur-fitur dalam suatu dataset sering kali memiliki korelasi atau keterkaitan tersembunyi. Sebagai contoh, dalam data teks, kemunculan suatu kata biasanya berkaitan erat dengan kata lainnya. Namun menariknya, penyederhanaan ini justru membuat perhitungan komputasi menjadi sangat ringkas tanpa mengorbankan kualitas prediksi secara drastis. Karena alasan tersebut, Naive Bayes sangat sering dijadikan model acuan pertama (", False, False),
        ("baseline model", True, False),
        (") pada berbagai kasus klasifikasi, terutama pada pemrosesan bahasa alami (", False, False),
        ("natural language processing", True, False),
        (") dan penyaringan dokumen berskala besar.", False, False)
    ])

    add_subchapter_header("1.2 Sejarah dan Tokoh Penemu")
    add_body_paragraph([
        ("Landasan pemikiran algoritma ini berakar dari gagasan Thomas Bayes (1701–1761), seorang pendeta dan matematikawan asal Inggris. Ia merumuskan cara memperbarui nilai peluang suatu peristiwa jika ada informasi atau bukti baru yang ditemukan. Catatan pemikiran tersebut baru dipublikasikan pada tahun 1763 setelah ia wafat, melalui makalah berjudul ", False, False),
        ("\"An Essay towards solving a Problem in the Doctrine of Chances\"", True, False),
        (" yang dipresentasikan oleh sahabatnya, Richard Price. Bentuk persamaan matematis yang kita kenal saat ini kemudian disempurnakan secara terpisah oleh matematikawan Prancis, Pierre-Simon Laplace, pada tahun 1774.", False, False)
    ])
    add_body_paragraph([
        ("Dalam bidang ilmu komputer, penerapan Teorema Bayes untuk klasifikasi otomatis pertama kali digagas oleh M. E. Maron pada tahun 1961 untuk keperluan pengindeksan dokumen perpustakaan. Popularitas algoritma ini meningkat pesat pada era 1990-an seiring meluasnya penggunaan internet, di mana Naive Bayes menjadi komponen utama pada sistem filter email ", False, False),
        ("spam", True, False),
        (". Salah satu tonggak penting yang membuat metode ini semakin populer di kalangan pengembang perangkat lunak adalah esai berjudul ", False, False),
        ("\"A Plan for Spam\"", True, False),
        (" yang ditulis oleh Paul Graham pada tahun 2002.", False, False)
    ])

    add_subchapter_header("1.3 Analogi Sederhana dalam Kehidupan Sehari-hari")
    add_body_paragraph([
        ("Untuk memahami logika kerja Naive Bayes dengan intuitif, dapat digunakan dua analogi praktis dari kehidupan sehari-hari:", False, False)
    ])
    add_point_paragraph("a. Analogi Diagnosis Dokter:", [
        ("Ketika seorang pasien datang ke klinik dengan keluhan demam, batuk, dan sakit kepala, dokter perlu menentukan apakah pasien menderita flu atau sekadar kelelahan. Naive Bayes bekerja dengan cara memeriksa riwayat statistik dari masing-masing gejala secara terpisah: seberapa sering orang yang sakit flu mengalami demam, batuk, dan sakit kepala. Dokter tidak memusingkan apakah batuk itu yang memicu sakit kepala atau sebaliknya. Peluang dari ketiga gejala tersebut cukup dikalikan dengan tingkat penyebaran penyakit flu di masyarakat. Keputusan diagnosis kemudian diambil berdasarkan nilai peluang gabungan yang paling besar.", False, False)
    ])
    add_point_paragraph("b. Analogi Menebak Jenis Buah:", [
        ("Bayangkan kita diminta menebak jenis buah yang tersimpan di dalam kantong tertutup hanya berdasarkan tiga ciri fisik: berwarna oranye, berbentuk bulat, dan berdiameter 8 cm. Naive Bayes akan menghitung peluang masing-masing ciri tersebut secara mandiri terhadap kandidat buah seperti jeruk, apel, atau tomat. Algoritma tidak menganalisis hubungan biologis antara warna dan bentuk buah, melainkan hanya mengalikan seluruh peluang kemunculan ciri tersebut. Buah dengan akumulasi probabilitas tertinggi langsung dipilih sebagai tebakan akhir.", False, False)
    ])

    # -------------------------------------------------------------------------
    # BAB II TEORI DAN KONSEP MATEMATIS
    # -------------------------------------------------------------------------
    doc.add_page_break()
    add_chapter_header("II", "TEORI DAN KONSEP MATEMATIS")

    add_subchapter_header("2.1 Prinsip Kerja Utama")
    add_body_paragraph([
        ("Naive Bayes tergolong sebagai model generatif (", False, False),
        ("generative model", True, False),
        ("). Berbeda dengan model diskriminatif seperti ", False, False),
        ("Support Vector Machine", True, False),
        (" (SVM) atau ", False, False),
        ("Logistic Regression", True, False),
        (" yang langsung mencari garis batas pemisah antar-kelas, model generatif mempelajari bagaimana data pada setiap kelas terbentuk secara probabilitas. Model ini memetakan peluang kemunculan fitur pada suatu kelas tertentu sekaligus memperhitungkan seberapa sering kelas tersebut muncul pada data historis.", False, False)
    ])
    add_body_paragraph([
        ("Siklus kerja Naive Bayes terbagi menjadi dua tahapan teknis:", False, False)
    ])
    add_point_paragraph("1. Tahap Pelatihan (Training):", [
        ("Model membaca seluruh dataset latih untuk menghitung frekuensi kemunculan kelas (", False, False),
        ("Prior", True, False),
        (") dan menghitung frekuensi nilai dari masing-masing fitur untuk tiap kelas (", False, False),
        ("Likelihood", True, False),
        ("). Karena tidak memerlukan proses iterasi penyesuaian bobot seperti algoritma berbasis ", False, False),
        ("gradient descent", True, False),
        (", tahap pelatihan ini selesai dengan sangat cepat dalam kompleksitas linier ", False, False),
        ("O(N * d)", True, False),
        (", dengan N adalah jumlah sampel data dan d adalah jumlah fitur.", False, False)
    ])
    add_point_paragraph("2. Tahap Pengujian (Prediction):", [
        ("Saat menerima sampel data baru, model menghitung nilai peluang posterior untuk semua kemungkinan kelas berdasarkan parameter yang telah dihitung pada tahap pelatihan. Kelas yang menghasilkan nilai peluang paling tinggi dipilih sebagai hasil prediksi akhir menggunakan prinsip ", False, False),
        ("Maximum A Posteriori", True, False),
        (" (MAP).", False, False)
    ])

    add_subchapter_header("2.2 Formulasi Teorema Bayes dan Asumsi Independensi Naif")
    add_body_paragraph([
        ("Hubungan matematis antara kelas target C dan vektor fitur masukan X dirumuskan melalui Teorema Bayes dasar:", False, False)
    ])

    add_equation_box("P(C | X) = [ P(X | C) * P(C) ] / P(X)", "2-1")

    add_body_paragraph([
        ("Penjelasan dari masing-masing komponen pada Persamaan (2-1) meliputi:", False, False)
    ])
    add_point_paragraph("• P(C | X) (Posterior):", [
        ("Peluang suatu sampel tergolong ke dalam kelas C setelah fitur X diamati secara nyata.", False, False)
    ])
    add_point_paragraph("• P(X | C) (Likelihood):", [
        ("Kemungkinan munculnya kombinasi fitur X jika diketahui sampel tersebut berasal dari kelas C.", False, False)
    ])
    add_point_paragraph("• P(C) (Prior):", [
        ("Peluang awal kemunculan kelas C yang dihitung dari perbandingan jumlah data kelas tersebut terhadap total seluruh data latih.", False, False)
    ])
    add_point_paragraph("• P(X) (Evidence):", [
        ("Peluang total kemunculan fitur X di semua kelas sebagai faktor normalisasi skala.", False, False)
    ])

    # Gambar 2.1
    p_enter_g1 = doc.add_paragraph()
    p_enter_g1.paragraph_format.line_spacing = 1.5
    p_g1 = doc.add_paragraph()
    p_g1.alignment = WD_ALIGN_PARAGRAPH.LEFT
    if os.path.exists("extracted_media/image2.png"):
        p_g1.add_run().add_picture("extracted_media/image2.png", width=Cm(12.5))
    
    p_cap_g1 = doc.add_paragraph()
    p_cap_g1.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_cap_g1.paragraph_format.line_spacing = 1.0
    p_cap_g1.paragraph_format.space_before = Pt(4)
    p_cap_g1.paragraph_format.space_after = Pt(12)
    r_lbl = p_cap_g1.add_run("Gambar 2.1 ")
    r_lbl.font.name = 'Times New Roman'
    r_lbl.font.size = Pt(11)
    r_lbl.font.italic = True
    r_txt = p_cap_g1.add_run("Struktur Dekomposisi Teorema Bayes dan Alur Formulasi Naive Bayes\nSumber: Dokumentasi Analisis Kelompok 5 (2026)")
    r_txt.font.name = 'Times New Roman'
    r_txt.font.size = Pt(10)

    add_body_paragraph([
        ("Kendala komputasi muncul ketika jumlah fitur d bertambah banyak, di mana ", False, False),
        ("X = (x1, x2, ..., xd)", True, False),
        (". Untuk menghitung probabilitas gabungan secara persis dibutuhkan data yang luar biasa masif. Asumsi independensi naif memecah perhitungan gabungan menjadi perkalian antar-fitur secara mandiri:", False, False)
    ])

    add_equation_box("P(X | C) = P(x1 | C) * P(x2 | C) * ... * P(xd | C) = PROD_{i=1}^d P(xi | C)", "2-2")

    add_subchapter_header("2.3 Aturan Keputusan Maximum A Posteriori (MAP) dan Log-Likelihood")
    add_body_paragraph([
        ("Karena nilai penyebut P(X) selalu tetap untuk seluruh kandidat kelas yang dievaluasi, klasifikasi difokuskan pada pencarian pembilang terbesar menggunakan aturan ", False, False),
        ("Maximum A Posteriori", True, False),
        (" (MAP):", False, False)
    ])

    add_equation_box("y_hat = argmax_{c in C} [ P(C=c) * PROD_{i=1}^d P(xi | C=c) ]", "2-3")

    add_body_paragraph([
        ("Dalam implementasi program, perkalian puluhan angka probabilitas kecil (0 hingga 1) rentan memicu galat ", False, False),
        ("floating-point underflow", True, False),
        (" di mana prosesor menganggap hasil perkalian sebagai angka nol. Untuk mengatasinya, persamaan ditransformasikan ke bentuk penjumlahan logaritma natural (", False, False),
        ("log-likelihood", True, False),
        ("):", False, False)
    ])

    add_equation_box("y_hat = argmax_{c in C} [ ln P(C=c) + SUM_{i=1}^d ln P(xi | C=c) ]", "2-4")

    add_body_paragraph([
        ("Karena fungsi logaritma bersifat monotonik naik, kelas yang memaksimalkan fungsi logaritma dipastikan identik dengan kelas pemaksimal fungsi probabilitas biasa. Selain menjaga stabilitas presisi desimal, operasi penjumlahan dieksekusi jauh lebih cepat oleh prosesor.", False, False)
    ])

    add_subchapter_header("2.4 Penanganan Zero Frequency Problem (Laplace Smoothing)")
    add_body_paragraph([
        ("Kelemahan fatal muncul bila suatu nilai fitur pada data uji belum pernah muncul pada data latih untuk kelas tertentu, sehingga ", False, False),
        ("P(xi | C) = 0", True, False),
        (". Karena perkalian bersifat berantai, keberadaan satu saja angka nol akan melenyapkan seluruh peluang posterior kelas tersebut menjadi nol mutlak (", False, False),
        ("Zero Frequency Problem", True, False),
        (").", False, False)
    ])
    add_body_paragraph([
        ("Masalah ini ditangani menggunakan teknik ", False, False),
        ("Laplace Smoothing", True, False),
        (" (atau ", False, False),
        ("Additive Smoothing", True, False),
        ("). Teknik ini menyisipkan konstanta positif alfa (standar bernilai 1.0) pada pembilang serta menambahkan alfa dikali ukuran kosakata (|V|) pada penyebut:", False, False)
    ])

    add_equation_box("P(w | C) = ( N_{wc} + alpha ) / ( N_c + alpha * |V| )", "2-5")

    add_subchapter_header("2.5 Varian-Varian Naive Bayes Berdasarkan Karakteristik Data")
    add_body_paragraph([
        ("Algoritma Naive Bayes memiliki tiga varian utama yang disesuaikan dengan tipe variabel data:", False, False)
    ])
    add_point_paragraph("1. Gaussian Naive Bayes:", [
        ("Dikhususkan untuk fitur angka kontinu (seperti suhu atau tinggi badan). Diasumsikan mengikuti kurva distribusi normal (Gaussian), di mana peluang dihitung melalui fungsi kepekatan probabilitas (PDF):", False, False)
    ])

    add_equation_box("P(xi | C=c) = (1 / sqrt(2*pi*sigma_{ci}^2)) * exp( - (xi - mu_{ci})^2 / (2*sigma_{ci}^2) )", "2-6")

    add_point_paragraph("2. Multinomial Naive Bayes:", [
        ("Sangat cocok untuk data diskret yang menunjukkan frekuensi kemunculan kata atau token (", False, False),
        ("word counts", True, False),
        ("), seperti pada representasi teks ", False, False),
        ("Bag-of-Words", True, False),
        (" dan pembobotan ", False, False),
        ("TF-IDF", True, False),
        (". Varian ini merupakan standar utama dalam klasifikasi teks dan analisis sentimen.", False, False)
    ])
    add_point_paragraph("3. Bernoulli Naive Bayes:", [
        ("Didesain khusus untuk data biner (0 atau 1) yang hanya mencatat ada atau tidaknya suatu fitur, tanpa memperhitungkan berapa kali fitur tersebut muncul.", False, False)
    ])

    # Gambar 2.2
    p_enter_g2 = doc.add_paragraph()
    p_enter_g2.paragraph_format.line_spacing = 1.5
    p_g2 = doc.add_paragraph()
    p_g2.alignment = WD_ALIGN_PARAGRAPH.LEFT
    if os.path.exists("extracted_media/image3.png"):
        p_g2.add_run().add_picture("extracted_media/image3.png", width=Cm(13.0))

    p_cap_g2 = doc.add_paragraph()
    p_cap_g2.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_cap_g2.paragraph_format.line_spacing = 1.0
    p_cap_g2.paragraph_format.space_before = Pt(4)
    p_cap_g2.paragraph_format.space_after = Pt(12)
    r_lbl2 = p_cap_g2.add_run("Gambar 2.2 ")
    r_lbl2.font.name = 'Times New Roman'
    r_lbl2.font.size = Pt(11)
    r_lbl2.font.italic = True
    r_txt2 = p_cap_g2.add_run("(A) Estimasi Densitas Fitur 1D Gaussian; (B) Garis Batas Keputusan (Decision Boundary) 2D Gaussian Naive Bayes\nSumber: Dokumentasi Analisis Kelompok 5 (2026)")
    r_txt2.font.name = 'Times New Roman'
    r_txt2.font.size = Pt(10)

    add_subchapter_header("2.6 Parameter dan Hyperparameter Penting")
    add_body_paragraph([
        ("Berbeda dengan arsitektur jaringan saraf tiruan (", False, False),
        ("neural network", True, False),
        (") yang rumit, Naive Bayes memiliki konfigurasi parameter yang sangat efisien sebagaimana dirangkum pada Tabel 2.1 di bawah ini:", False, False)
    ])

    # Judul Tabel 2.1 (di atas tabel, spasi 1.0, rata kiri)
    p_enter_t1 = doc.add_paragraph()
    p_enter_t1.paragraph_format.line_spacing = 1.5
    p_cap_t1 = doc.add_paragraph()
    p_cap_t1.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_cap_t1.paragraph_format.line_spacing = 1.0
    p_cap_t1.paragraph_format.space_after = Pt(4)
    r_tlbl = p_cap_t1.add_run("Tabel 2.1 ")
    r_tlbl.font.name = 'Times New Roman'
    r_tlbl.font.size = Pt(11)
    r_tlbl.font.italic = True
    r_ttxt = p_cap_t1.add_run("Ringkasan Parameter dan Hyperparameter pada Algoritma Naive Bayes")
    r_ttxt.font.name = 'Times New Roman'
    r_ttxt.font.size = Pt(11)
    r_ttxt.font.bold = True

    # Tabel 2.1
    t1 = doc.add_table(rows=5, cols=4)
    t1.alignment = WD_TABLE_ALIGNMENT.LEFT
    t1.autofit = False
    set_clean_table_borders(t1, color="000000", sz="6")
    t1_widths = [Cm(3.0), Cm(2.5), Cm(3.2), Cm(6.8)]
    t1_data = [
        ("Komponen", "Jenis", "Varian Terkait", "Fungsi dan Keterangan"),
        ("Prior P(C)", "Parameter", "Semua Varian", "Dihitung langsung dari proporsi jumlah sampel tiap kelas pada data latih."),
        ("Mean & Variance", "Parameter", "Gaussian NB", "Dihitung dari rata-rata empiris dan varians tiap fitur per kelas untuk kurva normal."),
        ("Alpha (Smoothing)", "Hyperparameter", "Multinomial & Bernoulli NB", "Faktor penghalus Laplace (standar 1.0) guna mencegah masalah zero probability."),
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

    # Sumber Tabel 2.1 (di bawah tabel, rata kiri, spasi 1.0)
    p_src_t1 = doc.add_paragraph()
    p_src_t1.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_src_t1.paragraph_format.line_spacing = 1.0
    p_src_t1.paragraph_format.space_before = Pt(4)
    p_src_t1.paragraph_format.space_after = Pt(12)
    r_src = p_src_t1.add_run("Sumber: Dokumentasi Sintesis Teori Kelompok 5 (2026)")
    r_src.font.name = 'Times New Roman'
    r_src.font.size = Pt(10)

    # -------------------------------------------------------------------------
    # BAB III KELEBIHAN DAN KEKURANGAN
    # -------------------------------------------------------------------------
    doc.add_page_break()
    add_chapter_header("III", "KELEBIHAN DAN KEKURANGAN")

    add_subchapter_header("3.1 Kelebihan Algoritma")
    add_body_paragraph([
        ("Keunggulan paling mencolok dari Naive Bayes terletak pada efisiensi komputasinya. Karena proses pelatihan hanya berupa penghitungan frekuensi kemunculan data dan estimasi parameter statistik sederhana, algoritma ini tidak memerlukan penyesuaian bobot secara bertahap. Kompleksitas waktunya yang bersifat linier ", False, False),
        ("O(N * d)", True, False),
        (" membuat proses pelatihan ratusan ribu sampel data selesai dalam hitungan detik. Kecepatan ini sangat berharga untuk sistem yang memerlukan pelatihan ulang secara berkala.", False, False)
    ])
    add_body_paragraph([
        ("Selain berkecepatan tinggi, Naive Bayes sangat tangguh saat bekerja dengan dataset berdimensi tinggi, seperti klasifikasi teks di mana jumlah kosakata unik dapat mencapai puluhan ribu dimensi fitur. Pada situasi di mana jumlah fitur jauh melebihi jumlah sampel data (", False, False),
        ("high-dimensional space", True, False),
        ("), model kompleks seperti pohon keputusan sering mengalami ", False, False),
        ("overfitting", True, False),
        (", sedangkan Naive Bayes cenderung tetap stabil. Algoritma ini juga hemat memori dan memiliki toleransi yang tinggi terhadap fitur pengganggu (", False, False),
        ("noise", True, False),
        ("), karena pengaruh fitur yang tidak relevan akan saling meniadakan secara alami.", False, False)
    ])
    add_body_paragraph([
        ("Keunggulan penting lainnya adalah transparansi keputusan (", False, False),
        ("interpretability", True, False),
        ("). Berbeda dengan model kotak hitam (", False, False),
        ("black-box", True, False),
        (") seperti jaringan saraf tiruan dalam, pengembang dapat menelusuri secara pasti kata atau fitur apa yang paling berkontribusi mendorong sampel data ke kelas tertentu hanya dengan meninjau matriks probabilitasnya.", False, False)
    ])

    add_subchapter_header("3.2 Kekurangan dan Kelemahan Fatal")
    add_body_paragraph([
        ("Di balik keunggulannya, kelemahan mendasar Naive Bayes bersumber langsung dari asumsi independensi fiturnya. Dalam kenyataan riil, variabel data hampir selalu memiliki keterkaitan korelasi. Sebagai contoh, dalam bahasa Indonesia kata 'Mesin' sangat sering bergandengan dengan kata 'Pembelajaran'. Naive Bayes memperlakukan kedua kata tersebut secara terpisah dan mandiri, sehingga informasi dari pasangan kata tersebut dihitung dua kali secara berlebihan.", False, False)
    ])
    add_body_paragraph([
        ("Kelemahan berikutnya adalah buruknya kalibrasi estimasi probabilitas output. Meskipun urutan peringkat kelas hasil prediksinya sangat akurat, nilai probabilitas numerik yang dihasilkan sering kali terlalu ekstrem mendekati angka 1 atau angka 0 akibat perkalian berantai angka kecil. Oleh sebab itu, angka probabilitas Naive Bayes tidak boleh langsung ditafsirkan sebagai nilai probabilitas murni tanpa melalui proses kalibrasi lanjutan (misalnya dengan ", False, False),
        ("Platt Scaling", True, False),
        (").", False, False)
    ])
    add_body_paragraph([
        ("Terakhir, karena batas keputusan Naive Bayes bersifat linier pada ruang logaritma, model ini tidak dapat menangkap interaksi multi-fitur non-linier yang rumit. Jika dataset memiliki interdependensi antar-fitur yang rapat, algoritma seperti ", False, False),
        ("Random Forest", True, False),
        (" atau SVM berbasis ", False, False),
        ("kernel", True, False),
        (" umumnya menghasilkan akurasi yang lebih unggul.", False, False)
    ])

    # -------------------------------------------------------------------------
    # BAB IV CONTOH PENERAPAN DI DUNIA NYATA
    # -------------------------------------------------------------------------
    doc.add_page_break()
    add_chapter_header("IV", "CONTOH PENERAPAN DI DUNIA NYATA")

    add_subchapter_header("4.1 Studi Kasus Industri Nyata")
    add_body_paragraph([
        ("Berkat kecepatan inferensi dan kebutuhan komputasinya yang ringan, Naive Bayes menjadi algoritma andalan pada berbagai sektor industri terkemuka:", False, False)
    ])
    add_point_paragraph("1. Penyaringan Email Spam pada Layanan Surel:", [
        ("Penyedia layanan email seperti Gmail, Yahoo Mail, maupun perangkat lunak ", False, False),
        ("open-source", True, False),
        (" SpamAssassin mengimplementasikan Multinomial Naive Bayes sebagai filter lini pertama. Sistem memindai kemunculan kata-kata berisiko (misalnya 'klaim hadiah', 'transfer dana segera', 'verifikasi kata sandi') beserta reputasi pengirim. Karena inferensi berlangsung di bawah satu milidetik, sistem mampu memilah jutaan email masuk per detik secara ", False, False),
        ("real-time", True, False),
        (" tanpa membebani infrastruktur server.", False, False)
    ])
    add_point_paragraph("2. Analisis Sentimen Ulasan pada E-Commerce:", [
        ("Platform perdagangan elektronik mengolah puluhan ribu komentar produk harian. Multinomial Naive Bayes digunakan mengelompokkan ulasan pembeli ke dalam polaritas Positif, Netral, atau Negatif. Keandalan model dalam menangani matriks renggang (", False, False),
        ("sparse matrix", True, False),
        (") memudahkan pelaporan kepuasan konsumen secara otomatis kepada manajemen.", False, False)
    ])
    add_point_paragraph("3. Triase Klinis dan Skrining Awal pada Fasilitas Medis:", [
        ("Pada sistem pendukung keputusan medis (", False, False),
        ("Clinical Decision Support System", True, False),
        ("), Naive Bayes membantu tenaga medis di instalasi gawat darurat melakukan triase awal gejala pasien berdasarkan tanda-tanda vital dan keluhan utama guna memprioritaskan tindakan penyelamatan kritis.", False, False)
    ])

    add_subchapter_header("4.2 Karakteristik Dataset yang Ideal untuk Naive Bayes")
    add_body_paragraph([
        ("Naive Bayes memberikan performa optimal pada dataset yang memiliki karakteristik teknis berikut:", False, False)
    ])
    add_point_paragraph("• Dataset Berbasis Teks atau Kosakata Masif:", [
        ("Dataset dengan puluhan ribu dimensi kata namun tersimpan dalam bentuk matriks renggang bernilai nol pada mayoritas entri.", False, False)
    ])
    add_point_paragraph("• Dataset Fitur Kategorikal Diskrit:", [
        ("Variabel input berupa kategori di mana frekuensi kemunculan dapat langsung dipetakan ke tabel probabilitas tanpa aproksimasi berat.", False, False)
    ])
    add_point_paragraph("• Rasio Sampel-ke-Fitur Rendah (Low Sample-to-Feature Ratio):", [
        ("Dataset di mana jumlah baris sampel relatif sedikit dibandingkan jumlah fiturnya, situasi di mana model parametrik lain sangat rentan ", False, False),
        ("overfitting", True, False),
        (".", False, False)
    ])
    add_point_paragraph("• Sistem Waktu Nyata Berlatensi Rendah (Low Latency):", [
        ("Aplikasi pada perangkat seluler atau mikrokontroler IoT yang menuntut respon kilat dengan penggunaan daya komputasi dan memori yang sangat terbatas.", False, False)
    ])

    # -------------------------------------------------------------------------
    # BAB V KESIMPULAN DAN REKOMENDASI
    # -------------------------------------------------------------------------
    doc.add_page_break()
    add_chapter_header("V", "KESIMPULAN DAN REKOMENDASI")

    add_subchapter_header("5.1 Kesimpulan")
    add_body_paragraph([
        ("Berdasarkan kajian teoritis, formulasi matematis, serta evaluasi komputasi yang telah dijabarkan, dapat ditarik beberapa simpulan mendasar:", False, False)
    ])
    add_point_paragraph("1. Efektivitas Teruji di Lapangan:", [
        ("Meskipun dibangun atas asumsi independensi fitur yang naif dan hampir tidak pernah terwujud di dunia nyata, Naive Bayes terbukti secara empiris mampu memberikan akurasi klasifikasi yang kompetitif dan tangguh terhadap pencilan data.", False, False)
    ])
    add_point_paragraph("2. Efisiensi Sumber Daya Luar Biasa:", [
        ("Dengan kompleksitas waktu pelatihan linier ", False, False),
        ("O(N * d)", True, False),
        (" dan tanpa siklus iterasi bobot berulang, Naive Bayes merupakan salah satu metode klasifikasi paling ringan dan ekonomis dalam ranah pembelajaran mesin.", False, False)
    ])
    add_point_paragraph("3. Standar Acuan Model (Baseline) yang Ideal:", [
        ("Pada setiap proyek rekayasa klasifikasi teks dan data tabular awal, Naive Bayes sangat direkomendasikan sebagai patokan performa awal sebelum mengeksplorasi algoritma yang lebih rumit.", False, False)
    ])

    add_subchapter_header("5.2 Rekomendasi Pemilihan Algoritma")
    add_body_paragraph([
        ("Sebagai pedoman praktis bagi praktisi dalam menentukan arsitektur pembelajaran mesin:", False, False)
    ])
    add_point_paragraph("a. Pilihlah Naive Bayes apabila:", [
        ("(1) Masalah berfokus pada klasifikasi teks, dokumen, atau sentimen; (2) Sistem menuntut inferensi berlatensi sub-milidetik; (3) Kapasitas komputasi prosesor dan memori sangat terbatas; atau (4) Data latih yang tersedia sangat sedikit.", False, False)
    ])
    add_point_paragraph("b. Pertimbangkan Model Lain (SVM, Random Forest, Gradient Boosting) apabila:", [
        ("(1) Terdapat korelasi non-linier yang kuat antar-fitur data; (2) Aplikasi memerlukan estimasi nilai probabilitas numerik yang terkalibrasi presisi; atau (3) Data tabular kontinu memiliki interaksi multivariat yang padat.", False, False)
    ])

    # -------------------------------------------------------------------------
    # DAFTAR PUSTAKA
    # -------------------------------------------------------------------------
    doc.add_page_break()
    p_dp_h = doc.add_paragraph()
    p_dp_h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_dp_h.paragraph_format.space_after = Pt(18)
    r = p_dp_h.add_run("DAFTAR PUSTAKA")
    r.font.name = 'Times New Roman'
    r.font.size = Pt(14)
    r.font.bold = True

    references = [
        ("Bayes, T. (1763). An Essay towards solving a Problem in the Doctrine of Chances. ", "Philosophical Transactions of the Royal Society of London", ", 53, 370–418."),
        ("Graham, P. (2002). ", "A Plan for Spam", ". Diakses dari http://www.paulgraham.com/spam.html pada 20 Oktober 2026."),
        ("Hastie, T., Tibshirani, R., & Friedman, J. (2009). ", "The Elements of Statistical Learning: Data Mining, Inference, and Prediction", " (Edisi ke-2). New York: Springer-Verlag."),
        ("Maron, M. E. (1961). Automatic Indexing: An Experimental Inquiry. ", "Journal of the ACM (JACM)", ", 8(3), 404–417."),
        ("McCallum, A., & Nigam, K. (1998). A comparison of event models for Naive Bayes text classification. ", "AAAI-98 Workshop on Learning for Text Categorization", ", 752, 41–48."),
        ("Mitchell, T. M. (1997). ", "Machine Learning", ". New York: McGraw-Hill Education."),
        ("Russell, S., & Norvig, P. (2020). ", "Artificial Intelligence: A Modern Approach", " (Edisi ke-4). Hoboken: Pearson Education."),
        ("Zhang, H. (2004). The optimality of Naive Bayes. ", "Proceedings of the Seventeenth International Florida Artificial Intelligence Research Society Conference (FLAIRS 2004)", ", 562–567.")
    ]

    for part1, it_part, part2 in references:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.left_indent = Cm(1.25)
        p.paragraph_format.first_line_indent = Cm(-1.25)
        p.paragraph_format.space_after = Pt(6)

        r1 = p.add_run(part1)
        r1.font.name = 'Times New Roman'
        r1.font.size = Pt(12)

        r_it = p.add_run(it_part)
        r_it.font.name = 'Times New Roman'
        r_it.font.size = Pt(12)
        r_it.font.italic = True

        r2 = p.add_run(part2)
        r2.font.name = 'Times New Roman'
        r2.font.size = Pt(12)

    # -------------------------------------------------------------------------
    # LEMBAR PEMISAH LAMPIRAN (Aturan 3: TNR 24 pt, Bold, di tengah kertas)
    # -------------------------------------------------------------------------
    doc.add_page_break()
    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(260)  # Push to middle of page
    p_lamp_h = doc.add_paragraph()
    p_lamp_h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_lh = p_lamp_h.add_run("LAMPIRAN")
    r_lh.font.name = 'Times New Roman'
    r_lh.font.size = Pt(24)
    r_lh.font.bold = True

    # -------------------------------------------------------------------------
    # ISI LAMPIRAN
    # -------------------------------------------------------------------------
    doc.add_page_break()
    p_l1_h = doc.add_paragraph()
    p_l1_h.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_l1_h.paragraph_format.space_after = Pt(12)
    r = p_l1_h.add_run("Lampiran 1: Matriks Pembagian Tugas dan Kontribusi Anggota Kelompok 5")
    r.font.name = 'Times New Roman'
    r.font.size = Pt(12)
    r.font.bold = True

    t_lamp1 = doc.add_table(rows=5, cols=4)
    t_lamp1.alignment = WD_TABLE_ALIGNMENT.LEFT
    t_lamp1.autofit = False
    set_clean_table_borders(t_lamp1, color="000000", sz="6")
    lamp_w = [Cm(1.2), Cm(4.8), Cm(3.0), Cm(6.5)]
    lamp_data = [
        ("No", "Nama Mahasiswa", "NIM", "Peran dan Tanggung Jawab Analisis"),
        ("1", "Hasbi As Shiddiq", "246512027", "Koordinator, Perumusan Konsep Matematis, Integrasi Laporan & Visualisasi"),
        ("2", "Rizky Septian", "246512028", "Studi Literatur Pendahuluan, Sejarah Teorema Bayes, dan Analogi Kasus"),
        ("3", "Irham Muhamad Syam", "246512029", "Analisis Varian Algoritma (Gaussian, Multinomial, Bernoulli) & Laplace Smoothing"),
        ("4", "Rachman Fauzy", "246512030", "Analisis Studi Kasus Industri, Kelebihan/Kelemahan, dan Penyusunan Rekomendasi")
    ]
    for r_i, row in enumerate(t_lamp1.rows):
        for c_i, cell in enumerate(row.cells):
            cell.width = lamp_w[c_i]
            set_cell_padding(cell, top=60, bottom=60, left=80, right=80)
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(lamp_data[r_i][c_i])
            r.font.name = 'Times New Roman'
            r.font.size = Pt(10)
            if r_i == 0:
                r.font.bold = True
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                if c_i in [0, 2]:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                else:
                    p.alignment = WD_ALIGN_PARAGRAPH.LEFT

    # Lampiran 2: Cuplikan Kode Python Scikit-Learn
    p_l2_h = doc.add_paragraph()
    p_l2_h.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_l2_h.paragraph_format.space_before = Pt(24)
    p_l2_h.paragraph_format.space_after = Pt(10)
    r = p_l2_h.add_run("Lampiran 2: Implementasi Ringkas Naive Bayes Menggunakan Pustaka Scikit-Learn")
    r.font.name = 'Times New Roman'
    r.font.size = Pt(12)
    r.font.bold = True

    code_snippet = (
        "# ==========================================================\n"
        "# Implementasi Naive Bayes Pipeline (Scikit-Learn)\n"
        "# ==========================================================\n"
        "from sklearn.naive_bayes import MultinomialNB, GaussianNB\n"
        "from sklearn.feature_extraction.text import TfidfVectorizer\n"
        "from sklearn.model_selection import train_test_split\n"
        "from sklearn.metrics import classification_report, accuracy_score\n\n"
        "# 1. Inisialisasi Model Multinomial Naive Bayes dengan Laplace Smoothing (alpha=1.0)\n"
        "model_nb = MultinomialNB(alpha=1.0, fit_prior=True)\n\n"
        "# 2. Pelatihan Model (Kompleksitas Linier O(N * d))\n"
        "model_nb.fit(X_train_vectorized, y_train)\n\n"
        "# 3. Prediksi dan Evaluasi Inferensi Berkecepatan Tinggi\n"
        "y_pred = model_nb.predict(X_test_vectorized)\n"
        "print(\"Akurasi Pengujian:\", accuracy_score(y_test, y_pred))\n"
        "print(classification_report(y_test, y_pred))"
    )
    p_code = doc.add_paragraph()
    p_code.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_code.paragraph_format.line_spacing = 1.0
    p_code.paragraph_format.left_indent = Cm(0.75)
    r_code = p_code.add_run(code_snippet)
    r_code.font.name = 'Courier New'
    r_code.font.size = Pt(9.5)

    # Lampiran 3: Kartu Asistensi (sesuai Aturan 6 di File 1)
    p_l3_h = doc.add_paragraph()
    p_l3_h.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_l3_h.paragraph_format.space_before = Pt(24)
    p_l3_h.paragraph_format.space_after = Pt(10)
    r = p_l3_h.add_run("Lampiran 3: Lembar Catatan Asistensi Bimbingan Laporan")
    r.font.name = 'Times New Roman'
    r.font.size = Pt(12)
    r.font.bold = True

    t_asist = doc.add_table(rows=5, cols=4)
    t_asist.alignment = WD_TABLE_ALIGNMENT.LEFT
    t_asist.autofit = False
    set_box_table_borders(t_asist, color="000000", sz="4")
    asist_w = [Cm(1.2), Cm(3.2), Cm(7.5), Cm(3.6)]
    asist_hdr = ["No", "Tanggal Asistensi", "Materi / Catatan Revisi Dosen", "Paraf Dosen"]
    for c_i, h in enumerate(asist_hdr):
        cell = t_asist.rows[0].cells[c_i]
        cell.width = asist_w[c_i]
        set_cell_padding(cell, top=70, bottom=70, left=80, right=80)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(10)
        r.font.bold = True

    for r_i in range(1, 5):
        for c_i in range(4):
            cell = t_asist.rows[r_i].cells[c_i]
            cell.width = asist_w[c_i]
            set_cell_padding(cell, top=120, bottom=120, left=80, right=80)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            if c_i == 0:
                p.add_run(str(r_i)).font.name = 'Times New Roman'
            else:
                p.add_run("").font.name = 'Times New Roman'

    out_filename = "Laporan Analisis Algoritma Machine Learning - Kelompok 5 Naive Bayes (Versi 2 Sesuai Format).docx"
    doc.save(out_filename)
    print(f"File successfully created: {out_filename}")

if __name__ == "__main__":
    create_report()
