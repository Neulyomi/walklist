# -*- coding: utf-8 -*-
"""
네이버 지도 내장 '걷기 좋은 동네(WalkList)' 기획·제안서 Word(.docx) 빌더
디자인 컨셉: White, Black & Charcoal Modern Editorial Typographic Style (Pretendard)
"""
import os
import re
from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls


# ── 컬러 팔레트 (Editorial Monochrome & Charcoal) ──
C_BLACK = RGBColor(0x11, 0x11, 0x11)
C_CHARCOAL = RGBColor(0x22, 0x22, 0x22)
C_BODY = RGBColor(0x2B, 0x2B, 0x2B)
C_GRAY_DARK = RGBColor(0x4E, 0x4E, 0x52)
C_GRAY_MID = RGBColor(0x6E, 0x6E, 0x73)
C_GRAY_LIGHT = RGBColor(0x99, 0x99, 0x9E)


def set_run_font(run, font_name="Pretendard", size_pt=10.5, bold=False, italic=False, color=C_BODY):
    """한글(eastAsia) 및 영문(ascii/hAnsi) 폰트를 Pretendard 계열로 완벽히 고정"""
    run.font.name = font_name
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), font_name)
    rFonts.set(qn("w:hAnsi"), font_name)
    rFonts.set(qn("w:eastAsia"), font_name)
    rFonts.set(qn("w:cs"), font_name)


def set_cell_background(cell, hex_color):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=110, bottom=110, left=140, right=140):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_editorial_table_borders(table):
    """세로선을 완전히 제거하고 상/하단 굵은 블랙 보더와 내부 헤어라인만 남기는 에디토리얼 북탭 스타일"""
    tblPr = table._tbl.tblPr
    borders = parse_xml(f"""
        <w:tblBorders {nsdecls("w")}>
            <w:top w:val="single" w:sz="12" w:space="0" w:color="111111"/>
            <w:bottom w:val="single" w:sz="12" w:space="0" w:color="111111"/>
            <w:insideH w:val="single" w:sz="4" w:space="0" w:color="DDDDDD"/>
            <w:left w:val="none"/>
            <w:right w:val="none"/>
            <w:insideV w:val="none"/>
        </w:tblBorders>
    """)
    tblPr.append(borders)


def set_header_row_bottom_border(row):
    for cell in row.cells:
        tcPr = cell._tc.get_or_add_tcPr()
        borders = parse_xml(f"""
            <w:tcBorders {nsdecls("w")}>
                <w:top w:val="single" w:sz="12" w:space="0" w:color="111111"/>
                <w:bottom w:val="single" w:sz="8" w:space="0" w:color="111111"/>
                <w:left w:val="none"/>
                <w:right w:val="none"/>
            </w:tcBorders>
        """)
        tcPr.append(borders)


def add_paragraph_bottom_border(paragraph, color="111111", sz="6"):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = parse_xml(f"""
        <w:pBdr {nsdecls("w")}>
            <w:bottom w:val="single" w:sz="{sz}" w:space="6" w:color="{color}"/>
        </w:pBdr>
    """)
    pPr.append(pBdr)


def add_callout_box(doc, title_text, body_lines, bg_hex="F6F6F7", border_hex="111111"):
    """좌측 굵은 차콜/블랙 보더와 연회색 배경을 가진 에디토리얼 콜아웃 박스 (단일 셀 테이블 활용)"""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_background(cell, bg_hex)
    set_cell_margins(cell, top=150, bottom=150, left=220, right=200)
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(f"""
        <w:tcBorders {nsdecls("w")}>
            <w:left w:val="single" w:sz="24" w:space="0" w:color="{border_hex}"/>
            <w:top w:val="none"/>
            <w:right w:val="none"/>
            <w:bottom w:val="none"/>
        </w:tcBorders>
    """)
    tcPr.append(borders)

    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.35
    if title_text:
        r_title = p.add_run(title_text + "\n")
        set_run_font(r_title, "Pretendard Bold", 10.5, bold=True, color=C_BLACK)

    for idx, line in enumerate(body_lines):
        if idx > 0:
            p = cell.add_paragraph()
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.35
        render_inline_rich_text(p, line, base_font="Pretendard", size_pt=9.8, base_color=C_CHARCOAL)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


def clean_latex_inline(text):
    """LaTeX 인라인 수식($...$)을 워드 문서에서 읽기 편한 유니코드 수식 표기로 변환"""
    replacements = [
        (r"\\left\(", "("),
        (r"\\right\)", ")"),
        (r"\\left\[", "["),
        (r"\\right\]", "]"),
        (r"\\lambda_\{\\max\}", "λ_max"),
        (r"\\lambda_\{max\}", "λ_max"),
        (r"\\lambda", "λ"),
        (r"\\mathbf\{([^}]+)\}", r"**\1**"),
        (r"\\text\{([^}]+)\}", r"\1"),
        (r"\\bar\{A\}", "Ā"),
        (r"\\bar\{a\}", "ā"),
        (r"\\sum_\{([^}]+)\}\^\{([^}]+)\}", r"Σ(\1..\2)"),
        (r"\\prod_\{([^}]+)\}\^\{([^}]+)\}", r"Π(\1..\2)"),
        (r"Sub_\{([^}]+)\}", r"Sub_\1"),
        (r"S_\{([^}]+)\}", r"S_\1"),
        (r"W_\{([^}]+)\}", r"W_\1"),
        (r"Q_\{([^}]+)\}", r"Q_\1"),
        (r"Score_\{100\}", "Score_100"),
        (r"a_\{([^}]+)\}\^\{\(([^)]+)\)\}", r"a_\1^(\2)"),
        (r"a_\{([^}]+)\}", r"a_\1"),
        (r"w\^\{\(([^)]+)\)\}", r"w^(\1)"),
        (r"r_\{([^}]+)\}", r"r_\1"),
        (r"p_\{([^}]+)\}", r"p_\1"),
        (r"X_\{([^}]+)\}", r"X_\1"),
        (r"\\sqrt\[40\]\{([^{}]+)\}", r"⁴⁰√(\1)"),
        (r"\\sqrt\[4\]\{([^{}]+)\}", r"⁴√(\1)"),
        (r"\\sqrt\{([^{}]+)\}", r"√(\1)"),
        (r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"(\1) / (\2)"),
        (r"\\sqrt\{([^{}]+)\}", r"√(\1)"),
        (r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"(\1) / (\2)"),
        (r"\\quad", "   "),
        (r"\\cdot", "·"),
        (r"\\times", "×"),
        (r"\\le(?![a-zA-Z])", "≤"),
        (r"\\ge(?![a-zA-Z])", "≥"),
        (r"\\ne(?![a-zA-Z])", "≠"),
        (r"\\approx", "≈"),
        (r"\\sim", "~"),
        (r"\\rightarrow", "→"),
        (r"\\to(?![a-zA-Z])", "→"),
        (r"\\Delta", "Δ"),
        (r"\\sigma", "σ"),
        (r"\\alpha", "α"),
        (r"\\gamma", "γ"),
        (r"\\%", "%"),
        (r"\\in(?![a-zA-Z])", "∈"),
        (r"\\\{", "{"),
        (r"\\\}", "}"),
        (r"\\min", "min"),
        (r"\\max", "max"),
        (r"\\exp", "exp"),
        (r"\\_", "_"),
    ]

    def convert_math_chunk(match):
        expr = match.group(1).strip()
        for pat, rep in replacements:
            expr = re.sub(pat, rep, expr)
        expr = expr.replace("{", "").replace("}", "")
        return expr

    text = re.sub(r"\$([^$]+)\$", convert_math_chunk, text)
    return text


def format_display_math_block(math_raw):
    """$$ ... $$ 블록 수식을 에디토리얼 수식 박스 텍스트로 정돈"""
    txt = math_raw.strip()
    if r"\begin{cases}" in txt:
        return [
            "Sub_pop(d) = ⎧ exp( −(d − 6.0)² / (2 · 1.8²) )            if d < 6.0m  (과밀 구간: 급격한 지수 감점)",
            "             ⎨ 1.0                                         if 6.0m ≤ d ≤ 12.0m  (골든존: 만점 플래토)",
            "             ⎩ max( 0.60, exp( −(d − 12.0)² / (2 · 6.0²) ) )  if d > 12.0m  (한적 구간: 완만한 감점·하한 0.60)"
        ]
    txt = clean_latex_inline("$" + txt + "$")
    return [line.strip() for line in txt.splitlines() if line.strip()]


def render_inline_rich_text(paragraph, text, base_font="Pretendard", size_pt=10.2, base_color=C_BODY):
    """마크다운 굵게(**...**), 인라인 코드(`...`), 기울임(*...*)을 파싱하여 Run으로 렌더링"""
    text = text.replace("<br>", "\n")
    text = clean_latex_inline(text)

    token_pattern = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|\*[^*\n]+\*)")
    pos = 0
    for m in token_pattern.finditer(text):
        if m.start() > pos:
            normal_str = text[pos:m.start()]
            r = paragraph.add_run(normal_str)
            set_run_font(r, base_font, size_pt, bold=False, italic=False, color=base_color)
        token = m.group(0)
        if token.startswith("**") and token.endswith("**"):
            content = token[2:-2]
            r = paragraph.add_run(content)
            set_run_font(r, "Pretendard Bold", size_pt, bold=True, italic=False, color=C_BLACK)
        elif token.startswith("`") and token.endswith("`"):
            content = token[1:-1]
            r = paragraph.add_run(content)
            set_run_font(r, "Pretendard SemiBold", size_pt, bold=True, italic=False, color=C_CHARCOAL)
        elif token.startswith("*") and token.endswith("*"):
            content = token[1:-1]
            r = paragraph.add_run(content)
            set_run_font(r, base_font, size_pt, bold=False, italic=True, color=C_GRAY_DARK)
        pos = m.end()

    if pos < len(text):
        r = paragraph.add_run(text[pos:])
        set_run_font(r, base_font, size_pt, bold=False, italic=False, color=base_color)


def add_formula_box(doc, formula_lines):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_background(cell, "F4F4F6")
    set_cell_margins(cell, top=120, bottom=120, left=180, right=180)
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(f"""
        <w:tcBorders {nsdecls("w")}>
            <w:left w:val="single" w:sz="18" w:space="0" w:color="333333"/>
            <w:top w:val="single" w:sz="4" w:space="0" w:color="E2E2E5"/>
            <w:right w:val="single" w:sz="4" w:space="0" w:color="E2E2E5"/>
            <w:bottom w:val="single" w:sz="4" w:space="0" w:color="E2E2E5"/>
        </w:tcBorders>
    """)
    tcPr.append(borders)

    for idx, fline in enumerate(formula_lines):
        p = cell.paragraphs[0] if idx == 0 else cell.add_paragraph()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.25
        r = p.add_run(fline)
        set_run_font(r, "Pretendard SemiBold", 9.8, bold=True, color=C_BLACK)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


def add_markdown_table(doc, table_lines):
    rows_data = []
    for line in table_lines:
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = [c.strip() for c in stripped.strip("|").split("|")]
        if all(re.match(r"^:?-{2,}:?$", c) for c in cells):
            continue
        rows_data.append(cells)

    if len(rows_data) < 2:
        return

    num_cols = max(len(r) for r in rows_data)
    tbl = doc.add_table(rows=len(rows_data), cols=num_cols)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_editorial_table_borders(tbl)

    for r_idx, row_vals in enumerate(rows_data):
        row = tbl.rows[r_idx]
        is_header = (r_idx == 0)
        for c_idx in range(num_cols):
            val = row_vals[c_idx] if c_idx < len(row_vals) else ""
            cell = row.cells[c_idx]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, top=100, bottom=100, left=110, right=110)
            if is_header:
                set_cell_background(cell, "F2F2F4")
            elif r_idx % 2 == 1:
                set_cell_background(cell, "FFFFFF")
            else:
                set_cell_background(cell, "FAFAFB")

            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.25
            if is_header:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if num_cols >= 4 else WD_ALIGN_PARAGRAPH.LEFT
                clean_val = val.replace("**", "")
                r = p.add_run(clean_latex_inline(clean_val))
                set_run_font(r, "Pretendard Bold", 9.2, bold=True, color=C_BLACK)
            else:
                if num_cols >= 5 and 0 < c_idx < num_cols - 1 and len(val) < 22:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                render_inline_rich_text(p, val, base_font="Pretendard", size_pt=9.0, base_color=C_BODY)

        if is_header:
            set_header_row_bottom_border(row)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(6)


def build_docx(md_path, out_docx_path, img_dir):
    doc = Document()

    # 용지 여백 설정 (A4 에디토리얼 레이아웃)
    for section in doc.sections:
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
        section.top_margin = Cm(2.2)
        section.bottom_margin = Cm(2.2)
        section.left_margin = Cm(2.2)
        section.right_margin = Cm(2.2)

        # 머리글 (에디토리얼 러닝 헤더)
        header = section.header
        hp = header.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hr = hp.add_run("PROJECT WALKLIST  |  네이버 지도 '걷기 좋은 동네' 기능 기획·제안서")
        set_run_font(hr, "Pretendard Light", 8.0, italic=False, color=C_GRAY_MID)

        # 바닥글
        footer = section.footer
        fp = footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fr = fp.add_run("Project WalkList Portfolio Report")
        set_run_font(fr, "Pretendard Light", 8.0, italic=False, color=C_GRAY_MID)

    # ── 커버 헤더 블록 (Editorial Magazine Masthead) ──
    p_kicker = doc.add_paragraph()
    p_kicker.paragraph_format.space_before = Pt(6)
    p_kicker.paragraph_format.space_after = Pt(4)
    r_kicker = p_kicker.add_run("프로젝트 코드명: Project WalkList (워크리스트)")
    set_run_font(r_kicker, "Pretendard Bold", 9.5, bold=True, color=C_GRAY_DARK)

    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(6)
    p_title.paragraph_format.line_spacing = 1.15
    r_title = p_title.add_run("네이버 지도 내장 '걷기 좋은 동네'\n탐색 기능 기획 및 보행환경 평가 체계")
    set_run_font(r_title, "Pretendard ExtraBold", 22.0, bold=True, color=C_BLACK)

    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_before = Pt(2)
    p_sub.paragraph_format.space_after = Pt(12)
    r_sub = p_sub.add_run("거리 단위 보행 환경 데이터화와 100만 페르소나 기반 맞춤형 산책 큐레이션 제안")
    set_run_font(r_sub, "Pretendard", 11.0, italic=True, color=C_GRAY_DARK)
    add_paragraph_bottom_border(p_sub, color="111111", sz="18")

    sp_after_meta = doc.add_paragraph()
    sp_after_meta.paragraph_format.space_after = Pt(6)

    # 마크다운 파일 파싱
    with open(md_path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    i = 0
    n = len(lines)
    in_exec_summary = False
    exec_summary_lines = []

    while i < n:
        line = lines[i]
        stripped = line.strip()

        # 최상단 타이틀 및 메타데이터 줄 스킵 (이미 마스트헤드로 렌더링됨)
        if i < 10 and (
            stripped.startswith("# [기획 제안서]")
            or stripped.startswith("**문서 번호**")
            or stripped.startswith("**프로젝트 코드명**")
            or stripped.startswith("**작성자**")
            or stripped.startswith("**문서 상태**")
            or stripped.startswith("**배포 대상**")
        ):
            i += 1
            continue

        # 수평 구분선
        if stripped == "---":
            if in_exec_summary and exec_summary_lines:
                add_callout_box(
                    doc,
                    "EXECUTIVE SUMMARY  |  핵심 요약",
                    exec_summary_lines,
                    bg_hex="F4F4F6",
                    border_hex="111111",
                )
                in_exec_summary = False
                exec_summary_lines = []
            i += 1
            continue

        if stripped == "## Executive Summary":
            in_exec_summary = True
            i += 1
            continue

        if in_exec_summary:
            if stripped:
                exec_summary_lines.append(stripped)
            i += 1
            continue

        # 코드/다이어그램 블록 (``` ... ```)
        if stripped.startswith("```"):
            code_lines = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1  # 닫는 ``` 스킵
            if code_lines:
                add_callout_box(doc, None, code_lines, bg_hex="F7F7F8", border_hex="55555A")
            continue

        # 수식 블록 ($$ ... $$)
        if stripped.startswith("$$"):
            math_lines = []
            if stripped.endswith("$$") and len(stripped) > 4:
                math_lines.append(stripped[2:-2])
                i += 1
            else:
                math_lines.append(stripped[2:])
                i += 1
                while i < n and not lines[i].strip().endswith("$$"):
                    math_lines.append(lines[i])
                    i += 1
                if i < n:
                    last_m = lines[i].strip()[:-2]
                    if last_m:
                        math_lines.append(last_m)
                    i += 1
            formatted_eq = format_display_math_block("\n".join(math_lines))
            add_formula_box(doc, formatted_eq)
            continue

        # 마크다운 표 (| ... |)
        if stripped.startswith("|"):
            tbl_lines = []
            while i < n and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i])
                i += 1
            add_markdown_table(doc, tbl_lines)
            continue

        # 이미지 삽입 (![caption](filename.png))
        img_match = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", stripped)
        if img_match:
            caption_text = img_match.group(1)
            img_file = img_match.group(2)
            img_full_path = os.path.join(img_dir, os.path.basename(img_file))
            if os.path.exists(img_full_path):
                p_img = doc.add_paragraph()
                p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_img.paragraph_format.space_before = Pt(8)
                p_img.paragraph_format.space_after = Pt(3)
                run_img = p_img.add_run()
                run_img.add_picture(img_full_path, width=Inches(6.2))

                p_cap = doc.add_paragraph()
                p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_cap.paragraph_format.space_before = Pt(0)
                p_cap.paragraph_format.space_after = Pt(10)
                r_cap = p_cap.add_run(caption_text)
                set_run_font(r_cap, "Pretendard Light", 8.8, italic=True, color=C_GRAY_MID)
            i += 1
            continue

        # H2 (챕터 대제목: ## 1. ...)
        if stripped.startswith("## "):
            h2_text = clean_latex_inline(stripped[3:].strip())
            p_h2 = doc.add_paragraph()
            p_h2.paragraph_format.space_before = Pt(18)
            p_h2.paragraph_format.space_after = Pt(6)
            p_h2.paragraph_format.keep_with_next = True
            r_h2 = p_h2.add_run(h2_text)
            set_run_font(r_h2, "Pretendard ExtraBold", 15.5, bold=True, color=C_BLACK)
            add_paragraph_bottom_border(p_h2, color="111111", sz="10")
            i += 1
            continue

        # H3 (섹션 중제목: ### 1.1 ...)
        if stripped.startswith("### "):
            h3_text = clean_latex_inline(stripped[4:].strip())
            p_h3 = doc.add_paragraph()
            p_h3.paragraph_format.space_before = Pt(13)
            p_h3.paragraph_format.space_after = Pt(4)
            p_h3.paragraph_format.keep_with_next = True
            r_h3 = p_h3.add_run(h3_text)
            set_run_font(r_h3, "Pretendard Bold", 12.2, bold=True, color=C_CHARCOAL)
            i += 1
            continue

        # H4 (소제목: #### (1) ...)
        if stripped.startswith("#### "):
            h4_text = clean_latex_inline(stripped[5:].strip())
            p_h4 = doc.add_paragraph()
            p_h4.paragraph_format.space_before = Pt(9)
            p_h4.paragraph_format.space_after = Pt(3)
            p_h4.paragraph_format.keep_with_next = True
            r_h4 = p_h4.add_run("▪ " + h4_text)
            set_run_font(r_h4, "Pretendard SemiBold", 10.8, bold=True, color=C_BLACK)
            i += 1
            continue

        # 불릿 리스트 (* 또는 - 또는 숫자.)
        bullet_match = re.match(r"^(\s*)([*\-]|\d+\.)\s+(.*)$", line)
        if bullet_match:
            indent_spaces = len(bullet_match.group(1))
            marker = bullet_match.group(2)
            content = bullet_match.group(3).strip()
            p_li = doc.add_paragraph()
            left_indent_pt = 12 if indent_spaces == 0 else 26
            p_li.paragraph_format.left_indent = Pt(left_indent_pt)
            p_li.paragraph_format.first_line_indent = Pt(-10)
            p_li.paragraph_format.space_before = Pt(1.5)
            p_li.paragraph_format.space_after = Pt(2.5)
            p_li.paragraph_format.line_spacing = 1.38

            prefix = ("• " if indent_spaces == 0 else "– ") if marker in ("*", "-") else f"{marker} "
            r_pre = p_li.add_run(prefix)
            set_run_font(r_pre, "Pretendard Bold", 10.0, bold=True, color=C_BLACK)
            render_inline_rich_text(p_li, content, base_font="Pretendard", size_pt=10.0, base_color=C_BODY)
            i += 1
            continue

        # 일반 본문 단락
        if stripped:
            p_body = doc.add_paragraph()
            p_body.paragraph_format.space_before = Pt(2)
            p_body.paragraph_format.space_after = Pt(5.5)
            p_body.paragraph_format.line_spacing = 1.45
            render_inline_rich_text(p_body, stripped, base_font="Pretendard", size_pt=10.2, base_color=C_BODY)

        i += 1

    os.makedirs(os.path.dirname(out_docx_path), exist_ok=True)
    doc.save(out_docx_path)
    print(f"[SUCCESS] Saved DOCX: {out_docx_path} ({os.path.getsize(out_docx_path):,} bytes)")


if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    md_file = os.path.join(base_dir, "proposal_portfolio", "walklist_feature_proposal.md")
    out_docx = os.path.join(base_dir, "proposal_portfolio", "네이버지도_걷기좋은동네_기획제안서.docx")
    img_folder = os.path.join(base_dir, "proposal_portfolio")
    build_docx(md_file, out_docx, img_folder)
