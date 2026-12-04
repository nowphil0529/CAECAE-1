# -*- coding: utf-8 -*-
"""Build the Word skeleton of the integrated report (이재필 통합안).

Styles and the cover page come from the previous CAECAE report (참고_이전보고서/*.docx).
Body = headings from 01_리포트_흐름_구상.md + grey Korean writing notes + figure/table caption slots.
Sentences are written by the team (Copykiller); this script writes no report prose.

    python3 build_word_skeleton.py            -> CAE_Report_NOVA4_통합안_v1.docx (next to this file)
"""
import copy
import os
import sys

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "참고_이전보고서", "MSDE327_Report_Draft_KO_CAECAE_2026-12-04.docx")
OUT = os.path.join(HERE, sys.argv[1] if len(sys.argv) > 1 else "CAE_Report_NOVA4_통합안_v1.docx")
COVER_LAST = 18          # paragraphs 0..18 of the template are the cover page
GREY = RGBColor(0x80, 0x80, 0x80)
RED = RGBColor(0xC0, 0x00, 0x00)

d = docx.Document(TEMPLATE)
body = d.element.body

# ---- keep the cover, drop everything after it (keep the final section properties)
cover_end = d.paragraphs[COVER_LAST]._p
drop, after = [], False
for el in list(body):
    if after and el.tag != qn("w:sectPr"):
        drop.append(el)
    if el is cover_end:
        after = True
for el in drop:
    body.remove(el)

# ---- cover text: same title as the team v1 report
def set_text(p, text):
    runs = p.runs
    if not runs:
        p.add_run(text)
        return
    runs[0].text = text
    for r in runs[1:]:
        r.text = ""

P = d.paragraphs
set_text(P[1], "MSDE 327_ Computer Aided Engineering")
set_text(P[3], "Thermal and Modal Design of the Flat Fins on a Delivery-Drone Motor Housing\n"
               "(Plettenberg NOVA 4, 25 kgf take-off weight)")
set_text(P[17], "6th December 2026")


# ---- helpers
def para(text="", style=None, align=None):
    p = d.add_paragraph(text, style=style)
    if align:
        p.alignment = align
    return p


def note(*lines):
    """Grey italic Korean writing note. Delete before submission."""
    for ln in lines:
        p = d.add_paragraph()
        r = p.add_run("※ " + ln)
        r.italic = True
        r.font.size = Pt(9)
        r.font.color.rgb = GREY


def pending(text):
    p = d.add_paragraph()
    r = p.add_run("[PENDING: %s]" % text)
    r.font.color.rgb = RED
    return p


def slot(kind, num, caption, src):
    """Empty picture/table slot + caption (English) + grey source note."""
    p = d.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("[%s %s 자리 — 출처: %s]" % (kind, num, src))
    r.font.color.rgb = RED
    r.font.size = Pt(9)
    c = d.add_paragraph("<%s %s. %s>" % ("Figure" if kind == "그림" else "Table", num, caption),
                        style="Caption")
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER


def body_slot():
    p = d.add_paragraph()
    r = p.add_run("(본문: 팀이 작성)")
    r.font.color.rgb = GREY
    r.font.size = Pt(9)


def page_break():
    d.add_paragraph().add_run().add_break(docx.enum.text.WD_BREAK.PAGE)


def toc():
    p = d.add_paragraph()
    r = p.add_run()
    for tag, txt in (("begin", None), (None, 'TOC \\o "1-2" \\h \\z \\u'), ("separate", None), (None, None), ("end", None)):
        if tag:
            f = OxmlElement("w:fldChar")
            f.set(qn("w:fldCharType"), tag)
            r._r.append(f)
        elif txt:
            t = OxmlElement("w:instrText")
            t.set(qn("xml:space"), "preserve")
            t.text = txt
            r._r.append(t)
        else:
            t = OxmlElement("w:t")
            t.text = "목차: Word에서 마우스 오른쪽 → 필드 업데이트"
            r._r.append(t)


# ---- legend + contents
page_break()
note("이 파일은 큰 틀이다 (이재필 통합안 v1, 2026-12-04). 구성 근거: report/통합안_이재필/01_리포트_흐름_구상.md",
     "회색 ※ 줄 = 작성 메모 (제출 전 전부 삭제). 빨간 [PENDING] / [그림·표 자리] = 결과·자료가 들어갈 곳.",
     "본문 문장은 팀이 직접 쓴다 (Copykiller GPT 검사). 숫자 원본: docs/해석계획/ANSYS_해석계획.md, ANSYS분석결과/.",
     "쪽 예산 (본문 12쪽): 1 Summary 0.75 / 2 Intro 1 / 3 Theory 1 / 4 Conditions 1.5 / 5 FE model 2.5 / 6 Results 4.75 / 7 Conclusion 0.5")
para("Contents", style="Heading 1")
toc()
page_break()

# ---- 1 Summary
para("1. Summary", style="Heading 1")
note("마지막에 쓴다. 순서: 문제(25 kgf, 217 W, H·t·N 상충) → 목표(≤100 °C, ≥1,662 Hz, 핀 무게 최소) → 방법(23개로 축소 + N 탐색, 열→정적→예응력 모달, 순환 대칭) → 검증 → 결과 → 시사점(무게 = 배달물).")
pending("S01, F02: 최경량안 H·t·N, Tmax, f_min, 핀 무게, 안전율")
body_slot()

# ---- 2 Introduction
para("2. Introduction", style="Heading 1")
para("2.1 Project background", style="Heading 2")
note("배달 하중↑ → 추력 ∝ rpm² → 토크·전류 → I²R 발열. 하우징 핀이 열을 공기로 낸다.")
body_slot()
para("2.2 Identifying problem", style="Heading 2")
note("실제 제품 Plettenberg NOVA 4 (인러너, 겉몸체 고정 → 바깥 핀, 고정자 한계 100 °C, 최대 추력 12.5 kg, 20극).",
     "극한 조건: 25 kgf → 모터당 6.25 kgf = 최대 추력의 50 %를 호버 내내. 발열 217 W = 30 A 시험 손실 47.2 W의 약 4.6배.",
     "상충: 높이↑ 냉각↑ 진동수↓ (f ∝ t/H²) → 2f_e = 1,278 Hz 공진 위험. 두께↑ 무게↑ → 배달물과 맞바꿈.")
slot("그림", 1, "Problem: NOVA 4 motor, load chain from 25 kgf to 217 W, and the vibration risk of tall thin fins",
     "자료표 사진 + 15초 영상 장면 (02_자료목록 F1)")
body_slot()
para("2.3 Previous work", style="Heading 2")
note("선행연구: Kim 2013 (핀 원통 대류), Milenin 2025 (드론 모터 온도 실측), [선행연구 검색 뒤].",
     "우리 이전 연구(CAECAE)에서 배운 두 가지: ① h 가정(15)이 실제(6.0)보다 2.5배 낙관 → 이번엔 h를 유동 조건에서 유도하고 Fluent로 확인 ② 핀 진동수는 t/H², N 영향 거의 없음 → 이번엔 두께를 진동식으로 먼저 정함.")
body_slot()
para("2.4 Objectives and methodology", style="Heading 2")
note("기준 3개, 해석 흐름(열 → 정적 → 예응력 모달 + Fluent h), 23개 설계, 장 구성 한 줄.")
slot("그림", 2, "Analysis flow: design-space reduction, design analyses and checks on the lightest design",
     "흐름도 (새로 그림)")
body_slot()

# ---- 3 Theory
para("3. Theory", style="Heading 1")
note("식마다 번호와 기호 설명, '어디에 쓰는지' 한 줄. 이전 보고서 3장 형식.",
     "(1) T = W/k, T = C_T ρ n² D⁴  (2) Q_τ = K_t I, 손실 I²R(T) + I₀V  (3) ∇·(k∇T) = 0, q = h(T − T∞)",
     "(4) Nu = 0.664 Re^½ Pr^⅓, δ ≈ 5L/√Re  (5) m = √(2h/kt), η = tanh(mH)/(mH)  (6) Ku = F_th, σ = −EαΔT",
     "(7) (K + K_σ − ω²M)φ = 0  (8) 순환 대칭 u_high = u_low·e^(i2πk/N), k = 0…N/2",
     "(9) f₁ = (1.875²/2π)(t/H²)√(E/12ρ) → 보정 f = c·t/H², c = 798.8 m/s  (10) f_e = p·rpm/60, 기준 1.3 × 2f_e  (11) Richardson")
pending("식 입력: Word 수식 또는 report/figs_v1/eq*.png (구의림)")
body_slot()

# ---- 4 Conditions and design space
para("4. Design Conditions and Design Space", style="Heading 1")
para("4.1 Load chain", style="Heading 2")
note("25 kgf → 61.3 N → 3,835 rpm (C_T 0.13 가정) → 2.24 Nm, 69 A → 217 W → 24,163 W/m². 10 m/s → Re 33,600~38,700 층류 → h = 49 W/m²K.",
     "가정 3개를 '보수 쪽'으로 정리: 층류, 뒤 끝면 단열, C_T 일정. 217 W의 R·I₀ 근거는 [확인 필요].")
slot("표", 1, "Load chain from take-off weight to boundary conditions", "tables/T1_load_chain.csv")
body_slot()
para("4.2 Acceptance criteria", style="Heading 2")
note("Tmax ≤ 100 °C (제조사 고정자 한계) / 핀 모드 ≥ 1.3 × 2f_e = 1,662 Hz (20극 = 제조사 값, 2f_e·1.3 = 가정) / 몸통 모드 제외 이유 / 통과안 중 핀 무게 최소.")
slot("표", 2, "Design conditions and acceptance criteria", "tables/T2_criteria.csv")
body_slot()
para("4.3 Design space", style="Heading 2")
note("이번 연구 방법의 핵심. 이전: 27개 격자 전수 → 이번: 공식으로 23개 + 통과 경계만 탐색.",
     "① H 10~50 mm 8수준 ② t_min = 2.08×10⁻³H² (식 9에 1,662 Hz), ×1.0/1.25/1.5 → 23쌍 ③ N₀ = 식 (5) 열 손계산 ④ ANSYS: N₀, N₀+2 → N₀+1 / 아래 / 위 → 통과 최소 N (간격 < 3.3 mm면 열 탈락) ⑤ 최소 N으로 모달 1회.",
     "손계산 예측: t ∝ H²이면 η 일정 → N·H 일정 → 핀 무게 ∝ H².")
slot("그림", 3, "Design space: (a) fin thickness from the frequency criterion for each height, (b) search for the minimum fin number",
     "data/design_space.csv + 흐름도 (02_자료목록 F2)")
body_slot()

# ---- 5 FE model
para("5. Finite Element Model", style="Heading 1")
para("5.1 3D model (CAD)", style="Heading 2")
note("도면 치수 Ø55 × 60.5, 가정은 벽 2.75 mm 하나. 앞 덮개 이유(자유단 찌그러짐 모드), 필렛 없음, 뒤 끝면에 핀 뿌리 선 새김, SpaceClaim 정확 부피로 질량.")
slot("그림", 4, "CAD model: (a) full housing, (b) 360°/N sector with the front cover, (c) design variables H, t, N",
     "SpaceClaim/Workbench 캡처 (F4)")
body_slot()
para("5.2 Loads, boundary conditions and symmetry", style="Heading 2")
note("열: 안쪽 24,163 W/m², 바깥 h 49 / 25 °C, 뒤 끝면·덮개 안쪽·조각 옆면 단열. 구조·모달: 뒤 '벽' 끝면만 Fixed, 핀 끝면 자유, Cyclic Region.",
     "대칭 근거: 이전 연구는 중력(자연대류) 때문에 핀 단위 대칭을 못 썼다 → 이번엔 강제 축방향 흐름이라 쓸 수 있다. 핀 끝면 고정 시 진동수 과대 (해석계획 7.11).")
slot("그림", 5, "Boundary conditions: (a) thermal, (b) structural and modal with cyclic symmetry",
     "Mechanical 캡처 (F5)")
body_slot()
para("5.3 Mesh design and convergence", style="Heading 2")
note("기본 메시 (M00 확정): 1.25 mm, 핀 두께 max(2, ⌈t/1.25⌉)칸, 모든 모서리 Hard, SOLID186 2차 육면체 MultiZone, 조각 ≤ 64,000 절점.",
     "1.25 mm vs Richardson 외삽: Tmax −0.02 K, 핀 모드 +0.44 % → 1,670 Hz 미만 설계는 촘촘한 메시로 재확인. 세부: 03_메시_설정과_품질.md")
slot("그림", 6, "Mesh of the sector model: (a) whole sector, (b) fin close-up, (c) skewness", "M00 결과 폴더 (F6)")
slot("그림", 7, "Mesh convergence: maximum temperature, stress, displacement and lowest fin frequency vs number of nodes",
     "ANSYS분석결과/M00_메시수렴_H10_t0.3_N43 (F7)")
slot("표", 3, "Mesh settings, quality and convergence", "M00 (T3)")
body_slot()
para("5.4 FE model validation", style="Heading 2")
note("기준 숫자를 결과보다 먼저. V0 에너지 수지 ≤ 1 % / 메시 ≤ 2 %, V1 1D 핀 이론 (제안), V2 Fluent h ≥ 49, V3 순환 대칭 vs 360° (제안).")
slot("표", 4, "FE model validation", "M00, F03, (V1, V3) (T4)")
body_slot()

# ---- 6 Results
para("6. Analysis Results and Discussion", style="Heading 1")
note("소제목은 결론 문장으로 (결과 뒤 숫자를 넣어 고친다).")
para("6.1 Thermal analysis", style="Heading 2")
pending("D01~D23: 설계별 N_min, Tmax, 열 탈락 여부")
note("손계산 N₀ 대비 ANSYS N_min 방향과 크기, Tmax 위치(뒤 끝면 쪽?), 간격 3.3 mm 근처 설계.")
slot("그림", 8, "Temperature of representative designs (same colour range 25–100 °C)", "D 결과 images, 색 범위 고정 그림 (F8)")
slot("그림", 9, "Minimum fin number N_min vs fin height for each thickness factor", "data/D_all.csv (F9)")
body_slot()
para("6.2 Modal analysis", style="Heading 2")
pending("D01~D23: 가장 낮은 핀 모드, 조화 지수, 통과/모달 탈락 수")
note("판 식이 맞는 범위와 어긋나는 이유(뿌리·벽 변형, 핀 두께/벽 두께 비). 이전 보고서 5.5(1)과 같은 현상인지. 모달 탈락 처리 규칙, 모드 수 기준 한계.")
slot("그림", 10, "Lowest fin modes (sector expanded to 360°, harmonic index shown)", "D images/mode_*.png (F10)")
slot("그림", 11, "Lowest fin frequency from FE vs plate formula", "data/D_all.csv (F11)")
body_slot()
para("6.3 Design selection", style="Heading 2")
pending("S01: 최경량안")
note("선정 논리를 단계로 (첫째… 넷째…). 핀 무게 ∝ H² 예측이 맞았나, 간격 한계가 최적을 막았나.")
slot("그림", 12, "Fin mass vs fin height of all designs by result (pass / thermal fail / modal fail)", "S01 (F12)")
slot("표", 5, "Candidate designs", "S01 (T5)")
body_slot()
para("6.4 Static structural and pre-stressed modal analysis", style="Heading 2")
pending("F02: von Mises (벽 중앙, 핀 뿌리), 안전율, 필렛 R = 0.5t / R = t 비교, 예응력 진동수 변화")
note("하중 = 열해석 온도장 가져오기 (이전: 균일 온도). 특이점은 Path·세분화로 분리 (강의자료 Wk10-3).")
slot("그림", 13, "Thermal stress of the lightest design: (a) von Mises, (b) converging mid-wall vs diverging corner", "F02 (F13)")
body_slot()
para("6.5 Sensitivity to the assumptions", style="Heading 2")
pending("F03 Fluent h, F04 뒤 끝면, (F05)")
slot("그림", 14, "Change of maximum temperature with the convection coefficient and the rear-face condition", "F03, F04 (F14)")
body_slot()
para("6.6 Discussion", style="Heading 2")
note("① 무엇이 온도·진동수를 정했나 (N·H·η vs t/H²) ② 손계산 vs FEM (표 6) ③ 이전 프로젝트와 비교 (조건·기준·방법·결과) ④ 무게와 배달물, 한계.")
slot("표", 6, "Hand calculation vs FE results", "S01 + data/design_space.csv (T6)")
body_slot()

# ---- 7 Conclusion
para("7. Conclusion", style="Heading 1")
slot("표", 7, "Final assessment", "S01, F02 (T7)")
note("번호 결론 4~5개 + 향후 과제 2줄 (토막 핀, 비균일 하강기류, 실물 시험).")
body_slot()

# ---- references + appendices
page_break()
para("References", style="Heading 1")
note("번호 스타일. 후보: NOVA 4 datasheet·test report, Milenin 2025, Kim 2013, Incropera, Drela, Gieras(2f_e), ANSYS Help, 강의자료. 쪽수 확인 후.")
para("Appendix", style="Heading 1")
for t, n in (("Appendix A. Basis of the conditions and changes from the plan", "25 kgf 사슬 상세, 2f_e, 구속 변경, 모드 수 기준"),
             ("Appendix B. Fluent check of the convection coefficient", "F03 영역·메시·단면 그림·면별 h"),
             ("Appendix C. All design results", "T8 열 (돌린 N 전부), T9 모달"),
             ("Appendix D. Campbell diagram", "rpm 범위 [확인 필요]"),
             ("Appendix E. Symmetry and mesh design details", "03_메시_설정과_품질.md, 품질 5지표 표, 히스토그램"),
             ("Appendix F. Material properties", "tables/T11_materials.csv")):
    para(t, style="Heading 2")
    note(n)

# ---- drop images/objects of the deleted template body (keep only relationships still referenced)
xml = d.element.xml
for rid, rel in list(d.part.rels.items()):
    if rel.reltype.endswith(("/image", "/oleObject", "/package", "/chart")) and ('"%s"' % rid) not in xml:
        del d.part.rels[rid]

d.save(OUT)
print("saved", OUT)
