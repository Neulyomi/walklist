# -*- coding: utf-8 -*-
"""
build_magazine_docx_v2.py
네이버 지도 V5 서비스 기획 제안서 — 스위스 모던(Swiss Modern) 에디토리얼 Word(.docx) 빌더

핵심 디자인 및 구조 원칙:
  1. 서체: PC 설치 최상위 네오 그로테스크 산세리프 'Pretendard' 웨이트 체계 전면 적용
     (ExtraBold · Bold · SemiBold · Medium · Regular) 및 한·영/숫자 자동 들뜸 제어(autoSpaceDE/DN=0)
  2. 컬러: 스위스 모던 팔레트 (카본 블랙 #111111 · 딥 차콜 #1E1E1C/#242422 · 본문 차콜 #3A3A37 ·
     뮤트 스톤 #66645E · 웜 아이보리 헤더 #F7F6F1 · 웜 아이보리 텍스트 #FAF9F5 · 화이트 캔버스 #FFFFFF)
     — 부제 및 소제목의 녹색·청색 포인트 컬러 전면 배제, WCAG AA/AAA 명도 대비 준수
  3. 편집 기호 청결성: 표제·본문·사진 좌측 검정 사각점(Word keepNext/keepLines/pageBreakBefore 기호) 및
     불릿·삼각 기호 전면 제거 (XML 내 keepNext=0, keepLines=0, pageBreakBefore=0, numPr=0 보장)
  4. 여백 및 리듬: 전 문단 줄간격 1.15 통일, 01~07 챕터 사이 가로 구분선 및 넉넉한 상·하 여백 배치,
     하위 1. 2. 3. 소제목 및 표제목 전후 시원한 여백, 2~3문장 호흡 단락 분리로 벽돌 텍스트 해소
  5. 표제 및 바닥글: 영문 챕터명 전면 삭제(순수 한글 표제 01~07), 머리글 비움, 바닥글 단순 쪽수(1, 2, ...) 표시
  6. 콘텐츠 구성:
     - 1페이지 완결형 핵심 요약
     - 01 문제 정의 / 02 8종 공공 빅데이터와 독창적 4대 보행 지표 설계 / 03 100만 페르소나 개인화 검증 /
       04 뷰포트 압축 탐색 화면과 4단계 퍼널 / 05 행동 로그 및 3단계 출시 로드맵 /
       06 한계점 및 네이버 생태계 결합 발전 방향 / 07 프로젝트 리뷰 및 결언
"""

import os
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
# 스위스 모던 컬러 시스템 (Black · White · Ivory · Charcoal — 포인트 컬러 배제)
# ---------------------------------------------------------------------------
HEX_BLACK = "111111"            # 스위스 카본 블랙 (대제목, 챕터 표제, 상단 주 실선)
HEX_CHARCOAL_BAR = "1E1E1C"     # 1페이지 요약 헤더 바용 딥 차콜 배경
HEX_CHARCOAL_DEEP = "242422"    # 딥 차콜 (부제, 소제목 인사이트, 표제목, 표 키 컬럼)
HEX_CHARCOAL_LEAD = "2E2E2B"    # 챕터 리드 문장 차콜
HEX_CHARCOAL_BODY = "3A3A37"    # 본문 및 표 데이터 차콜 (화이트 대비 11.4:1 AAA)
HEX_CHARCOAL_MUTED = "66645E"   # 주석·캡션·쪽수 뮤트 차콜 (화이트 대비 5.8:1 AA)
HEX_IVORY_SURFACE = "F7F6F1"    # 데이터 표 헤더용 소프트 웜 아이보리 표면
HEX_IVORY_TEXT = "FAF9F5"       # 딥 차콜 배경 위 웜 아이보리 화이트 폰트 (15.8:1 AAA)
HEX_RULE_CHAPTER = "3A3A37"     # 01~07 챕터 사이 가로 구분선 차콜
HEX_RULE_MID = "C8C4B8"         # 중간 구분선 (웜 아이보리 스톤)
HEX_RULE_LIGHT = "E2DFD7"       # 표 행간 가는 실선 (웜 아이보리 라이트)

RGB_BLACK = RGBColor(0x11, 0x11, 0x11)
RGB_CHARCOAL_DEEP = RGBColor(0x24, 0x24, 0x22)
RGB_CHARCOAL_LEAD = RGBColor(0x2E, 0x2E, 0x2B)
RGB_CHARCOAL_BODY = RGBColor(0x3A, 0x3A, 0x37)
RGB_CHARCOAL_MUTED = RGBColor(0x66, 0x64, 0x5E)
RGB_IVORY_TEXT = RGBColor(0xFA, 0xF9, 0xF5)

# ---------------------------------------------------------------------------
# Pretendard 웨이트 체계 (PC 설치 정품 OTF 웨이트 매핑)
# ---------------------------------------------------------------------------
FONT_EXTRABOLD = "Pretendard ExtraBold"
FONT_SEMIBOLD = "Pretendard SemiBold"
FONT_MEDIUM = "Pretendard Medium"
FONT_REGULAR = "Pretendard"  # bold=True 시 Pretendard-Bold.otf 자동 매핑

LINE_SPACING = 1.15  # 전 문단 줄간격 1.15 통일


# ---------------------------------------------------------------------------
# OXML 및 타이포그래피 헬퍼 (keepNext / keepLines / pageBreakBefore / numPr = 0)
# ---------------------------------------------------------------------------
def clean_paragraph_format(p, space_before=0.0, space_after=0.0, align=None, left_indent_in=None):
    """좌측 사각점을 유발하는 단락 속성을 원천 배제하고 1.15 줄간격 및 Pretendard 정밀 자간 적용"""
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

    # MS Word 기본 한·영/숫자 자동 간격 들뜸 제거 (Pretendard 고유 커닝 유지)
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


def set_paragraph_borders(paragraph, top=None, bottom=None):
    """문단 상·하단 수평 실선(Hairline) 설정"""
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


def set_cell_margins(cell, top=105, bottom=105, left=95, right=95):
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
    borders_dict = {"top": top, "bottom": bottom, "left": left, "right": right}
    for side, bspec in borders_dict.items():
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
    """행 분할 방지 및 머리글 반복 (단락 keepNext 없이 표 속성만으로 처리)"""
    for i, row in enumerate(table.rows):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        if has_header and i == 0:
            trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))


def add_page_number_to_footer(footer_para):
    """바닥글 중앙에 단순 문서 쪽수(PAGE 필드)만 깔끔하게 삽입"""
    clean_paragraph_format(footer_para, space_before=0, space_after=0, align=WD_ALIGN_PARAGRAPH.CENTER)
    run_begin = footer_para.add_run()
    set_run_font(run_begin, FONT_REGULAR, 8.5, bold=False, color=RGB_CHARCOAL_MUTED)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    run_begin._r.append(fld_begin)

    run_instr = footer_para.add_run()
    set_run_font(run_instr, FONT_REGULAR, 8.5, bold=False, color=RGB_CHARCOAL_MUTED)
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = " PAGE "
    run_instr._r.append(instr_text)

    run_sep = footer_para.add_run()
    set_run_font(run_sep, FONT_REGULAR, 8.5, bold=False, color=RGB_CHARCOAL_MUTED)
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    run_sep._r.append(fld_sep)

    run_val = footer_para.add_run("1")
    set_run_font(run_val, FONT_REGULAR, 8.5, bold=False, color=RGB_CHARCOAL_MUTED)

    run_end = footer_para.add_run()
    set_run_font(run_end, FONT_REGULAR, 8.5, bold=False, color=RGB_CHARCOAL_MUTED)
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run_end._r.append(fld_end)


def add_clean_page_break(doc):
    """문단 pageBreakBefore 대신 런 단위 페이지 전환 사용"""
    p = doc.add_paragraph()
    clean_paragraph_format(p, space_before=0, space_after=0)
    r = p.add_run()
    set_run_font(r, FONT_REGULAR, 1.0, bold=False, color=RGB_CHARCOAL_BODY)
    br = OxmlElement("w:br")
    br.set(qn("w:type"), "page")
    r._r.append(br)
    return p


# ---------------------------------------------------------------------------
# 스위스 모던 문서 구성 컴포넌트
# ---------------------------------------------------------------------------
def add_chapter_divider(doc, space_before=30, space_after=26):
    """01, 02, 03 ... 챕터 사이에 들어가는 수평 구분선과 넉넉한 상·하 여백"""
    p_div = doc.add_paragraph()
    clean_paragraph_format(p_div, space_before=space_before, space_after=space_after)
    set_paragraph_borders(
        p_div,
        bottom={"val": "single", "sz": "6", "space": "1", "color": HEX_RULE_CHAPTER}
    )
    return p_div


def add_chapter_header(doc, chapter_num, title_ko, lead_text, top_space=0):
    """영문 챕터명 없이 순수 한글 표제(01 ~ 07)와 리드 요약문으로 구성되는 스위스 모던 챕터 헤더"""
    p_title = doc.add_paragraph()
    clean_paragraph_format(p_title, space_before=top_space, space_after=8)
    r_num = p_title.add_run(f"{chapter_num:02d}   ")
    set_run_font(r_num, FONT_EXTRABOLD, 16.5, bold=False, color=RGB_BLACK)
    r_tit = p_title.add_run(title_ko)
    set_run_font(r_tit, FONT_REGULAR, 15.8, bold=True, color=RGB_BLACK)

    p_lead = doc.add_paragraph()
    clean_paragraph_format(p_lead, space_before=0, space_after=20)
    r_lead = p_lead.add_run(lead_text)
    set_run_font(r_lead, FONT_MEDIUM, 9.7, bold=False, color=RGB_CHARCOAL_LEAD)


def add_subsection_header(doc, title_ko, is_first=False, top_space_override=None):
    """하위 1. 2. 3. 소제목 — 포인트 컬러 없이 블랙·딥차콜 웨이트 대비와 시원한 상·하 여백 적용"""
    sb = top_space_override if top_space_override is not None else (8 if is_first else 28)
    p = doc.add_paragraph()
    clean_paragraph_format(p, space_before=sb, space_after=10)
    if " — " in title_ko:
        topic, insight = title_ko.split(" — ", 1)
        r_top = p.add_run(topic + " — ")
        set_run_font(r_top, FONT_REGULAR, 11.5, bold=True, color=RGB_BLACK)
        r_ins = p.add_run(insight)
        set_run_font(r_ins, FONT_SEMIBOLD, 11.5, bold=False, color=RGB_CHARCOAL_DEEP)
    else:
        r = p.add_run(title_ko)
        set_run_font(r, FONT_REGULAR, 11.5, bold=True, color=RGB_BLACK)


def add_body_p(doc, text, space_before=0.0, space_after=8.5):
    """2~3문장 호흡의 쾌적한 본문 단락"""
    p = doc.add_paragraph()
    clean_paragraph_format(p, space_before=space_before, space_after=space_after)
    r = p.add_run(text)
    set_run_font(r, FONT_REGULAR, 9.7, bold=False, color=RGB_CHARCOAL_BODY)
    return p


def add_dash_item(doc, bold_prefix, text, space_after=6.5):
    """Word 기본 불릿 기호 대신 깔끔한 스위스 타이포그래피 엔대시(–) 항목"""
    p = doc.add_paragraph()
    clean_paragraph_format(p, space_before=1.5, space_after=space_after, left_indent_in=0.12)
    r_dash = p.add_run("–  ")
    set_run_font(r_dash, FONT_MEDIUM, 9.5, bold=False, color=RGB_CHARCOAL_MUTED)
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        set_run_font(r_pre, FONT_SEMIBOLD, 9.5, bold=False, color=RGB_CHARCOAL_DEEP)
    r_txt = p.add_run(text)
    set_run_font(r_txt, FONT_REGULAR, 9.5, bold=False, color=RGB_CHARCOAL_BODY)
    return p


def add_model_note(doc, note_text, space_before=4, space_after=12):
    """소제목 하단 무박스 한글 산출 모형 주석"""
    p = doc.add_paragraph()
    clean_paragraph_format(p, space_before=space_before, space_after=space_after)
    r = p.add_run(note_text)
    set_run_font(r, FONT_REGULAR, 8.1, bold=False, color=RGB_CHARCOAL_MUTED)
    return p


def add_editorial_image(doc, img_path, fig_label, insight_text, width_in=5.30, tight_after=False, space_before=14):
    """차트 이미지 및 단일 문단 한글 에디토리얼 캡션"""
    if not os.path.exists(img_path):
        print(f"[경고] 이미지 없음: {img_path}")
        return
    p_img = doc.add_paragraph()
    clean_paragraph_format(p_img, space_before=space_before, space_after=6, align=WD_ALIGN_PARAGRAPH.CENTER)
    p_img.add_run().add_picture(img_path, width=Inches(width_in))

    p_cap = doc.add_paragraph()
    clean_paragraph_format(
        p_cap,
        space_before=0,
        space_after=(6 if tight_after else 14),
        align=WD_ALIGN_PARAGRAPH.CENTER
    )
    r_lbl = p_cap.add_run(f"{fig_label}  ")
    set_run_font(r_lbl, FONT_SEMIBOLD, 8.4, bold=False, color=RGB_CHARCOAL_DEEP)
    r_ins = p_cap.add_run(insight_text)
    set_run_font(r_ins, FONT_REGULAR, 8.3, bold=False, color=RGB_CHARCOAL_MUTED)


def add_swiss_table(doc, table_title, headers, rows_data, col_widths, center_cols=None, title_space_before=18):
    """표제목 여백과 웜 아이보리 헤더가 조화된 스위스 오픈 가로선(Booktabs) 표"""
    if center_cols is None:
        center_cols = []

    if table_title:
        p_tbl_title = doc.add_paragraph()
        clean_paragraph_format(p_tbl_title, space_before=title_space_before, space_after=7.5)
        r_tt = p_tbl_title.add_run(table_title)
        set_run_font(r_tt, FONT_SEMIBOLD, 9.0, bold=False, color=RGB_CHARCOAL_DEEP)

    tbl = doc.add_table(rows=len(rows_data) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    configure_table_rows(tbl, has_header=True)

    # 헤더 행: 웜 아이보리(#F7F6F1) 표면 + 상단 블랙 실선 + 하단 차콜 실선 + 카본 블랙 텍스트
    for c_i, h_text in enumerate(headers):
        c = tbl.cell(0, c_i)
        c.width = Inches(col_widths[c_i])
        set_cell_shading(c, HEX_IVORY_SURFACE)
        set_cell_margins(c, top=105, bottom=105, left=90, right=90)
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
        set_run_font(p.add_run(h_text), FONT_SEMIBOLD, 8.6, bold=False, color=RGB_BLACK)

    # 본문 행: 화이트 표면 + 중간 0.5pt 웜 아이보리 스톤 실선 + 마지막 행 0.75pt 차콜 마감 실선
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
            set_cell_margins(c, top=96, bottom=96, left=90, right=90)
            set_cell_borders(c, bottom=b_spec)
            p = c.paragraphs[0]
            clean_paragraph_format(
                p,
                space_before=0,
                space_after=0,
                align=(WD_ALIGN_PARAGRAPH.CENTER if c_i in center_cols else WD_ALIGN_PARAGRAPH.LEFT)
            )
            if c_i == 0:
                set_run_font(p.add_run(val), FONT_SEMIBOLD, 8.4, bold=False, color=RGB_CHARCOAL_DEEP)
            else:
                set_run_font(p.add_run(val), FONT_REGULAR, 8.4, bold=False, color=RGB_CHARCOAL_BODY)

    return tbl


# ---------------------------------------------------------------------------
# 메인 빌더 함수
# ---------------------------------------------------------------------------
def build_walklist_v2_docx():
    base_dir = os.path.dirname(__file__)
    assets_dir = os.path.join(base_dir, "assets")
    out_docx = os.path.join(base_dir, "네이버지도_걷기좋은동네_PM기획제안서_v2.docx")

    doc = Document()

    # 모든 내장 스타일에서 좌측 사각점을 유발하는 keepNext/keepLines/pageBreakBefore 원천 제거
    for st in doc.styles:
        st_pPr = st._element.find(qn("w:pPr"))
        if st_pPr is not None:
            for tag in ("w:keepNext", "w:keepLines", "w:pageBreakBefore"):
                node = st_pPr.find(qn(tag))
                if node is not None:
                    st_pPr.remove(node)

    # 기본 Normal 스타일 초기화 (줄간격 1.15, keepNext/keepLines/pageBreakBefore 미생성)
    normal_style = doc.styles["Normal"]
    normal_style.font.name = FONT_REGULAR
    normal_style.font.size = Pt(9.7)
    normal_pf = normal_style.paragraph_format
    normal_pf.line_spacing = LINE_SPACING
    normal_pf.space_before = Pt(0)
    normal_pf.space_after = Pt(0)

    # A4 여백 및 단순 쪽수 바닥글 설정 (좌우 22.8mm, 상하 23.4mm -> 본문 폭 6.47in)
    for section in doc.sections:
        section.page_width = Inches(8.27)
        section.page_height = Inches(11.69)
        section.top_margin = Inches(0.92)
        section.bottom_margin = Inches(0.92)
        section.left_margin = Inches(0.90)
        section.right_margin = Inches(0.90)
        section.different_first_page_header_footer = False

        # 머리글: 완전 비움 (스위스 미니멀 여백)
        hdr_p = section.header.paragraphs[0]
        hdr_p.text = ""
        clean_paragraph_format(hdr_p, space_before=0, space_after=0)

        # 바닥글: 단순 문서 쪽수 표시
        ftr_p = section.footer.paragraphs[0]
        ftr_p.text = ""
        add_page_number_to_footer(ftr_p)

    print("[WalkList v2 Swiss Modern Builder] Pretendard 스위스 모던 문서 빌드 시작...")

    # =======================================================================
    # PAGE 1: 타이틀 블록 + 오픈 메트릭 스트립 + 1페이지 완결형 핵심 요약
    # =======================================================================
    p_mast = doc.add_paragraph()
    clean_paragraph_format(p_mast, space_before=0, space_after=5)
    set_paragraph_borders(
        p_mast,
        top={"val": "single", "sz": "12", "space": "10", "color": HEX_BLACK}
    )
    r_mast = p_mast.add_run("네이버 지도 V5 서비스 기획 제안서")
    set_run_font(r_mast, FONT_SEMIBOLD, 8.8, bold=False, color=RGB_CHARCOAL_MUTED)

    p_title = doc.add_paragraph()
    clean_paragraph_format(p_title, space_before=0, space_after=4)
    r_main_title = p_title.add_run("걷기 좋은 동네 (WalkList)")
    set_run_font(r_main_title, FONT_EXTRABOLD, 24.5, bold=False, color=RGB_BLACK)

    p_sub = doc.add_paragraph()
    clean_paragraph_format(p_sub, space_before=0, space_after=7)
    r_sub = p_sub.add_run("점(Pin)의 목적성 길찾기에서 면(Polygon)의 일상 탐색으로의 전환")
    set_run_font(r_sub, FONT_MEDIUM, 12.0, bold=False, color=RGB_CHARCOAL_DEEP)

    p_meta = doc.add_paragraph()
    clean_paragraph_format(p_meta, space_before=0, space_after=11)
    r_meta = p_meta.add_run(
        "제안 직무: 네이버 지도 서비스 PM   ·   대상: 모바일 앱 V5 탐색 레이어   ·   검증 기준: 전국 12개 권역 295개 거리 · 100만 페르소나 실측 (2026.10)"
    )
    set_run_font(r_meta, FONT_REGULAR, 8.3, bold=False, color=RGB_CHARCOAL_MUTED)

    # 사각 박스 없는 스위스 오픈 메트릭 스트립
    tbl_kpi = doc.add_table(rows=1, cols=4)
    tbl_kpi.alignment = WD_TABLE_ALIGNMENT.CENTER
    configure_table_rows(tbl_kpi, has_header=False)

    kpi_items = [
        ("3,000만 vs 11분", "MAU 대비 짧은 체류 병목"),
        ("전국 295개 거리", "8종 공공데이터 실측 검증"),
        ("100만 페르소나", "3대 군집 · 집단 AHP 가중치"),
        ("4단계 완결 퍼널", "무드 · 비교 · 스펙 · 길찾기")
    ]
    kpi_widths = [1.61, 1.62, 1.62, 1.62]

    for idx, (num, desc) in enumerate(kpi_items):
        cell = tbl_kpi.cell(0, idx)
        cell.width = Inches(kpi_widths[idx])
        set_cell_margins(cell, top=95, bottom=95, left=50, right=50)
        set_cell_borders(
            cell,
            top={"val": "single", "sz": "6", "color": HEX_BLACK},
            bottom={"val": "single", "sz": "4", "color": HEX_RULE_MID}
        )
        p_c = cell.paragraphs[0]
        clean_paragraph_format(p_c, space_before=0, space_after=0, align=WD_ALIGN_PARAGRAPH.CENTER)
        r_num = p_c.add_run(f"{num}\n")
        set_run_font(r_num, FONT_EXTRABOLD, 11.8, bold=False, color=RGB_BLACK)
        r_desc = p_c.add_run(desc)
        set_run_font(r_desc, FONT_REGULAR, 8.0, bold=False, color=RGB_CHARCOAL_MUTED)

    # 핵심 요약 섹션 (순수 한글 표제)
    p_es_hdr = doc.add_paragraph()
    clean_paragraph_format(p_es_hdr, space_before=14, space_after=5)
    r_es_t = p_es_hdr.add_run("핵심 요약")
    set_run_font(r_es_t, FONT_REGULAR, 12.6, bold=True, color=RGB_BLACK)

    p_es_lead1 = doc.add_paragraph()
    clean_paragraph_format(p_es_lead1, space_before=0, space_after=5)
    set_run_font(
        p_es_lead1.add_run(
            "네이버 지도는 월간 활성 사용자(MAU) 3,000만 명을 보유한 국내 1위 위치 플랫폼이지만 1인당 일평균 체류시간은 약 11분에 머문다. "
            "주말 나들이나 산책지를 고르는 초기 여가 탐색 시간(일평균 35~40분)이 외부 소셜 미디어로 빠져나가기 때문이다."
        ),
        FONT_REGULAR, 9.2, bold=False, color=RGB_CHARCOAL_BODY
    )

    p_es_lead2 = doc.add_paragraph()
    clean_paragraph_format(p_es_lead2, space_before=0, space_after=9)
    set_run_font(
        p_es_lead2.add_run(
            "걷기 좋은 동네(WalkList)는 개별 매장 핀(Pin) 중심의 지도 위에 보행 쾌적도와 거리 분위기를 담은 가로망(Polygon) 탐색 레이어를 구축한다. "
            "거리 발견부터 물리 스펙 검증, 도보 길찾기, 현장 소비와 기록까지 지도 안에서 끊김 없이 잇는 로컬 라이프스타일 확장 전략이다."
        ),
        FONT_REGULAR, 9.2, bold=False, color=RGB_CHARCOAL_BODY
    )

    # 1페이지 핵심 요약 스위스 매트릭스 (딥 차콜 바 + 웜 아이보리 화이트 텍스트 헤더)
    es_rows = [
        ("01 문제 정의",
         "목적지 확정 후 최단 경로만 확인하고 이탈하는 11분 체류 병목을 진단하고, 개별 매장 핀(Pin) 한계를 넘는 반경 120~150m 생활권 가로망 폴리곤(약 300~800m, 중앙값 624m) 탐색 단위를 정립했다."),
        ("02 보행 지표 설계",
         "8종 공공데이터를 결합해 도로 길이 왜곡을 잡는 100m당 상점 선밀도와 보도폭 결합 보행 간격 물리 변환식을 고안했다. 6~12m 비대칭 골든존 모델을 세우고 상권 활력과 보행 여유도 간 상충 관계(상관계수 −0.542)를 실증했다."),
        ("03 개인화·등급 검증",
         "한국인 100만 페르소나 군집화와 120인 집단 AHP로 국민 표준 가중치(33.1 : 30.6 : 12.8 : 23.5) 및 보행안전 하한선(10%)을 확립했다. 비선형 스트레칭(평균 70.3점, 표준편차 11.2점) 기반 5단계 등급화와 성수동 +27점 스윙을 입증했다."),
        ("04–05 탐색 UX·로그·출시",
         "기존 길찾기 간섭 없는 On/Off 탐색 레이어, 12개 시·도 분할 지연 로딩(평균 87KB), 뷰포트 TOP 5 압축 및 도보 길찾기 완결형 4단계 퍼널을 구현했다. 3대 가설과 매핑된 6대 GA4 로그 및 3단계 출시 로드맵으로 검증한다."),
        ("06–07 생태계 수익화·결언",
         "보행 간격 5.0m 미만 과밀 광고 자동 차단 캡 기반 2단계 맞춤 광고, 클립 5초 상단 자동 재생, 클로바 공간 활력 자산화 및 6단계 락인 루프·런칭 챌린지로 지속 가능한 로컬 생태계를 완성한다.")
    ]
    es_w = [1.56, 4.91]

    tbl_es = doc.add_table(rows=len(es_rows) + 1, cols=2)
    tbl_es.alignment = WD_TABLE_ALIGNMENT.CENTER
    configure_table_rows(tbl_es, has_header=True)

    for c_i, h_label in enumerate(["핵심 영역", "주요 기획 설계 및 실증 결과"]):
        ch = tbl_es.cell(0, c_i)
        ch.width = Inches(es_w[c_i])
        set_cell_shading(ch, HEX_CHARCOAL_BAR)
        set_cell_margins(ch, top=72, bottom=72, left=(42 if c_i == 0 else 72), right=42)
        set_cell_borders(
            ch,
            top={"val": "single", "sz": "6", "color": HEX_BLACK},
            bottom={"val": "single", "sz": "4", "color": HEX_BLACK}
        )
        ph = ch.paragraphs[0]
        clean_paragraph_format(ph, space_before=0, space_after=0)
        set_run_font(ph.add_run(h_label), FONT_SEMIBOLD, 8.4, bold=False, color=RGB_IVORY_TEXT)

    for r_i, (col_left, col_right) in enumerate(es_rows, start=1):
        c0 = tbl_es.cell(r_i, 0)
        c1 = tbl_es.cell(r_i, 1)
        c0.width = Inches(es_w[0])
        c1.width = Inches(es_w[1])
        set_cell_shading(c0, HEX_IVORY_SURFACE)
        set_cell_margins(c0, top=68, bottom=68, left=42, right=45)
        set_cell_margins(c1, top=68, bottom=68, left=72, right=38)
        bot_b = {
            "val": "single",
            "sz": "6" if r_i == len(es_rows) else "4",
            "color": HEX_CHARCOAL_DEEP if r_i == len(es_rows) else HEX_RULE_LIGHT
        }
        set_cell_borders(c0, bottom=bot_b)
        set_cell_borders(c1, bottom=bot_b)

        p0 = c0.paragraphs[0]
        clean_paragraph_format(p0, space_before=0, space_after=0)
        set_run_font(p0.add_run(col_left), FONT_SEMIBOLD, 8.4, bold=False, color=RGB_BLACK)

        p1 = c1.paragraphs[0]
        clean_paragraph_format(p1, space_before=0, space_after=0)
        set_run_font(p1.add_run(col_right), FONT_REGULAR, 8.2, bold=False, color=RGB_CHARCOAL_BODY)

    # 1페이지 요약 종료 후 본문 시작 페이지 전환
    add_clean_page_break(doc)

    # =======================================================================
    # 01  점(Pin)의 길찾기에서 면(Polygon)의 일상 탐색으로
    # =======================================================================
    add_chapter_header(
        doc, 1,
        "점(Pin)의 길찾기에서 면(Polygon)의 일상 탐색으로",
        "네이버 지도는 목적지를 정한 뒤 경로를 찾는 데 초점이 맞춰져 있어 초기 여가 탐색 트래픽을 외부 소셜 미디어에 내어주고 있다. "
        "생활권 가로망의 보행 맥락을 지도 안에 구축해 비목적성 일상 탐색 수요를 흡수한다.",
        top_space=2
    )

    add_subsection_header(doc, "1. 3,000만 MAU와 11분 체류 병목", is_first=True)
    add_body_p(
        doc,
        "네이버 지도는 국내 모빌리티 앱 중 가장 많은 3,000만 MAU를 확보하고도 1인당 일평균 사용시간이 약 11분에 머문다. "
        "모바일인덱스와 와이즈앱 지표(2026년 기준)를 보면 인스타그램 등 외부 소셜 미디어의 일평균 체류시간은 35~40분에 이른다."
    )
    add_body_p(
        doc,
        "사용자는 주말에 어디서 걸을지 고르는 초기 탐색을 외부 피드에서 끝낸다. "
        "네이버 지도에는 최종 확정된 상호만 복사해 넣고 최단 경로만 확인한 뒤 1~2분 만에 앱을 닫는다. "
        "여가 의사결정의 출발점이 플랫폼 밖에 놓인 셈이다."
    )

    add_swiss_table(
        doc,
        table_title="표 1. 로컬 여가 탐색 여정의 트래픽 단절 구조",
        headers=["단계", "사용자 여정 및 주요 행동", "플랫폼 체류시간", "비즈니스 영향 및 기회손실"],
        rows_data=[
            ("1단계", "외부 소셜 미디어에서 거리 분위기·사진·숏폼 탐색", "35~40분 (외부 점유)", "고부가가치 초기 여가 탐색 트래픽 외부 유출"),
            ("2단계", "방문할 특정 상호 확정 후 네이버 지도에 복사·입력", "즉시 전이", "단순 좌표 확인 및 경로 계산 도구로 소비"),
            ("3단계", "최단 도보 경로 확인 직후 앱 종료", "1~2분 (체류 종료)", "플랫폼 내 로컬 발견 경험 및 후속 탐색 단절")
        ],
        col_widths=[0.80, 2.62, 1.30, 1.75],
        center_cols=[0, 2]
    )

    add_body_p(
        doc,
        "네이버 지도가 이동 유틸리티를 넘어 로컬 라이프스타일 플랫폼으로 자리 잡으려면 "
        "목적지 확정 이후의 길 안내뿐 아니라 목적지를 고르기 전의 동네와 거리 발견 과정을 지도 안으로 끌어들여야 한다.",
        space_before=14
    )

    add_subsection_header(doc, "2. 가로 맥락의 부재와 생활권 완충 폴리곤(Polygon) 설계")
    add_body_p(
        doc,
        "사용자가 나들이 출발점으로 지도 앱을 쓰지 않는 이유는 분명하다. "
        "개별 식당이나 카페 같은 점(Point)은 매장 바로 앞이 인도와 차도가 뒤섞인 좁은 길인지, 인파가 과밀한 구간인지 보여주지 못한다."
    )
    add_body_p(
        doc,
        "등산 앱의 단일 선형 트랙(Line) 역시 중심 가로 양옆 골목과 상점을 자유롭게 넘나드는 일상 산책 동선을 담아내지 못한다. "
        "중심 가로 양옆 반경 120~150m 완충 권역을 다각형으로 묶은 생활권 가로망 폴리곤(약 300~800m, 실측 중앙값 624m)을 "
        "탐색 기본 단위로 정의해 공간 맥락 전달과 지도 시인성을 함께 확보했다."
    )

    add_swiss_table(
        doc,
        table_title="표 2. 로컬 여가 탐색 수단별 공간 단위 및 특성 비교",
        headers=["비교 항목", "네이버 지도 (기존)", "트레킹 전문 앱", "소셜 미디어 피드", "WalkList (제안 모델)"],
        rows_data=[
            ("공간 단위", "개별 장소 핀 (Point)", "장거리 산악 트랙 (Line)", "개별 게시물 (Feed)", "생활권 가로망 (Polygon)"),
            ("탐색 목적", "확정 목적지 경로 확인", "아웃도어 등산·운동 기록", "사진 중심 분위기 소비", "일상 산책 · 마실 · 골목 탐색"),
            ("정보 신뢰도", "개별 매장 평점·리뷰", "등고선 및 이동 궤적", "연출된 사진 (인파 은폐)", "물리 보행 스펙 + 실측 인구밀도"),
            ("여정 완결성", "길찾기 안내로 종료", "코스 기록 저장으로 종료", "지도 앱 재검색 단절", "무드 선택 → 스펙 검증 → 길찾기")
        ],
        col_widths=[0.97, 1.25, 1.30, 1.30, 1.65],
        center_cols=[0]
    )

    add_subsection_header(doc, "3. 탐색 체류·맞춤 전환·맥락 상권 3대 제품 가설")
    add_body_p(
        doc,
        "거리별 보행 환경을 정량 지수로 투명하게 공개하고 취향별 탐색부터 도보 길찾기까지 단일 화면에서 연결하면 "
        "외부로 빠져나가던 여가 탐색 세션을 지도 안에 안착시킬 수 있다. 세 가지 핵심 제품 가설을 세워 정량 검증한다."
    )
    add_dash_item(
        doc,
        "탐색 체류 확장 가설: ",
        "개별 장소 핀 대신 가로망별 보행 등급(S~D)과 거리 분위기를 지도 위에 직관적으로 시각화하면 비목적성 초기 탐색 체류시간이 늘어난다."
    )
    add_dash_item(
        doc,
        "맞춤 전환 상승 가설: ",
        "획일적인 단일 순위표 대신 당일 산책 목적(힐링·마실·문화)에 맞춘 원클릭 프리셋을 제공하면 취향 적합도가 높아져 실제 도보 길찾기 전환율이 올라간다."
    )
    add_dash_item(
        doc,
        "맥락형 상권 연결 가설: ",
        "산책 동선 안에 현재 무드와 어울리는 로컬 매장을 자연스럽게 제안하면 일반 배너 광고보다 거부감이 줄고 매장 저장·방문 전환 효율이 높아진다."
    )

    # 01 ↔ 02 수평 구분선 및 여유 여백
    add_chapter_divider(doc)

    # =======================================================================
    # 02  8종 공공 빅데이터와 독창적 4대 보행 지표 설계
    # =======================================================================
    add_chapter_header(
        doc, 2,
        "8종 공공 빅데이터와 독창적 4대 보행 지표 설계",
        "국가공간정보포털과 통계청 등 8종 공공 빅데이터를 결합해 전국 12개 권역 295개 거리를 실측했다. "
        "도로 길이 왜곡을 바로잡는 100m당 상점 선밀도 정규화와 보도폭 결합 물리 보행 간격 변환식, 6~12m 비대칭 골든존 모델로 객관적인 거리 평가 체계를 세웠다."
    )

    add_subsection_header(doc, "1. 공간 왜곡을 바로잡는 2대 정규화 — 100m당 상점 선밀도와 물리 보행 간격 변환", is_first=True)
    add_body_p(
        doc,
        "원시 공공데이터를 단순 합산하면 두 가지 구조적 랭킹 왜곡이 발생한다. "
        "단순 상점 합계로 평가하면 2km 간선도로가 255m 알짜 골목인 익선동보다 항상 앞서는 도로 길이 왜곡이 생기고, "
        "통계청 100m 격자 유동인구만 쓰면 보도폭 2.8m 익선동과 보도폭 8.5m 광화문광장의 실제 혼잡 차이를 가려내지 못하는 보도폭 무시 왜곡이 일어난다."
    )
    add_dash_item(
        doc,
        "8종 공공 빅데이터 반경 300m 공간 결합: ",
        "국가공간정보포털(NSDI) 도로명 전자지도(유효 보도폭), 국토지리정보원 수치지형도(경사도), 경찰청·지자체 차량 통제 현황, "
        "통계청 통계지리정보서비스(SGIS) 100m 격자 유동인구, 소진공 상권 DB, 문화포털 축제 API, 국토부 대중교통 정보(TAGO), "
        "국가철도공단 역사·정류장 데이터를 공간 조인해 전국 12개 권역 295개 가로망 표준 스키마를 구축했다."
    )
    add_dash_item(
        doc,
        "100m당 상점 선밀도 정규화 (길이 왜곡 제거): ",
        "구간 내 로컬 스팟 수를 총연장(m)으로 나눈 100m당 밀도로 환산했다. "
        "평균 보행 속도(70m/분) 기준 도보 약 10초마다 새로운 독립서점·카페·공방이 시야에 이어져 지루함이 끊기는 "
        "100m당 8개소(평균 12.5m 간격)를 만점(1.0) 임계치로 설정해 짧고 밀도 높은 골목의 매력을 공정하게 반영했다."
    )
    add_dash_item(
        doc,
        "보도폭 결합 물리 보행 간격 변환 (체감 혼잡도 정밀 분리): ",
        "시간당 격자 유동인구에 실외 보행 계수(0.18)를 적용한 뒤 NSDI 유효 보도폭(m)과 평균 보행 속도(70m/분)를 결합해 "
        "앞뒤 보행자 간 평균 물리 간격(m)으로 변환했다. "
        "수식 전개 과정에서 구간 길이 변수가 분자·분모에서 완전 소거되어 길이 편차가 사라지며, "
        "동일 인파에서도 좁은 골목의 어깨 간섭과 광폭 보도의 개방감을 정확히 갈라낸다."
    )
    add_model_note(
        doc,
        "※ 공간 변환 모형: ① 100m당 상점 선밀도 점수 = 최소값(1.0, [구간 내 로컬 스팟 수 ÷ 구간 연장(m) × 100] ÷ 8.0)  |  "
        "② 평균 보행 간격 d(m) = √[(60 × 보행속도 70m/분 × 유효보도폭 W) ÷ (실외계수 0.18 × 시간당 격자 유동인구 Q)]"
    )

    add_subsection_header(doc, "2. 4대 보행 지표 임계치 설계 근거와 6~12m 비대칭 골든존 모델")
    add_body_p(
        doc,
        "보행자가 걷기 좋은 거리를 체감하는 물리적·환경적 요소를 안심 도보 환경, 쾌적 인구밀도, 로컬 콘텐츠, 초역세권 교통의 4대 핵심 지표로 구조화했다. "
        "모든 만점·감점 임계치는 도시공학의 보행 서비스 수준 이론, 근접학, 교통약자 이동 기준에 근거해 설정했다."
    )
    add_body_p(
        doc,
        "쾌적 인구밀도는 유동인구가 많을수록 명소라는 통념을 깨고 대칭 종 모양이 아닌 '사다리꼴 플래토(6~12m 만점) + 비대칭 감점(편차 1.8 vs 6.0) + 0.60 하한선' 곡선으로 설계했다. "
        "6m 미만에서는 어깨 충돌과 회피 보행 피로를 반영해 가파르게 감점하고, 12m 초과 구간은 숲길 사색 가치를 지키면서도 "
        "인적 없는 유령도로의 1위 왜곡과 야간 치안 불안(CPTED)을 방어하도록 완만 감점과 0.60 하한을 적용했다."
    )

    add_swiss_table(
        doc,
        table_title="표 3. 4대 보행 환경 핵심 지표의 세부 구성 및 임계치 설계 근거",
        headers=["평가 지표", "세부 구성 비중", "산출 원리 및 만점·감점 기준", "데이터 출처"],
        rows_data=[
            ("① 안심 도보 환경",
             "보도폭 35% · 차량통제 35% · 경사도 30%",
             "유모차·성인 2인 교행 최소폭 3.5m 만점, 완전 보행전용(1.0)·보행자우선(0.85)·일방서행(0.70)·혼용(0.40) 차등, 휠체어 무부하 평지 3% 이하 만점(급경사 15% 이상 0점)",
             "NSDI 도로명지도 · 국토지리원 지형도 · 차량통제 DB"),
            ("② 쾌적 인구밀도",
             "보행 간격 d 기반 비대칭 골든존 곡선",
             "회피 보행 스트레스 없는 6~12m 골든존 만점(1.0), 6m 미만 과밀 급격 감점(편차 1.8), 12m 초과 한적 구간 완만 감점 및 치안·유령도로 방어 하한(편차 6.0, 하한 0.60)",
             "통계청 SGIS 100m 격자 인구 + NSDI 보도폭"),
            ("③ 로컬 콘텐츠",
             "문화행사 빈도 50% · 100m당 상점 선밀도 50%",
             "최근 분기 축제·플리마켓·전시 개최 빈도와 도보 10초 간격 활력 기준(100m당 8개소 만점) 로컬 스팟 선밀도를 이원 결합",
             "문화포털 API · 소진공 상권 DB"),
            ("④ 초역세권 교통",
             "최단 도보시간 60% · 노선 다양성 40%",
             "역·정류장 입구 도보 3분(약 210m) 이내 만점(15분 이상 0점) 및 지하철·버스 환승 선택지(섀넌 다양성 지수) 반영",
             "국토부 TAGO · 국가철도공단 역사 DB")
        ],
        col_widths=[1.16, 1.38, 2.75, 1.18],
        center_cols=[0, 3]
    )

    add_body_p(
        doc,
        "실측한 보행자 간 평균 간격은 사용자가 거리 분위기를 직관적으로 가늠할 수 있도록 네 가지 한국어 보행 바이브로 정의했다.",
        space_before=14
    )
    add_dash_item(doc, "북적북적 (간격 5.0m 미만): ", "어깨가 스칠 듯 붐벼 회피 보행 피로가 쌓이는 과밀 구간 (성수동 연무장길 평균 4.8m, 밀도 점수 0.801 감점)")
    add_dash_item(doc, "도란도란 (간격 5.0m ~ 6.5m 미만): ", "도심의 생동감과 걸음의 여유가 공존하는 적정 활력 구간 (남산 둘레길 평균 5.8m, 밀도 점수 0.994)")
    add_dash_item(doc, "오순도순 (간격 6.5m ~ 8.5m 미만): ", "시야 개방감과 심리적 안정감이 함께 유지되는 골든존 중심 구간 (송도 센트럴파크 평균 7.5m, 밀도 점수 1.000 만점)")
    add_dash_item(doc, "설렁설렁 (간격 8.5m 이상): ", "고즈넉한 숲길·수변길의 사색 가치를 존중하되 야간 인적 단절 우려만 완만히 반영하는 구간 (최저 점수 0.60 보장)")
    add_body_p(
        doc,
        "평가 곡선의 만점 구간(6~12m)과 별개로 사용자 체감 혼잡도를 직관화하고자 UI 바이브를 5.0m·6.5m·8.5m 경계로 세분화했다(8.5~12.0m는 만점 1.0을 유지하는 한적 구간이며 12.0m 초과부터 완만 감점 적용). "
        "초기 버전에서는 통계청 100m 격자 기준의 평소 평균 유동인구로 기본 쾌적도를 산출하며 전국 확장 단계(Phase 2)에서 네이버 실시간 장소 혼잡도를 결합해 평일·주말 및 시간대별 변화를 정밀 보정한다.",
        space_before=6
    )

    add_editorial_image(
        doc,
        os.path.join(assets_dir, "fig1_golden_zone_gaussian.png"),
        "그림 1.",
        "6~12m 골든존에서 쾌적성이 가장 높으며 성수동(간격 4.8m, 북적북적)의 과밀 감점과 송도 센트럴파크(간격 7.5m, 오순도순)의 여유도를 구분한다.",
        width_in=5.30,
        tight_after=True
    )
    add_model_note(
        doc,
        "※ 산출 모형: ① 안심 도보환경 = 보도폭×0.35 + 차량통제×0.35 + 경사도×0.30  |  "
        "② 쾌적 인구밀도 = 보행 간격 6~12m 구간 1.0 만점, 6m 미만 과밀 지수 감점(편차 1.8), 12m 초과 완만 감점(편차 6.0, 하한 0.60)  |  "
        "③ 로컬 콘텐츠 = 행사빈도×0.50 + 상점선밀도×0.50  |  ④ 초역세권 교통 = 역도보시간×0.60 + 노선다양성×0.40"
    )

    add_subsection_header(doc, "3. 실측 상관관계(−0.542) 검증과 지표의 서비스 제어 장치화")
    add_body_p(
        doc,
        "전국 295개 거리의 4대 실측 지표를 교차 분석한 결과 물리적 보행 인프라인 안심 도보환경은 나머지 세 지표와 상관계수 절대값 0.209 이하로 독립성을 유지했다. "
        "전 지표의 분산팽창지수(VIF) 역시 1.9 미만(최대 1.89, 다중공선성 기준치 5.0 크게 하회)으로 지표 간 중복이 없다."
    )
    add_body_p(
        doc,
        "초역세권 교통과 로컬 콘텐츠는 강한 양의 상관(+0.630)을 보이는 데 비해 두 지표 모두 쾌적 인구밀도와는 뚜렷한 음의 상관(−0.542, −0.522)을 나타냈다. "
        "역세권 핵심 상권일수록 인파가 몰려 보행 여유도가 떨어지는 도시 공간의 구조적 상충 관계가 실측된 만큼, 단일 절대 순위 대신 당일 산책 목적에 맞춘 가중치 전환이 필수적이다."
    )
    add_body_p(
        doc,
        "검증된 4대 지표는 단순 점수 산출에 그치지 않고 보행안전 하한선(10%), 비선형 등급 변별력 제어, "
        "보행 간격 5.0m 미만 과밀 구간 광고 자동 차단 캡까지 제품 핵심 운영 규칙으로 직결된다."
    )

    add_editorial_image(
        doc,
        os.path.join(assets_dir, "fig2_subscore_correlation.png"),
        "그림 2.",
        "도보환경은 타 지표와 독립적이나 역세권 상권과 쾌적밀도 간 음의 상관(−0.542)이 실측되어 무드별 가중치 전환의 당위성을 뒷받침한다.",
        width_in=5.20,
        tight_after=True
    )
    add_model_note(
        doc,
        "※ 통계 검증: 전국 295개 가로망 피어슨 상관계수 산출 (초역세권 교통↔로컬 콘텐츠 +0.630, 초역세권 교통↔쾌적 인구밀도 −0.542, 안심 도보환경 독립성 절대값 0.209 이하, 전 지표 분산팽창지수 1.9 미만·최대 1.89)"
    )

    # 02 ↔ 03 수평 구분선 및 여유 여백
    add_chapter_divider(doc)

    # =======================================================================
    # 03  100만 페르소나 군집화와 맞춤 가중치·등급 실증
    # =======================================================================
    add_chapter_header(
        doc, 3,
        "100만 페르소나 군집화와 맞춤 가중치·등급 실증",
        "통계청 인구 구조를 재현한 한국인 100만 페르소나에서 3대 보행 무드를 도출하고 집단 계층화 분석으로 표준·맞춤 가중치와 보행안전 하한선(10%)을 확립했다. "
        "전국 295개 거리를 평균 70.3점의 5단계 등급으로 검증했으며 무드 전환 시 성수동이 +27점 반등하는 맞춤 큐레이션을 실증했다."
    )

    add_subsection_header(doc, "1. 100만 페르소나 3대 산책 군집 도출", is_first=True)
    add_body_p(
        doc,
        "통계청 인구주택총조사 분포를 반영한 NVIDIA 한국인 페르소나 100만 건(Nemotron-Personas-Korea) 전수를 분석해 가중치 산정의 임의성을 배제했다. "
        "원본 26개 변수 중 학력·병역 등 보행과 무관한 18개 노이즈 변수를 걷어냈으며, 선행 주성분분석(PCA) 시 발생하는 40% 이상의 분산 손실을 막기 위해 "
        "연령·가구 형태·야외 활동·여가 취향 등 핵심 8개 변수 기반 4차원 보행 선호 벡터 원공간에서 직접 K-평균 군집화를 수행했다."
    )
    add_body_p(
        doc,
        "군집 수를 2개에서 3개로 늘릴 때 군집 내 오차제곱합이 가장 가파르게 줄어든다(SSE 143,555 감소). "
        "선택지가 5개 이상으로 늘어나면 힉의 법칙(Hick's Law)에 따라 모바일 상단 필터의 의사결정 피로가 커지므로, "
        "통계적 변곡점과 모바일 조작 직관성이 만나는 3개 군집을 최적 프리셋 수로 확정했다."
    )

    add_editorial_image(
        doc,
        os.path.join(assets_dir, "fig3_nemotron_elbow_silhouette.png"),
        "그림 3.",
        "군집 2→3 구간의 최대 오차 감소폭(−143.6k)과 모바일 필터 직관성을 결합할 때 3개 군집 분할이 최적점이다.",
        width_in=5.35
    )

    add_body_p(doc, "분석 결과 대한민국 보행자의 산책 성향은 조용히 힐링하기(34.1%), 편하게 마실가기(31.4%), 문화생활도 중요해(34.6%)의 세 집단으로 고르게 나뉜다.")
    add_dash_item(
        doc,
        "조용히 힐링하기 (Cluster 0, 340,692명 · 34.1%): ",
        "도심 상권 선호(0.306)가 가장 낮고 자연·사색 지향(0.526, 상권 대비 1.72배)이 뚜렷한 정적 휴식 집단이다. "
        "대표 페르소나 강병주 씨(52세)처럼 번화가를 피해 한적한 숲길과 둘레길을 걸으며 머리를 식히는 산책을 선호한다."
    )
    add_dash_item(
        doc,
        "편하게 마실가기 (Cluster 1, 313,732명 · 31.4%): ",
        "배우자·자녀 동거 가구 비중이 86.2%에 이르며 가족 보행 안전 선호(0.647)와 자연 친화성(0.575)이 가장 높은 생활권 안심 산책 집단이다. "
        "대표 페르소나 김정태 씨(47세)처럼 차가 다니지 않고 경사가 완만한 근린공원 산책로를 가족과 함께 걷는 여가를 즐긴다."
    )
    add_dash_item(
        doc,
        "문화생활도 중요해 (Cluster 2, 345,576명 · 34.6%): ",
        "도심 상권·문화 선호(0.342)가 전 군집 중 가장 높고 대중교통 접근성(0.425)을 중시하는 도심 문화·여가 탐방 집단이다. "
        "대표 페르소나 박예슬 씨(28세)처럼 지하철역 인근 골목에서 전시·팝업스토어·카페를 두루 들르며 걷는 외출을 선호한다."
    )

    add_editorial_image(
        doc,
        os.path.join(assets_dir, "fig4_persona_clusters_profile.png"),
        "그림 4.",
        "힐링(자연·사색 0.526), 마실(안전·가족 0.647), 문화(상권 0.342·교통 0.425)의 3대 보행 지향점이 뚜렷하게 분리된다.",
        width_in=5.15,
        tight_after=True
    )
    add_model_note(doc, "※ 군집 모형: 핵심 8개 변수 기반 4차원 보행 선호 벡터 K-평균 군집화 (군집 2→3 구간 오차제곱합 최대 감소폭 143,555 기록, 군집 3개 평균 실루엣 계수 0.2701, 세 군집 점유율 합 34.1%+31.4%+34.6%=100.1%는 소수점 첫째 자리 반올림 기준)")

    add_subsection_header(doc, "2. 집단 계층화 분석(Group AHP)과 보행안전 하한선(Safety Floor)")
    add_body_p(
        doc,
        "중심극한정리에 따라 군집별 40명씩 총 120명의 전형 페르소나를 무작위 층화추출해 단일 표본 편향을 줄였다. "
        "기하평균 집단 계층화 분석(RGMM Group AHP)으로 쌍대비교 행렬을 산출한 결과 전 군집 모두 일관성 비율 기준(CR < 0.10)을 통과해 논리적 정합성을 확보했다."
    )
    add_body_p(
        doc,
        "취향을 아직 고르지 않은 초기 진입 사용자에게는 임의의 25% 균등 배분 대신 실제 100만 인구 구성비를 가중평균한 "
        "국민 표준 밸런스(33.1% : 30.6% : 12.8% : 23.5%)를 기본값으로 제공한다. "
        "어떤 산책 무드나 향후 온라인 가중치 자동 보정 과정에서도 차도 혼용 위험 골목이 무분별하게 상위 노출되지 않도록 "
        "안심 도보환경 최소 가중치 10%를 강제하는 보행안전 하한선(Safety Floor ≥ 10%)을 산출 엔진에 내장했다."
    )

    add_editorial_image(
        doc,
        os.path.join(assets_dir, "fig5_group_ahp_weights.png"),
        "그림 5.",
        "국민 표준 균형 배분 대비 힐링은 쾌적밀도(52.5%), 마실은 도보환경(56.7%), 문화는 대중교통(41.2%)·로컬콘텐츠(26.3%)에 집중된다.",
        width_in=5.10
    )

    add_swiss_table(
        doc,
        table_title="표 4. 4종 산책 프리셋별 가중치 및 일관성 검증",
        headers=["프리셋 명칭", "안심 도보환경", "쾌적 인구밀도", "로컬 콘텐츠", "초역세권 교통", "일관성 비율"],
        rows_data=[
            ("전체 추천 (국민 표준)", "33.1%", "30.6%", "12.8%", "23.5%", "인구비 가중 통합"),
            ("조용히 힐링하기", "25.0%", "52.5% (최고)", "6.5%", "16.0%", "0.0342 (적합)"),
            ("편하게 마실가기", "56.7% (최고)", "26.3%", "4.6%", "12.4%", "0.0802 (적합)"),
            ("문화생활도 중요해", "19.7%", "12.8%", "26.3%", "41.2% (최고)", "0.0050 (적합)")
        ],
        col_widths=[1.42, 0.98, 1.03, 0.94, 1.02, 1.08],
        center_cols=[1, 2, 3, 4, 5]
    )
    add_model_note(
        doc,
        "※ 가중치 모형: 120명 층화표본 기하평균 쌍대비교 행렬 산출  |  국민 표준 가중치 = 힐링 가중치×0.341 + 마실 가중치×0.314 + 문화 가중치×0.346 (초역세권 교통 산출값 23.57%는 합계 100.0% 맞춤을 위해 23.5%로 조정, 전 군집 CR < 0.10 통과, 안심 도보환경 하한선 10% 적용)",
        space_before=8
    )

    add_subsection_header(doc, "3. 전국 295개 거리 5단계 등급화 — 평점 인플레이션 방어와 물리 변별력 실증")
    add_body_p(
        doc,
        "지수 1.7 비선형 스트레칭으로 상위권 평점 인플레이션을 해소하고, 향후 실시간 혼잡도와 현장 리뷰 가산 여지를 남기기 위해 정적 상한을 95점으로 설정했다. "
        "전국 295개 가로망을 100점 만점으로 환산한 결과 평균 70.3점, 표준편차 11.2점의 고른 분포와 5단계 등급 피라미드를 구축했다."
    )
    add_body_p(
        doc,
        "최상위 S등급은 전국 6.4%(19개소)에만 부여해 명소 추천의 희소성을 지켰으며 일상 산책길에 해당하는 B·C등급이 전체의 61.7%로 탄탄한 허리층을 이룬다. "
        "상점 밀도가 높은 익선동 한옥골목(100m당 8.2개소·연장 255.5m)은 좁은 보도폭 2.8m에 따른 보행 간격 4.6m 감점으로 52점(D등급)에 머무는 데 비해, "
        "보행 간격 5.0m인 광화문광장은 8.5m 광폭 보도와 개방감 덕분에 74점(B등급)을 기록해 물리 보행 변별력을 실증했다."
    )

    add_editorial_image(
        doc,
        os.path.join(assets_dir, "fig6_score_tier_distribution.png"),
        "그림 6.",
        "비선형 보정으로 평균 70.3점의 고른 분포를 달성했으며 B(29.8%)·C(31.9%) 중심의 안정적인 5단계 피라미드를 형성한다.",
        width_in=4.85
    )

    add_swiss_table(
        doc,
        table_title="표 5. 전국 295개 거리 5단계 등급 분포 및 대표 사례",
        headers=["등급", "점수 구간", "가로망 수", "점유율", "대표 가로망 실측 사례 (국민 표준 밸런스 기준)"],
        rows_data=[
            ("S등급", "90~95점", "19개소", "6.4%", "송도 센트럴파크(95), 광주 ACC 하늘마당길(95), 경주 대릉원 돌담길(95)"),
            ("A등급", "80~89점", "43개소", "14.6%", "올림픽공원 나홀로나무길(84), 용산공원 산책로(83), 남산 둘레길 소나무숲(83)"),
            ("B등급", "70~79점", "88개소", "29.8%", "서울숲 바람의언덕(78), 광화문광장(74), 연남동 경의선 숲길(73), 덕수궁 돌담길(72)"),
            ("C등급", "60~69점", "94개소", "31.9%", "한남동 카페거리(63), 대학로 마로니에(61), 성수동 연무장길(61, 간격 4.8m 북적북적)"),
            ("D등급", "60점 미만", "51개소", "17.3%", "삼청동 문화거리(58), 부산 전포 카페거리(57, 간격 4.7m), 익선동 한옥골목(52)")
        ],
        col_widths=[0.74, 0.88, 0.82, 0.73, 3.30],
        center_cols=[0, 1, 2, 3],
        title_space_before=12
    )
    add_model_note(
        doc,
        "※ 환산 모형: 최종 보행 점수(100점 만점) = 40 + 55 × [(4대 지표 가중합 − 최소 기준 0.820) ÷ (최대 기준 0.985 − 0.820)]¹·⁷",
        space_before=8
    )

    add_subsection_header(doc, "4. 무드 전환 다이내믹 스윙과 성수동 +27점 실증")
    add_body_p(
        doc,
        "WalkList의 핵심 가치는 고정 순위표가 아닌, 무드 칩 선택에 따라 점수와 순위가 즉각 재편되는 다이내믹 스윙(Dynamic Swing)에 있다."
    )
    add_body_p(
        doc,
        "인파가 붐비는 성수동 연무장길(평균 간격 4.8m)은 조용히 힐링하기에서는 49점(D등급)으로 밀려나지만 "
        "문화생활도 중요해를 선택하면 초역세권 입지와 팝업 콘텐츠 강점이 반영되어 76점(B등급)으로 +27점 반등한다. "
        "반대로 상업 시설이 적은 남산 둘레길 소나무숲은 문화 무드에서는 69점(C등급)이지만 힐링(90점) 서울 유일 S등급이자 마실(94점) 서울 1위로, 두 무드 동시 S등급을 달성한 서울 유일 거리로 올라선다."
    )

    add_editorial_image(
        doc,
        os.path.join(assets_dir, "fig7_preset_rank_shift_case.png"),
        "그림 7.",
        "무드 전환 시 성수동이 49점(D)→76점(B)으로 +27점 반등하며 남산 둘레길은 힐링 유일·마실 1위로 두 무드 동시 서울 유일 S등급을 기록한다.",
        width_in=4.92,
        space_before=14
    )

    add_swiss_table(
        doc,
        table_title="표 6. 주요 거리 보행 무드 전환별 점수 및 등급 변화",
        headers=["대표 거리명", "전체 추천", "조용히 힐링", "편하게 마실", "문화생활 중요", "무드 전환에 따른 큐레이션 변화"],
        rows_data=[
            ("성수동 연무장길", "61점 (C)", "49점 (D)", "61점 (C)", "76점 (B)", "과밀 감점으로 힐링에선 제외되나 문화 탐색 시 +27점 반등해 상위 진입"),
            ("남산 둘레길 숲길", "83점 (A)", "90점 (S)", "94점 (S)", "69점 (C)", "상점은 적으나 보차 분리 숲길 강점으로 힐링 유일·마실 1위, 두 무드 동시 서울 유일 S등급"),
            ("연남동 경의선 숲길", "73점 (B)", "62점 (C)", "80점 (A)", "79점 (B)", "주말 인파로 힐링 점수는 낮지만 평탄한 선형 녹지 덕분에 마실 A등급"),
            ("덕수궁 돌담길", "72점 (B)", "62점 (C)", "80점 (A)", "76점 (B)", "평지 광폭 보도와 고궁·미술관 밀집 특성으로 가족 마실·문화 동반 강세"),
            ("송도 센트럴파크", "95점 (S)", "95점 (S)", "95점 (S)", "88점 (A)", "광폭 보도(6.5m)·차량 차단·골든존(7.5m)을 고루 갖춰 3개 무드 연속 S등급")
        ],
        col_widths=[1.17, 0.78, 0.78, 0.78, 0.82, 2.14],
        center_cols=[1, 2, 3, 4],
        title_space_before=16
    )

    # 03 ↔ 04 수평 구분선 및 여유 여백
    add_chapter_divider(doc)

    # =======================================================================
    # 04  뷰포트 압축 탐색 화면과 4단계 완결형 유저 퍼널
    # =======================================================================
    add_chapter_header(
        doc, 4,
        "뷰포트 압축 탐색 화면과 4단계 완결형 유저 퍼널",
        "기존 길찾기 동선을 침범하지 않는 On/Off 탐색 레이어와 12개 시·도 분할 지연 로딩으로 경량 진입 구조를 설계했다. "
        "현재 지도 화면의 상위 5개 거리만 압축 추천하고 아코디언 상세 리포트에서 도보 길찾기와 현장 공감까지 4단계 여정을 끊김 없이 완결한다."
    )

    add_subsection_header(doc, "1. 경량 진입 레이어·시·도 분할 로딩과 뷰포트 TOP 5 압축", is_first=True)
    add_body_p(
        doc,
        "하단 메인 탭을 신설해 기존 길찾기 동선을 침범하지 않고, 네이버 지도 V5 홈 상단 빠른 탐색 칩(걷기 좋은 동네)과 주변 탭 내부의 On/Off 탐색 레이어로 경량 내장한다. "
        "레이어 활성화 시 전국 데이터를 한꺼번에 받지 않고 12개 시·도 분할(Sharding) 데이터 중 현재 권역 파일(평균 87KB, 43~176KB)만 지연 로딩해 "
        "기존 지도 초기 렌더링 속도 저하를 원천 차단했다."
    )
    add_body_p(
        doc,
        "지도 위에 수십 개 경로가 겹치는 피로를 줄이려 현재 화면(Viewport) 반경 내 상위 TOP 5 거리만 압축 노출하고, "
        "복잡한 가중치 슬라이더 대신 상단 원클릭 무드 칩과 5종 공간 테마 필터(수변·자연·문화·로컬·역사)를 배치했다. "
        "조건 부합 거리가 0건이면 탐색 반경 확장 안내(Empty State)를 띄우고, 타 시·도로 멀리 이동할 때만 권역 재탐색 버튼을 노출하며, "
        "내 위치(GPS) 버튼은 기존 사용자의 우측 엄지 동선으로 일원화했다."
    )

    add_swiss_table(
        doc,
        table_title="표 7. 주요 화면 구성 요소 및 UX 설계 의도",
        headers=["화면 구성 요소", "배치 영역", "핵심 인터랙션 및 시각 설계", "UX 설계 의도"],
        rows_data=[
            ("보행 무드 칩 바", "지도 상단 플로팅 영역", "오늘의 산책 무드 라벨과 4종 프리셋 칩 원클릭 전환", "복잡한 설정 없이 1초 만에 산책 목적 전환"),
            ("권역 재탐색 버튼", "지도 상단 중앙 (조건부)", "타 시·도로 지도를 멀리 이동했을 때만 재탐색 버튼 노출", "평시 화면 간섭을 줄이고 원거리 탐색 지원"),
            ("지도 표준 컨트롤", "지도 우측 컨트롤 컬럼", "확대·축소·나침반 하단에 내 위치(GPS) 버튼 일원화 배치", "네이버 지도 기존 사용자의 우측 엄지 습관 계승"),
            ("가로망 폴리곤·아이콘", "지도 본문 오버레이", "등급별 컬러 완충 폴리곤(반경 120~150m) 및 권역 평균 편차 기반 대표 무드 아이콘 표시", "선형 경로 겹침 없이 보행 권역 범위와 성격 전달"),
            ("무드 브리핑·가이드", "좌측 플로팅 독 상·하단", "TOP 5 압축 카드·공간 테마 필터·활성 가중치 요약·산출식 모달 및 결과 0건 안내", "탐색 흐름을 끊지 않으면서 점수 신뢰 근거 공개")
        ],
        col_widths=[1.22, 1.24, 2.35, 1.66],
        center_cols=[0],
        title_space_before=20
    )

    add_subsection_header(doc, "2. 설명 가능한 상세 리포트와 도보 길찾기 완결형 4단계 퍼널", top_space_override=30)
    add_body_p(
        doc,
        "거리 카드를 열면 4대 지표 분할 게이지, 물리 보행 스펙 칩(보도폭·경사도·역 도보시간·차량통제 등급), 100m당 스팟 밀도를 투명 공개해 "
        "추천 근거를 납득시키는 설명 가능한 UI(Explainable UI)를 구현했다. "
        "특정 카드를 펼쳐 상세 리포트를 읽더라도 아래 추천 목록이 유지되어 자유로운 연속 비교가 가능하다."
    )
    add_body_p(
        doc,
        "폴리곤(면) 단위 특성상 단일 목적지 핀이 없으므로, 네이버 지도 길찾기 실행 시 내 위치(GPS)에서 해당 가로망의 최단 초역세권 진입 시점"
        "(또는 대표 중심 랜드마크 좌표)으로 도보 내비게이션 심링크를 즉시 연결한다. "
        "현장 방문 뒤에는 산책 바이브 공감 원클릭 피드백으로 지수와 체감의 일치도를 축적한다."
    )

    add_swiss_table(
        doc,
        table_title="표 8. 4단계 완결형 탐색·이동 퍼널 명세",
        headers=["단계", "퍼널 명칭", "사용자 핵심 행동", "화면 응답 및 연결 가치"],
        rows_data=[
            ("1단계", "산책 무드 선택", "상단 4종 무드 칩 중 당일 산책 목적 선택", "295개 가로망 점수·등급 즉시 재계산 및 폴리곤 갱신"),
            ("2단계", "뷰포트 TOP 5 비교", "현재 지도 화면 내 상위 5개 거리 카드·폴리곤 비교", "등급 배지(S~D)와 4대 보행 바이브 직관 대조"),
            ("3단계", "물리 스펙·스팟 확인", "관심 거리 카드를 열어 아코디언 상세 리포트 열람", "보도폭·경사·역도보 스펙과 동선 내 스팟·축제 확인"),
            ("4단계", "길찾기 전환·현장 공감", "네이버 지도 길찾기 실행 및 산책 바이브 공감 참여", "도보 내비게이션 즉시 연동 및 현장 체감 피드백 축적")
        ],
        col_widths=[0.75, 1.32, 2.10, 2.30],
        center_cols=[0],
        title_space_before=20
    )

    # 04 ↔ 05 수평 구분선 및 여유 여백
    add_chapter_divider(doc)

    # =======================================================================
    # 05  행동 로그 택소노미와 3단계 서비스 출시 로드맵
    # =======================================================================
    add_chapter_header(
        doc, 5,
        "행동 로그 택소노미와 3단계 서비스 출시 로드맵",
        "실제 작동하는 웹 프로토타입 코드와 100% 일치하는 6대 행동 이벤트 로깅 체계를 구축해 3대 제품 가설과 퍼널 전환을 정량 추적한다. "
        "수도권 베타 검증부터 전국 권역 확장, 생태계 비즈니스 결합까지 3단계로 안전하게 출시한다."
    )

    add_subsection_header(doc, "1. 3대 가설과 매핑된 6대 GA4 이벤트 택소노미 (app.js 동기화)", is_first=True)
    add_body_p(
        doc,
        "실제 구현한 WalkList 웹 프로토타입(app.js)과 동일한 명칭·파라미터 구조의 6대 GA4 이벤트를 설계해 01장 3대 제품 가설을 검증하고 "
        "06장 온라인 베이지안 보정의 입력 신호로 직결한다. "
        "온라인 탐색 행동이 실제 도보 길찾기 실행(walk_navigate_click)과 현장 체감 공감(walk_vibe_feedback)으로 이어지는 구간별 전환율과 이탈 지점을 일관되게 추적한다."
    )
    add_body_p(
        doc,
        "웹 프로토타입에서는 카드 클릭 시 아코디언이 즉시 전개되어 walk_card_click과 walk_detail_expand가 동시 발화하나, "
        "상용 앱 출시(Phase 1)에서는 지도 폴리곤·카드 탐색과 상세 시트 전개를 분리 계측해 2→3단계 전환율을 독립 추적한다."
    )

    add_swiss_table(
        doc,
        table_title="표 9. 6대 핵심 GA4 이벤트 택소노미 (app.js 동기화)",
        headers=["단계", "이벤트명 (코드 동기화)", "발생 조건", "주요 수집 파라미터", "가설 검증 및 데이터 활용 목적"],
        rows_data=[
            ("1단계", "preset_click", "상단 4종 보행 무드 칩 선택", "preset_id, preset_label, weights_env~tra", "[가설 2] 시간대·권역별 선호 무드 수요 및 전환 분모 집계"),
            ("2단계", "walk_card_view", "뷰포트 TOP 5 추천 리스트 노출", "region, mood_id, top_count", "[가설 1] 뷰포트 거리 노출 대비 클릭률(CTR) 분모 집계"),
            ("2단계", "walk_card_click", "추천 리스트 내 특정 거리 선택", "street_id, score_100, vibe_tag", "[가설 1] 등급·보행 바이브별 초기 탐색 관심도 검증"),
            ("3단계", "walk_detail_expand", "거리 카드 상세 아코디언 전개", "street_id, score_100, vibe_tag", "[가설 1·3] 물리 스펙 및 동선 내 로컬 스팟 열람률 분석"),
            ("4단계", "walk_navigate_click", "네이버 지도 길찾기 버튼 클릭", "street_id, street_name, mood_id, region", "[가설 2·3] 맞춤 탐색의 실제 도보 이동 전환 및 보정 신호"),
            ("4단계", "walk_vibe_feedback", "산책 바이브 공감 버튼 클릭", "street_id, street_name, liked, mood_id", "[지수-체감 일치도] 공공데이터 지수 검증 및 베이지안 보정 입력")
        ],
        col_widths=[0.64, 1.32, 1.30, 1.50, 1.71],
        center_cols=[0, 1]
    )

    add_subsection_header(doc, "2. 3단계 서비스 출시 로드맵 (수도권 → 전국 → 생태계)", top_space_override=40)
    add_body_p(
        doc,
        "기존 길찾기 성능을 해치지 않으면서 데이터 정합성을 단계별로 검증할 수 있도록 "
        "수도권 클로즈드 베타(Phase 1) → 전국 권역 및 실시간 신호 확장(Phase 2) → 네이버 생태계 수익화 결합(Phase 3) 순으로 출시한다."
    )

    add_swiss_table(
        doc,
        table_title="표 10. 3단계 서비스 출시 로드맵 (수도권 → 전국 → 생태계)",
        headers=["추진 단계", "적용 범위", "핵심 구현 및 고도화 과제", "단계별 완료 검증 기준"],
        rows_data=[
            ("Phase 1\nMVP 베타 검증", "서울·수도권\n주요 산책 가로망", "8종 공공데이터 기반 4대 보행 지수 및 4종 무드 프리셋 오픈\n뷰포트 연동 TOP 5 추천 및 도보 길찾기 원클릭 전환 검증", "12개 시·도 분할 지연 로딩 기반 기존 지도 초기 렌더링 속도 저하 없음 확인 및 무드 전환→길찾기 퍼널 로그 정합성 확보"),
            ("Phase 2\n전국 권역 확장", "전국 12개 시·도\n295개+ 가로망", "전국 핵심 로컬 산책권역 확대 및 시·도 이동 시 조건부 재탐색 안착\n실시간 장소 혼잡도 및 계절·기상 보정 신호 결합", "권역 간 등급 분포 균형 검증 및 정적 공공데이터의 갱신 시차 보완 파이프라인 가동"),
            ("Phase 3\n생태계 결합", "스마트플레이스\n페이·클립·클로바", "과밀 보호 캡 기반 2단계 맞춤 광고 상품 및 예약·픽업 연동\n클립 숏폼 상단 자동 재생 및 클로바 공간 활력 자산화", "광고 매장 노출 시 사용자 이탈 상승 없음 확인 및 로컬 가맹점 방문·결제 전환 검증")
        ],
        col_widths=[1.02, 1.08, 2.30, 2.07],
        center_cols=[0, 1]
    )

    # 05 ↔ 06 수평 구분선 및 여유 여백
    add_chapter_divider(doc)

    # =======================================================================
    # 06  한계점 및 네이버 생태계 결합 발전 방향
    # =======================================================================
    add_chapter_header(
        doc, 6,
        "한계점 및 네이버 생태계 결합 발전 방향",
        "합성 페르소나 시뮬레이션 가중치의 한계를 실사용자 행동 로그 기반 베이지안 보정으로 보완한다. "
        "보행 지수와 연동된 맞춤 광고, 클립 숏폼, 클로바 공간 데이터, 6단계 락인 루프와 런칭 프로모션을 결합해 지속 가능한 네이버 로컬 생태계를 완성한다."
    )

    add_subsection_header(doc, "1. 합성 페르소나 한계와 온라인 베이지안 가중치 보정", is_first=True)
    add_body_p(
        doc,
        "본 제안서가 도출한 무드별 가중치는 실제 사람을 직접 설문한 결과가 아니라, 통계청 인구 분포를 재현한 NVIDIA 100만 페르소나 데이터에서 추출한 "
        "4차원 보행 선호 벡터를 Saaty 1~9 척도로 수학적 매핑해 산출한 기하평균 집단 쌍대비교(RGMM Group AHP) 결과다. "
        "K-평균 군집화 과정에서 이진 성별 더미 변수(sex_male)의 분산 기여로 힐링·문화 군집이 성별 축과 강하게 맞물리는 통계적 한계가 있어, "
        "실제 네이버 지도 사용자의 현장 클릭·체류·길찾기 전환 행동과는 미세한 편차가 발생할 수 있다."
    )
    add_body_p(
        doc,
        "출시 직후에는 실사용자 A/B 테스트 행동 로그(preset_click 대비 walk_navigate_click 및 walk_vibe_feedback 전환율)를 추적해 "
        "초기 가중치 오차를 점진적으로 교정하는 온라인 베이지안 업데이트 파이프라인을 가동한다."
    )
    add_body_p(
        doc,
        "보도폭·경사도 같은 고정 인프라 위에 실시간 장소 혼잡도와 최신 방문 리뷰 신호를 덧입혀 계절·기상 변화와 일시적 인파 쏠림까지 반영해 나갈 계획이다."
    )

    add_subsection_header(doc, "2. 보행 지수와 연동된 네이버 생태계 3대 연계 모델", top_space_override=40)
    add_body_p(
        doc,
        "거리 탐색 레이어는 단독 기능에 머물지 않고 보행 지수와 연동된 2단계 맞춤 광고 상품, 네이버 클립(Clip) 숏폼 상단 재생, "
        "클로바(CLOVA) AI 공간 활력 데이터 자산화와 맞물려 사용자·소상공인·플랫폼이 함께 성장하는 생태계로 확장된다."
    )
    add_dash_item(
        doc,
        "전략 1 — 과밀 보호 캡 기반 2단계 맞춤 광고 상품: ",
        "1단계로 사용자가 고른 산책 무드(힐링·마실·문화)와 어울리는 동선 내 제휴 매장을 상세 리포트 상단에 자연스럽게 매칭한다. "
        "2단계로 지도 폴리곤 위에 제휴 매장의 상호와 아이콘이 돋보이는 하이라이트 핀을 노출해 현장 유입을 돕는다. "
        "단, 보행 간격이 5.0m 미만인 과밀 구간(북적북적)에서는 우선 노출을 자동 차단하고 화면당 스폰서 매장을 최대 1곳으로 제한하는 과밀 보호 캡을 두어 보행 쾌적성과 추천 신뢰도를 지킨다."
    )
    add_dash_item(
        doc,
        "전략 2 — 네이버 클립(Clip) 5초 분위기 파악 상단 자동 재생: ",
        "사용자가 특정 거리를 선택하면 상세 시트 상단에서 해당 거리의 최신 클립 숏폼이 무음으로 자동 재생된다. "
        "텍스트나 사진을 일일이 넘기지 않아도 5초 만에 골목의 현재 인파 흐름과 계절감을 직관적으로 체감할 수 있으며 로컬 크리에이터가 제작한 산책 영상의 노출 접점도 넓어진다."
    )
    add_dash_item(
        doc,
        "전략 3 — 클로바(CLOVA) AI 공간 활력 프로파일 자산화: ",
        "개별 식당의 맛·친절도에 치중된 영수증 리뷰의 한계를 넘어, 거리 권역 내 네이버페이 결제 추이(시간대별 결제 비중, 객단가, 재방문 주기)와 방문자 클립·사진 메타데이터를 "
        "클로바 멀티모달 AI로 통합 분석한다. 구축된 거리 단위 공간 활력 프로파일은 스마트플레이스 광고주의 상권 분석 도구는 물론 지자체 보행 환경 개선을 지원하는 B2B·B2G 데이터 자산으로 쓰인다."
    )

    add_swiss_table(
        doc,
        table_title="표 11. 3대 보행 세그먼트 네이버 생태계 연계 시나리오",
        headers=["보행 세그먼트", "대표 페르소나", "검색·쇼핑 의도 연계", "2단계 맞춤 광고 상품", "클립·페이·공간 자산화"],
        rows_data=[
            ("조용히 힐링하기\n(쾌적밀도 52.5%)", "강병주 (52세 남)\n숲길·둘레길 사색", "둘레길·트레킹화 검색·쇼핑 이력 보유 시 주말 힐링 산책 코스 제안", "산책로 주변 독립서점·전통 찻집 우선 매칭 및 하이라이트 핀 표시", "고즈넉한 숲길 클립 상단 재생 및 로컬 매장 페이 결제 적립"),
            ("편하게 마실가기\n(안심도보 56.7%)", "김정태 (47세 남)\n근린공원 가족 마실", "유모차 산책·아이와 가볼만한곳 검색 연동 완만한 평지 큐레이션", "동선 내 유모차 출입 가능 브런치·베이커리 매칭 및 안심 핀 배지", "평지 공원길 클립 재생 + 스마트오더 픽업 및 가족 소비 프로파일화"),
            ("문화생활도 중요해\n(교통 41.2%·콘텐츠 26.3%)", "박예슬 (28세 여)\n트렌드 골목 탐방", "성수동 전시·주말 팝업 검색 시 초역세권 문화 거리 즉시 매칭", "골목 내 인디 쇼룸·감성 카페의 네이버 예약·웨이팅 연계 핀 노출", "현장 분위기 클립 상단 재생 + 페이 현장 결제 시 콘텐츠 리워드 연계")
        ],
        col_widths=[1.12, 1.00, 1.35, 1.50, 1.50],
        center_cols=[0, 1]
    )

    add_subsection_header(doc, "3. 6단계 완결형 플랫폼 락인 루프와 2대 런칭 프로모션")
    add_body_p(
        doc,
        "거리 탐색 기능이 단발성 캠페인에 그치지 않고 지속적인 성장 동력을 얻으려면 외부 유입부터 현장 결제와 신규 콘텐츠 재생산까지 닫힌 고리로 순환하는 "
        "6단계 완결형 플랫폼 락인(Lock-in) 퍼널과 초기 데이터를 빠르게 채우는 콜드 스타트(Cold Start) 프로모션이 맞물려야 한다."
    )

    add_swiss_table(
        doc,
        table_title="표 12. 6단계 완결형 플랫폼 락인(Lock-in) 퍼널",
        headers=["순환 단계", "생태계 접점", "사용자 행동 및 플랫폼 연결 흐름", "플랫폼 선순환 효과"],
        rows_data=[
            ("1단계 · 유입", "통합검색 · 블로그 · 클립", "주말 산책하기 좋은 동네 등 여가 키워드 및 숏폼 탐색", "여가 의사결정 초기 탐색 접점 확보"),
            ("2단계 · 거리 탐색", "네이버 지도 WalkList", "산책 무드별 S~D 등급과 보행 바이브를 비교해 목적 거리 확정", "지도 앱 내 비목적성 탐색 체류시간 확장"),
            ("3단계 · 현장 보행", "도보 길찾기 · 플레이스", "도보 내비게이션을 따라 산책하며 동선 내 맞춤 제휴 매장 방문", "온라인 탐색의 오프라인 실방문 전환"),
            ("4단계 · 현장 결제", "네이버페이 · 스마트오더", "제휴 카페·소품샵에서 네이버페이 QR 결제·픽업 이용 및 적립", "골목 상권 매출 기여 및 결제 생태계 락인"),
            ("5단계 · 체감 기록", "클립 숏폼 · 영수증 리뷰", "결제 직후 알림으로 현장 산책 클립 및 영수증 리뷰 등록", "거리별 최신 분위기·혼잡도 현장 데이터 축적"),
            ("6단계 · 재유입 확산", "클로바 AI · 통합검색 피드", "축적된 클립·리뷰가 지수를 정교화하고 검색 피드에 재노출", "추가 광고비 없이 신규 탐색자를 부르는 자생 루프")
        ],
        col_widths=[1.05, 1.32, 2.30, 1.80],
        center_cols=[0]
    )

    add_body_p(
        doc,
        "출시 초기 전국 295개 거리의 현장 영상과 결제 데이터를 빠르게 모으려면 초기 마중물이 필요하다. "
        "네이버의 리워드 자산을 활용한 두 가지 참여형 챌린지를 함께 연다.",
        space_before=14
    )
    add_dash_item(
        doc,
        "프로모션 1 — 오늘클립 챌린지 (걷기 좋은 동네 편): ",
        "전국 295개 추천 산책 거리에서 촬영한 숏폼 영상을 #걷기좋은동네, #거리이름 해시태그 및 방문 매장 위치 태그와 함께 클립에 업로드하면 네이버페이 포인트를 지급한다. "
        "런칭 초기 거리 상세 시트 상단의 5초 분위기 파악 숏폼 콘텐츠를 빠르게 채우는 마중물 역할을 한다."
    )
    add_dash_item(
        doc,
        "프로모션 2 — 동네 산책 영수증 챌린지: ",
        "추천 산책 거리 내 제휴 가맹점을 이용하고 네이버페이 결제 영수증으로 인증 리뷰를 남기면 결제 금액 추가 적립과 우리 동네 산책러 디지털 배지를 부여한다. "
        "오프라인 매장 방문과 페이 결제를 직접 견인하는 동시에, 클로바 공간 활력 프로파일 구축에 필요한 거리 단위 결제 데이터를 조기에 확보할 수 있다."
    )

    # 06 ↔ 07 수평 구분선 및 여유 여백
    add_chapter_divider(doc, space_before=36, space_after=28)

    # =======================================================================
    # 07  프로젝트 리뷰 및 결언
    # =======================================================================
    add_chapter_header(
        doc, 7,
        "프로젝트 리뷰 및 결언",
        "문제 정의부터 공공 빅데이터·100만 페르소나 실증, 작동하는 웹 프로토타입 구현, 네이버 생태계 비즈니스 모델까지 "
        "단일 논리로 완주한 엔드투엔드 기획 여정을 되짚고 미래 비전을 제언한다."
    )

    add_subsection_header(doc, "1. 엔드투엔드 기획 및 실증 성과 요약", is_first=True)
    add_body_p(
        doc,
        "본 프로젝트는 플랫폼 병목 진단부터 도시공학 기반 수식 설계, 대규모 데이터 실증, 작동 프로토타입 구현, 생태계 수익화 설계까지 "
        "끊김 없는 인과 사슬로 검증한 엔드투엔드(End-to-End) 프로덕트 기획이다. "
        "어떤 거리가 걷기 좋은가라는 주관적 질문을 8종 공공 빅데이터와 6~12m 비대칭 골든존 모델로 정량화하고, "
        "사람마다 걷고 싶은 이유가 다르다는 현실을 100만 페르소나 군집화와 집단 계층화 분석 가중치로 풀어냈다."
    )
    add_body_p(
        doc,
        "문서 속 수식이 실제 화면에서 어떻게 작동하는지도 직접 검증했다. "
        "전국 12개 권역 295개 거리의 시·도 분할 지연 로딩(평균 87KB), 실측 산출 엔진, 6대 GA4 이벤트 로깅을 100% 동기화한 웹 프로토타입을 구현해 서비스 실행력을 입증했다."
    )

    add_swiss_table(
        doc,
        table_title="표 13. 엔드투엔드 기획 및 실증 핵심 성과 요약",
        headers=["검증 축", "핵심 기획 과제", "실증 방법 및 주요 산출물"],
        rows_data=[
            ("문제 정의", "3,000만 MAU 대비 11분 체류 병목 원인 규명", "개별 점(Pin) 한계를 넘어선 반경 120~150m 완충 폴리곤(300~800m 생활권 가로망) 탐색 단위 정립"),
            ("정량 지수화", "도로 길이·보도폭 왜곡 제거 및 과밀 피로 반영", "8종 공공데이터 결합, 100m당 상점 선밀도 정규화, 보도폭 결합 보행 간격 변환식 및 6~12m 골든존 모델 구축"),
            ("개인화 검증", "기획자 직관을 배제한 객관적 가중치 도출", "한국인 100만 페르소나 3대 군집화, 120인 집단 AHP, 보행안전 하한선(10%) 및 295개 거리 5단계 등급화"),
            ("프로덕트 구현", "탐색 피로 최소화 및 길찾기 전환 검증", "12개 시·도 분할 지연 로딩(평균 87KB), 뷰포트 TOP 5 압축 UI, 4단계 퍼널·GA4 로그 동기화 웹 프로토타입"),
            ("생태계 확장", "보행 쾌적성을 지키는 지속 가능 수익화", "5.0m 미만 과밀 보호 캡 맞춤 광고, 클립 5초 자동 재생, 클로바 자산화 및 6단계 락인 루프")
        ],
        col_widths=[1.00, 1.98, 3.49],
        center_cols=[0],
        title_space_before=24
    )

    add_subsection_header(doc, "2. 일상의 걸음을 설계하는 로컬 라이프스타일 플랫폼")
    add_body_p(
        doc,
        "지도는 오랫동안 이미 정해진 목적지까지 가장 빠르게 이동하는 경로를 계산하는 도구였다. "
        "그러나 주말과 일상의 만족도는 목적지 핀 하나가 아니라 그곳에 닿기까지 걷는 보도의 폭, 차량 통제 안전감, "
        "어깨가 부딪히지 않는 인파의 여유가 어우러진 거리 위에서 결정된다."
    )
    add_body_p(
        doc,
        "걷기 좋은 동네(WalkList)는 공공 공간 데이터와 100만 페르소나 분석을 결합해 사진 몇 장으로는 알 수 없던 거리의 실제 보행 품질을 검증 가능한 지수로 번역했다. "
        "이 탐색 레이어가 스마트플레이스, 네이버페이, 클립과 맞물릴 때 소상공인은 골목 분위기에 맞는 손님을 만나고, "
        "네이버 지도는 목적지를 정한 뒤 켜는 도구를 넘어 오늘 어느 동네를 걸을지 가장 먼저 여는 로컬 라이프스타일 플랫폼으로 확장된다.",
        space_after=18
    )

    p_colophon = doc.add_paragraph()
    clean_paragraph_format(p_colophon, space_before=6, space_after=0)
    set_paragraph_borders(
        p_colophon,
        top={"val": "single", "sz": "4", "space": "8", "color": HEX_RULE_MID}
    )
    r_col = p_colophon.add_run(
        "본 제안서의 정량 분석 파이프라인, 가중치 산출 알고리즘 및 인터랙티브 웹 프로토타입 소스코드는 프로젝트 저장소(Projects/walklist)에서 통합 관리된다."
    )
    set_run_font(r_col, FONT_REGULAR, 8.1, bold=False, color=RGB_CHARCOAL_MUTED)

    doc.save(out_docx)
    print(f"[성공] 스위스 모던 에디토리얼 Word 기획제안서 v2 생성 완료: {out_docx}")


if __name__ == "__main__":
    build_walklist_v2_docx()
