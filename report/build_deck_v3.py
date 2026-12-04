# -*- coding: utf-8 -*-
"""Build NOVA 4 CAE deck v3 (v2 + flow fixes from the 12/4 first-listener review) on the team's v11 template (layouts, logos, fonts)."""
import copy, math, sys
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.dml import MSO_LINE
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION

SRC = r"C:\Users\구의림\Downloads\모터하우징_방열핀_CAE발표_v11.pptx"
OUT = sys.argv[1]
IMG = r"C:\Users\구의림\projects\CAECAE-1\docs\실제모터_조사\자료"

NAVY = RGBColor(0x1B, 0x25, 0x8F); TINT = RGBColor(0xEE, 0xF0, 0xFA)
INK = RGBColor(0x11, 0x11, 0x11); GRAY = RGBColor(0x59, 0x59, 0x59)
LGRAY = RGBColor(0x7F, 0x7F, 0x7F); RED = RGBColor(0xC0, 0x00, 0x00)
WHITE = RGBColor(0xFF, 0xFF, 0xFF); MIST = RGBColor(0xD9, 0xD9, 0xD9)
FONT = "맑은 고딕"

prs = Presentation(SRC)
_tpl = Presentation(SRC)
NOTES_PH = [copy.deepcopy(ph._element) for ph in _tpl.slides[0].notes_slide.placeholders
            if ph.placeholder_format.type in (101, 2)]


def set_notes(sl, s):
    ns = sl.notes_slide
    if ns.notes_text_frame is None:
        for el in NOTES_PH: ns.shapes._spTree.append(copy.deepcopy(el))
    ns.notes_text_frame.text = s
# drop every old slide (unreferenced parts are not written on save)
sldIdLst = prs.slides._sldIdLst
for sldId in list(sldIdLst):
    prs.part.drop_rel(sldId.rId)
    sldIdLst.remove(sldId)
L_CONTENT, L_COVER, L_PLAIN = prs.slide_layouts[1], prs.slide_layouts[2], prs.slide_layouts[3]


def text(sl, x, y, w, h, s, size=14, bold=False, color=INK, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, name=None):
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name: tb.name = name
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.06); tf.margin_top = tf.margin_bottom = Inches(0.03)
    lines = s if isinstance(s, list) else [s]
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        runs = ln if isinstance(ln, list) else [(ln, {})]
        for t, o in runs:
            r = p.add_run(); r.text = t
            f = r.font; f.name = FONT; f.size = Pt(o.get("size", size)); f.bold = o.get("bold", bold)
            f.color.rgb = o.get("color", color)
    return tb


def box(sl, x, y, w, h, fill=TINT, line=None, shape=MSO_SHAPE.RECTANGLE, dash=False, name=None):
    sh = sl.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if name: sh.name = name
    if fill is None: sh.fill.background()
    else: sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if line is None: sh.line.fill.background()
    else:
        sh.line.color.rgb = line; sh.line.width = Pt(1.25)
        if dash: sh.line.dash_style = MSO_LINE.DASH
    sh.shadow.inherit = False
    return sh


def arrow(sl, x, y, w=0.5, h=0.4, color=GRAY, down=False):
    sh = box(sl, x, y, w, h, fill=color, shape=MSO_SHAPE.DOWN_ARROW if down else MSO_SHAPE.RIGHT_ARROW)
    return sh


def new(title, notes="", layout=None):
    sl = prs.slides.add_slide(layout or L_CONTENT)
    for ph in sl.placeholders:
        if "Slide Number" in ph.name: continue
        ph.text_frame.text = ""
        r = ph.text_frame.paragraphs[0].add_run(); r.text = title
        r.font.name = FONT; r.font.size = Pt(20); r.font.bold = True; r.font.color.rgb = RGBColor(0, 0, 0)
        break
    if notes: set_notes(sl, notes)
    add_slide_number(sl)
    return sl


def add_slide_number(sl):
    for sh in sl.slide_layout.placeholders:
        if "Slide Number" in sh.name:
            sl.shapes._spTree.append(copy.deepcopy(sh._element))


def source(sl, s):
    text(sl, 0.6, 6.9, 10.1, 0.4, s, size=10, color=LGRAY)


def pending(sl, x, y, w, h, what, job):
    box(sl, x, y, w, h, fill=WHITE, line=LGRAY, dash=True)
    text(sl, x, y, w, h, [[("결과 대기  ", {"bold": True, "color": RED}), (job, {"bold": True, "color": NAVY})],
                          what], size=13, color=GRAY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


def header_bar(sl, x, y, w, label, value, right=None):
    box(sl, x, y, w, 0.5, fill=NAVY)
    text(sl, x + 0.1, y, w * 0.7, 0.5, [[(label + "   ", {"size": 12, "color": WHITE}),
                                          (value, {"size": 16, "bold": True, "color": WHITE})]],
         anchor=MSO_ANCHOR.MIDDLE)
    if right: text(sl, x + w * 0.62, y, w * 0.37, 0.5, right, size=12, color=WHITE, align=PP_ALIGN.RIGHT,
                   anchor=MSO_ANCHOR.MIDDLE)


def fin_ring(sl, cx, cy, r, H, n, t=0.035, hi=None, color=NAVY):
    """Housing circle + n radial fins (shapes). hi = index of highlighted fin."""
    for k in range(n):
        a = 2 * math.pi * k / n
        rc = r + H / 2
        x, y = cx + rc * math.cos(a), cy + rc * math.sin(a)
        f = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x - H / 2), Inches(y - t / 2), Inches(H), Inches(t))
        f.rotation = math.degrees(a)
        f.fill.solid(); f.fill.fore_color.rgb = (RED if k == hi else (MIST if hi is not None else color))
        f.line.fill.background(); f.shadow.inherit = False
    c = box(sl, cx - r, cy - r, 2 * r, 2 * r, fill=WHITE, line=color, shape=MSO_SHAPE.OVAL)
    c.line.width = Pt(2.5)
    return c


# ---------------------------------------------------------------- 1 cover
sl = prs.slides.add_slide(L_COVER)
text(sl, 0.6, 1.15, 12.13, 1.3, ["25 kgf 배달 드론 모터의 방열핀 설계",
                                 "열해석 · 열응력 · 모달 해석으로 찾은 가장 가벼운 핀"],
     size=28, bold=True, align=PP_ALIGN.CENTER)
sl.shapes.add_picture(IMG + r"\nova4_front_s.jpg", Inches(4.35), Inches(2.6), height=Inches(3.0))
text(sl, 4.35, 5.6, 4.6, 0.3, "Plettenberg NOVA 4 (제조사 사진)", size=10, color=LGRAY, align=PP_ALIGN.CENTER)
text(sl, 0.25, 5.75, 4.0, 1.4, [[("CAE Final Project", {"bold": True})], "열해석 · 열응력 · 모달 해석", "2026. 12."],
     size=14)
text(sl, 9.4, 5.45, 3.7, 1.75, ["21101992 Koo, Uirim", "22101962 An, Sungbeen", "22101964 Yoon, Dongwook",
                                "22101971 Lee, Jaephil", "22101945 Koo, Bongyu"], size=14, bold=True)
set_notes(sl, "[발표 ?] 무거운 짐을 싣는 배달 드론 모터가 뜨거워지는 문제를, 핀 모양을 바꿔 가장 가볍게 푼 과정을 말씀드리겠습니다.")

# ---------------------------------------------------------------- 2 contents
sl = new("Contents", "[발표 ?] 문제, 해석 방법, 검증, 결과, 결론 순서입니다.")
items = [("1", "문제 정의", "실제 모터 NOVA 4 · 25 kgf 극한상황 · 핀을 키우면 떤다"),
         ("2", "해석 방법", "열 → 열응력 → 모달 · 조각 모델 · 23개 설계"),
         ("3", "해석 검증", "메시 수렴 · 에너지 수지 · 손계산 · Fluent h"),
         ("4", "설계 결과", "최소 핀 수 · 진동수 · 가장 가벼운 핀"),
         ("5", "결론", "강도 확인 · 판정표 · 한계"),
         ("6", "기존과 다른 점", "열만 본 핀 설계 vs 열 + 진동 + 무게")]
for i, (n, a, b) in enumerate(items):
    y = 1.5 + i * 0.86
    box(sl, 1.2, y, 0.75, 0.75, fill=NAVY, shape=MSO_SHAPE.OVAL)
    text(sl, 1.2, y, 0.75, 0.75, n, size=22, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(sl, 2.2, y + 0.02, 3.2, 0.7, a, size=22, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    text(sl, 5.3, y + 0.02, 7.2, 0.7, b, size=16, color=GRAY, anchor=MSO_ANCHOR.MIDDLE)

# ---------------------------------------------------------------- 2b problem video (v2)
VID = r"C:\Users\구의림\projects\CAECAE-1\report\CAE_문제정의_15s.mp4"
POSTER = r"C:\Users\구의림\projects\cae-deck-build\video\poster.png"
sl = new("1. 문제 정의 – 15초로 보는 문제: 짐 → 발열 → 핀을 키우면 떤다",
         "[발표 ?] 먼저 15초 영상으로 상황을 보겠습니다. 25 kgf 배달 드론은 모터 한 대가 6.25 kgf를 듭니다. "
         "모터 한 대가 217 W를 열로 버립니다. 핀을 키우면 식지만, 길고 얇은 핀은 모터 진동과 공진할 수 있습니다. "
         "그래서 열과 진동을 함께 통과하는 가장 가벼운 핀을 찾았습니다. (영상은 클릭하면 재생됩니다)")
H_ = 5.15; W_ = H_ * 16 / 9
mv = sl.shapes.add_movie(VID, Inches((13.333 - W_) / 2), Inches(1.55), Inches(W_), Inches(H_),
                         poster_frame_image=POSTER, mime_type="video/mp4")
mv.name = "problem video 15 s"

# ---------------------------------------------------------------- 3 load chain
SL_CHAIN = sl = new("1. 극한상황 – 25 kgf면 모터 한 대가 217 W를 버린다: 제조사 시험의 4.6배",
         "[발표 ?] 총 25 kgf를 모터 4개가 들면 한 대가 6.25 kgf, 제조사 최대 추력 12.5 kg의 절반을 호버링 내내 냅니다. "
         "무게가 늘면 회전수와 토크가 늘고, 열은 전류의 제곱으로 늘어 217 W가 됩니다. 제조사 30 A 시험 손실 47.2 W의 4.6배입니다. "
         "짧은 핀으로 이 열을 빼려면 높이 10 mm 핀이 43장 필요하고, 핀 사이가 3.7 mm로 한계 3.3 mm에 거의 붙습니다. 그래서 핀을 키워야 합니다.")
chain = [("총 이륙중량", "25 kgf", "모터 4개"), ("모터 1개 추력", "61.3 N", "6.25 kgf"),
         ("회전수", "3,835 rpm", "22×7.4인치 프로펠러"), ("토크 · 전류", "2.24 Nm · 69 A", "Drela 모터 모델"),
         ("모터 1개 발열", "217 W", "열로 버려지는 양")]
for i, (a, b, c) in enumerate(chain):
    x = 0.6 + i * 2.5
    last = i == len(chain) - 1
    box(sl, x, 1.65, 2.0, 0.5, fill=RED if last else NAVY)
    text(sl, x, 1.65, 2.0, 0.5, a, size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    box(sl, x, 2.15, 2.0, 1.95, fill=TINT)
    text(sl, x, 2.35, 2.0, 0.9, (b.split(" · ") if "·" in b else b), size=(30 if last else (20 if "·" in b else 24)), bold=True, color=RED if last else NAVY,
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(sl, x, 3.35, 2.0, 0.6, c, size=12, color=GRAY, align=PP_ALIGN.CENTER)
    if not last: arrow(sl, x + 2.03, 2.9, 0.42, 0.36)
eqs = [("하중", "6.25 kgf = 최대 추력 12.5 kg의 50 %를 호버 내내"),
       ("추력", "T = C_T ρ n² D⁴  →  무게가 a배면 rpm은 √a배"),
       ("발열", "Q ≈ I²R + 무부하 손실  →  전류의 제곱으로 증가")]
for i, (a, b) in enumerate(eqs):
    y = 4.4 + i * 0.62
    text(sl, 0.6, y, 1.1, 0.52, a, size=14, bold=True, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
    box(sl, 1.7, y, 5.6, 0.52, fill=None, line=NAVY)
    text(sl, 1.8, y, 5.45, 0.52, b, size=13, anchor=MSO_ANCHOR.MIDDLE)
box(sl, 0.6, 6.3, 6.7, 0.5, fill=WHITE, line=RED)
text(sl, 0.7, 6.3, 6.55, 0.5, "한계: 짧은 핀(H 10 mm)은 43장 필요 → 간격 3.7 mm (하한 3.3 mm)",
     size=12, bold=True, color=RED, anchor=MSO_ANCHOR.MIDDLE)
cd = CategoryChartData(); cd.categories = ["제조사 시험 30 A", "25 kgf 호버 (우리 조건)"]
cd.add_series("모터 1개 발열 [W]", (47.2, 217))
gf = sl.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(7.6), Inches(4.25), Inches(5.1), Inches(2.6), cd)
ch = gf.chart; ch.has_legend = False; ch.has_title = True
ch.chart_title.text_frame.text = "모터 1개 발열 [W]  ×4.6"
ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(13)
ch.chart_title.text_frame.paragraphs[0].runs[0].font.name = FONT
pl = ch.plots[0]; pl.gap_width = 80; pl.has_data_labels = True
pl.data_labels.font.size = Pt(14); pl.data_labels.font.bold = True; pl.data_labels.number_format = '0.0'
pl.data_labels.number_format_is_linked = False; pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
ser = pl.series[0]
for idx, col in ((0, MIST), (1, RED)):
    pt = ser.points[idx]; pt.format.fill.solid(); pt.format.fill.fore_color.rgb = col
ch.value_axis.has_major_gridlines = False; ch.value_axis.visible = False; ch.value_axis.maximum_scale = 260
ch.category_axis.tick_labels.font.size = Pt(12); ch.category_axis.tick_labels.font.name = FONT
source(sl, "출처: 해석계획 1.1절 · Drela 모터 모델(MIT, 2007) · NOVA 4 자료표 1쪽(최대 추력), 시험 보고서 2024-04-08(30 A: 447.0 − 399.8 W) · 손계산 D01(t 0.3 mm, N 43)")

# ---------------------------------------------------------------- 5 NOVA 4
SL_NOVA = sl = new("1. 실제 제품과 한계 – NOVA 4의 짧은 핀은 30 A · 47.2 W 시험까지만 공개됐다",
         "[발표 ?] 실제로 있는 무인기용 모터입니다. 안쪽 축만 돌고 겉몸체는 돌지 않아서 몸체 바깥에 핀을 붙일 수 있습니다. "
         "제조사 핀은 높이 약 12 mm로 짧고, 공개된 열 시험은 30 A, 손실 47.2 W까지입니다. 짐이 무거워지면 이 핀으로 충분한지 알 수 없습니다.")
sl.shapes.add_picture(IMG + r"\nova4_front_s.jpg", Inches(0.6), Inches(1.7), width=Inches(3.6))
sl.shapes.add_picture(IMG + r"\nova4_pc_s.jpg", Inches(4.3), Inches(1.7), width=Inches(3.6))
text(sl, 0.6, 4.2, 7.3, 0.4, "안쪽 축만 돌고(인러너) 겉몸체는 안 돈다 → 몸체 바깥 전체에 핀", size=14, bold=True, color=NAVY)
box(sl, 0.6, 5.0, 7.3, 1.0, fill=WHITE, line=RED)
text(sl, 0.7, 5.0, 7.1, 1.0, [[("한계  ", {"bold": True, "color": RED}), ("공개 열 시험 = 30 A, 손실 47.2 W까지", {"bold": True})],
                             "무거운 배달 짐에서 이 짧은 핀으로 충분한지는 근거가 없다"],
     size=14, anchor=MSO_ANCHOR.MIDDLE)
rows = [("용도", "멀티콥터 · VTOL · 고정익 무인기"), ("몸체 / 핀 끝 지름", "Ø55 / Ø79 mm  →  핀 높이 약 12 mm"),
        ("몸체 길이", "60.5 mm"), ("극 수", "20극 (10극쌍)"), ("고정자 최고 온도", "+100 °C (센서)"),
        ("제조사 열 시험 조건", "25 °C, 바람 10 m/s"), ("무게 · 최대 출력", "700 g · 2.4 kW")]
tb = sl.shapes.add_table(len(rows), 2, Inches(8.3), Inches(1.7), Inches(4.4), Inches(4.2)).table
tb.columns[0].width = Inches(1.75); tb.columns[1].width = Inches(2.65)
for i, (a, b) in enumerate(rows):
    for j, v in enumerate((a, b)):
        c = tb.cell(i, j); c.text = v
        p = c.text_frame.paragraphs[0]; r = p.runs[0]
        r.font.name = FONT; r.font.size = Pt(12); r.font.bold = (j == 0)
        r.font.color.rgb = NAVY if j == 0 else INK
        c.fill.solid(); c.fill.fore_color.rgb = TINT if j == 0 else WHITE
source(sl, "출처: Plettenberg NOVA 4 자료표 1·2쪽, 제조사 제품 사진 · docs/실제모터_조사/NOVA모터_조사정리_v1.md")

# ---------------------------------------------------------------- 6 trade-off
sl = new("1. 문제 – 핀을 키우면 식지만, 길고 얇은 핀은 모터 진동과 공진한다",
         "[발표 ?] 217 W를 빼려면 핀이 더 커야 합니다. 그런데 핀 한 장은 외팔 판이라 길수록, 얇을수록 고유진동수가 떨어집니다. "
         "모터는 전기 주파수의 2배(2f_e = 1,278 Hz)로 흔듭니다. 여기에 1.3배 여유를 둔 1,662 Hz 아래로 떨어지면 안 됩니다. "
         "(가능하면 얇고 긴 판이 공진으로 부러지는 영상 삽입 — 구본규 제안)")
cards = [("H ↑", "핀 높이", "면적 ↑ → 온도 ↓", "f ∝ 1/H²  → 크게 ↓"), ("t ↑", "핀 두께", "온도 영향 작음", "f ∝ t  → ↑ (무게 ↑)"),
         ("N ↑", "핀 개수", "면적 ↑ → 온도 ↓", "간격 ≥ 3.3 mm\n(경계층 2개 두께)")]
text(sl, 0.6, 1.55, 6.0, 0.4, "변수마다 열과 진동이 반대로 움직인다", size=16, bold=True)
text(sl, 2.1, 2.0, 2.2, 0.35, "열", size=12, bold=True, color=GRAY, align=PP_ALIGN.CENTER)
text(sl, 4.35, 2.0, 2.2, 0.35, "진동", size=12, bold=True, color=GRAY, align=PP_ALIGN.CENTER)
for i, (a, b, c, d) in enumerate(cards):
    y = 2.4 + i * 1.05
    box(sl, 0.6, y, 1.4, 0.9, fill=NAVY)
    text(sl, 0.6, y, 1.4, 0.55, a, size=22, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(sl, 0.6, y + 0.5, 1.4, 0.35, b, size=11, color=WHITE, align=PP_ALIGN.CENTER)
    box(sl, 2.1, y, 2.2, 0.9, fill=TINT); text(sl, 2.1, y, 2.2, 0.9, c, size=13, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    box(sl, 4.35, y, 2.2, 0.9, fill=TINT); text(sl, 4.35, y, 2.2, 0.9, d, size=13, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
box(sl, 0.6, 5.5, 5.95, 1.15, fill=None, line=NAVY)
text(sl, 0.7, 5.5, 5.8, 1.15, [[("핀 1장 = 외팔 판  ", {"bold": True, "color": NAVY}), ("f = c·t/H²  (c 798.8 m/s, 이전 FEM 보정)", {"size": 13})],
                              [("기준  ", {"bold": True, "color": RED}), ("모터 가진 2f_e 1,278 Hz × 여유 1.3 = ", {"size": 13}),
                               ("1,662 Hz", {"bold": True, "color": RED})]],
     size=14, anchor=MSO_ANCHOR.MIDDLE)
cd = CategoryChartData(); Hs = [10, 15, 20, 25, 30, 35, 40, 50]; cd.categories = [str(h) for h in Hs]
for t in (1, 2, 3):
    cd.add_series(f"t = {t} mm", [round(798.8 * (t / 1000) / (h / 1000) ** 2) for h in Hs])
cd.add_series("기준 1,662 Hz", [1662] * len(Hs))
gf = sl.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(6.9), Inches(1.55), Inches(5.85), Inches(4.85), cd)
ch = gf.chart; ch.has_title = True; ch.chart_title.text_frame.text = "손계산 핀 1차 진동수 [Hz, 로그] vs 핀 높이 H [mm]"
ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(13)
ch.chart_title.text_frame.paragraphs[0].runs[0].font.name = FONT
ch.has_legend = True; ch.legend.position = XL_LEGEND_POSITION.BOTTOM; ch.legend.include_in_layout = False
ch.legend.font.size = Pt(11); ch.legend.font.name = FONT
va = ch.value_axis; va.maximum_scale = 100000; va.minimum_scale = 100
from pptx.oxml.ns import qn
from lxml import etree
_sc = va._element.find(qn("c:scaling")); _lb = etree.SubElement(_sc, qn("c:logBase")); _lb.set("val", "10")
_sc.remove(_lb); _sc.insert(0, _lb)
va.tick_labels.number_format = '#,##0'; va.tick_labels.number_format_is_linked = False
va.tick_labels.font.size = Pt(11); va.has_major_gridlines = True
va.major_gridlines.format.line.color.rgb = MIST
ch.category_axis.tick_labels.font.size = Pt(11)
cols = [RGBColor(0x9D, 0xA4, 0xD6), RGBColor(0x5C, 0x66, 0xB8), NAVY, RED]
for s, col in zip(ch.plots[0].series, cols):
    s.format.line.color.rgb = col; s.format.line.width = Pt(2.25); s.smooth = False
    s.marker.format.fill.solid(); s.marker.format.fill.fore_color.rgb = col; s.marker.format.line.color.rgb = col
lim = ch.plots[0].series[3]; lim.format.line.dash_style = MSO_LINE.DASH; lim.marker.style = None
from pptx.enum.chart import XL_MARKER_STYLE
lim.marker.style = XL_MARKER_STYLE.NONE
source(sl, "출처: 해석계획 1.1·1.3절 (c는 이전 프로젝트 FEM으로 보정한 외팔 판 식) · 2f_e = 20극 ÷ 2 × 3,835 rpm ÷ 60 × 2 = 1,278 Hz, 기준 = 1.3 × 2f_e")

# ---------------------------------------------------------------- 7 prior work
SL_DIFF = sl = new("6. 기존과 다른 점 – 열만 본 핀 설계에 진동 · 무게 기준을 더했다 (선행 연구 검색 후 확정)",
         "[발표 ?] 이 장은 선행 연구 검색 뒤에 채웁니다. 검색하기 전에는 «아무도 안 했다»라고 말하지 않습니다. "
         "우리가 못 한 칸은 ✕ 그대로 둡니다.")
hdr = ["연구 · 제품", "열", "진동", "무게 최적", "실제 운용 하중"]
rws = [["Plettenberg NOVA 4 (제품)", "●", "?", "?", "?"],
       ["Milenin 2025 (FPV 드론 모터 온도 실측)", "●", "?", "?", "?"],
       ["Kim et al. 2013 · Grabowski et al. 2016 (핀 하우징 열전달)", "●", "?", "?", "?"],
       ["[검색으로 찾은 연구 1~2개]", "?", "?", "?", "?"],
       ["우리 (NOVA 4 · 25 kgf)", "●", "●", "●", "●"]]
tb = sl.shapes.add_table(len(rws) + 1, 5, Inches(0.6), Inches(1.7), Inches(12.1), Inches(3.9)).table
tb.columns[0].width = Inches(5.3)
for j in range(1, 5): tb.columns[j].width = Inches(1.7)
for i, row in enumerate([hdr] + rws):
    for j, v in enumerate(row):
        c = tb.cell(i, j); c.text = v; r = c.text_frame.paragraphs[0].runs[0]
        r.font.name = FONT; r.font.size = Pt(13); r.font.bold = (i == 0 or i == len(rws))
        r.font.color.rgb = WHITE if i == 0 else (NAVY if i == len(rws) else INK)
        c.text_frame.paragraphs[0].alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
        c.fill.solid(); c.fill.fore_color.rgb = NAVY if i == 0 else (TINT if i == len(rws) else WHITE)
box(sl, 0.6, 5.85, 12.1, 0.7, fill=WHITE, line=RED)
text(sl, 0.7, 5.85, 11.9, 0.7, "? 칸은 원문 확인 전입니다. 검색으로 확인한 칸만 ● / ✕로 바꿉니다. 우리가 못 한 칸이 있으면 ✕ 그대로 둡니다.",
     size=14, bold=True, color=RED, anchor=MSO_ANCHOR.MIDDLE)
source(sl, "할 일: 「방열핀 최적화 + 고유진동수」, 「motor housing fin vibration」, 「drone motor fin thermal modal」 검색 → 출처 URL과 함께 채움")

# ---------------------------------------------------------------- 8 objective
sl = new("1. 목표 – 100 °C 이하와 1,662 Hz 이상을 지키는 가장 가벼운 핀을 찾는다",
         "[발표 ?] 바꾸는 것은 핀 높이 H, 두께 t, 개수 N 세 가지입니다. 기준은 하우징 최고 온도 100 °C 이하, "
         "가장 낮은 핀 진동수 1,662 Hz 이상이고, 둘 다 통과한 안 중 가장 가벼운 핀을 고릅니다. 핀이 가벼울수록 배달물을 더 싣습니다.")
fin_ring(sl, 2.8, 4.0, 1.25, 0.55, 24)
text(sl, 1.55, 3.75, 2.5, 0.5, "Ø55 × 60.5 mm\n벽 2.75 mm", size=11, color=GRAY, align=PP_ALIGN.CENTER)
text(sl, 0.6, 6.0, 4.4, 0.4, "N (핀 개수) · 일자 판핀, 몸체 길이 전체", size=12, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
text(sl, 5.4, 1.6, 3.5, 0.4, "설계 변수", size=17, bold=True)
var = [("H", "핀 높이", "10 ~ 50 mm (8단계)"), ("t", "핀 두께", "t_min(H) × 1.0 · 1.25 · 1.5"),
       ("N", "핀 개수", "온도를 통과하는 최소 개수 탐색")]
for i, (a, b, c) in enumerate(var):
    y = 2.1 + i * 1.05
    box(sl, 5.4, y, 3.5, 0.9, fill=TINT)
    text(sl, 5.5, y, 0.7, 0.9, a, size=26, bold=True, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
    text(sl, 6.2, y + 0.08, 2.7, 0.4, b, size=14, bold=True)
    text(sl, 6.2, y + 0.45, 2.7, 0.4, c, size=12, color=GRAY)
text(sl, 9.3, 1.6, 3.4, 0.4, "합격 기준", size=17, bold=True)
crit = [("하우징 최고 온도", "≤ 100 °C"), ("가장 낮은 핀 진동수", "≥ 1,662 Hz"), ("핀 무게", "최소"),
        ("열응력 (최경량안)", "안전율 ≥ 1")]
for i, (a, b) in enumerate(crit):
    y = 2.1 + i * 0.8
    box(sl, 9.3, y, 3.4, 0.7, fill=WHITE, line=NAVY)
    text(sl, 9.4, y, 1.8, 0.7, a, size=13, bold=True, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
    text(sl, 11.1, y, 1.55, 0.7, b, size=16, bold=True, color=NAVY, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
box(sl, 5.4, 5.35, 7.3, 0.75, fill=NAVY)
text(sl, 5.5, 5.35, 7.1, 0.75, "23개 (H, t) = 높이 8 × 두께 3 − 겹침 1  →  최소 N  →  가장 가벼운 안",
     size=15, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
source(sl, "출처: 해석계획 1.1~1.3절 · 온도 기준은 제조사 고정자 한계 100 °C를 하우징에 적용(여유 없음) · t_min(H) = 1,662 · H² / 798.8 ≈ 2.08×10⁻³ · H² (mm) · 핀 간격 πD/N − t ≥ 3.3 mm")

# ---------------------------------------------------------------- 9 analysis flow
sl = new("2. 해석 방법 – 온도를 응력으로, 응력을 진동으로 차례로 넘긴다",
         "[발표 ?] 세 해석을 순서대로 연결했습니다. 열해석 온도장을 열응력에 넣고, 그 응력을 예응력 모달에 넣습니다. "
         "23개 설계는 열해석과 모달을 돌리고, 가장 가벼운 안 하나에 열응력과 예응력 모달을 합니다. 해석은 팀 노트북 6대가 대기열로 나눠 돌립니다.")
steps = [("① 얼마나 뜨거워지나?", "하우징 최고 온도", "Steady-State Thermal", "안쪽 열유속 24,163 W/m²\n바깥 대류 h = 49 W/m²K"),
         ("② 늘어나며 얼마나 힘 받나?", "열응력", "Static Structural", "온도장 가져오기\n항복 276 MPa 대비 안전율"),
         ("③ 핀은 1초에 몇 번 떠나?", "가장 낮은 핀 진동수", "(Pre-stressed) Modal", "Cyclic Region, 조화 지수 0 ~ N/2\n예응력: 열응력이 진동수를 바꾸나")]
for i, (a, b, c, d) in enumerate(steps):
    x = 0.6 + i * 4.29
    box(sl, x, 1.55, 3.55, 0.5, fill=NAVY)
    text(sl, x, 1.55, 3.55, 0.5, a, size=16, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    box(sl, x, 2.05, 3.55, 2.2, fill=TINT)
    text(sl, x, 2.25, 3.55, 1.8, d, size=14, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(sl, x, 4.3, 3.55, 0.45, b, size=18, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
    text(sl, x, 4.75, 3.55, 0.3, c, size=11, color=GRAY, align=PP_ALIGN.CENTER)
    if i < 2:
        arrow(sl, x + 3.6, 2.9, 0.6, 0.4)
        text(sl, x + 3.5, 3.35, 0.8, 0.5, ["온도", "넘김"] if i == 0 else ["응력", "넘김"], size=10, color=GRAY, align=PP_ALIGN.CENTER)
box(sl, 0.6, 5.35, 5.9, 1.2, fill=WHITE, line=NAVY)
text(sl, 0.7, 5.4, 5.7, 1.1, [[("설계 23개  ", {"bold": True, "color": NAVY}), ("① 열 + ③ 모달", {})],
                              [("가장 가벼운 안  ", {"bold": True, "color": NAVY}), ("② 열응력 + ③ 예응력 모달", {})]],
     size=14, anchor=MSO_ANCHOR.MIDDLE)
box(sl, 6.8, 5.35, 5.9, 1.2, fill=WHITE, line=RED)
text(sl, 6.9, 5.4, 5.7, 1.1, [[("23개 설계를 팀 노트북 6대가 나눠 계산", {"bold": True, "color": RED})],
                              "자동 대기열: 작업 하나 = 설계 하나, 에너지 수지 자동 검사"], size=14, anchor=MSO_ANCHOR.MIDDLE)
source(sl, "출처: 해석계획 2·6절 · scripts/D_design/README.md · docs/WORKER_GUIDE.md")

# ---------------------------------------------------------------- 10 sector model
sl = new("2. 해석 방법 – 핀 한 장이 든 조각만 풀어 23개 설계를 모두 돌린다",
         "[발표 ?] 하우징은 핀 N장이 똑같이 반복됩니다. 그래서 핀 한 장이 가운데 오는 360/N도 조각만 모델링합니다. "
         "열해석에서 조각 옆면은 대칭이라 단열로 두고, 구조와 모달은 순환 대칭으로 360도 모드를 복원합니다. "
         "학생판은 조각 하나에 6만 4천 절점까지만 풀 수 있어서 이 방법이 필요했습니다.")
fin_ring(sl, 2.6, 4.0, 1.2, 0.55, 24, hi=0)
text(sl, 0.6, 6.0, 4.0, 0.4, "360°/N 조각 = 핀 1장 + 벽 + 앞 덮개", size=13, bold=True, color=RED, align=PP_ALIGN.CENTER)
arrow(sl, 4.75, 3.8, 0.6, 0.4)
pts = [("열해석", "조각 양옆 = 대칭면 → 단열", "발열과 바람이 원주 방향으로 고르므로 정확"),
       ("구조 · 모달", "Cyclic Region (원통 좌표)", "조화 지수 0 ~ N/2로 360° 모드 복원"),
       ("학생판 한도", "조각 64,000 절점", "솔버가 조각을 2개로 복제 → 128,000의 절반"),
       ("앞 덮개", "프로펠러 쪽 Ø55, 두께 2.75 mm", "없으면 자유단 벽이 찌그러지는 모드가 핀 모드와 섞임")]
for i, (a, b, c) in enumerate(pts):
    y = 1.6 + i * 1.2
    box(sl, 5.6, y, 7.1, 1.05, fill=TINT)
    text(sl, 5.7, y, 1.9, 1.05, a, size=15, bold=True, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
    text(sl, 7.6, y + 0.1, 5.0, 0.45, b, size=14, bold=True)
    text(sl, 7.6, y + 0.52, 5.0, 0.45, c, size=12, color=GRAY)
source(sl, "출처: 해석계획 1.2·2.1·3.1·7.5절 · 그림은 개념도 (실제 형상은 Workbench 화면으로 교체)")

# ---------------------------------------------------------------- 11 BCs
sl = new("2. 해석 방법 – 모르는 조건은 더 뜨겁게, 더 불리하게 잡았다",
         "[발표 ?] 바람은 제조사 시험 조건 10 m/s, 층류 평판식으로 h = 49를 넣었습니다. 실제 프로펠러 바람은 난류가 섞여 더 잘 식습니다. "
         "뒤 끝면은 프레임에 붙어 단열로 두었습니다. 구조 쪽은 뒤 벽 끝면만 고정하고 핀 끝면은 자유로 두었습니다. "
         "핀 끝면까지 고정하면 진동수가 높게 나온다는 것을 이전 프로젝트에서 이론값과 비교해 찾았습니다.")
hdr = ["면 · 조건", "넣은 값", "근거", "결과에 주는 방향"]
rws = [["벽 안쪽 면", "열유속 24,163 W/m²", "217 W ÷ (π × 49.5 × 57.75 mm²)", "—"],
       ["바깥 면 전체", "대류 h = 49 W/m²K, 25 °C", "평판 층류, Re_L ≈ 38,700 < 5×10⁵", "더 뜨겁게 (난류면 h ↑)"],
       ["뒤 끝면 (프레임 쪽)", "단열", "프레임에 닿아 공기에 안 드러남", "더 뜨겁게 (약 1 K)"],
       ["재료", "Al 6061-T6, 상온값 고정", "k 167, E 68.9 GPa, α 23.6×10⁻⁶ /K", "—"],
       ["구조 · 모달 구속", "뒤 벽 끝면만 Fixed, 핀 끝면 자유", "핀은 프레임에 결합 안 됨", "진동수를 과대평가하지 않음"]]
tb = sl.shapes.add_table(len(rws) + 1, 4, Inches(0.6), Inches(1.6), Inches(12.1), Inches(4.2)).table
for j, wdt in enumerate((2.4, 3.2, 3.9, 2.6)): tb.columns[j].width = Inches(wdt)
for i, row in enumerate([hdr] + rws):
    for j, v in enumerate(row):
        c = tb.cell(i, j); c.text = v; r = c.text_frame.paragraphs[0].runs[0]
        r.font.name = FONT; r.font.size = Pt(13); r.font.bold = (i == 0 or j == 0)
        r.font.color.rgb = WHITE if i == 0 else (RED if (j == 3 and "더 뜨겁게" in v) else (NAVY if j == 0 else INK))
        c.fill.solid(); c.fill.fore_color.rgb = NAVY if i == 0 else (TINT if j == 0 else WHITE)
box(sl, 0.6, 6.0, 12.1, 0.6, fill=WHITE, line=RED)
text(sl, 0.7, 6.0, 11.9, 0.6, "불리한 가정에서 통과하면 실제로도 통과한다 → h는 Fluent 유동해석으로, 뒤 끝면은 h 49로 바꿔 따로 확인",
     size=14, bold=True, color=RED, anchor=MSO_ANCHOR.MIDDLE)
source(sl, "출처: 해석계획 1.2·2.2~2.4·7.6~7.8·7.11절 · Çengel 표 A-9 (공기 물성) · Incropera 7장 (평판 층류)")

# ---------------------------------------------------------------- 12 M00
sl = new("3. 해석 검증 ① – 메시를 줄여도 답이 안 바뀌는 크기를 먼저 정한다",
         "[발표 ?] 설계 하나(H10·t0.3·N43)를 칸 크기 7단계(2.5 ~ 0.625 mm)로 풀었습니다. "
         "마지막 두 단계 변화가 2 % 이하이고 줄어드는 중이면 수렴으로 봅니다. 그 크기를 23개 설계 전부에 씁니다.")
header_bar(sl, 0.6, 1.55, 12.1, "합격 기준", "마지막 두 단계 변화 ≤ 2 %, 변화량 감소", "2.5 → 0.625 mm, 7단계")
gr = [("하우징 최고 온도", "[°C] vs 절점 수"), ("von Mises (벽 중앙 · 핀 뿌리)", "[MPa] vs 절점 수"),
      ("변위 (앞 끝 · 핀 끝)", "[μm] vs 절점 수"), ("가장 낮은 핀 진동수", "[Hz] vs 절점 수")]
for i, (a, b) in enumerate(gr):
    x = 0.6 + (i % 2) * 6.1; y = 2.2 + (i // 2) * 2.25
    pending(sl, x, y, 6.0, 2.1, f"{a} {b}", "[M00]")
source(sl, "출처: 해석계획 3.2절 · 2.5 / 1.25 / 0.625 mm 세 점으로 Richardson 외삽값과 남은 오차(%)를 함께 적는다")

# ---------------------------------------------------------------- 13 validation
sl = new("3. 해석 검증 ② – 열 수지 · 손계산 · Fluent h · 끝면 가정으로 모델을 확인한다",
         "[발표 ?] 합격 기준을 숫자로 먼저 적고 결과를 맞춰 봤습니다. 기준이 비어 있는 줄은 팀이 정해야 합니다.")
hdr = ["확인", "무엇과 비교", "합격 기준", "결과"]
rws = [["에너지 수지", "대류로 나간 열 vs 넣은 217 / N W", "오차 ≤ 1 %", "[대기]"],
       ["손계산 (열)", "바깥 벽 평균 온도 손계산 vs ANSYS 최고", "[팀 결정]", "[대기]"],
       ["판 식 (진동)", "f = c·t/H² vs 가장 낮은 핀 모드", "[팀 결정]", "[대기]"],
       ["대류계수 h", "Fluent 면 평균 h vs 49", "h ≥ 49면 유지, 작으면 재계산", "[대기]"],
       ["뒤 끝면 가정", "단열 vs h 49", "[팀 결정] (손계산 약 1 K)", "[대기]"]]
tb = sl.shapes.add_table(len(rws) + 1, 4, Inches(0.6), Inches(1.6), Inches(12.1), Inches(4.6)).table
for j, wdt in enumerate((2.3, 4.6, 3.3, 1.9)): tb.columns[j].width = Inches(wdt)
for i, row in enumerate([hdr] + rws):
    for j, v in enumerate(row):
        c = tb.cell(i, j); c.text = v; r = c.text_frame.paragraphs[0].runs[0]
        r.font.name = FONT; r.font.size = Pt(14); r.font.bold = (i == 0 or j == 0)
        r.font.color.rgb = WHITE if i == 0 else (RED if "[" in v else (NAVY if j == 0 else INK))
        c.fill.solid(); c.fill.fore_color.rgb = NAVY if i == 0 else (TINT if j == 0 else WHITE)
source(sl, "출처: 해석계획 2.5·3.2·7.4·7.8절 · scripts/D_design/README.md (자동 검사: 에너지 수지 ≤ 1 %, 절점 ≤ 64,000)")

# ---------------------------------------------------------------- 14 thermal results
sl = new("4. 설계 결과 ① – (H, t)마다 핀이 최소 [N_min]장이면 100 °C 아래다",
         "[발표 ?] 결과가 나오면 채웁니다. 왼쪽은 대표 설계의 온도 분포, 오른쪽은 높이별 최소 핀 수입니다.")
pending(sl, 0.6, 1.6, 5.4, 4.9, "대표 설계 온도 컨투어 (360° 확장)\n최고 온도 위치 표시", "[D]")
pending(sl, 6.3, 1.6, 6.4, 4.9, "그래프: 가로 H [mm], 세로 최소 핀 수 N_min\nt 배율 3개 선 (×1.0 / 1.25 / 1.5)", "[D01~D23]")
source(sl, "넣을 것: ANSYS분석결과/D**_H*_t*/summary.csv (Tmax_C, thermal_pass), images/")

# ---------------------------------------------------------------- 15 modal results
sl = new("4. 설계 결과 ② – 23개 중 [통과 수]개가 1,662 Hz 위에 있다",
         "[발표 ?] 결과가 나오면 채웁니다. 손계산 식이 큰 H에서도 맞는지 함께 봅니다.")
pending(sl, 0.6, 1.6, 5.4, 4.9, "가장 낮은 핀 모드 모양 2~3개\n(조화 지수 표시, 360° 확장)", "[D]")
pending(sl, 6.3, 1.6, 6.4, 4.9, "그래프: 가로 t/H², 세로 가장 낮은 핀 진동수\n손계산 f = c·t/H²와 비교", "[D01~D23]")
source(sl, "넣을 것: ANSYS분석결과/D**/modes.csv (f_fin_min_Hz, 조화 지수) · 모드 수 기준(유효 질량 비)은 팀 결정 필요")

# ---------------------------------------------------------------- 16 lightest
sl = new("4. 설계 결과 ③ – 두 기준을 통과한 가장 가벼운 핀은 [H·t·N], [g]이다",
         "[발표 ?] 결과가 나오면 채웁니다. 핀이 가벼워진 만큼 배달물을 더 싣는다는 처음 이야기로 돌아갑니다.")
pending(sl, 0.6, 1.6, 7.6, 4.9, "판정 지도: 가로 H, 세로 핀 무게\n점 23개 = 통과 / 열 탈락 / 모달 탈락, 최경량안만 강조", "[S01]")
box(sl, 8.5, 1.6, 4.2, 4.9, fill=TINT)
text(sl, 8.6, 1.7, 4.0, 0.5, "최경량안", size=18, bold=True, color=NAVY)
for i, (a, b) in enumerate([("H · t · N", "[ ]"), ("최고 온도", "[ ] °C"), ("가장 낮은 핀 진동수", "[ ] Hz"),
                            ("핀 무게 (모터 1개)", "[ ] g"), ("가장 무거운 통과안 대비", "배달물 +[ ] g")]):
    y = 2.35 + i * 0.8
    text(sl, 8.6, y, 1.9, 0.7, a, size=13, color=GRAY, anchor=MSO_ANCHOR.MIDDLE)
    text(sl, 10.4, y, 2.25, 0.7, b, size=16, bold=True, color=RED, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
source(sl, "넣을 것: ANSYS분석결과/S01_결과모음/ (표, 핀 무게–H 그래프)")

# ---------------------------------------------------------------- 17 conclusion
SL_CONCL = sl = new("5. 결론 – 217 W에서 [H·t·N] 핀이 100 °C · 1,662 Hz를 지키고, 운전 온도 강도도 충분하다",
         "[발표 ?] 가장 가벼운 안을 열응력과 예응력 모달로 다시 봤습니다. 날카로운 모서리 응력은 메시를 줄일수록 계속 커지는 특이점이라 "
         "Path로 평평한 구간 값만 판정합니다. 마지막으로 가정이 결과를 얼마나 바꾸는지 보입니다.")
pending(sl, 0.6, 1.6, 6.0, 3.0, "von Mises 컨투어 + Path 그래프\n(특이점 구간 vs 평평한 구간), 안전율", "[F02]")
pending(sl, 6.8, 1.6, 5.9, 3.0, "민감도 막대: Fluent h, 뒤 끝면 가정이\n최고 온도에 주는 차이 [K] (판정이 바뀌는가)", "[F03 · F04]")
hdr = ["기준", "값", "판정"]
rws = [["하우징 최고 온도 ≤ 100 °C", "[ ] °C", "[ ]"], ["가장 낮은 핀 진동수 ≥ 1,662 Hz", "[ ] Hz", "[ ]"],
       ["열응력 안전율 (항복 276 MPa)", "[ ]", "[ ]"]]
tb = sl.shapes.add_table(4, 3, Inches(0.6), Inches(4.85), Inches(12.1), Inches(1.7)).table
for j, wdt in enumerate((6.1, 3.5, 2.5)): tb.columns[j].width = Inches(wdt)
for i, row in enumerate([hdr] + rws):
    for j, v in enumerate(row):
        c = tb.cell(i, j); c.text = v; r = c.text_frame.paragraphs[0].runs[0]
        r.font.name = FONT; r.font.size = Pt(13); r.font.bold = (i == 0 or j == 0)
        r.font.color.rgb = WHITE if i == 0 else (NAVY if j == 0 else RED)
        c.fill.solid(); c.fill.fore_color.rgb = NAVY if i == 0 else (TINT if j == 0 else WHITE)
source(sl, "Further work: H·t·N 범위를 더 촘촘하게 · 실제 NOVA처럼 축 방향으로 끊긴 핀 비교 · 프로펠러 난류 바람 (Fluent)")

# ---------------------------------------------------------------- 18 thanks
sl = prs.slides.add_slide(L_PLAIN)
text(sl, 0.6, 2.6, 12.1, 1.0, "감사합니다", size=40, bold=True, align=PP_ALIGN.CENTER)
text(sl, 0.6, 3.6, 12.1, 0.6, "Q & A", size=24, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
text(sl, 0.6, 5.2, 12.1, 0.4, "질문 담당: 문제 · 조건 → [ ]   |   메시 · 검증 → [ ]   |   결과 · 설계 선택 → [ ]",
     size=13, color=LGRAY, align=PP_ALIGN.CENTER)

# ---------------------------------------------------------------- 19 references
sl = new("References")
refs = ["[1] Plettenberg Elektromotoren, NOVA 4-30-B8 P20 LW datasheet; NOVA 4 test report (2024-04-08).",
        "[2] M. Drela, “First-Order DC Electric Motor Model,” MIT, 2007.",
        "[3] A. Milenin, “The Impact of FPV Drone Frame Materials on Motor Thermal Conditions,” Processes, 13(10), 3034, 2025.",
        "[4] T. L. Bergman, A. S. Lavine, F. P. Incropera, D. P. DeWitt, Fundamentals of Heat and Mass Transfer, 7th ed., Wiley, 2011.",
        "[5] Y. A. Çengel, Heat and Mass Transfer, Table A-9 (properties of air).",
        "[6] H. J. Kim et al., “Experimental study on natural convection heat transfer from horizontal cylinders with longitudinal plate fins,” J. Mech. Sci. Technol., 27(2), 593–599, 2013.",
        "[7] ANSYS Inc., ANSYS 2026 R1 Documentation (Cyclic Symmetry, SOLID186, Mesh Metrics).",
        "[8] MSDE327 lecture notes, Wk10-3 2D simulation (stress singularity), 2026.",
        "[ ] 2f_e 주 가진 근거 [R15] — 원문 확인 후 추가"]
text(sl, 0.6, 1.6, 12.1, 5.2, refs, size=13)

# ---------------------------------------------------------------- 20 appendix divider
sl = prs.slides.add_slide(L_PLAIN)
text(sl, 0.6, 2.7, 12.1, 0.9, "Appendix", size=36, bold=True, align=PP_ALIGN.CENTER)
text(sl, 0.6, 3.6, 12.1, 0.5, "질의응답 자료", size=18, color=GRAY, align=PP_ALIGN.CENTER)
text(sl, 0.6, 4.3, 12.1, 0.5, "A1 가진 기준 1,662 Hz   ·   A2 뒤 끝면 단열   ·   A3 층류 가정   ·   A4 벽 두께 2.75 mm",
     size=15, color=NAVY, align=PP_ALIGN.CENTER)

# ---------------------------------------------------------------- 21-24 appendix cards
qa = [("A1. 가진 기준 1,662 Hz는 어떻게 정했나",
       [("극 수 (제조사)", "20극 → 10극쌍"), ("전기 주파수", "f_e = 10 × 3,835 / 60 = 639 Hz"),
        ("주 가진 (가정)", "2f_e = 1,278 Hz"), ("여유 (가정)", "1.3 × 2f_e = 1,662 Hz")],
       "극 수는 제조사 값, «2f_e가 주 가진»과 1.3배는 문헌 가정 — [R15] 원문 확인 필요"),
      ("A2. 뒤 끝면을 왜 단열로 두었나",
       [("이유", "프레임에 붙어 공기에 드러나지 않음"), ("방향", "열이 전부 핀으로 → 더 뜨겁게 (보수 쪽)"),
        ("크기", "뒤 끝면 ≈ 전체 방열 면적의 1.4 %"), ("손계산", "단열 99.2 °C vs h 49 98.1 °C (약 1 K)")],
       "최경량안으로 F04에서 다시 확인"),
      ("A3. 층류 가정이 맞나",
       [("레이놀즈 수", "Re_L = 10 × 0.0605 / 1.562×10⁻⁵ ≈ 38,700"), ("천이 기준", "5×10⁵ → 층류"),
        ("실제", "프로펠러 난류가 섞여 h가 더 큼"), ("방향", "층류 가정 = 덜 식음 (보수 쪽)")],
       "Fluent로 h 확인 (F03). h ≥ 49면 결과 유지"),
      ("A4. 벽 두께 2.75 mm는 어디서 왔나",
       [("도면", "Ø55 · Ø79 · 60.5 mm만 있음, 안지름 없음"), ("가정", "이전 설계 벽/지름 비 0.05 × 55 mm"),
        ("온도 영향", "217 W가 벽을 지나는 온도 차 약 0.4 K"), ("주 영향", "응력과 모드")],
       "공개 자료를 찾지 못해 가정으로 표시")]
for title, rows, foot in qa:
    sl = new(title)
    for i, (a, b) in enumerate(rows):
        y = 1.7 + i * 1.0
        box(sl, 0.6, y, 3.4, 0.85, fill=NAVY)
        text(sl, 0.7, y, 3.2, 0.85, a, size=15, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
        box(sl, 4.0, y, 8.7, 0.85, fill=TINT)
        text(sl, 4.15, y, 8.5, 0.85, b, size=16, anchor=MSO_ANCHOR.MIDDLE)
    box(sl, 0.6, 5.85, 12.1, 0.65, fill=WHITE, line=RED)
    text(sl, 0.7, 5.85, 11.9, 0.65, foot, size=14, bold=True, color=RED, anchor=MSO_ANCHOR.MIDDLE)
    source(sl, "출처: 해석계획 7.1·7.2·7.6·7.8절")

ids = list(sldIdLst)
iN, iC = prs.slides.index(SL_NOVA), prs.slides.index(SL_CHAIN)
iD, iK = prs.slides.index(SL_DIFF), prs.slides.index(SL_CONCL)
order = list(range(len(ids)))
order.remove(iN); order.insert(order.index(iC), iN)
order.remove(iD); order.insert(order.index(iK) + 1, iD)
for el in ids: sldIdLst.remove(el)
for i in order: sldIdLst.append(ids[i])
prs.save(OUT)
print("saved", OUT, len(prs.slides), "slides")
