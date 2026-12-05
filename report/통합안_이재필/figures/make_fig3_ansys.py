"""Fig. 3 (analysis model) from ANSYS screenshots, English labels. Same panels as fig3_model.png:
(a) side view (half section), (b) axial view with the computed 360/N sector, (c) Mechanical sector model,
(d) cross-section with the design variables H, t, N.

ANSYS images (Mechanical 2026 R1, geometry only, D01: H 10 mm, t 0.3 mm, N 43) are in ansys/ next to this script:
made with scripts/render_fig3/ (SpaceClaim + Mechanical, fixed camera). Pixel scales below were measured on them.
Usage: python make_fig3_ansys.py      -> 31.5kgf/03_model/fig3_model_ansys.png and 03_model/fig3_model_ansys.png
"""
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.image as mpimg  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "ansys")
M00 = os.path.join(HERE, "..", "..", "..", "ANSYS분석결과", "M00_메시수렴_H10_t0.3_N43", "images")
ROUT, RIN, TIP, L, TC, N = 27.5, 24.75, 37.5, 60.5, 2.75, 43
BLUE, RED = "#1f77b4", "#d62728"
BOX = dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.85)
ARW = dict(arrowstyle="->", color="white", lw=1.2)


def view(ax, name, crop, title, tag):
    img = mpimg.imread(os.path.join(SRC, name))
    x0, y0, x1, y1 = crop
    ax.imshow(img[y0:y1, x0:x1])
    ax.set_xlim(0, x1 - x0)
    ax.set_ylim(y1 - y0, 0)
    ax.axis("off")
    ax.set_title(title, fontsize=10)
    ax.text(-0.02, 1.06, tag, transform=ax.transAxes, fontsize=13, fontweight="bold", va="bottom")


def note(ax, text, xy, xytext, color="black", ha="left"):
    ax.annotate(text, xy, xytext=xytext, fontsize=8, color=color, ha=ha, va="center", bbox=BOX,
                arrowprops=dict(arrowstyle="->", color="white", lw=1.2))


fig = plt.figure(figsize=(16, 4.9))
gs = fig.add_gridspec(1, 4, width_ratios=[1.2, 1.0, 1.0, 1.0])

# (a) half section, viewed from -x: z to the right (front cover at the left), y up.  11.14 px/mm, (800, 500) = (z 30.25, y 0)
ax = fig.add_subplot(gs[0])
c = (250, 0, 1300, 1000)
view(ax, "fig3_side_left.png", c, "Side view, half section (D01)", "(a)")
S, cx, cy = 11.14, 800 - c[0], 500 - c[1]
P = lambda z, y: (cx + (z - 30.25) * S, cy - y * S)  # noqa: E731
for y in (-28, -10, 10, 28):
    ax.annotate("", xy=P(-2.5, y), xytext=P(-16, y), arrowprops=dict(arrowstyle="-|>", color="#4fa3ff", lw=1.6))
ax.text(*P(-9.5, -36.5), "Air\n10 m/s\n(propeller\nside)", fontsize=8, color="#4fa3ff", ha="center", va="center")
ax.plot([P(-18, 0)[0], P(L + 6, 0)[0]], [P(0, 0)[1]] * 2, color="white", ls="-.", lw=0.8)
ax.text(*P(L + 5.5, -2.2), "axis", fontsize=7.5, color="white", ha="right", va="top")
note(ax, "Front cover 2.75 mm", P(1.4, -14), P(8, -14))
note(ax, "Wall 2.75 mm", P(50, -26.1), P(36, -18.5))
note(ax, "Fin (full length,\nheight H)", P(45, 33), P(30, 18))
ax.text(*P(30.25, 4), "Stator inside:\n217 W as heat flux\non the inner wall", fontsize=8, ha="center", va="center", bbox=BOX)
ax.text(*P(L + 1.5, -31), "Rear end:\nfixed to frame", fontsize=8, ha="left", va="center", bbox=BOX)
ax.annotate("", xy=P(0, 40.5), xytext=P(L, 40.5), arrowprops=dict(arrowstyle="<->", color="white", lw=1))
ax.text(*P(L / 2, 42.3), "L = 60.5 mm", fontsize=8, color="white", ha="center", va="bottom")

# (b) axial view (from +z), sector body in blue.  11.76 px/mm, (800, 500) = (x 0, y 0)
ax = fig.add_subplot(gs[1])
c = (330, 20, 1270, 960)
view(ax, "fig3_axial.png", c, "Axial view, N = 43 fins", "(b)")
S, cx, cy = 11.76, 800 - c[0], 500 - c[1]
P = lambda x, y: (cx + x * S, cy - y * S)  # noqa: E731
note(ax, "Computed sector\n360°/N = 8.37°", P(0.8, 31), P(13, 34), ha="left")
ax.text(*P(0, -6), "Bore Ø49.5 mm\n(stator, not modelled)", fontsize=8, ha="center", va="center", bbox=BOX)

# (c) Mechanical sector model (M00 image)
ax = fig.add_subplot(gs[2])
img = mpimg.imread(os.path.join(M00, "L1.25_fig_sector_geometry.png"))
ax.imshow(img[75:705, 320:1075])
ax.axis("off")
ax.set_title("Analysis model: one 360°/N sector", fontsize=10)
ax.text(-0.02, 1.06, "(c)", transform=ax.transAxes, fontsize=13, fontweight="bold", va="bottom")
ax.text(0.03, 0.04, "Cyclic symmetry on the two sector sides\nFront cover part (grey) + wall and fin",
        transform=ax.transAxes, fontsize=8, va="bottom", bbox=BOX)

# (d) cross-section close-up (from +z), sector in blue.  19.5 px/mm, (800, 500) = (x 0, y 31.5)
ax = fig.add_subplot(gs[3])
c = (540, 280, 1060, 690)
view(ax, "fig3_zoom.png", c, "Cross-section and design variables", "(d)")
S, cx, cy = 19.5, 800 - c[0], 500 - c[1]
P = lambda x, y: (cx + x * S, cy - (y - 31.5) * S)  # noqa: E731
ax.annotate("", xy=P(-0.9, TIP), xytext=P(-0.9, ROUT), arrowprops=dict(arrowstyle="<->", color="white", lw=1.1))
ax.text(*P(-1.3, 33.2), "H", fontsize=11, color="white", fontweight="bold", ha="right", va="center")
ax.annotate("t", P(0.1, TIP - 0.6), xytext=P(1.8, TIP + 0.9), fontsize=11, color="white", fontweight="bold",
            arrowprops=dict(arrowstyle="->", color="white", lw=1))
a = 2 * math.pi / N
xr, yr = 35 * math.sin(a), 35 * math.cos(a)
ax.annotate("", xy=P(0.25, 35), xytext=P(xr - 0.2, yr), arrowprops=dict(arrowstyle="<->", color="#ffd54f", lw=1.1))
ax.text(*P(xr / 2, 35.6), "s", fontsize=11, color="#ffd54f", fontweight="bold", ha="center", va="bottom")
note(ax, "Wall 2.75 mm", P(-7.5, 25.8), P(-12.5, 30.5))
ax.text(*P(0, 22.6), "Inner wall: heat flux 24,163 W/m²", fontsize=8, color=RED, ha="center", va="center", bbox=BOX)
ax.text(0.0, -0.03, "H: fin height (10-50 mm)    t: fin thickness\nN: number of fins -> gap s = 2πr/N - t"
        "  (D01: N 43, s 3.72 mm)\nBlue: the computed sector", transform=ax.transAxes, fontsize=7.6,
        va="top", ha="left", linespacing=1.35, bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#bbb"))

fig.tight_layout()
for d in (os.path.join(HERE, "31.5kgf", "03_model"), os.path.join(HERE, "03_model")):
    os.makedirs(d, exist_ok=True)
    fig.savefig(os.path.join(d, "fig3_model_ansys.png"), dpi=170)
print("saved")
