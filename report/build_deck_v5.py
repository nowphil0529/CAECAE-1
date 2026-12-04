# -*- coding: utf-8 -*-
"""Deck v5: v4 content (10-step flow) in the style of the 2025 CAE Team 2 final deck
(big section title + black bar + navy/red rule, logos top right, navy diagonal section dividers, few words)."""
import copy, math, sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.dml import MSO_LINE
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION, XL_MARKER_STYLE
from pptx.oxml.ns import qn
from lxml import etree

OUT = sys.argv[1]
A = r"C:\Users\구의림\projects\CAECAE-1\report\deck_assets"
LOGO_NU, LOGO_ST = A + r"\logo_그림1.png", A + r"\logo_그림2.jpg"
IMG = r"C:\Users\구의림\projects\CAECAE-1\docs\실제모터_조사\자료"
FR = r"C:\Users\구의림\projects\cae-deck-build\video\frames"
VID = r"C:\Users\구의림\projects\CAECAE-1\report\CAE_문제정의_15s.mp4"
POSTER = r"C:\Users\구의림\projects\cae-deck-build\video\poster.png"

NAVY = RGBColor(0x00, 0x20, 0x60); RED = RGBColor(0xC0, 0x00, 0x00); BLUE = RGBColor(0x00, 0x70, 0xC0)
BLACK = RGBColor(0, 0, 0); GRAY = RGBColor(0x59, 0x59, 0x59); LGRAY = RGBColor(0xA6, 0xA6, 0xA6)
PALE = RGBColor(0xF2, 0xF2, 0xF2); WHITE = RGBColor(0xFF, 0xFF, 0xFF); SKY = RGBColor(0xDE, 0xEB, 0xF7)
FONT = "맑은 고딕"
W, H = 13.333, 7.5

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(W), Inches(H)
BLANK = prs.slide_layouts[6]


def T(sl, x, y, w, h, s, size=18, bold=True, color=BLACK, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    for i, ln in enumerate(s if isinstance(s, list) else [s]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        for t, o in (ln if isinstance(ln, list) else [(ln, {})]):
            r = p.add_run(); r.text = t; f = r.font
            f.name = FONT; f.size = Pt(o.get("size", size)); f.bold = o.get("bold", bold)
            f.color.rgb = o.get("color", color)
    return tb


def rect(sl, x, y, w, h, fill, shape=MSO_SHAPE.RECTANGLE, line=None, dash=False):
    s = sl.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None: s.fill.background()
    else: s.fill.solid(); s.fill.fore_color.rgb = fill
    if line is None: s.line.fill.background()
    else:
        s.line.color.rgb = line; s.line.width = Pt(1.25)
        if dash: s.line.dash_style = MSO_LINE.DASH
    s.shadow.inherit = False
    return s


def arrow(sl, x1, y1, x2, y2, color=BLACK, w=2.0):
    c = sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color; c.line.width = Pt(w)
    ln = c.line._get_or_add_ln(); te = etree.SubElement(ln, qn("a:tailEnd")); te.set("type", "triangle")
    return c


def logos(sl):
    sl.shapes.add_picture(LOGO_ST, Inches(W - 3.75), Inches(0.12), height=Inches(0.58))
    sl.shapes.add_picture(LOGO_NU, Inches(W - 1.55), Inches(0.2), height=Inches(0.42))


def notes(sl, s):
    if s: sl.notes_slide.notes_text_frame.text = s


def page(section, sub, note=""):
    sl = prs.slides.add_slide(BLANK)
    T(sl, 0.05, 0.0, 8.0, 0.8, section, size=32)
    rect(sl, 0, 0.78, 5.6, 0.12, BLACK)
    rect(sl, 5.6, 0.85, 6.0, 0.035, NAVY); rect(sl, 11.6, 0.85, W - 11.6, 0.035, RED)
    logos(sl)
    T(sl, 0.05, 0.95, 9.0, 0.5, sub, size=20)
    notes(sl, note)
    return sl


def divider(title, items, note=""):
    sl = prs.slides.add_slide(BLANK)
    logos(sl)
    rect(sl, 1.2, 4.35, W + 1.0, H - 4.35, NAVY, shape=MSO_SHAPE.PARALLELOGRAM).adjustments[0] = 0.55
    T(sl, 6.1, 3.25, 7.0, 1.0, title, size=36)
    if items: T(sl, 6.1, 4.65, 6.8, 1.6, ["- " + i for i in items], size=18, color=WHITE)
    notes(sl, note)
    return sl


def pending(sl, x, y, w, h, what):
    rect(sl, x, y, w, h, PALE, line=LGRAY, dash=True)
    T(sl, x, y, w, h, [[("[결과 대기]", {"color": RED, "size": 14})], [(what, {"size": 14, "bold": False, "color": GRAY})]],
      align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


def table(sl, x, y, w, rows, widths, size=14, hl=None):
    tb = sl.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(0.42 * len(rows))).table
    for j, wd in enumerate(widths): tb.columns[j].width = Inches(wd)
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            c = tb.cell(i, j); c.text = v or " "
            p = c.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER; r = p.runs[0]
            r.font.name = FONT; r.font.size = Pt(size); r.font.bold = (i == 0 or j == 0)
            r.font.color.rgb = RED if (hl and v in hl) else BLACK
            c.fill.solid(); c.fill.fore_color.rgb = PALE if i == 0 else WHITE
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            tcPr = c._tc.get_or_add_tcPr()
            for k, tag in enumerate(("a:lnL", "a:lnR", "a:lnT", "a:lnB")):
                ln = etree.Element(qn(tag), w="9525"); sf = etree.SubElement(ln, qn("a:solidFill"))
                etree.SubElement(sf, qn("a:srgbClr"), val="404040"); tcPr.insert(k, ln)
    tblPr = tb._tbl.tblPr; tblPr.set("firstRow", "0"); tblPr.set("bandRow", "0")
    return tb


def fin_ring(sl, cx, cy, r, Hf, n, t=0.04, color=NAVY, hi=None):
    for k in range(n):
        a = 2 * math.pi * k / n; rc = r + Hf / 2
        x, y = cx + rc * math.cos(a), cy + rc * math.sin(a)
        f = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x - Hf / 2), Inches(y - t / 2), Inches(Hf), Inches(t))
        f.rotation = math.degrees(a); f.fill.solid()
        f.fill.fore_color.rgb = RED if k == hi else (LGRAY if hi is not None else color)
        f.line.fill.background(); f.shadow.inherit = False
    c = rect(sl, cx - r, cy - r, 2 * r, 2 * r, WHITE, shape=MSO_SHAPE.OVAL, line=color); c.line.width = Pt(2.5)


# ================================================================ 1 cover
sl = prs.slides.add_slide(BLANK); logos(sl)
rect(sl, 0.9, 1.25, 7.6, 0.04, NAVY); rect(sl, 8.5, 1.25, 3.9, 0.04, RED)
T(sl, 0.5, 1.45, 12.3, 1.6, ["25 kgf 배달 드론 모터의", "방열핀 설계"], size=40, align=PP_ALIGN.CENTER)
rect(sl, 0.9, 3.2, 7.6, 0.04, NAVY); rect(sl, 8.5, 3.2, 3.9, 0.04, RED)
T(sl, 0.5, 3.6, 12.3, 0.5, "CAE Final Presentation", size=20, align=PP_ALIGN.CENTER)
T(sl, 0.5, 4.15, 12.3, 0.9, ["Team [ ]", [("Dept. of MSDE, Seoul National University of Science and Technology", {"bold": False, "size": 15})]],
  size=16, align=PP_ALIGN.CENTER)
T(sl, 0.5, 5.15, 12.3, 1.8, ["21101992 Koo, Uirim", "22101962 An, Sungbeen", "22101964 Yoon, Dongwook",
                             "22101971 Lee, Jaephil", "22101945 Koo, Bongyu"], size=14, bold=False, align=PP_ALIGN.CENTER)
notes(sl, "무거운 짐을 싣는 배달 드론 모터가 뜨거워지는 문제를, 핀 모양을 바꿔 가장 가볍게 푼 과정을 말씀드리겠습니다.")

# ================================================================ 2 contents
sl = prs.slides.add_slide(BLANK); logos(sl)
T(sl, 0.05, 0.0, 6.0, 0.8, "Contents", size=32)
rect(sl, 0, 0.78, 5.6, 0.12, BLACK); rect(sl, 5.6, 0.85, 6.0, 0.035, NAVY); rect(sl, 11.6, 0.85, W - 11.6, 0.035, RED)
rect(sl, 1.68, 1.3, 0.03, 5.6, BLACK)
for i, (a, b) in enumerate([("서론", "What if · 우리의 가정 · 설계 변수"), ("유한요소 모델", "경계 조건 · 해석 방법 · 메시"),
                            ("해석 결과", "열해석 · 만족 형상 · 모달 · 무게 · 최적 형상"), ("결론", "요약 · 한계")]):
    y = 1.6 + i * 1.35
    c = rect(sl, 1.3, y, 0.78, 0.78, WHITE, shape=MSO_SHAPE.OVAL, line=BLACK); c.line.width = Pt(2.5)
    T(sl, 1.3, y, 0.78, 0.78, str(i + 1), size=20, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    T(sl, 2.5, y + 0.02, 4.0, 0.5, a, size=22)
    T(sl, 2.5, y + 0.45, 8.0, 0.4, b, size=14, bold=False, color=GRAY)

# ================================================================ Introduction
divider("서론", ["What if – 우리의 가정", "실제 모터 NOVA 4", "무엇을 바꾸나"])

sl = page("서론", "What if – 배달 드론에 25 kgf를 실으면?",
          "15초 영상입니다. 25 kgf를 실으면 모터 한 대가 6.25 kgf를 들고, 열이 납니다. 핀을 키우면 식지만 길고 얇은 핀은 떱니다. (클릭하면 재생)")
Hv = 5.0; Wv = Hv * 16 / 9
sl.shapes.add_movie(VID, Inches((W - Wv) / 2), Inches(1.6), Inches(Wv), Inches(Hv), poster_frame_image=POSTER, mime_type="video/mp4")
T(sl, 0.5, 6.7, 12.3, 0.5, "짐 ↑  →  발열 ↑  →  핀을 키우면 식지만  →  길고 얇은 핀은 떤다", size=18, align=PP_ALIGN.CENTER)

sl = page("서론", "실제 모터 – Plettenberg NOVA 4",
          "실제 무인기 모터 NOVA 4입니다. 안쪽 축만 돌고 겉몸체는 안 돌아서 몸체 바깥에 핀을 달 수 있습니다. "
          "제조사가 공개한 열 시험은 30 A, 47.2 W까지입니다. 무거운 짐에서도 이 핀으로 충분한지는 모릅니다.")
sl.shapes.add_picture(IMG + r"\nova4_front_s.jpg", Inches(0.5), Inches(1.8), width=Inches(3.7))
sl.shapes.add_picture(IMG + r"\nova4_pc_s.jpg", Inches(4.3), Inches(1.8), width=Inches(3.7))
T(sl, 0.5, 4.55, 7.5, 0.45, "NOVA 4 (인러너: 겉몸체는 안 돈다)", size=18, align=PP_ALIGN.CENTER)
table(sl, 8.5, 1.8, 4.4, [["항목", "값"], ["몸체", "Ø55 × 60.5 mm"], ["핀 높이", "약 12 mm"], ["극 수", "20극"],
                          ["고정자 한계", "100 °C"], ["시험 조건", "25 °C, 10 m/s"], ["공개 열 시험", "30 A · 47.2 W"]],
      [1.8, 2.6], size=14, hl=("30 A · 47.2 W",))
T(sl, 0.5, 5.6, 12.3, 0.9, [[("→ 공개된 시험은 47.2 W까지.  ", {"color": RED}), ("짐이 무거우면?", {})]], size=24)
T(sl, 0.05, 7.15, 8.0, 0.3, "[1] Plettenberg NOVA 4 datasheet, test report (2024)", size=9, bold=False, color=GRAY)

sl = page("서론", "우리의 가정 – 25 kgf면 모터 한 대가 217 W",
          "총 25 kgf를 모터 4개가 들면 한 대가 6.25 kgf입니다. 회전수와 전류가 오르고, 열은 전류의 제곱으로 늘어 217 W가 됩니다. "
          "제조사 시험의 4.6배입니다.")
chain = [("25 kgf", "총 무게"), ("6.25 kgf", "모터 1개"), ("3,835 rpm", "회전수"), ("69 A", "전류"), ("217 W", "발열")]
for i, (a, b) in enumerate(chain):
    x = 0.4 + i * 2.55
    T(sl, x, 1.85, 2.1, 0.6, a, size=23, color=RED if i == 4 else BLACK, align=PP_ALIGN.CENTER)
    T(sl, x, 2.45, 2.1, 0.4, b, size=15, bold=False, color=GRAY, align=PP_ALIGN.CENTER)
    if i < 4: arrow(sl, x + 2.1, 2.15, x + 2.5, 2.15)
sl.shapes.add_picture(FR + r"\f_0200.png", Inches(0.5), Inches(3.35), height=Inches(3.3))
T(sl, 0.5, 6.65, 5.9, 0.4, "발열하는 모터 (3D 구상도, 실물 아님)", size=12, bold=False, color=GRAY, align=PP_ALIGN.CENTER)
cd = CategoryChartData(); cd.categories = ["제조사 시험", "25 kgf (우리)"]; cd.add_series("발열 W", (47.2, 217))
ch = sl.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(7.0), Inches(3.3), Inches(5.6), Inches(3.4), cd).chart
ch.has_legend = False; ch.has_title = True; ch.chart_title.text_frame.text = "모터 1개 발열 [W]"
ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(14); ch.chart_title.text_frame.paragraphs[0].runs[0].font.name = FONT
pl = ch.plots[0]; pl.gap_width = 90; pl.has_data_labels = True; pl.data_labels.font.size = Pt(16); pl.data_labels.font.bold = True
pl.data_labels.number_format = '0.0'; pl.data_labels.number_format_is_linked = False; pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
for idx, col in ((0, LGRAY), (1, RED)):
    pt = pl.series[0].points[idx]; pt.format.fill.solid(); pt.format.fill.fore_color.rgb = col
ch.value_axis.visible = False; ch.value_axis.has_major_gridlines = False; ch.value_axis.maximum_scale = 260
ch.category_axis.tick_labels.font.size = Pt(13); ch.category_axis.tick_labels.font.name = FONT
T(sl, 8.55, 4.55, 1.6, 0.5, "× 4.6", size=26, color=RED, align=PP_ALIGN.CENTER)

sl = page("서론", "무엇을 바꾸나 – 핀 개수 N · 두께 t · 높이 H",
          "바꾸는 것은 핀 개수 N, 두께 t, 높이 H 세 가지입니다. 높이 8단계와 두께 3단계로 23개 조합을 만들고, "
          "열 → 진동 → 무게 순서로 거릅니다.")
fin_ring(sl, 3.0, 4.25, 1.35, 0.65, 24)
arrow(sl, 3.0 + 1.35 * 0.0 + 1.38, 4.25, 3.0 + 1.38 + 0.62, 4.25, color=RED, w=1.5)
T(sl, 4.9, 3.75, 0.6, 0.4, "H", size=20, color=RED)
T(sl, 1.7, 3.95, 2.6, 0.6, ["Ø55 × 60.5 mm"], size=13, bold=False, color=GRAY, align=PP_ALIGN.CENTER)
T(sl, 0.9, 6.35, 4.2, 0.4, "N = 핀 개수 (원주 방향)", size=15, align=PP_ALIGN.CENTER)
table(sl, 6.4, 1.75, 6.4, [["변수", "범위"], ["H (높이)", "10 ~ 50 mm, 8단계"], ["t (두께)", "t_min × 1.0 / 1.25 / 1.5"],
                          ["N (개수)", "100 °C를 지키는 최소 개수"]], [1.9, 4.5], size=15)
T(sl, 6.4, 3.75, 6.4, 0.5, [[("→ 23개 조합", {"color": BLUE})], ], size=22)
T(sl, 6.4, 4.5, 6.4, 1.8, ["① 열해석   하우징 ≤ 100 °C", "② 모달해석   핀 진동수 ≥ 1,662 Hz", "③ 무게   가장 가볍게"],
  size=18)
T(sl, 6.4, 6.2, 6.4, 0.5, "+ 최종안 열응력 확인", size=15, bold=False, color=GRAY)

# ================================================================ FE model
divider("유한요소 모델", ["경계 조건", "해석 방법", "메시 수렴"])

sl = page("유한요소 모델", "경계 조건 – 제조사 자료표의 시험 조건",
          "경계 조건은 제조사 시험 조건(25 °C, 바람 10 m/s)에서 가져왔습니다. 모르는 조건은 더 뜨거운 쪽으로 잡았습니다. "
          "뒤 끝면은 프레임에 붙어 단열, 구조는 뒤 벽 끝면만 고정했습니다.")
fin_ring(sl, 2.7, 4.2, 1.15, 0.6, 20)
T(sl, 0.3, 1.85, 4.8, 0.5, "안쪽 벽: 열유속", size=16, color=RED, align=PP_ALIGN.CENTER)
T(sl, 0.3, 6.25, 4.8, 0.5, "바깥 면: 대류 (10 m/s)", size=16, color=BLUE, align=PP_ALIGN.CENTER)
table(sl, 5.6, 1.75, 7.3, [["면", "조건", "값"], ["벽 안쪽", "열유속", "24,163 W/m²"], ["바깥 면", "대류", "h = 49 W/m²K, 25 °C"],
                          ["뒤 끝면", "단열", "프레임에 붙음"], ["뒤 벽 끝면", "Fixed", "구조 · 모달"], ["재료", "Al 6061-T6", "k 167 · E 68.9 GPa"]],
      [1.6, 1.8, 3.9], size=14)
T(sl, 5.6, 4.6, 7.3, 1.6, ["h: 평판 층류, Re ≈ 38,700", [("→ 모르는 조건은 더 뜨겁게 (보수적)", {"color": RED})]], size=17)

sl = page("유한요소 모델", "해석 방법 – 열로 모으고, 진동으로 거르고, 무게로 고른다",
          "23개 설계는 열해석과 모달해석을 돌립니다. 남은 안 중 가장 가벼운 안 하나만 열응력을 봅니다. "
          "핀 N장이 똑같이 반복되므로 핀 한 장이 든 조각(360/N도)만 풀고, 모달은 순환 대칭으로 360도 모드를 복원합니다.")
fin_ring(sl, 2.4, 3.9, 1.2, 0.6, 18, hi=0)
T(sl, 0.4, 5.85, 4.0, 0.5, "360°/N 조각만 계산", size=18, color=RED, align=PP_ALIGN.CENTER)
T(sl, 0.4, 6.3, 4.0, 0.8, ["Cyclic symmetry · 학생판 절점 한도 안"], size=13, bold=False, color=GRAY, align=PP_ALIGN.CENTER)
steps = [("열해석", "23개", "100 °C 이하?"), ("모달해석", "23개", "1,662 Hz 이상?"), ("열응력", "최종안 1개", "안전율 ≥ 1?")]
for i, (a, b, c) in enumerate(steps):
    x = 5.0 + i * 2.8
    rect(sl, x, 2.6, 2.2, 1.2, SKY if i < 2 else PALE, line=NAVY)
    T(sl, x, 2.6, 2.2, 1.2, [a, [(b, {"size": 14, "bold": False, "color": GRAY})]], size=20, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    T(sl, x - 0.2, 3.95, 2.6, 0.5, c, size=16, bold=False, align=PP_ALIGN.CENTER)
    if i < 2: arrow(sl, x + 2.25, 3.2, x + 2.75, 3.2)
T(sl, 5.0, 5.2, 7.8, 1.6, ["Steady-State Thermal → Modal → Static Structural", [("23개 설계 = 팀 노트북 6대가 나눠 계산", {"color": BLUE})]],
  size=18)

sl = page("유한요소 모델", "메시 수렴 – 칸 크기 · 품질 · 수렴",
          "칸 크기를 2.5 mm부터 0.625 mm까지 7단계로 줄였습니다. 메시 품질은 skewness로 보고, 마지막 두 단계 변화가 2 % 이하이면 수렴으로 봅니다. "
          "정한 크기를 23개 설계에 모두 씁니다.")
T(sl, 0.4, 1.6, 6.0, 0.5, [[("Skewness 최대 < 0.95", {"color": RED})]], size=20)
T(sl, 6.8, 1.6, 6.2, 0.5, [[("Error < 2 %", {"color": RED})]], size=20, align=PP_ALIGN.RIGHT)
T(sl, 4.3, 2.1, 8.7, 0.4, "Error = |T(n+1) − T(n)| / T(n+1) × 100 %", size=14, bold=False, align=PP_ALIGN.RIGHT)
table(sl, 0.4, 2.65, 12.5, [["칸 크기 (mm)", "절점 수", "Skewness 평균", "T_max (°C)", "Error (%)", "f_min (Hz)"],
                            ["2.5", "[ ]", "[ ]", "[ ]", "–", "[ ]"], ["…", "", "", "", "", ""],
                            ["0.625", "[ ]", "[ ]", "[ ]", "[ ]", "[ ]"]], [2.1, 2.0, 2.2, 2.1, 2.0, 2.1], size=14)
pending(sl, 0.4, 4.55, 6.1, 2.5, "T_max vs 절점 수")
pending(sl, 6.8, 4.55, 6.1, 2.5, "f_min vs 절점 수")

# ================================================================ Results
divider("해석 결과", ["열해석 · 만족 형상", "모달해석", "무게 · 최적 형상"])

sl = page("해석 결과", "열해석 – N · t · H의 관계",
          "높이와 두께마다 100 °C를 지키는 최소 핀 수를 찾았습니다. 손계산은 핀이 높을수록 필요한 개수가 줄어든다고 예측했습니다. 결과로 확인합니다.")
pending(sl, 0.4, 1.65, 5.8, 4.6, "대표 설계 온도 컨투어 (360°)")
pending(sl, 6.5, 1.65, 6.4, 4.6, "H vs 최소 핀 수 N_min (t 3개 선)")
T(sl, 0.4, 6.4, 12.5, 0.6, [[("H ↑  →  N ↓", {"color": BLUE}), ("      t는 온도에 영향 작음", {"bold": False})]], size=22, align=PP_ALIGN.CENTER)

sl = page("해석 결과", "열해석을 만족하는 형상들",
          "열해석만 보면 짧고 촘촘한 핀도, 길고 성긴 핀도 100 °C를 지킵니다. 그런데 길고 얇은 핀은 진동이 문제로 보입니다. 그래서 모달해석을 합니다.")
for i, (a, Hf, n) in enumerate([("짧고 촘촘", 0.22, 40), ("중간", 0.5, 22), ("길고 성김", 0.95, 10)]):
    cx = 2.4 + i * 4.25
    fin_ring(sl, cx, 3.6, 0.62, Hf, n, color=RED if i == 2 else NAVY)
    T(sl, cx - 1.8, 5.25, 3.6, 0.5, a, size=20, color=RED if i == 2 else BLACK, align=PP_ALIGN.CENTER)
T(sl, 0.4, 5.8, 12.5, 0.4, "모두 100 °C 이하  (그림은 개념도, 결과로 교체)", size=14, bold=False, color=GRAY, align=PP_ALIGN.CENTER)
T(sl, 0.4, 6.35, 12.5, 0.6, [[("길고 얇은 핀 → 고유진동수 문제?", {"color": RED})]], size=24, align=PP_ALIGN.CENTER)

sl = page("해석 결과", "모달해석 – 핀이 길면 진동수가 떨어진다",
          "핀 한 장은 한쪽이 붙은 판이라 길수록, 얇을수록 고유진동수가 떨어집니다. 높이가 2배면 진동수는 1/4입니다. "
          "모터는 1,278 Hz로 흔듭니다. 여기에 1.3배 여유를 둔 1,662 Hz 아래로 떨어지면 안 됩니다.")
T(sl, 0.4, 1.7, 5.6, 0.7, "f = c · t / H²", size=32, color=NAVY)
T(sl, 0.4, 2.5, 5.6, 0.5, "c = 798.8 m/s (이전 FEM으로 보정)", size=14, bold=False, color=GRAY)
T(sl, 0.4, 3.25, 5.6, 1.0, ["H 2배  →  f 1/4", "t 2배  →  f 2배 (무게 ↑)"], size=20)
T(sl, 0.4, 4.65, 5.6, 1.4, ["모터 가진 2f_e = 1,278 Hz", [("× 1.3  =  1,662 Hz 이상", {"color": RED})]], size=20)
cd = CategoryChartData(); Hs = [10, 15, 20, 25, 30, 35, 40, 50]; cd.categories = [str(h) for h in Hs]
for t in (1, 2, 3): cd.add_series(f"t = {t} mm", [round(798.8 * (t / 1000) / (h / 1000) ** 2) for h in Hs])
cd.add_series("1,662 Hz", [1662] * len(Hs))
ch = sl.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(6.3), Inches(1.6), Inches(6.7), Inches(5.3), cd).chart
ch.has_title = True; ch.chart_title.text_frame.text = "핀 진동수 [Hz, 로그] vs 높이 H [mm] (손계산)"
ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(13); ch.chart_title.text_frame.paragraphs[0].runs[0].font.name = FONT
ch.has_legend = True; ch.legend.position = XL_LEGEND_POSITION.BOTTOM; ch.legend.include_in_layout = False; ch.legend.font.size = Pt(11)
va = ch.value_axis; va.maximum_scale = 100000; va.minimum_scale = 100
sc = va._element.find(qn("c:scaling")); lb = etree.SubElement(sc, qn("c:logBase")); lb.set("val", "10"); sc.remove(lb); sc.insert(0, lb)
va.tick_labels.number_format = '#,##0'; va.tick_labels.number_format_is_linked = False; va.tick_labels.font.size = Pt(11)
va.major_gridlines.format.line.color.rgb = PALE; ch.category_axis.tick_labels.font.size = Pt(11)
for s, col in zip(ch.plots[0].series, [RGBColor(0x9D, 0xB4, 0xD6), RGBColor(0x4F, 0x7C, 0xB8), NAVY, RED]):
    s.format.line.color.rgb = col; s.format.line.width = Pt(2.25); s.smooth = False
    s.marker.format.fill.solid(); s.marker.format.fill.fore_color.rgb = col; s.marker.format.line.color.rgb = col
lim = ch.plots[0].series[3]; lim.format.line.dash_style = MSO_LINE.DASH; lim.marker.style = XL_MARKER_STYLE.NONE

sl = page("해석 결과", "모달해석 결과 – [ ]개 중 [ ]개 통과",
          "결과가 나오면 채웁니다. 핀이 긴 설계는 모달해석에서 탈락합니다. 손계산 식이 큰 H에서도 맞는지 같이 봅니다.")
pending(sl, 0.4, 1.65, 5.8, 4.6, "가장 낮은 핀 모드 모양 (360°)")
pending(sl, 6.5, 1.65, 6.4, 4.6, "t/H² vs 핀 진동수 (FE vs 손계산)")
T(sl, 0.4, 6.4, 12.5, 0.6, [[("핀이 길면 → 탈락", {"color": RED}), ("      1,662 Hz 아래", {"bold": False})]], size=22, align=PP_ALIGN.CENTER)

sl = page("해석 결과", "무게 – 핀이 무거우면 배달물이 줄어든다",
          "이륙 무게 25 kgf는 정해져 있습니다. 핀이 무거우면 그만큼 짐을 덜 싣습니다. 열과 진동을 통과한 안을 무게로 줄 세웁니다.")
pending(sl, 0.4, 1.65, 7.6, 5.3, "H vs 핀 무게 (통과 / 열 탈락 / 모달 탈락)")
T(sl, 8.4, 1.9, 4.6, 1.2, ["핀 무게 ↑", [("→ 배달물 ↓", {"color": RED})]], size=26)
table(sl, 8.4, 3.6, 4.5, [["통과안", "핀 무게"], ["가장 가벼운", "[ ] g"], ["가장 무거운", "[ ] g"], ["차이 × 4", "+[ ] g"]],
      [2.2, 2.3], size=15)

sl = page("해석 결과", "최적 형상",
          "가장 가벼운 안의 형상입니다. 이 안 하나에 열응력을 돌렸습니다. 모서리 응력은 특이점이라 평평한 구간 값으로 판정합니다.")
pending(sl, 0.4, 1.65, 6.0, 5.3, "최적 형상 렌더 (블렌더)")
table(sl, 6.8, 1.75, 6.1, [["항목", "값", "판정"], ["H · t · N", "[ ]", ""], ["최고 온도", "[ ] °C", "≤ 100 °C"],
                          ["핀 진동수", "[ ] Hz", "≥ 1,662 Hz"], ["핀 무게", "[ ] g", "최소"], ["열응력 안전율", "[ ]", "≥ 1"]],
      [2.0, 1.9, 2.2], size=15)
pending(sl, 6.8, 4.55, 6.1, 2.4, "von Mises + Path (열응력)")

# ================================================================ Conclusion
divider("결론", ["요약", "한계", "참고문헌"])

sl = page("결론", "요약",
          "25 kgf 배달 드론 모터를 가정하고, 열로 모으고 진동으로 거르고 무게로 골라 가장 가벼운 핀을 찾았습니다. "
          "이 해석은 모터 설계에서 핀 높이·두께·개수를 정하는 단계에 들어갑니다.")
rect(sl, 0.4, 3.35, 2.6, 1.3, SKY, line=NAVY)
T(sl, 0.45, 3.35, 2.5, 1.3, ["25 kgf 드론 모터", [("217 W · 방열핀", {"bold": False, "size": 14})]], size=16, anchor=MSO_ANCHOR.MIDDLE)
rows = [("열해석", "N · t · H → 최소 N", "100 °C 만족 형상"), ("모달해석", "핀 진동수", "긴 핀 탈락"), ("무게 · 열응력", "가장 가벼운 안", "[H · t · N], [ ] g")]
for i, (a, b, c) in enumerate(rows):
    y = 1.75 + i * 1.75
    rect(sl, 4.0, y, 3.6, 1.25, SKY, line=NAVY)
    T(sl, 4.05, y, 3.5, 1.25, [a, [("- " + b, {"bold": False, "size": 14})]], size=16, anchor=MSO_ANCHOR.MIDDLE)
    rect(sl, 8.4, y, 4.5, 1.25, SKY, line=NAVY)
    T(sl, 8.45, y, 4.4, 1.25, [[("- " + c, {"color": RED if i == 2 else BLACK})]], size=16, anchor=MSO_ANCHOR.MIDDLE)
    arrow(sl, 3.0, 4.0, 4.0, y + 0.62, color=NAVY, w=1.5); arrow(sl, 7.6, y + 0.62, 8.4, y + 0.62, color=NAVY, w=1.5)
T(sl, 0.4, 6.95, 12.5, 0.45, [[("→ 모터 설계에서 «핀 높이 · 두께 · 개수»를 정하는 단계에 쓴다", {"color": BLUE})]], size=17)

sl = page("결론", "한계",
          "한계는 네 가지입니다. 바람을 균일한 10 m/s로 둔 것, 상온 물성, 가진 주파수와 여유의 가정, 그리고 실제 NOVA 4와 다른 연속 판핀입니다. "
          "바람과 끝면 가정의 영향은 Fluent와 추가 해석으로 확인합니다.")
T(sl, 0.4, 1.8, 12.5, 3.4, ["→ 바람 = 균일한 10 m/s  (실제는 프로펠러 난류)", "→ 재료 = 상온값, 고정자는 모델링 안 함",
                           "→ 가진 2f_e · 여유 1.3배 = 가정", "→ 연속 판핀  (실제 NOVA 4는 끊긴 핀)"], size=22)
pending(sl, 0.4, 5.05, 12.5, 1.9, "Fluent h · 뒤 끝면 가정이 최고 온도에 주는 차이 [K]")

sl = page("결론", "참고문헌")
T(sl, 0.4, 1.7, 12.5, 5.0, ["[1] Plettenberg Elektromotoren, NOVA 4-30-B8 P20 LW datasheet; NOVA 4 test report (2024-04-08).",
                           "[2] M. Drela, “First-Order DC Electric Motor Model,” MIT, 2007.",
                           "[3] A. Milenin, “The Impact of FPV Drone Frame Materials on Motor Thermal Conditions,” Processes, 13(10), 3034, 2025.",
                           "[4] T. L. Bergman et al., Fundamentals of Heat and Mass Transfer, 7th ed., Wiley, 2011.",
                           "[5] Y. A. Çengel, Heat and Mass Transfer, Table A-9 (properties of air).",
                           "[6] H. J. Kim et al., J. Mech. Sci. Technol., 27(2), 593–599, 2013.",
                           "[7] ANSYS Inc., ANSYS 2026 R1 Documentation (Cyclic Symmetry, Mesh Metrics).",
                           "[8] MSDE327 lecture notes, Wk10-3 (stress singularity), 2026."], size=12, bold=False)

sl = divider("감사합니다", [])
T(sl, 6.1, 4.7, 6.8, 0.6, "Q & A", size=24, color=WHITE)

# ================================================================ Appendix
sl = page("부록", "모델 검증", "열 수지, 손계산, Fluent h, 끝면 가정으로 모델을 확인합니다. 기준이 빈 줄은 팀이 정합니다.")
table(sl, 0.4, 1.75, 12.5, [["확인", "비교", "기준", "결과"], ["에너지 수지", "나간 열 vs 넣은 열", "오차 ≤ 1 %", "[ ]"],
                            ["손계산 (열)", "벽 온도 손계산 vs ANSYS", "[팀 결정]", "[ ]"], ["판 식 (진동)", "c·t/H² vs FE", "[팀 결정]", "[ ]"],
                            ["대류계수", "Fluent h vs 49", "h ≥ 49", "[ ]"], ["뒤 끝면", "단열 vs h 49", "[팀 결정]", "[ ]"]],
      [2.4, 4.6, 3.0, 2.5], size=15)

sl = page("부록", "기존과 다른 점 (검색 후 확정)", "선행 연구 검색 뒤 채웁니다. 우리가 못 한 칸은 ✕로 둡니다.")
table(sl, 0.4, 1.75, 12.5, [["연구 · 제품", "열", "진동", "무게", "운용 하중"], ["Plettenberg NOVA 4", "●", "?", "?", "?"],
                            ["Milenin 2025", "●", "?", "?", "?"], ["Kim 2013 · Grabowski 2016", "●", "?", "?", "?"],
                            ["우리", "●", "●", "●", "●"]], [4.9, 1.9, 1.9, 1.9, 1.9], size=15)

sl = page("부록", "가진 기준 1,662 Hz", "극 수는 제조사 값이고, 2f_e가 주 가진이라는 것과 1.3배 여유는 문헌 가정입니다.")
table(sl, 0.4, 1.75, 9.0, [["항목", "값"], ["극 수 (제조사)", "20극 → 10극쌍"], ["전기 주파수", "f_e = 10 × 3,835 / 60 = 639 Hz"],
                           ["주 가진 (가정)", "2f_e = 1,278 Hz"], ["여유 (가정)", "1.3 × 2f_e = 1,662 Hz"]], [3.0, 6.0], size=16, hl=("1.3 × 2f_e = 1,662 Hz",))
T(sl, 0.4, 4.3, 12.5, 0.5, "[R15] 원문 확인 필요", size=16, color=RED)

sl = page("부록", "가정 3가지", "뒤 끝면 단열, 층류, 벽 두께는 가정입니다. 모두 더 뜨겁거나 불리한 쪽입니다.")
table(sl, 0.4, 1.75, 12.5, [["가정", "근거", "영향"], ["뒤 끝면 단열", "프레임에 붙음, 면적 1.4 %", "약 1 K 더 뜨겁게"],
                            ["층류 (h = 49)", "Re ≈ 38,700 < 5×10⁵", "덜 식음 (보수적)"], ["벽 두께 2.75 mm", "이전 설계 비 0.05 × 55 mm", "온도 차 약 0.4 K"]],
      [3.2, 5.2, 4.1], size=16)

prs.save(OUT)
print("saved", OUT, len(prs.slides), "slides")
