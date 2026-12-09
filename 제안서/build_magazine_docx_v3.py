# -*- coding: utf-8 -*-
"""
build_magazine_docx_v3.py
네이버 지도 V5 서비스 기획 제안서 (v3) — 스위스 모던(Swiss Modern) 에디토리얼 Word(.docx) 빌더

v2 스위스 모던 디자인 시스템을 100% 계승하고,
walklist_pm_proposal_v3.md를 단일 원본(Single Source of Truth)으로 파싱하여
v3 최신 콘텐츠(01~06장, 13개 표, 7개 에디토리얼 차트, 네이버 데이터랩 대조 및 지역검색 API 연동)를
오차 없이 반영한다.
"""

import os
import re
import sys
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# ---------------------------------------------------------------------------
# 스위스 모던 컬러 시스템 (v2 기준 100% 계승)
# ---------------------------------------------------------------------------
HEX_BLACK = "111111"
HEX_CHARCOAL_BAR = "1E1E1C"
HEX_CHARCOAL_DEEP = "242422"
HEX_CHARCOAL_LEAD = "2E2E2B"
HEX_CHARCOAL_BODY = "3A3A37"
HEX_CHARCOAL_MUTED = "66645E"
HEX_IVORY_SURFACE = "F7F6F1"
HEX_IVORY_TEXT = "FAF9F5"
HEX_RULE_CHAPTER = "3A3A37"
HEX_RULE_MID = "C8C4B8"
HEX_RULE_LIGHT = "E2DFD7"

RGB_BLACK = RGBColor(0x11, 0x11, 0x11)
RGB_CHARCOAL_DEEP = RGBColor(0x24, 0x24, 0x22)
RGB_CHARCOAL_LEAD = RGBColor(0x2E, 0x2E, 0x2B)
RGB_CHARCOAL_BODY = RGBColor(0x3A, 0x3A, 0x37)
RGB_CHARCOAL_MUTED = RGBColor(0x66, 0x64, 0x5E)
RGB_IVORY_TEXT = RGBColor(0xFA, 0xF9, 0xF5)

FONT_EXTRABOLD = "Pretendard ExtraBold"
FONT_SEMIBOLD = "Pretendard SemiBold"
FONT_MEDIUM = "Pretendard Medium"
FONT_REGULAR = "Pretendard"

LINE_SPACING = 1.15

# 표별 맞춤 열 폭 (합계 = 6.47in, A4 좌우 0.90in 여백 기준)
TABLE_SPECS = {
    1: ([0.65, 2.22, 1.30, 2.30], [0, 2]),
    2: ([0.95, 1.38, 1.38, 1.38, 1.38], []),
    3: ([1.32, 2.55, 2.60], []),
    4: ([0.58, 1.24, 2.25, 2.40], [0]),
    5: ([1.12, 1.25, 2.85, 1.25], []),
    6: ([0.68, 0.85, 0.72, 0.65, 3.57], [0, 1, 2, 3]),
    7: ([1.55, 0.96, 0.96, 0.96, 0.96, 1.08], [1, 2, 3, 4, 5]),
    8: ([1.30, 0.72, 0.72, 0.72, 0.76, 2.25], [1, 2, 3, 4]),
    9: ([0.55, 1.38, 1.35, 1.35, 1.84], [0]),
    10: ([0.95, 1.02, 2.35, 2.15], [0]),
    11: ([1.10, 1.02, 1.45, 1.45, 1.45], []),
    12: ([0.92, 1.15, 2.40, 2.00], [0]),
    13: ([1.15, 1.12, 1.20, 3.00], [1, 2]),
}

INLINE_TOKEN_RE = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*)")


# ---------------------------------------------------------------------------
# OXML 및 타이포그래피 헬퍼 (좌측 사각점 0개 보장)
# ---------------------------------------------------------------------------
def clean_paragraph_format(p, space_before=0.0, space_after=0.0, align=None, left_indent_in=None):
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = LINE_SPACING
    if left_indent_in is not None:
        pf.left_indent = Inches(left_indent_in)
    if align is not None:
        p.alignment = align

    pPr = p._p.get_or_add_pPr()
    for tag in ("w:keepNext", "w:keepLines", "w:pageBreakBefore", "w:numPr"):
        existing = pPr.find(qn(tag))
        if existing is not None:
            pPr.remove(existing)

    for auto_tag in ("w:autoSpaceDE", "w:autoSpaceDN"):
        el = pPr.find(qn(auto_tag))
        if el is None:
            el = OxmlElement(auto_tag)
            pPr.append(el)
        el.set(qn("w:val"), "0")

    return pf


def set_run_font(run, font_name=FONT_REGULAR, size_pt=9.7, bold=False, italic=False, color=RGB_CHARCOAL_BODY):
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


def add_rich_runs(paragraph, text, base_font=FONT_REGULAR, size_pt=9.7, base_color=RGB_CHARCOAL_BODY, bold_color=RGB_CHARCOAL_DEEP):
    """마크다운 인라인(**bold**, `code`, *italic*)과 <br>을 깔끔한 Pretendard 런으로 변환"""
    normalized = text.replace("<br>", "\n")
    parts = INLINE_TOKEN_RE.split(normalized)
    for part in parts:
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            r = paragraph.add_run(part[2:-2])
            set_run_font(r, FONT_SEMIBOLD, size_pt, bold=False, color=bold_color)
        elif part.startswith("`") and part.endswith("`"):
            r = paragraph.add_run(part[1:-1])
            set_run_font(r, FONT_MEDIUM, size_pt - 0.2, bold=False, color=RGB_CHARCOAL_DEEP)
        elif part.startswith("*") and part.endswith("*"):
            r = paragraph.add_run(part[1:-1])
            set_run_font(r, FONT_REGULAR, size_pt - 0.3, bold=False, italic=False, color=RGB_CHARCOAL_MUTED)
        else:
            r = paragraph.add_run(part)
            set_run_font(r, base_font, size_pt, bold=False, color=base_color)


def strip_md_plain(text):
    t = text.replace("<br>", "\n")
    t = re.sub(r"\*\*([^*]+)\*\*", r"\1", t)
    t = re.sub(r"`([^`]+)`", r"\1", t)
    t = re.sub(r"\*([^*]+)\*", r"\1", t)
    return t.strip()


def set_paragraph_borders(paragraph, top=None, bottom=None):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    for side, spec in [("top", top), ("bottom", bottom)]:
        if spec:
            el = parse_xml(
                f'<w:{side} {nsdecls("w")} w:val="{spec.get("val", "single")}" '
                f'w:sz="{spec.get("sz", "6")}" w:space="{spec.get("space", "6")}" '
                f'w:color="{spec.get("color", HEX_RULE_MID)}"/>'
            )
            pBdr.append(el)
    pPr.append(pBdr)


def set_cell_shading(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    old = tcPr.find(qn("w:shd"))
    if old is not None:
        tcPr.remove(old)
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{fill_hex}"/>'))


def set_cell_margins(cell, top=100, bottom=100, left=90, right=90):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_cell_borders(cell, top=None, bottom=None, left=None, right=None):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for side, bspec in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        if bspec:
            b_el = parse_xml(
                f'<w:{side} {nsdecls("w")} w:val="{bspec.get("val", "single")}" '
                f'w:sz="{bspec.get("sz", "4")}" w:space="0" w:color="{bspec.get("color", HEX_RULE_LIGHT)}"/>'
            )
            tcBorders.append(b_el)
        else:
            b_el = parse_xml(f'<w:{side} {nsdecls("w")} w:val="none"/>')
            tcBorders.append(b_el)
    tcPr.append(tcBorders)


def configure_table_rows(table, has_header=True):
    for i, row in enumerate(table.rows):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        if has_header and i == 0:
            trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))


def add_page_number_to_footer(footer_para):
    clean_paragraph_format(footer_para, space_before=0, space_after=0, align=WD_ALIGN_PARAGRAPH.CENTER)
    for ftype in ("begin",):
        r = footer_para.add_run()
        set_run_font(r, FONT_REGULAR, 8.5, color=RGB_CHARCOAL_MUTED)
        el = OxmlElement("w:fldChar")
        el.set(qn("w:fldCharType"), ftype)
        r._r.append(el)

    r_instr = footer_para.add_run()
    set_run_font(r_instr, FONT_REGULAR, 8.5, color=RGB_CHARCOAL_MUTED)
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    r_instr._r.append(instr)

    r_sep = footer_para.add_run()
    set_run_font(r_sep, FONT_REGULAR, 8.5, color=RGB_CHARCOAL_MUTED)
    sep = OxmlElement("w:fldChar")
    sep.set(qn("w:fldCharType"), "separate")
    r_sep._r.append(sep)

    r_val = footer_para.add_run("1")
    set_run_font(r_val, FONT_REGULAR, 8.5, color=RGB_CHARCOAL_MUTED)

    r_end = footer_para.add_run()
    set_run_font(r_end, FONT_REGULAR, 8.5, color=RGB_CHARCOAL_MUTED)
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    r_end._r.append(end)


def add_clean_page_break(doc):
    p = doc.add_paragraph()
    clean_paragraph_format(p, space_before=0, space_after=0)
    r = p.add_run()
    set_run_font(r, FONT_REGULAR, 1.0, color=RGB_CHARCOAL_BODY)
    br = OxmlElement("w:br")
    br.set(qn("w:type"), "page")
    r._r.append(br)
    return p


# ---------------------------------------------------------------------------
# 스위스 모던 문서 구성 컴포넌트 (v2 동일 규격)
# ---------------------------------------------------------------------------
def add_chapter_divider(doc, space_before=30, space_after=24):
    p_div = doc.add_paragraph()
    clean_paragraph_format(p_div, space_before=space_before, space_after=space_after)
    set_paragraph_borders(
        p_div,
        bottom={"val": "single", "sz": "6", "space": "1", "color": HEX_RULE_CHAPTER}
    )


def add_chapter_header(doc, chapter_num, title_ko, lead_text, top_space=0):
    p_title = doc.add_paragraph()
    clean_paragraph_format(p_title, space_before=top_space, space_after=8)
    r_num = p_title.add_run(f"{chapter_num:02d}   ")
    set_run_font(r_num, FONT_EXTRABOLD, 16.5, color=RGB_BLACK)
    r_tit = p_title.add_run(title_ko)
    set_run_font(r_tit, FONT_REGULAR, 15.8, bold=True, color=RGB_BLACK)

    if lead_text:
        p_lead = doc.add_paragraph()
        clean_paragraph_format(p_lead, space_before=0, space_after=18)
        add_rich_runs(p_lead, lead_text, base_font=FONT_MEDIUM, size_pt=9.7, base_color=RGB_CHARCOAL_LEAD)


def add_subsection_header(doc, title_ko, is_first=False):
    sb = 8 if is_first else 26
    p = doc.add_paragraph()
    clean_paragraph_format(p, space_before=sb, space_after=10)
    clean_title = strip_md_plain(title_ko)
    if " — " in clean_title:
        topic, insight = clean_title.split(" — ", 1)
        set_run_font(p.add_run(topic + " — "), FONT_REGULAR, 11.5, bold=True, color=RGB_BLACK)
        set_run_font(p.add_run(insight), FONT_SEMIBOLD, 11.5, color=RGB_CHARCOAL_DEEP)
    else:
        set_run_font(p.add_run(clean_title), FONT_REGULAR, 11.5, bold=True, color=RGB_BLACK)


def add_body_p(doc, text, space_before=0.0, space_after=8.5):
    p = doc.add_paragraph()
    clean_paragraph_format(p, space_before=space_before, space_after=space_after)
    add_rich_runs(p, text, base_font=FONT_REGULAR, size_pt=9.7, base_color=RGB_CHARCOAL_BODY)
    return p


def add_dash_item(doc, raw_text, space_after=6.5):
    p = doc.add_paragraph()
    clean_paragraph_format(p, space_before=1.5, space_after=space_after, left_indent_in=0.12)
    set_run_font(p.add_run("–  "), FONT_MEDIUM, 9.5, color=RGB_CHARCOAL_MUTED)
    add_rich_runs(p, raw_text, base_font=FONT_REGULAR, size_pt=9.5, base_color=RGB_CHARCOAL_BODY)
    return p


def add_model_note(doc, note_text, space_before=4, space_after=12):
    p = doc.add_paragraph()
    clean_paragraph_format(p, space_before=space_before, space_after=space_after)
    add_rich_runs(p, note_text, base_font=FONT_REGULAR, size_pt=8.1, base_color=RGB_CHARCOAL_MUTED, bold_color=RGB_CHARCOAL_DEEP)
    return p


def add_editorial_image(doc, img_path, caption_full, width_in=5.30):
    if not os.path.exists(img_path):
        raise FileNotFoundError(f"차트 이미지를 찾을 수 없습니다: {img_path}")
    p_img = doc.add_paragraph()
    clean_paragraph_format(p_img, space_before=14, space_after=6, align=WD_ALIGN_PARAGRAPH.CENTER)
    p_img.add_run().add_picture(img_path, width=Inches(width_in))

    p_cap = doc.add_paragraph()
    clean_paragraph_format(p_cap, space_before=0, space_after=14, align=WD_ALIGN_PARAGRAPH.CENTER)
    m = re.match(r"^(그림\s*\d+\.)\s*(.*)$", caption_full.strip())
    if m:
        set_run_font(p_cap.add_run(m.group(1) + "  "), FONT_SEMIBOLD, 8.4, color=RGB_CHARCOAL_DEEP)
        set_run_font(p_cap.add_run(m.group(2)), FONT_REGULAR, 8.3, color=RGB_CHARCOAL_MUTED)
    else:
        set_run_font(p_cap.add_run(caption_full), FONT_REGULAR, 8.3, color=RGB_CHARCOAL_MUTED)


def add_swiss_table(doc, table_title, headers, rows_data, col_widths, center_cols=None, title_space_before=18):
    if center_cols is None:
        center_cols = []

    if table_title:
        p_tbl_title = doc.add_paragraph()
        clean_paragraph_format(p_tbl_title, space_before=title_space_before, space_after=7.5)
        set_run_font(p_tbl_title.add_run(strip_md_plain(table_title)), FONT_SEMIBOLD, 9.0, color=RGB_CHARCOAL_DEEP)

    tbl = doc.add_table(rows=len(rows_data) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    configure_table_rows(tbl, has_header=True)

    for c_i, h_text in enumerate(headers):
        c = tbl.cell(0, c_i)
        c.width = Inches(col_widths[c_i])
        set_cell_shading(c, HEX_IVORY_SURFACE)
        set_cell_margins(c, top=100, bottom=100, left=84, right=84)
        set_cell_borders(
            c,
            top={"val": "single", "sz": "8", "color": HEX_BLACK},
            bottom={"val": "single", "sz": "4", "color": HEX_CHARCOAL_DEEP}
        )
        p = c.paragraphs[0]
        clean_paragraph_format(
            p,
            space_before=0,
            space_after=0,
            align=(WD_ALIGN_PARAGRAPH.CENTER if c_i in center_cols else WD_ALIGN_PARAGRAPH.LEFT)
        )
        add_rich_runs(p, h_text, base_font=FONT_SEMIBOLD, size_pt=8.4, base_color=RGB_BLACK, bold_color=RGB_BLACK)

    total_body = len(rows_data)
    for r_i, row in enumerate(rows_data, start=1):
        is_last = (r_i == total_body)
        b_spec = {
            "val": "single",
            "sz": "6" if is_last else "4",
            "color": HEX_CHARCOAL_DEEP if is_last else HEX_RULE_LIGHT
        }
        for c_i, val in enumerate(row):
            c = tbl.cell(r_i, c_i)
            c.width = Inches(col_widths[c_i])
            set_cell_margins(c, top=92, bottom=92, left=84, right=84)
            set_cell_borders(c, bottom=b_spec)
            p = c.paragraphs[0]
            clean_paragraph_format(
                p,
                space_before=0,
                space_after=0,
                align=(WD_ALIGN_PARAGRAPH.CENTER if c_i in center_cols else WD_ALIGN_PARAGRAPH.LEFT)
            )
            if c_i == 0:
                add_rich_runs(p, val, base_font=FONT_SEMIBOLD, size_pt=8.3, base_color=RGB_CHARCOAL_DEEP, bold_color=RGB_CHARCOAL_DEEP)
            else:
                add_rich_runs(p, val, base_font=FONT_REGULAR, size_pt=8.3, base_color=RGB_CHARCOAL_BODY, bold_color=RGB_CHARCOAL_DEEP)

    return tbl


def parse_md_table(lines, start_idx):
    """마크다운 테이블 블록을 파싱하여 (headers, rows, align_center_indices, next_idx) 반환"""
    def split_row(line):
        s = line.strip()
        if s.startswith("|"):
            s = s[1:]
        if s.endswith("|"):
            s = s[:-1]
        return [c.strip() for c in s.split("|")]

    headers = split_row(lines[start_idx])
    align_cells = split_row(lines[start_idx + 1])
    center_cols = [i for i, a in enumerate(align_cells) if a.startswith(":") and a.endswith(":")]

    rows = []
    idx = start_idx + 2
    while idx < len(lines) and lines[idx].strip().startswith("|"):
        rows.append(split_row(lines[idx]))
        idx += 1
    return headers, rows, center_cols, idx


def render_page_1(doc, lead_paras, summary_rows):
    """1페이지 완결형 타이틀 + 오픈 메트릭 스트립 + 핵심 요약 매트릭스 (v2 레이아웃 100% 계승)"""
    p_mast = doc.add_paragraph()
    clean_paragraph_format(p_mast, space_before=0, space_after=4)
    set_paragraph_borders(p_mast, top={"val": "single", "sz": "12", "space": "10", "color": HEX_BLACK})
    set_run_font(p_mast.add_run("네이버 지도 V5 서비스 기획 제안서  ·  v3"), FONT_SEMIBOLD, 8.8, color=RGB_CHARCOAL_MUTED)

    p_title = doc.add_paragraph()
    clean_paragraph_format(p_title, space_before=0, space_after=4)
    set_run_font(p_title.add_run("걷기 좋은 동네 (WalkList)"), FONT_EXTRABOLD, 24.5, color=RGB_BLACK)

    p_sub = doc.add_paragraph()
    clean_paragraph_format(p_sub, space_before=0, space_after=7)
    set_run_font(p_sub.add_run("점(매장 핀)의 목적성 길찾기에서 면(산책 구역)의 일상 탐색으로의 전환"), FONT_MEDIUM, 11.8, color=RGB_CHARCOAL_DEEP)

    p_meta = doc.add_paragraph()
    clean_paragraph_format(p_meta, space_before=0, space_after=10)
    set_run_font(
        p_meta.add_run(
            "제안 직무: 네이버 지도 서비스 PM   ·   검증 기준: 전국 12개 권역 295개 가로망 · 100만 페르소나 · 네이버 데이터랩 대조 (2026.12)"
        ),
        FONT_REGULAR, 8.2, color=RGB_CHARCOAL_MUTED
    )

    # 4열 스위스 오픈 메트릭 스트립
    tbl_kpi = doc.add_table(rows=1, cols=4)
    tbl_kpi.alignment = WD_TABLE_ALIGNMENT.CENTER
    configure_table_rows(tbl_kpi, has_header=False)

    kpi_items = [
        ("3,000만 vs 11분", "MAU 대비 짧은 체류 병목"),
        ("전국 295개 거리", "8종 공공데이터 실측 검증"),
        ("100만 페르소나", "3대 무드 · 집단 AHP 가중치"),
        ("데이터랩 외부 검증", "인식·현실 괴리 실증 확인")
    ]
    kpi_widths = [1.61, 1.62, 1.62, 1.62]
    for idx, (num, desc) in enumerate(kpi_items):
        cell = tbl_kpi.cell(0, idx)
        cell.width = Inches(kpi_widths[idx])
        set_cell_margins(cell, top=88, bottom=88, left=45, right=45)
        set_cell_borders(
            cell,
            top={"val": "single", "sz": "6", "color": HEX_BLACK},
            bottom={"val": "single", "sz": "4", "color": HEX_RULE_MID}
        )
        p_c = cell.paragraphs[0]
        clean_paragraph_format(p_c, space_before=0, space_after=0, align=WD_ALIGN_PARAGRAPH.CENTER)
        set_run_font(p_c.add_run(f"{num}\n"), FONT_EXTRABOLD, 11.4, color=RGB_BLACK)
        set_run_font(p_c.add_run(desc), FONT_REGULAR, 7.9, color=RGB_CHARCOAL_MUTED)

    p_es_hdr = doc.add_paragraph()
    clean_paragraph_format(p_es_hdr, space_before=12, space_after=4)
    set_run_font(p_es_hdr.add_run("핵심 요약"), FONT_REGULAR, 12.2, bold=True, color=RGB_BLACK)

    for idx, lp in enumerate(lead_paras):
        p = doc.add_paragraph()
        clean_paragraph_format(p, space_before=0, space_after=(8 if idx == len(lead_paras) - 1 else 4.5))
        add_rich_runs(p, lp, base_font=FONT_REGULAR, size_pt=9.0, base_color=RGB_CHARCOAL_BODY)

    # 6행 핵심 요약 스위스 매트릭스 (1페이지 완결 밀도 조정)
    es_w = [1.48, 4.99]
    tbl_es = doc.add_table(rows=len(summary_rows) + 1, cols=2)
    tbl_es.alignment = WD_TABLE_ALIGNMENT.CENTER
    configure_table_rows(tbl_es, has_header=True)

    for c_i, h_label in enumerate(["핵심 영역", "주요 기획 설계 및 실증 결과"]):
        ch = tbl_es.cell(0, c_i)
        ch.width = Inches(es_w[c_i])
        set_cell_shading(ch, HEX_CHARCOAL_BAR)
        set_cell_margins(ch, top=62, bottom=62, left=(42 if c_i == 0 else 72), right=42)
        set_cell_borders(
            ch,
            top={"val": "single", "sz": "6", "color": HEX_BLACK},
            bottom={"val": "single", "sz": "4", "color": HEX_BLACK}
        )
        ph = ch.paragraphs[0]
        clean_paragraph_format(ph, space_before=0, space_after=0)
        set_run_font(ph.add_run(h_label), FONT_SEMIBOLD, 8.3, color=RGB_IVORY_TEXT)

    for r_i, (col_left, col_right) in enumerate(summary_rows, start=1):
        c0 = tbl_es.cell(r_i, 0)
        c1 = tbl_es.cell(r_i, 1)
        c0.width = Inches(es_w[0])
        c1.width = Inches(es_w[1])
        set_cell_shading(c0, HEX_IVORY_SURFACE)
        set_cell_margins(c0, top=56, bottom=56, left=42, right=42)
        set_cell_margins(c1, top=56, bottom=56, left=72, right=38)
        bot_b = {
            "val": "single",
            "sz": "6" if r_i == len(summary_rows) else "4",
            "color": HEX_CHARCOAL_DEEP if r_i == len(summary_rows) else HEX_RULE_LIGHT
        }
        set_cell_borders(c0, bottom=bot_b)
        set_cell_borders(c1, bottom=bot_b)

        p0 = c0.paragraphs[0]
        clean_paragraph_format(p0, space_before=0, space_after=0)
        set_run_font(p0.add_run(strip_md_plain(col_left)), FONT_SEMIBOLD, 8.2, color=RGB_BLACK)

        p1 = c1.paragraphs[0]
        clean_paragraph_format(p1, space_before=0, space_after=0)
        add_rich_runs(p1, col_right, base_font=FONT_REGULAR, size_pt=8.0, base_color=RGB_CHARCOAL_BODY)

    add_clean_page_break(doc)


def build_walklist_v3_docx(md_path, assets_dir, out_docx):
    with open(md_path, encoding="utf-8") as f:
        lines = [ln.rstrip("\r\n") for ln in f.readlines()]

    doc = Document()

    for st in doc.styles:
        st_pPr = st._element.find(qn("w:pPr"))
        if st_pPr is not None:
            for tag in ("w:keepNext", "w:keepLines", "w:pageBreakBefore"):
                node = st_pPr.find(qn(tag))
                if node is not None:
                    st_pPr.remove(node)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = FONT_REGULAR
    normal_style.font.size = Pt(9.7)
    normal_style.paragraph_format.line_spacing = LINE_SPACING
    normal_style.paragraph_format.space_before = Pt(0)
    normal_style.paragraph_format.space_after = Pt(0)

    for section in doc.sections:
        section.page_width = Inches(8.27)
        section.page_height = Inches(11.69)
        section.top_margin = Inches(0.92)
        section.bottom_margin = Inches(0.92)
        section.left_margin = Inches(0.90)
        section.right_margin = Inches(0.90)
        section.different_first_page_header_footer = False

        hdr_p = section.header.paragraphs[0]
        hdr_p.text = ""
        clean_paragraph_format(hdr_p, space_before=0, space_after=0)

        ftr_p = section.footer.paragraphs[0]
        ftr_p.text = ""
        add_page_number_to_footer(ftr_p)

    # 1. 마크다운에서 핵심 요약(Page 1)과 본문(01~06) 분리 파싱
    i = 0
    in_summary = False
    summary_leads = []
    summary_rows = []
    body_start_idx = 0

    while i < len(lines):
        line = lines[i].strip()
        if line == "## 핵심 요약":
            in_summary = True
            i += 1
            continue
        if re.match(r"^##\s+01\s+", line):
            body_start_idx = i
            break
        if in_summary:
            if line.startswith("|") and i + 1 < len(lines) and "---" in lines[i + 1]:
                _, rows, _, i = parse_md_table(lines, i)
                summary_rows = [(r[0], r[1]) for r in rows if len(r) >= 2]
                continue
            elif line and line != "---":
                summary_leads.append(line)
        i += 1

    render_page_1(doc, summary_leads, summary_rows)

    # 2. 본문 01~06장 순회 렌더링
    i = body_start_idx
    first_sub_in_chapter = False
    pending_table_title = None
    chapters_built = 0
    tables_built = 0
    images_built = 0
    after_table = False

    while i < len(lines):
        line = lines[i].strip()

        if not line:
            i += 1
            continue

        # 장 구분선 (---)
        if line == "---":
            # 마지막 콜로폰 직전 ---는 콜로폰 보더로 처리하므로 다음 비어있지 않은 줄 확인
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and lines[j].strip().startswith("## "):
                add_chapter_divider(doc, space_before=30, space_after=24)
            elif j < len(lines):
                # 콜로폰 렌더링
                col_text = strip_md_plain(lines[j].strip())
                p_col = doc.add_paragraph()
                clean_paragraph_format(p_col, space_before=14, space_after=0)
                set_paragraph_borders(p_col, top={"val": "single", "sz": "4", "space": "8", "color": HEX_RULE_MID})
                set_run_font(p_col.add_run(col_text), FONT_REGULAR, 8.1, color=RGB_CHARCOAL_MUTED)
                i = j + 1
                continue
            i += 1
            continue

        # 챕터 헤더 (## 01  제목)
        ch_m = re.match(r"^##\s+(\d{2})\s+(.+)$", line)
        if ch_m:
            ch_num = int(ch_m.group(1))
            ch_title = ch_m.group(2).strip()
            # 바로 다음 첫 문단을 리드 문장으로 소비
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            lead_txt = ""
            if j < len(lines) and not lines[j].strip().startswith("#"):
                lead_txt = lines[j].strip()
                i = j + 1
            else:
                i += 1
            add_chapter_header(doc, ch_num, ch_title, lead_txt, top_space=(2 if chapters_built == 0 else 0))
            chapters_built += 1
            first_sub_in_chapter = True
            continue

        # 소제목 (### 1. ...)
        if line.startswith("### "):
            add_subsection_header(doc, line[4:].strip(), is_first=first_sub_in_chapter)
            first_sub_in_chapter = False
            i += 1
            continue

        # 표 제목 (**표 N. ...**)
        if re.match(r"^\*\*표\s*\d+\.", line):
            pending_table_title = line
            i += 1
            continue

        # 마크다운 표
        if line.startswith("|") and i + 1 < len(lines) and "---" in lines[i + 1]:
            headers, rows, md_centers, next_i = parse_md_table(lines, i)
            tbl_num_m = re.search(r"표\s*(\d+)\.", pending_table_title or "")
            tbl_num = int(tbl_num_m.group(1)) if tbl_num_m else None
            if tbl_num in TABLE_SPECS:
                col_widths, center_cols = TABLE_SPECS[tbl_num]
            else:
                col_widths = [round(6.47 / len(headers), 2)] * len(headers)
                center_cols = md_centers
            add_swiss_table(doc, pending_table_title, headers, rows, col_widths, center_cols=center_cols)
            pending_table_title = None
            tables_built += 1
            after_table = True
            i = next_i
            continue

        # 이미지 (![그림 N. ...](assets/...))
        img_m = re.match(r"^!\[(.+?)\]\((.+?)\)$", line)
        if img_m:
            cap_text = img_m.group(1).strip()
            rel_img = img_m.group(2).strip()
            img_path = os.path.join(assets_dir, os.path.basename(rel_img))
            add_editorial_image(doc, img_path, cap_text, width_in=5.30)
            images_built += 1
            i += 1
            continue

        # 산출 모형 주석 (※ ...)
        if line.startswith("※"):
            add_model_note(doc, line, space_before=(7 if after_table else 4))
            after_table = False
            i += 1
            continue

        # 엔대시 항목 (– ...)
        if line.startswith("– ") or line.startswith("- "):
            add_dash_item(doc, line[2:].strip())
            after_table = False
            i += 1
            continue

        # 일반 본문 단락
        add_body_p(doc, line, space_before=(10.0 if after_table else 0.0))
        after_table = False
        i += 1

    os.makedirs(os.path.dirname(os.path.abspath(out_docx)), exist_ok=True)
    doc.save(out_docx)

    # XML 청결성 및 무결성 자동 자가 감사
    bad_tags = []
    for tag in ("w:keepNext", "w:keepLines", "w:pageBreakBefore", "w:numPr"):
        cnt = len(doc.element.body.findall(f".//{qn(tag)}"))
        if cnt > 0:
            bad_tags.append((tag, cnt))
    assert not bad_tags, f"좌측 사각점/리스트 기호 XML 태그 검출: {bad_tags}"

    all_text = "\n".join(p.text for p in doc.paragraphs)
    for tbl in doc.tables:
        for row in tbl.rows:
            for cell in row.cells:
                all_text += "\n" + cell.text
    for raw_tok in ("**", "<br>", "!["):
        assert raw_tok not in all_text, f"변환 누락된 원시 마크다운 토큰 발견: {raw_tok}"

    print(f"[PASS] WalkList v3 스위스 모던 DOCX 생성 완료: {out_docx}")
    print(f"       챕터={chapters_built}, 본문표={tables_built}, 차트={images_built}, 금지XML태그=0, 원시마크다운=0")


if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    md_file = os.path.join(base_dir, "walklist_pm_proposal_v3.md")
    assets = os.path.join(base_dir, "assets")
    out_file = os.path.join(base_dir, "네이버지도_걷기좋은동네_PM기획제안서_v3.docx")
    build_walklist_v3_docx(md_file, assets, out_file)
