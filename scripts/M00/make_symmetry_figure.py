# -*- coding: utf-8 -*-
"""Explanation figure: how the cyclic symmetry is used (drawn to scale from the plan dimensions).

    python make_symmetry_figure.py <out.png> [H_mm t_mm N]      (default: M00 design H10, t0.3, N43)

(a) full cross-section with N fins and the one sector that is computed (Low / High cyclic boundaries)
(b) the sector cross-section with the thermal boundary conditions
(c) side section (r-z): front cover, rear wall end face fixed, fin end free
"""
import math
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Wedge, Rectangle

OUT = sys.argv[1]
H, T, N = (float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (10.0, 0.3, 43)
RIN, ROUT, L, TC = 24.75, 27.5, 60.5, 2.75
HALF = 180.0 / N
plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False
GREY, BLUE, RED, GREEN, ORANGE = "#b0b0b0", "#1f77b4", "#d62728", "#2ca02c", "#ff7f0e"


def fin_poly(th_deg, r0=(RIN + ROUT) / 2):
    a = math.radians(th_deg)
    c, s = math.cos(a), math.sin(a)
    pts = [(r0, -T / 2), (ROUT + H, -T / 2), (ROUT + H, T / 2), (r0, T / 2)]
    return [(x * c - y * s, x * s + y * c) for x, y in pts]


fig = plt.figure(figsize=(15, 5.6))
# (a) full cross-section
ax = fig.add_subplot(1, 3, 1)
ax.add_patch(Wedge((0, 0), ROUT, 0, 360, width=ROUT - RIN, color=GREY))
for k in range(N):
    ax.add_patch(Polygon(fin_poly(k * 360.0 / N), closed=True, color=GREY))
ax.add_patch(Wedge((0, 0), ROUT + H + 1.5, -HALF, HALF, color=BLUE, alpha=0.25))
for sgn, lab in ((-1, "Low"), (1, "High")):
    a = math.radians(sgn * HALF)
    ax.plot([0, (ROUT + H + 4) * math.cos(a)], [0, (ROUT + H + 4) * math.sin(a)], color=BLUE, lw=1.2)
    ax.text((ROUT + H + 5) * math.cos(a), (ROUT + H + 5) * math.sin(a) + sgn * 1.5, lab, color=BLUE, fontsize=9,
            va="center")
ax.text(0, 0, "축", ha="center", va="center", fontsize=9)
ax.set_title("(a) 전체 단면, 핀 %d개 → 계산은 파란 조각 1개 (360°/%d = %.2f°)" % (N, N, 2 * HALF), fontsize=10)
ax.set_aspect("equal")
lim = ROUT + H + 9
ax.set_xlim(-lim, lim)
ax.set_ylim(-lim, lim)
ax.axis("off")

# (b) sector cross-section, thermal boundary conditions
ax = fig.add_subplot(1, 3, 2)
ax.add_patch(Wedge((0, 0), ROUT, -HALF, HALF, width=ROUT - RIN, color=GREY))
ax.add_patch(Polygon(fin_poly(0.0), closed=True, color=GREY))
a = math.radians(HALF)
for sgn in (-1, 1):
    ax.plot([RIN * math.cos(a), (ROUT + H) * math.cos(a)], [sgn * RIN * math.sin(a), sgn * (ROUT + H) * math.sin(a)],
            color=BLUE, lw=1.5, ls="--")
ax.plot([RIN * math.cos(t) for t in [-a + 2 * a * i / 30 for i in range(31)]],
        [RIN * math.sin(t) for t in [-a + 2 * a * i / 30 for i in range(31)]], color=RED, lw=3)
ax.plot([ROUT, ROUT + H, ROUT + H, ROUT], [T / 2, T / 2, -T / 2, -T / 2], color=GREEN, lw=2)
ax.plot([ROUT * math.cos(t) for t in [a * i / 15 for i in range(16)]],
        [ROUT * math.sin(t) for t in [a * i / 15 for i in range(16)]], color=GREEN, lw=2)
ax.plot([ROUT * math.cos(t) for t in [-a * i / 15 for i in range(16)]],
        [ROUT * math.sin(t) for t in [-a * i / 15 for i in range(16)]], color=GREEN, lw=2)
ax.annotate("벽 안쪽: 열유속 24,163 W/m²", (RIN, 0), (RIN - 1, -4.2), color=RED, fontsize=9,
            arrowprops=dict(arrowstyle="->", color=RED))
ax.annotate("바깥 면 전체: 대류 h 49 W/m²K, 25 °C", (ROUT + H * 0.6, T / 2), (ROUT + 0.5, 3.8), color=GREEN, fontsize=9,
            arrowprops=dict(arrowstyle="->", color=GREEN))
ax.text(ROUT + H * 0.35, -4.9, "조각 양옆 (파란 점선)\n= 순환 대칭면 Low / High", color=BLUE, fontsize=9)
ax.text(RIN + 0.2, 0.35, "벽 %.2f mm" % (ROUT - RIN), fontsize=8)
ax.text(ROUT + H + 0.3, 0, "핀 끝\nr = %.1f" % (ROUT + H), fontsize=8, va="center")
ax.set_title("(b) 조각 단면 (H %g, t %g mm)" % (H, T), fontsize=10)
ax.set_aspect("equal")
ax.set_xlim(RIN - 2, ROUT + H + 4)
ax.set_ylim(-5.5, 5)
ax.axis("off")

# (c) side section r-z
ax = fig.add_subplot(1, 3, 3)
ax.add_patch(Rectangle((0, 0), TC, ROUT, color=GREY))               # cover (to the axis)
ax.add_patch(Rectangle((0, RIN), L, ROUT - RIN, color=GREY))         # wall
ax.add_patch(Rectangle((0, ROUT), L, H, color="#d0d0d0"))            # fin (shown in its plane)
ax.plot([L, L], [RIN, ROUT], color=ORANGE, lw=4)
ax.plot([L, L], [ROUT, ROUT + H], color="black", lw=1, ls=":")
ax.plot([TC, L], [RIN, RIN], color=RED, lw=3)
ax.annotate("뒤 벽 끝면: 고정 (열응력·모달)\n뒤 끝면 전체: 단열 (열해석)", (L, (RIN + ROUT) / 2), (L - 30, 10), color=ORANGE,
            fontsize=9, arrowprops=dict(arrowstyle="->", color=ORANGE))
ax.annotate("핀 끝면: 자유", (L, ROUT + H / 2), (L - 22, ROUT + H + 3), fontsize=9, arrowprops=dict(arrowstyle="->"))
ax.annotate("앞 덮개 %.2f mm (축까지)" % TC, (TC / 2, 12), (8, 4), fontsize=9, arrowprops=dict(arrowstyle="->"))
ax.annotate("", (18, ROUT + H + 7), (2, ROUT + H + 7), arrowprops=dict(arrowstyle="->", lw=1.5))
ax.text(2, ROUT + H + 8.2, "바람 10 m/s (앞 → 뒤)", fontsize=9)
ax.text(1, -3.5, "z = 0 앞 (프로펠러 쪽)", fontsize=8)
ax.text(L - 18, -3.5, "z = %.1f 뒤 (전선 쪽)" % L, fontsize=8)
ax.plot([-2, L + 2], [0, 0], color="black", lw=0.8, ls="-.")
ax.text(L + 2.5, 0, "축", fontsize=8, va="center")
ax.set_title("(c) 옆 단면 (r–z)", fontsize=10)
ax.set_aspect("equal")
ax.set_xlim(-3, L + 8)
ax.set_ylim(-6, ROUT + H + 12)
ax.axis("off")
fig.tight_layout()
fig.savefig(OUT, dpi=150)
print("saved", OUT)
