# -*- coding: utf-8 -*-
"""Report figures for draft v5 (h = 49 assumption, Fluent not used).
    python make_report_figures.py          # repo draft v5: 25 kgf, criterion 1,662 Hz, 23 designs -> figures/<section>/
    python make_report_figures.py 31.5     # Teams draft v5: 31.5 kgf, criterion 2,134 Hz, 24 designs (with D24)
                                           #   -> figures/31.5kgf/<section>/
Reads ANSYS분석결과/ (M00, S01 D_all.csv, F02, F02 fillet) and data/design_space.csv, writes PNGs into figures/<section>/.
Design figures use D01-D23 only (D24 is an out-of-rule check, not part of the main 23-design grid).
"""
import csv, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from matplotlib.patches import Rectangle, FancyBboxPatch, Wedge, Circle, Polygon
import numpy as np

plt.rcParams["font.family"] = ["Malgun Gothic", "Apple SD Gothic Neo", "NanumGothic"]
plt.rcParams["axes.unicode_minus"] = False
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
RES = os.path.join(ROOT, u"ANSYS분석결과")
M00 = os.path.join(RES, u"M00_메시수렴_H10_t0.3_N43")
F02 = os.path.join(RES, u"F02_열응력_예응력모달_D01_H10_t0.3_N43")
FIL = os.path.join(RES, u"F02_필렛비교_D01_H10_t0.3_N43")
CASE = sys.argv[1] if len(sys.argv) > 1 else "25"
W315 = CASE == "31.5"
IDS = ["D%02d" % i for i in range(1, 25 if W315 else 24)]
NDES = len(IDS)
FACT = [("x1.0", u"×1.0", "#1f77b4", "o"), ("x1.25", u"×1.25", "#ff7f0e", "s"), ("x1.5", u"×1.5", "#2ca02c", "^")]
F_CRIT = 2134.0 if W315 else 1662.0
FC = "{:,.0f}".format(F_CRIT)


def rd(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def out(sec, name):
    d = os.path.join(HERE, "31.5kgf", sec) if W315 else os.path.join(HERE, sec)
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, name)


def fl(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def factors(r):
    # In the 23-design grid D01 is both x1.0 and x1.25 (both round up to 0.3 mm); with D24 (H10 t0.2) D01 is x1.25 only
    return ["x1.0", "x1.25"] if r["id"] == "D01" and not W315 else [x.strip() for x in r["t_factor"].split("/")]


def crop(img, box):  # box = (x0, y0, x1, y1) in pixels
    x0, y0, x1, y1 = box
    return img[y0:y1, x0:x1]


def tag(ax, s):
    ax.text(0.0, 1.02, s, transform=ax.transAxes, fontsize=11, fontweight="bold", va="bottom")


hand = {r["id"]: r for r in rd(os.path.join(HERE, "..", "data", "design_space.csv"))}
dall = {r["id"]: r for r in rd(os.path.join(RES, u"S01_결과모음", "D_all.csv"))}

# ---------------------------------------------------------------- Fig 1 analysis flow
fig, ax = plt.subplots(figsize=(12, 6.2))
ax.set_xlim(0, 120); ax.set_ylim(0, 62); ax.axis("off")


def box(x, y, w, h, title, body, fc):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2", fc=fc, ec="#444", lw=1))
    ax.text(x + w / 2, y + h - 1.6, title, ha="center", va="top", fontsize=10, fontweight="bold")
    ax.text(x + w / 2, y + h - 5.2, body, ha="center", va="top", fontsize=8.3, linespacing=1.45)


def arrow(x0, y0, x1, y1):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", lw=1.4, color="#333"))


C1, C2, C3, C4 = "#e8f0fa", "#fdf1e2", "#e9f5e9", "#f4e9f5"
if W315:
    T1 = u"이륙중량 31.5 kgf, 모터 4대\n→ 추력 77.2 N, 5,566 rpm\n→ 손실 217 W, 바람 10 m/s\n→ h 49 W/m²K (평판 층류, 가정)\n→ 2f_e 1,855 Hz"
    T2 = u"최고 온도 ≤ 100 °C\n가장 낮은 핀 진동수\n≥ 1.15 × 2f_e = 2,134 Hz\n두 기준 통과 중\n핀 무게 최소"
    T3 = u"H 10~50 mm, 8수준\nt = t_min(H) × 1.0 / 1.25 / 1.5\n(설정 1,662 Hz 판 식, 0.1 mm)\n→ (H, t) 24개\n핀 효율 손계산 → $N_0$"
else:
    T1 = u"이륙중량 25 kgf, 모터 4대\n→ 추력 61.3 N, 3,835 rpm\n→ 손실 217 W, 바람 10 m/s\n→ h 49 W/m²K (평판 층류, 가정)\n→ 2f_e 1,278 Hz"
    T2 = u"최고 온도 ≤ 100 °C\n가장 낮은 핀 진동수\n≥ 1.3 × 2f_e = 1,662 Hz\n두 기준 통과 중\n핀 무게 최소"
    T3 = u"H 10~50 mm, 8수준\nt = t_min(H) × 1.0 / 1.25 / 1.5\n(판 식, 0.1 mm 올림)\n→ (H, t) 23개\n핀 효율 손계산 → $N_0$"
NPASS = sum(1 for i in IDS if fl(dall[i]["f_fin_min_Hz"]) >= F_CRIT)
box(1, 40, 26, 20, u"① 하중 조건", T1, C1)
box(32, 40, 26, 20, u"② 판정 기준", T2, C1)
box(63, 40, 26, 20, u"③ 설계 공간 (손계산)", T3, C2)
box(94, 40, 25, 20, u"④ 메시 규칙 (M00)", u"H10·t0.3·N43, 7단계\n단면 1.25 mm,\n핀 두께 max(2, ceil(t/1.25))칸\nTmax -0.02 K,\n진동수 +0.44 %", C2)
box(1, 9, 26, 22, u"⑤ 열해석 (%d개)" % NDES, u"360°/N 조각, Mechanical\n$N_0$, $N_0$+2부터 계산,\n핀 개수를 하나씩 옮겨\nTmax ≤ 100 °C인\n최소 N_min", C3)
box(32, 9, 26, 22, u"⑥ 모달 해석 (N_min)", u"순환 대칭, 조화 지수 0~N/2\n뒤 벽 끝면 고정\n가장 낮은 핀 모드\n≥ %s Hz ?\n→ %d개 중 %d개 통과" % (FC, NDES, NPASS), C3)
box(63, 9, 26, 22, u"⑦ 설계 선정", u"통과 %d개를 핀 무게순 정렬\n" % NPASS + u"→ D01 (H10·t0.3·N43)\n21.1 g\n핀 간격 3.72 mm\n(h 가정 경계 확인)", C4)
box(94, 9, 25, 22, u"⑧ D01 추가 해석", u"열응력 (메시 3단계)\n뿌리 필렛 R = 0.5t, t\n예응력 모달\n뒤 끝면 대류 비교", C4)
arrow(27.8, 50, 31.2, 50); arrow(58.8, 50, 62.2, 50); arrow(89.8, 50, 93.2, 50)
arrow(76, 39.2, 18, 32)
arrow(106.5, 39.2, 20, 32.2)
arrow(27.8, 20, 31.2, 20); arrow(58.8, 20, 62.2, 20); arrow(89.8, 20, 93.2, 20)
ax.text(1, 3.5, u"손계산(①~③)으로 설계 공간과 출발 핀 개수를 줄이고, FEM(⑤~⑧)은 판정 경계 근처만 계산하였다. "
                u"해석 도구는 ANSYS Workbench Mechanical (Student 2025 R2 / 2026 R1).", fontsize=8.5, color="#444")
fig.tight_layout(); fig.savefig(out("01_intro", "fig1_flow.png"), dpi=170); plt.close(fig)

# ---------------------------------------------------------------- Fig 2 design space
fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.6))
H = np.linspace(8, 52, 200)
tmin = 2.08e-3 * H ** 2
for k, lab, ls in ((1.0, u"t_min × 1.0", "-"), (1.25, u"t_min × 1.25", "--"), (1.5, u"t_min × 1.5", ":")):
    a1.plot(H, k * tmin, color="#555", ls=ls, lw=1, label=lab)
for key, lab, col, mk in FACT:
    pts = [hand[i] for i in IDS if key in factors(hand[i])]
    a1.plot([fl(r["H_mm"]) for r in pts], [fl(r["t_mm"]) for r in pts], marker=mk, color=col, ls="none", ms=7,
            mfc="none" if key == "x1.25" else col, label=u"설계 (두께 %s, 0.1 mm 올림)" % lab)
    pts = sorted(pts, key=lambda r: fl(r["H_mm"]))
    a2.plot([fl(r["H_mm"]) for r in pts], [fl(r["fin_mass_hand_g"]) for r in pts], marker=mk, color=col,
            label=u"두께 %s" % lab)
if W315:
    a1.plot(H, F_CRIT / 1662.0 * tmin, color="#d62728", ls="--", lw=1, label=u"최종 기준 2,134 Hz의 판 식 두께")
    a1.annotate(u"H10: ×1.0 = 0.208 → 0.2 mm (D24)\n×1.25 = 0.260 → 0.3 mm (D01)", (10, 0.3), xytext=(14, 4.2), fontsize=8,
                arrowprops=dict(arrowstyle="->"))
else:
    a1.annotate(u"H10: ×1.0(0.208)과 ×1.25(0.260)가\n모두 0.3 mm → D01 하나 (23개)", (10, 0.3), xytext=(14, 4.2), fontsize=8,
                arrowprops=dict(arrowstyle="->"))
a1.set_xlabel(u"핀 높이 H (mm)"); a1.set_ylabel(u"핀 두께 t (mm)"); a1.grid(alpha=0.3); a1.legend(fontsize=7.5)
a1.set_title(u"t_min = 1,662·H²/798.8×10³ = 2.08×$10^{-3}$·H²  (판 식 (9)%s)" % (u", 설정 진동수" if W315 else ""), fontsize=9.5)
tag(a1, "(a)")
a2.set_yscale("log"); a2.set_xlabel(u"핀 높이 H (mm)"); a2.set_ylabel(u"손계산 핀 무게 (g, $N_0$개)")
a2.grid(alpha=0.3, which="both"); a2.legend(fontsize=8); tag(a2, "(b)")
a2.set_title(u"핀 무게 = N·H·t·L·ρ, 대략 H²에 비례", fontsize=9.5)
fig.tight_layout(); fig.savefig(out("01_intro", "fig2_design_space.png"), dpi=170); plt.close(fig)

# ---------------------------------------------------------------- Fig 3 model
ROUT, RIN, TIP, L, TC, N, T = 27.5, 24.75, 37.5, 60.5, 2.75, 43, 0.3
fig = plt.figure(figsize=(14, 4.9))
gs = fig.add_gridspec(1, 4, width_ratios=[1.25, 1.0, 1.0, 1.25])
# (a) side view
ax = fig.add_subplot(gs[0])
for s in (1, -1):
    ax.add_patch(Rectangle((0, s * ROUT if s > 0 else -TIP), L, TIP - ROUT, fc="#c9d1d8", ec="#5b6670", lw=0.8))
    for k in range(1, 6):
        y = s * (ROUT + k * (TIP - ROUT) / 6)
        ax.plot([0, L], [y, y], color="#8a96a0", lw=0.4)
ax.add_patch(Rectangle((0, -ROUT), L, 2 * ROUT, fc="#9aa4ad", ec="#5b6670", lw=0.8))
ax.add_patch(Rectangle((TC, -RIN), L - TC, 2 * RIN, fc="#f6d7c3", ec="#c08060", lw=0.6, ls="--"))
ax.text(L / 2, 9, u"고정자 (217 W)", ha="center", va="center", fontsize=8.5, color="#9a4a1a")
ax.add_patch(Rectangle((L, -ROUT), 25, 2 * ROUT, fc="#ececec", ec="#aaa", hatch="//"))
ax.text(L + 12.5, 12, u"기체\n프레임", ha="center", va="center", fontsize=8, color="#555", bbox=dict(fc="#ececec", ec="none", pad=1))
ax.plot([-25, L + 30], [0, 0], color="k", ls="-.", lw=0.6)
ax.text(L + 27, -3, u"회전축", ha="right", va="top", fontsize=7.5, color="#444")
for y in (-30, -10, 10, 30):
    ax.annotate("", xy=(-4, y), xytext=(-22, y), arrowprops=dict(arrowstyle="-|>", color="#1f77b4", lw=1.4))
ax.text(-13, 41, u"바람 10 m/s\n(프로펠러 쪽)", ha="center", fontsize=8, color="#1f77b4")
ax.annotate(u"앞 덮개 2.75 mm", (1.3, -18), xytext=(8, -16), fontsize=8, arrowprops=dict(arrowstyle="->"))
ax.annotate("", xy=(0, -46), xytext=(L, -46), arrowprops=dict(arrowstyle="<->", lw=0.8))
ax.text(L / 2, -47.5, "L = 60.5", ha="center", va="top", fontsize=8)
ax.annotate(u"핀 (길이 전체, 높이 H)", (40, 33), xytext=(26, 46), fontsize=8, arrowprops=dict(arrowstyle="->"))
ax.set_xlim(-26, L + 28); ax.set_ylim(-56, 56); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(u"옆에서 본 하우징 (mm)", fontsize=10); tag(ax, "(a)")
# (b) front view
ax = fig.add_subplot(gs[1])
ax.add_patch(Circle((0, 0), ROUT, fc="#9aa4ad", ec="#5b6670"))
ax.add_patch(Circle((0, 0), RIN, fc="#f6d7c3", ec="#c08060"))
for k in range(N):
    th = 2 * np.pi * k / N + np.pi / 2
    ax.plot([ROUT * np.cos(th), TIP * np.cos(th)], [ROUT * np.sin(th), TIP * np.sin(th)], color="#5b6670", lw=1.1)
half = 180.0 / N
ax.add_patch(Wedge((0, 0), TIP + 1, 90 - half, 90 + half, fc="#d62728", alpha=0.35, ec="#d62728"))
ax.text(0, -4, u"고정자", ha="center", fontsize=8.5, color="#9a4a1a")
ax.text(0, TIP + 3, u"360°/N = 8.37° 조각", ha="center", fontsize=8.5, color="#b30000")
ax.set_xlim(-42, 42); ax.set_ylim(-42, 44); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(u"앞에서 본 모습 (N = 43)", fontsize=10); tag(ax, "(b)")
# (c) sector screenshot
ax = fig.add_subplot(gs[2])
img = mpimg.imread(os.path.join(M00, "images", "L1.25_fig_sector_geometry.png"))
ax.imshow(crop(img, (320, 75, 1075, 705))); ax.axis("off")
ax.set_title(u"해석 모델: 360°/N 조각 (Mechanical)", fontsize=10); tag(ax, "(c)")
# (d) cross-section with design variables
ax = fig.add_subplot(gs[3])
hw = np.radians(half)
th = np.linspace(np.pi / 2 - hw * 2.7, np.pi / 2 + hw * 2.7, 80)
ax.add_patch(Polygon(np.c_[np.r_[ROUT * np.cos(th), RIN * np.cos(th[::-1])], np.r_[ROUT * np.sin(th), RIN * np.sin(th[::-1])]],
                     fc="#9aa4ad", ec="#5b6670"))
for k in (-1, 0, 1):
    a = np.pi / 2 + k * 2 * hw
    c, s_ = np.cos(a), np.sin(a)
    px, py = -s_, c
    w = 0.6  # drawn twice the real 0.3 mm so it is visible
    pts = [(ROUT * c + px * w / 2, ROUT * s_ + py * w / 2), (TIP * c + px * w / 2, TIP * s_ + py * w / 2),
           (TIP * c - px * w / 2, TIP * s_ - py * w / 2), (ROUT * c - px * w / 2, ROUT * s_ - py * w / 2)]
    ax.add_patch(Polygon(pts, fc="#5b6670" if k else "#d62728", ec="none"))
for a in (np.pi / 2 - hw, np.pi / 2 + hw):
    ax.plot([RIN * np.cos(a), (TIP + 0.8) * np.cos(a)], [RIN * np.sin(a), (TIP + 0.8) * np.sin(a)], "--", color="#1f4e9a", lw=1)
ax.annotate("", xy=(-1.1, TIP), xytext=(-1.1, ROUT), arrowprops=dict(arrowstyle="<->", lw=0.9))
ax.text(-1.4, 33.5, "H", fontsize=10, va="center", ha="right", fontweight="bold")
ax.annotate("t", (0.25, TIP - 0.8), xytext=(1.6, TIP + 1.6), fontsize=10, fontweight="bold", arrowprops=dict(arrowstyle="->"))
xr = 36 * np.sin(2 * hw)
ax.annotate("", xy=(0.35, 36), xytext=(xr - 0.4, 36), arrowprops=dict(arrowstyle="<->", lw=0.9))
ax.text(xr / 2, 36.3, "s", fontsize=10, ha="center", va="bottom", fontweight="bold")
ax.text(0, (RIN + ROUT) / 2, u"벽 2.75 mm", fontsize=8, va="center", ha="center", bbox=dict(fc="#9aa4ad", ec="none", pad=0.5), zorder=5)
ax.text(0, RIN - 0.4, u"벽 안쪽: 열유속 24,163 W/m²", fontsize=8, ha="center", va="top", color="#b30000")
ax.text(0.0, 1.0, u"H: 핀 높이 (10~50 mm)\nt: 핀 두께 (실제보다 두껍게 그림)\nN: 핀 개수 → 간격 s = 2πr/N - t\n     (D01: N 43, s 3.72 mm)\n빨강: 계산하는 핀\n파란 점선: 조각 경계",
        transform=ax.transAxes, fontsize=7.8, ha="left", va="top", linespacing=1.4, bbox=dict(fc="white", ec="#bbb", pad=3))
ax.set_xlim(-17, 9); ax.set_ylim(21.5, 41); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(u"단면과 설계 변수 (H, t, N)", fontsize=10); tag(ax, "(d)")
fig.tight_layout(); fig.savefig(out("03_model", "fig3_model.png"), dpi=170); plt.close(fig)

# ---------------------------------------------------------------- Fig 4 boundary conditions
shots = [("L1.25_fig_bc_heat_flux_inner_wall.png", u"(a) 열: 벽 안쪽 열유속 24,163 W/m²"),
         ("L1.25_fig_bc_convection_outer_faces.png", u"(b) 열: 바깥 면 대류 h 49 W/m²K, 25 °C (뒤 끝면·앞 덮개 안쪽 단열)"),
         ("L1.25_fig_bc_fixed_rear_wall_end.png", u"(c) 정적·모달: 뒤 벽 끝면 고정, 핀 끝 자유"),
         ("L1.25_fig_cyclic_region_low_high.png", u"(d) 정적·모달: 순환 대칭 Low / High 면")]
fig, axs = plt.subplots(2, 2, figsize=(12, 8.2))
for ax, (f, t) in zip(axs.flat, shots):
    img = mpimg.imread(os.path.join(M00, "images", f))
    ax.imshow(crop(img, (0, 0, 1200, 800))); ax.axis("off")
    ax.set_title(t, fontsize=10, loc="left")
fig.tight_layout(); fig.savefig(out("03_model", "fig4_bc.png"), dpi=140); plt.close(fig)

# ---------------------------------------------------------------- Fig 5 mesh convergence + mesh quality
# convergence = the result stops changing when the mesh is refined further; mesh quality graded with the
# ANSYS Meshing User's Guide skewness table (0-0.25 excellent, 0.25-0.5 good, 0.5-0.75 fair, 0.75-0.9 poor, 0.9-1 bad)
conv = rd(os.path.join(M00, "convergence.csv"))
sz = [fl(r["size_mm"]) for r in conv]; nd = [fl(r["nodes"]) for r in conv]
tm = [fl(r["Tmax_C"]) for r in conv]; ff = [fl(r["f_fin_min_Hz"]) for r in conv]
mq = rd(os.path.join(M00, "mesh_quality.csv"))
def q(metric, col):
    d = {fl(r["size_mm"]): fl(r[col]) for r in mq if r["metric"] == metric}
    return [d[x] for x in sz]
f02 = {}
for lv in ("L1.25", "L0.8", "L0.625"):
    import json
    f02[lv] = json.load(open(os.path.join(F02, "levels", lv + "_level_result.json"), encoding="utf-8-sig"))
fig = plt.figure(figsize=(15, 8.6))
gs = fig.add_gridspec(2, 3, width_ratios=[1.15, 1, 1])
ax = fig.add_subplot(gs[0, 0])
ax.imshow(crop(mpimg.imread(os.path.join(M00, "images", "L1.25_fig_mesh_skewness.png")), (0, 20, 1200, 780))); ax.axis("off")
ax.set_title(u"선택 메시 1.25 mm (7,773 절점), 요소별 Skewness", fontsize=10); tag(ax, "(a)")
i125 = sz.index(1.25)
for k, (y, lab, ext, dig) in enumerate(((tm, u"최고 온도 (°C)", 99.139, 3), (ff, u"가장 낮은 핀 진동수 (Hz)", 2536.3, 1))):
    ax = fig.add_subplot(gs[0, k + 1])
    ax.plot(nd, y, "o-", color="#1f77b4")
    for x_, y_, s_ in zip(nd, y, sz):
        ax.annotate("%g" % s_, (x_, y_), xytext=(4, 5 if k == 0 else -11), textcoords="offset points", fontsize=7.5)
    ax.plot(nd[i125], y[i125], "o", ms=12, mfc="none", mec="#d62728", mew=1.6)
    ax.axhline(ext, color="#555", ls="--", lw=1)
    ax.text(nd[-1], ext, (u"Richardson 외삽 %." + str(dig) + "f") % ext, ha="right", va="bottom" if k == 0 else "top", fontsize=8, color="#555")
    ch = (y[-1] - y[-2]) / y[-2] * 100
    ax.text(0.97, 0.5 if k == 0 else 0.6, u"마지막 두 단계 변화 %+.3f %%\n1.25 mm 오차 %s" % (ch, u"-0.02 K" if k == 0 else u"+0.44 %"),
            transform=ax.transAxes, ha="right", fontsize=8.5, bbox=dict(fc="white", ec="#bbb"))
    ax.set_xlabel(u"조각 절점 수 (숫자 = 단면 요소 크기 mm)"); ax.set_ylabel(lab); ax.grid(alpha=0.3)
    tag(ax, "(b)" if k == 0 else "(c)")
# (d) stress: converged locations vs singular points
ax = fig.add_subplot(gs[1, 0])
ax.plot(nd, [fl(r["seqv_max_avg_MPa"]) for r in conv], "o-", color="#d62728", label=u"모델 최대 = 뒤 고정 모서리 (특이점, 발산)")
ax.plot(nd, [fl(r["seqv_fin_root_mid_avg_MPa"]) for r in conv], "s-", color="#ff7f0e", label=u"핀 뿌리 직각 모서리 (특이점, 천천히 증가)")
fn = [f02[l]["nodes"] for l in ("L1.25", "L0.8", "L0.625")]
ax.plot(fn, [f02[l]["path_finside_max_MPa"] for l in ("L1.25", "L0.8", "L0.625")], "^-", color="#2ca02c", label=u"핀 끝 (경로, 수렴)")
ax.plot(nd, [fl(r["seqv_wall_mid_nocorner_avg_MPa"]) for r in conv], "D-", color="#1f77b4", label=u"벽 중앙, 모서리 제외 (수렴)")
ax.set_yscale("log"); ax.set_ylim(7, 700)
ax.set_xlabel(u"조각 절점 수"); ax.set_ylabel(u"von Mises, 절점 평균 (MPa, 로그)")
ax.set_title(u"열응력: 수렴하는 위치와 발산하는 특이점", fontsize=10); ax.grid(alpha=0.3, which="both"); ax.legend(fontsize=7.5, loc="center right")
tag(ax, "(d)")
# (e) skewness with ANSYS grades
ax = fig.add_subplot(gs[1, 1])
bands = [(0, .25, "#d9f0d3", "excellent"), (.25, .5, "#eef7e0", "good"), (.5, .75, "#fff6d5", "fair"), (.75, .9, "#fde2c8", "poor"), (.9, 1, "#f8c9c4", "bad")]
for lo, hi, c, lab in bands:
    ax.axhspan(lo, hi, color=c, zorder=0); ax.text(0.53, 0.05 if lo == 0 else (lo + hi) / 2, lab, fontsize=8, va="center", ha="right", color="#555")
ax.plot(sz, q("Skewness", "average"), "o-", color="#1f77b4", label=u"평균")
ax.plot(sz, q("Skewness", "max"), "v-", color="#d62728", label=u"최대 (앞 덮개 꼭짓점·핀 끝 프리즘)")
ax.axvline(1.25, color="#d62728", ls=":", lw=1)
ax.set_xlim(2.65, 0.5); ax.set_ylim(0, 1)
ax.set_xlabel(u"단면 요소 크기 (mm, 오른쪽일수록 촘촘)"); ax.set_ylabel("Skewness (0 = 최상, 1 = 퇴화)")
ax.set_title(u"Skewness와 ANSYS 등급 [12]", fontsize=10); ax.legend(fontsize=7.5, loc="center left"); tag(ax, "(e)")
# (f) element quality
ax = fig.add_subplot(gs[1, 2])
ax.plot(sz, q("ElementQuality", "average"), "o-", color="#1f77b4", label=u"평균")
ax.plot(sz, q("ElementQuality", "min"), "v-", color="#d62728", label=u"최소")
ax.axvline(1.25, color="#d62728", ls=":", lw=1)
ax.set_xlim(2.65, 0.5); ax.set_ylim(0, 1.02)
ax.set_xlabel(u"단면 요소 크기 (mm, 오른쪽일수록 촘촘)"); ax.set_ylabel(u"Element Quality (1 = 정육면체, 0 = 부피 0)")
ax.set_title(u"Element Quality", fontsize=10); ax.grid(alpha=0.3); ax.legend(fontsize=8); tag(ax, "(f)")

fig.tight_layout(); fig.savefig(out("04_mesh", "fig5_mesh_python.png"), dpi=170); plt.close(fig)

# Fig 5 from ANSYS captures only: mesh, Workbench parameter charts (7 design points), Mechanical Mesh Metrics charts
IM = os.path.join(M00, "images")
panels = [("L1.25_mesh.png", (300, 70, 1075, 705), u"(a) 1.25 mm 메시 (7,773 절점)"),
          ("ansys_wb_param_chart_Tmax.png", None, u"(b) Workbench: 최고 온도 vs 요소 크기"),
          ("ansys_wb_param_chart_freq.png", None, u"(c) Workbench: 가장 낮은 핀 진동수 vs 요소 크기"),
          ("ansys_mesh_metric_skewness_L1.25.png", (0, 20, 950, 549), u"(d) Mechanical Mesh Metrics: Skewness (1.25 mm)"),
          ("ansys_mesh_metric_element_quality_L1.25.png", (0, 20, 950, 549), u"(e) Mechanical Mesh Metrics: Element Quality (1.25 mm)")]
fig = plt.figure(figsize=(15, 9.2))
gs = fig.add_gridspec(2, 6)
slots = [gs[0, 0:2], gs[0, 2:4], gs[0, 4:6], gs[1, 0:3], gs[1, 3:6]]
for sl, (f, box_, t) in zip(slots, panels):
    ax = fig.add_subplot(sl)
    img = mpimg.imread(os.path.join(IM, f))
    ax.imshow(crop(img, box_) if box_ else img); ax.axis("off")
    ax.set_title(t, fontsize=10.5, loc="left")
fig.tight_layout(); fig.savefig(out("04_mesh", "fig5_mesh.png"), dpi=170); plt.close(fig)

# ---------------------------------------------------------------- S01-type figures, 23 (or 24) designs
rows = []
for i in IDS:
    r = dict(dall[i]); r["factors"] = factors(r)
    for k in ("H_mm", "N_min", "N0_hand", "f_fin_min_Hz", "f_plate_Hz", "f_fem_over_plate", "fin_mass_g"):
        r[k] = fl(r[k])
    r["verdict"] = u"통과" if r["f_fin_min_Hz"] >= F_CRIT else u"모달 탈락"  # all designs pass the thermal criterion
    rows.append(r)
# Fig 7 N_min vs H
fig, ax = plt.subplots(figsize=(7.5, 4.6))
for key, lab, col, mk in FACT:
    pts = sorted([r for r in rows if key in r["factors"]], key=lambda r: r["H_mm"])
    ax.plot([r["H_mm"] for r in pts], [r["N_min"] for r in pts], marker=mk, color=col, label=u"FEM N_min, 두께 %s" % lab)
    ax.plot([r["H_mm"] for r in pts], [r["N0_hand"] for r in pts], marker=mk, color=col, ls="none", mfc="none", ms=11,
            label=u"손계산 $N_0$, 두께 %s" % lab)
ax.set_xlabel(u"핀 높이 H (mm)"); ax.set_ylabel(u"최고 온도 ≤ 100 °C인 최소 핀 개수")
ax.legend(fontsize=7.5, ncol=2, loc="center right"); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(out("06_thermal", "fig7_nmin_vs_H.png"), dpi=170); plt.close(fig)
# Fig 9 FEM vs plate
fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.6))
for key, lab, col, mk in FACT:
    pts = sorted([r for r in rows if key in r["factors"]], key=lambda r: r["H_mm"])
    a1.plot([r["f_plate_Hz"] for r in pts], [r["f_fin_min_Hz"] for r in pts], marker=mk, color=col, ls="none", label=u"두께 %s" % lab)
    a2.plot([r["H_mm"] for r in pts], [r["f_fem_over_plate"] for r in pts], marker=mk, color=col, label=u"두께 %s" % lab)
for r in rows:
    a1.annotate(r["id"], (r["f_plate_Hz"], r["f_fin_min_Hz"]), fontsize=6, xytext=(3, 3), textcoords="offset points")
lim = [1100, 3500]
a1.plot(lim, lim, color="#555", lw=0.8, label=u"FEM = 판 식")
a1.axhline(F_CRIT, color="#d62728", ls="--", lw=1); a1.text(lim[1], F_CRIT, u"기준 %s Hz" % FC, color="#d62728", ha="right", va="bottom", fontsize=8)
a1.set_xlim(lim); a1.set_ylim(lim)
a1.set_xlabel(u"판 식 (9) f = 798.8×10³·t/H² (Hz)"); a1.set_ylabel(u"FEM 가장 낮은 핀 모드 (Hz)")
a2.axhline(1.0, color="#555", lw=0.8)
a2.set_xlabel(u"핀 높이 H (mm)"); a2.set_ylabel(u"FEM / 판 식")
for a, t in ((a1, "(a)"), (a2, "(b)")):
    a.grid(alpha=0.3); a.legend(fontsize=8); tag(a, t)
fig.tight_layout(); fig.savefig(out("07_modal", "fig9_fem_vs_plate.png"), dpi=170); plt.close(fig)
# Fig 10 selection map
fig, ax = plt.subplots(figsize=(7.5, 4.6))
for v, lab, col, mk in ((u"통과", u"두 기준 통과", "#2ca02c", "o"), (u"모달 탈락", u"진동 기준 탈락", "#d62728", "x")):
    pts = [r for r in rows if r["verdict"] == v]
    ax.plot([r["H_mm"] for r in pts], [r["fin_mass_g"] for r in pts], marker=mk, color=col, ls="none", ms=8,
            label="%s (%d)" % (lab, len(pts)))
for r in rows:
    ax.annotate(r["id"], (r["H_mm"], r["fin_mass_g"]), fontsize=6.5, xytext=(5, -3), textcoords="offset points")
b = min([r for r in rows if r["verdict"] == u"통과"], key=lambda r: r["fin_mass_g"])
ax.annotate(u"최경량 통과: %s, %.1f g" % (b["id"], b["fin_mass_g"]), (b["H_mm"], b["fin_mass_g"]), xytext=(25, 60),
            textcoords="offset points", fontsize=9, arrowprops=dict(arrowstyle="->"))
ax.set_xlabel(u"핀 높이 H (mm)"); ax.set_ylabel(u"핀 무게 (g, N_min개)"); ax.legend(fontsize=9); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(out("08_selection", "fig10_selection_map.png"), dpi=170); plt.close(fig)

# ---------------------------------------------------------------- Fig 11 thermal stress
fig = plt.figure(figsize=(13, 9))
gs = fig.add_gridspec(2, 2)
ax = fig.add_subplot(gs[0, 0])
ax.imshow(mpimg.imread(os.path.join(F02, "images", "L0.625_seqv_averaged.png"))); ax.axis("off")
ax.set_title(u"von Mises (0.625 mm). Max = 뒤 고정 모서리 특이점", fontsize=9.5); tag(ax, "(a)")
ax = fig.add_subplot(gs[0, 1])
for lv, col in (("L1.25", "#9ecae1"), ("L0.8", "#4292c6"), ("L0.625", "#08306b")):
    p = rd(os.path.join(F02, "levels", lv + "_path_finside.csv"))
    ax.plot([fl(q["s_mm"]) for q in p], [fl(q["seqv_MPa"]) for q in p], color=col, label=u"핀 옆면, %s mm" % lv[1:])
    p = rd(os.path.join(F02, "levels", lv + "_path_wallthru.csv"))
    ax.plot([fl(q["s_mm"]) for q in p], [fl(q["seqv_MPa"]) for q in p], color=col, ls="--",
            label=u"벽 두께 방향, %s mm" % lv[1:] if lv == "L0.625" else None)
ax.annotate(u"핀 끝 39.5 MPa", (10, 39.45), xytext=(4.5, 36.5), fontsize=8.5, arrowprops=dict(arrowstyle="->"))
ax.text(3.2, 9.0, u"벽: 안쪽 10.7 → 바깥 6.0 MPa", fontsize=8)
ax.set_xlabel(u"경로 거리 (mm): 핀 뿌리 → 핀 끝 / 벽 안쪽 → 바깥"); ax.set_ylabel("von Mises (MPa)")
ax.set_title(u"길이 중앙 단면 경로", fontsize=9.5); ax.grid(alpha=0.3); ax.legend(fontsize=7.5); tag(ax, "(b)")
ax = fig.add_subplot(gs[1, 0])
for f, lab, col in (("R0_L1.25", u"필렛 없음 (날카로운 모서리)", "#7f7f7f"), ("R0.15_F8", u"R = 0.5t = 0.15 mm (8분할)", "#ff7f0e"),
                    ("R0.3_F12", u"R = t = 0.3 mm (12분할)", "#2ca02c")):
    p = rd(os.path.join(FIL, "paths", f + "_path_root.csv"))
    ax.plot([fl(q["s_mm"]) for q in p], [fl(q["seqv_avg_MPa"]) for q in p], color=col, label=lab)
ax.axvspan(1.65, 2.2, color="#ddd", alpha=0.5); ax.text(1.92, 5.5, u"뿌리\n(필렛)", ha="center", fontsize=8)
ax.set_xlabel(u"경로 거리 (mm): 핀 옆면 → 뿌리 → 벽 바깥 면"); ax.set_ylabel(u"von Mises, 절점 평균 (MPa)")
ax.set_title(u"핀 뿌리 필렛: 길이 중앙 단면 경로", fontsize=9.5); ax.grid(alpha=0.3); ax.legend(fontsize=7.5); tag(ax, "(c)")
ax = fig.add_subplot(gs[1, 1])
fs = rd(os.path.join(FIL, "summary.csv"))
for R_, lab, col, mk in (("0.15", u"R = 0.5t = 0.15 mm", "#ff7f0e", "s"), ("0.3", u"R = t = 0.3 mm", "#2ca02c", "^")):
    pts = [r for r in fs if r["fillet_mm"] == R_ and r["ok"] == "True"]
    ax.plot([int(r["fillet_div"]) for r in pts], [fl(r["seqv_fin_root_mid_avg_MPa"]) for r in pts], marker=mk, color=col, label=lab)
ax.axhline(39.45, color="#1f77b4", ls="--", lw=1); ax.text(15.8, 39.0, u"핀 끝 39.5 MPa (수렴, 판정 값)", ha="right", va="top", fontsize=8, color="#1f77b4")
ax.annotate(u"8 → 12칸 차이 1.5 %: 약 27 MPa로 수렴", (12, 26.93), xytext=(6.5, 20.5), fontsize=8.5, arrowprops=dict(arrowstyle="->"))
ax.annotate(u"계속 증가 (10칸 이상 메시 실패)", (8, 30.15), xytext=(3.0, 34.5), fontsize=8.5, arrowprops=dict(arrowstyle="->"))
ax.set_xlim(0, 16.5); ax.set_ylim(15, 42)
ax.set_xlabel(u"필렛 원호 분할 수"); ax.set_ylabel(u"핀 뿌리 응력, 길이 중앙 (MPa)")
ax.set_title(u"필렛 넣은 뿌리 응력의 수렴", fontsize=9.5); ax.grid(alpha=0.3); ax.legend(fontsize=8, loc="lower right"); tag(ax, "(d)")
fig.tight_layout(); fig.savefig(out("09_stress", "fig11_thermal_stress.png"), dpi=170); plt.close(fig)
print("ok")
