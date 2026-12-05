# -*- coding: utf-8 -*-
"""Writes 그림_목록.md: every PNG in the repo that can go into the report, by folder, with thumbnails (GitHub view)."""
import os, re, glob
from urllib.parse import quote
R = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(R, "report/통합안_이재필/그림_목록.md")
def link(p): return quote("../../" + p)
def img(p, w=170): return '<img src="%s" width="%d">' % (link(p), w)
def desc(n):
    rules = [
     (r"fig_bc_heat_flux", "경계조건: 벽 안쪽 열유속"), (r"fig_bc_convection", "경계조건: 바깥 면 대류"),
     (r"fig_bc_fixed", "경계조건: 뒤 벽 끝면 고정"), (r"fig_cyclic", "순환 대칭 Low/High 면"),
     (r"fig_sector_geometry", "360°/N 조각 형상"), (r"fig_symmetry_sector", "대칭 조각 설명 그림"),
     (r"element_quality_front", "메시 품질(Element Quality), 앞쪽"), (r"element_quality_rear", "메시 품질, 뒤쪽"),
     (r"element_quality", "메시 품질(Element Quality)"), (r"skewness_front", "Skewness, 앞쪽"), (r"skewness_rear", "Skewness, 뒤쪽"),
     (r"skewness", "Skewness"), (r"fin_root_closeup", "핀 뿌리 메시 확대"),
     (r"closeup_mesh", "핀 뿌리 메시 확대 (뒤 끝)"), (r"closeup_seqv", "핀 뿌리 응력 확대 (뒤 끝)"),
     (r"mesh_rear_section", "뒤 끝 단면 메시"), (r"_mesh\.png$", "메시"),
     (r"seqv_averaged", "von Mises 응력 (절점 평균)"), (r"seqv_unaveraged", "von Mises 응력 (비평균)"),
     (r"temperature", "온도 분포"), (r"deformation", "열변형"),
     (r"prestress_HI0_(\d+)Hz", "가장 낮은 핀 모드, 예응력 있음 (\\1 Hz)"), (r"free_HI0_(\d+)Hz", "가장 낮은 핀 모드, 예응력 없음 (\\1 Hz)"),
     (r"mode_lowest_fin_HI0_(\d+)Hz", "가장 낮은 핀 모드 (\\1 Hz)"),
     (r"conv_1", "수렴: 최고 온도"), (r"conv_2b", "수렴: 모델 최대 응력"), (r"conv_2_", "수렴: 단면 응력"),
     (r"conv_3", "수렴: 변위"), (r"conv_4", "수렴: 진동수"), (r"conv_5", "수렴: 메시 품질"),
     (r"F9_", "N_min–H (S01, 1,662 Hz 판)"), (r"F11_", "FEM–판 식 (S01, 1,662 Hz 판)"), (r"F12_", "판정 지도 (S01, 1,662 Hz 판)")]
    for pat, d in rules:
        m = re.search(pat, n)
        if m: return m.expand(d)
    return ""
def level(n):
    m = re.match(r"(L[\d.]+|R[\d.]+_(?:F\d+|L[\d.]+))_", n)
    if not m: return ""
    s = m.group(1)
    if s.startswith("L"): return "메시 %s mm" % s[1:]
    r, f = s.split("_"); return "필렛 R %s mm, %s" % (r[1:], ("원호 %s칸" % f[1:]) if f.startswith("F") else "필렛 없음")
L = []
L += ["# 리포트에 넣을 수 있는 그림 목록", "",
      "> 저장소 안의 그림(PNG)을 폴더별로 모았다. 작은 그림을 누르면 원본이 열린다. Word에 넣을 때는 GitHub에서 원본을 내려받거나, 맥에서는 `~/Desktop/2026-2/CAE/CAECAE-1/` 아래 같은 경로에서 바로 넣으면 된다.",
      "> 만든 날: 2026-12-06. 그림이 늘면 `python3 report/통합안_이재필/make_figure_list.py`로 다시 만든다.", "",
      "## 1. 리포트용으로 만든 그림 (Teams v5 = 31.5 kgf, 2,134 Hz, 설계 24개)", "",
      "`report/통합안_이재필/figures/31.5kgf/` — `figures/make_report_figures.py 31.5`로 만든 그림. **Teams v5에는 이 그림이 지금 들어가 있다.**", "",
      "| 리포트 번호 | 파일 | 내용 | 미리보기 |", "|---|---|---|---|"]
F = [("Fig. 1", "01_intro/fig1_flow.png", "해석 흐름도 ①~⑧"), ("Fig. 2", "01_intro/fig2_design_space.png", "(a) 설계 24개와 t_min(H) 곡선, (b) 손계산 핀 무게"),
     ("Fig. 3", "03_model/fig3_model.png", "(a) 옆모습 (b) 앞모습·조각 (c) Mechanical 조각 (d) 단면·설계 변수"),
     ("Fig. 4", "03_model/fig4_bc.png", "경계조건 4장 묶음 (열유속, 대류, 고정, 순환 대칭)"),
     ("Fig. 5", "04_mesh/fig5_mesh.png", "(a) 1.25 mm 메시 (b) 온도 수렴 (c) 진동수 수렴"),
     ("Fig. 7", "06_thermal/fig7_nmin_vs_H.png", "N_min–H, 손계산 N₀ 비교"),
     ("Fig. 9", "07_modal/fig9_fem_vs_plate.png", "(a) FEM–판 식, 기준선 2,134 Hz (b) 비율–H"),
     ("Fig. 10", "08_selection/fig10_selection_map.png", "판정 지도: 통과 8, 탈락 16"),
     ("Fig. 11", "09_stress/fig11_thermal_stress.png", "(a) 응력 분포 (b) 경로 3메시 (c) 필렛 비교")]
for no, f, d in F:
    p = "report/통합안_이재필/figures/31.5kgf/" + f
    L.append("| %s | [%s](%s) | %s | %s |" % (no, os.path.basename(f), link(p), d, img(p, 220)))
L += ["", "Fig. 6, 8은 아래 F02 폴더의 `L1.25_temperature.png`, `L1.25_mode_lowest_fin_free_HI0_2547Hz.png`를 그대로 쓴다.", "",
      "`report/통합안_이재필/figures/` 바로 아래(01_intro … 09_stress)는 **25 kgf·1,662 Hz·23개 판**(저장소 v5)이다. Teams v5에는 쓰지 않는다.", ""]
L += ["## 2. 해석 결과 폴더의 원본 그림 (ANSYS 화면)", ""]
secs = [("M00_메시수렴_H10_t0.3_N43", "메시 수렴 (D01 형상, 7단계). 경계조건·메시 품질 그림, 수렴 그래프"),
        ("F02_열응력_예응력모달_D01_H10_t0.3_N43", "선정 설계 D01: 온도, 열응력, 예응력 모달 (메시 3단계)"),
        ("F02_필렛비교_D01_H10_t0.3_N43", "D01 핀 뿌리 필렛 R 0.15 / 0.3 mm 비교"),
        ("S01_결과모음", "설계 전체 그래프 (주의: 1,662 Hz 기준 판, Teams v5에는 1절 그림을 쓴다)")]
for d, about in secs:
    fs = sorted(glob.glob(os.path.join(R, "ANSYS분석결과", d, "**", "*.png"), recursive=True))
    L += ["### %s" % d, "", about + " — %d장" % len(fs), "", "| 파일 | 조건 | 내용 | 미리보기 |", "|---|---|---|---|"]
    for f in fs:
        rel = os.path.relpath(f, R); n = os.path.basename(f)
        L.append("| [%s](%s) | %s | %s | %s |" % (n, link(rel), level(n), desc(n), img(rel)))
    L.append("")
L += ["### D01 ~ D24 설계 폴더", "",
      "폴더마다 같은 규칙의 그림이 있다. `images/thermal_N<핀 개수>_temperature.png` (온도), `images/thermal_N<핀 개수>_mesh.png` (메시), "
      "`images/mode_HI<조화 지수>_m01_<진동수>Hz.png` (조화 지수마다 가장 낮은 모드). 굵은 글씨 N이 N_min이다.", "",
      "| 폴더 | 온도·메시 그림이 있는 핀 개수 | 모드 그림 (조화 지수: 진동수 Hz) | N_min 온도 미리보기 |", "|---|---|---|---|"]
import csv
dall = {r["id"]: r for r in csv.DictReader(open(os.path.join(R, "ANSYS분석결과/S01_결과모음/D_all.csv"), encoding="utf-8-sig"))}
for d in sorted(glob.glob(os.path.join(R, "ANSYS분석결과", "D[0-9][0-9]_*"))):
    name = os.path.basename(d); did = name[:3]
    nmin = dall.get(did, {}).get("N_min", "")
    ns = sorted({int(m.group(1)) for f in glob.glob(d + "/images/thermal_N*_temperature.png") for m in [re.search(r"N(\d+)_", f)]})
    modes = sorted(glob.glob(d + "/images/mode_HI*.png"))
    mtxt = ", ".join("%d: %s" % (int(re.search(r"HI(\d+)", m).group(1)), re.search(r"_(\d+)Hz", m).group(1)) for m in modes)
    nst = ", ".join(("**%d**" % n) if str(n) == nmin else str(n) for n in ns)
    t = "%s/images/thermal_N%s_temperature.png" % (os.path.relpath(d, R), nmin)
    L.append("| [%s](%s) | %s | %s | %s |" % (name, link(os.path.relpath(d, R)), nst, mtxt, img(t, 140) if os.path.exists(os.path.join(R, t)) else ""))
open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
print(OUT, len(L))
