"""MSDE327 final report v1 (NOVA 4 flat-fin housing, 25 kgf delivery drone).

Format copied from the 2025 Team 2 report (cover, contents, Arial 11 justified, '<Figure N. ...>' captions),
page budget from the 2026 guideline: Summary 1, Introduction 1, Theory 1, FE Model 3, Results 5, Conclusion 1
= 12 pages. Front page, contents, references and appendix are outside the 12 pages (guideline list).

Numbers come from docs/해석계획/ANSYS_해석계획.md. Values that need ANSYS results are red [PENDING: job id].

    python build_report_v1.py      -> report/CAE_Report_NOVA4_v1.docx
"""
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Wedge, Circle, FancyArrowPatch
from PIL import Image

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FIG = HERE / "figs_v1"
FIG.mkdir(exist_ok=True)
OUT = HERE / "CAE_Report_NOVA4_v1.docx"
PHOTO = ROOT / "docs" / "실제모터_조사" / "자료" / "nova4_front_s.jpg"
RENDER = Path.home() / "projects" / "cae-deck-build" / "video" / "frames"   # Blender concept frames
RED, GREY = RGBColor(0xC0, 0x00, 0x00), RGBColor(0x59, 0x59, 0x59)
plt.rcParams.update({"font.family": "Arial", "font.size": 9, "mathtext.fontset": "stix"})

# ------------------------------------------------------------------ design data (ANSYS plan 1.1, 1.3, 6.1)
DESIGNS = [  # id, H mm, t mm, t factor, hand-calc N
    ("D01", 10, 0.3, "1.0/1.25", 43), ("D02", 10, 0.4, "1.5", 42),
    ("D03", 15, 0.5, "1.0", 29), ("D04", 15, 0.6, "1.25", 29), ("D05", 15, 0.8, "1.5", 28),
    ("D06", 20, 0.9, "1.0", 22), ("D07", 20, 1.1, "1.25", 22), ("D08", 20, 1.3, "1.5", 22),
    ("D09", 25, 1.4, "1.0", 18), ("D10", 25, 1.7, "1.25", 18), ("D11", 25, 2.0, "1.5", 17),
    ("D12", 30, 1.9, "1.0", 15), ("D13", 30, 2.4, "1.25", 15), ("D14", 30, 2.9, "1.5", 15),
    ("D15", 35, 2.6, "1.0", 13), ("D16", 35, 3.2, "1.25", 13), ("D17", 35, 3.9, "1.5", 13),
    ("D18", 40, 3.4, "1.0", 11), ("D19", 40, 4.2, "1.25", 11), ("D20", 40, 5.0, "1.5", 11),
    ("D21", 50, 5.3, "1.0", 9), ("D22", 50, 6.6, "1.25", 9), ("D23", 50, 7.9, "1.5", 9),
]
L_FIN, RHO, D_ROOT, C_PLATE = 60.5, 2.7e-3, 55.0, 798.8      # mm, g/mm3, mm, m/s


def fin_mass_g(H, t, N):          # hand estimate: N plates of H x t x L
    return N * H * t * L_FIN * RHO


def gap_mm(t, N):
    return math.pi * D_ROOT / N - t


def f_plate(H, t):                # f = c t / H^2 (t, H in mm -> Hz)
    return C_PLATE * (t * 1e-3) / (H * 1e-3) ** 2


# ------------------------------------------------------------------ figures
def save(fig, name, dpi=250):
    p = FIG / name
    fig.savefig(p, dpi=dpi, bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)
    return p


def fig_problem():
    frames = [RENDER / "f_0060.png", RENDER / "f_0200.png", RENDER / "f_0420.png"]
    fig, ax = plt.subplots(2, 2, figsize=(6.4, 3.75)); ax = ax.ravel()
    imgs = [Image.open(PHOTO)] + [Image.open(f) for f in frames]
    labels = ["(a) NOVA 4 [1]", "(b) 25 kgf delivery drone", "(c) 217 W per motor", "(d) tall thin fins vibrate"]
    for a, im, lb in zip(ax, imgs, labels):
        a.imshow(im); a.set_axis_off(); a.set_title(lb, fontsize=8, pad=3)
    return save(fig, "fig1_problem.png")


def fig_cad():
    fig, ax = plt.subplots(1, 2, figsize=(6.6, 2.7), gridspec_kw={"width_ratios": [1, 1.25]})
    R, Ri, H, t, N = 27.5, 24.75, 20, 1.1, 22
    a = ax[0]
    a.add_patch(Circle((0, 0), R, fc="#B8C2CC", ec="k", lw=0.6))
    a.add_patch(Circle((0, 0), Ri, fc="white", ec="k", lw=0.6))
    for j in range(N):
        th = 2 * math.pi * j / N
        c, s = math.cos(th), math.sin(th)
        p = [(R * c - t / 2 * -s, R * s - t / 2 * c), ((R + H) * c - t / 2 * -s, (R + H) * s - t / 2 * c),
             ((R + H) * c + t / 2 * -s, (R + H) * s + t / 2 * c), (R * c + t / 2 * -s, R * s + t / 2 * c)]
        a.add_patch(plt.Polygon(p, fc="#B8C2CC", ec="k", lw=0.4))
    half = 180 / N
    a.add_patch(Wedge((0, 0), R + H + 3, -half, half, fc="#1B5FCC", alpha=0.25, ec="#1B5FCC", lw=1))
    a.annotate("sector 360°/N", (R + H + 3, 0), (R + H + 6, -24), fontsize=8, color="#1B5FCC",
               arrowprops=dict(arrowstyle="-", color="#1B5FCC", lw=0.6))
    a.text(0, 0, "Ø49.5 bore\n(stator)", ha="center", va="center", fontsize=7)
    a.set_xlim(-52, 62); a.set_ylim(-52, 52); a.set_aspect("equal"); a.set_axis_off()
    a.set_title("(a) cross-section, N fins", fontsize=8)
    b = ax[1]   # sector side view with dimensions
    b.add_patch(Rectangle((0, 0), 60.5, 2.75, fc="#B8C2CC", ec="k", lw=0.6))            # wall
    b.add_patch(Rectangle((0, 2.75), 60.5, H, fc="#D9DEE4", ec="k", lw=0.6))           # fin
    b.add_patch(Rectangle((-2.75, -1.5), 2.75, 2.75 + H + 1.5, fc="#8A96A3", ec="k", lw=0.6))  # front cover
    b.annotate("", (64, 2.75), (64, 2.75 + H), arrowprops=dict(arrowstyle="<->", lw=0.6))
    b.text(65.5, 2.75 + H / 2, "H", va="center", fontsize=9, style="italic")
    b.annotate("", (0, -4), (60.5, -4), arrowprops=dict(arrowstyle="<->", lw=0.6))
    b.text(30, -7.5, "L = 60.5 mm (fin length = body length)", ha="center", fontsize=7)
    b.text(-1.4, 2.75 + H + 2.5, "front cover\n(propeller side)", ha="center", fontsize=7)
    b.text(61, -1.2, "rear end\n(frame side)", ha="left", va="top", fontsize=7)
    b.text(30, 1.37, "wall 2.75 mm", ha="center", va="center", fontsize=7)
    b.text(30, 2.75 + H / 2, "flat fin, thickness t", ha="center", va="center", fontsize=8)
    b.set_xlim(-12, 78); b.set_ylim(-11, 32); b.set_aspect("equal"); b.set_axis_off()
    b.set_title("(b) axial section of one sector", fontsize=8)
    return save(fig, "fig2_cad.png")


def fig_bc():
    fig, ax = plt.subplots(1, 2, figsize=(6.8, 2.1))
    for k, a in enumerate(ax):
        H = 16
        a.add_patch(Rectangle((0, 0), 60.5, 2.75, fc="#B8C2CC", ec="k", lw=0.6))
        a.add_patch(Rectangle((0, 2.75), 60.5, H, fc="#D9DEE4", ec="k", lw=0.6))
        a.add_patch(Rectangle((-2.75, 0), 2.75, 2.75 + H, fc="#8A96A3", ec="k", lw=0.6))
        a.set_xlim(-16, 80); a.set_ylim(-12, 30); a.set_aspect("equal"); a.set_axis_off()
        if k == 0:
            for x in range(6, 60, 9):
                a.annotate("", (x, 0), (x, -7), arrowprops=dict(arrowstyle="->", color="#C00000", lw=0.8))
            a.text(30, -10.5, "inner wall: q = 24,163 W/m²", ha="center", fontsize=7, color="#C00000")
            for x in range(8, 58, 12):
                a.annotate("", (x + 6, 2.75 + H + 6), (x, 2.75 + H + 6), arrowprops=dict(arrowstyle="->", color="#1B5FCC", lw=0.8))
            a.text(30, 2.75 + H + 8.5, "outer surfaces: h = 49 W/m²K, 25 °C (air 10 m/s)", ha="center", fontsize=7, color="#1B5FCC")
            a.plot([60.5, 60.5], [0, 2.75 + H], color="k", lw=2.2)
            a.text(62, 9, "rear end:\nadiabatic", fontsize=7, va="center")
            a.text(-15.5, 9, "cover inner:\nadiabatic", fontsize=7, va="center")
            a.set_title("(a) steady-state thermal", fontsize=8)
        else:
            a.plot([60.5, 60.5], [0, 2.75], color="#C00000", lw=3)
            for y in (0.4, 1.4, 2.4):
                a.plot([60.5, 62.5], [y, y - 1.2], color="#C00000", lw=0.6)
            a.text(63, 1.0, "rear wall end:\nfixed support", fontsize=7, va="center", color="#C00000")
            a.text(62, 2.75 + H - 3, "fin end face: free", fontsize=7, va="center")
            a.text(30, 2.75 + H + 4, "imported temperature (ref. 25 °C) + cyclic symmetry", ha="center", fontsize=7)
            a.text(30, -6, "static structural → pre-stressed modal", ha="center", fontsize=7)
            a.set_title("(b) static structural and modal", fontsize=8)
    return save(fig, "fig3_bc.png")


def fig_design_space():
    fig, ax = plt.subplots(1, 2, figsize=(6.8, 2.35))
    Hs = [d[1] for d in DESIGNS]
    a = ax[0]
    h = [x / 2 for x in range(16, 104)]
    a.plot(h, [1662 * (x * 1e-3) ** 2 / C_PLATE * 1e3 for x in h], color="k", lw=0.8)
    a.scatter(Hs, [d[2] for d in DESIGNS], s=10, color="#1B5FCC", zorder=3)
    a.set_xlabel("Fin height H (mm)"); a.set_ylabel("Fin thickness t (mm)")
    a.set_title("(a) 23 designs and $t_{min}(H)$", fontsize=8)
    b = ax[1]
    b.scatter(Hs, [fin_mass_g(d[1], d[2], d[4]) for d in DESIGNS], s=10, color="#1B5FCC")
    b.set_xlabel("Fin height H (mm)"); b.set_ylabel("Fin mass, hand estimate (g)")
    b.set_title("(b) hand-calculated fin mass (N from hand calc.)", fontsize=8)
    for x in ax:
        x.spines[["top", "right"]].set_visible(False); x.tick_params(labelsize=7)
    fig.tight_layout(w_pad=2)
    return save(fig, "fig4_design_space.png")


def fig_pending(name, w_cm, h_cm, label):
    fig = plt.figure(figsize=(w_cm / 2.54, h_cm / 2.54))
    a = fig.add_axes([0, 0, 1, 1]); a.set_axis_off()
    a.add_patch(Rectangle((0.005, 0.01), 0.99, 0.98, fill=True, fc="#F4F5F7", ec="#9AA3AD", lw=1, ls="--"))
    a.text(0.5, 0.5, label, ha="center", va="center", fontsize=8.5, color="#C00000", wrap=True)
    return save(fig, name, dpi=150)


EQS = {
    1: r"$T = C_T\,\rho\,n^2 D^4$",
    2: r"$Q = I^2 R_m + I_0\,V_m,\qquad I = I_0 + \tau / K_t$",
    3: r"$\nabla\cdot(k\,\nabla T) = 0,\qquad -k\,\partial T/\partial n = h\,(T - T_\infty)$",
    4: r"$Nu_L = hL/k = 0.664\,Re_L^{1/2}\,Pr^{1/3},\qquad Re_L = VL/\nu$",
    5: r"$\eta_f = \tanh(mH)/(mH),\qquad m = \sqrt{2h/(k\,t)}$",
    6: r"$[K]\{u\} = \{F_{th}\},\qquad \{\sigma\} = [D]\left(\{\varepsilon\} - \alpha\,\Delta T\,\{1\,1\,1\,0\,0\,0\}^T\right)$",
    7: r"$\left([K] + [K_\sigma] - \omega^2 [M]\right)\{\phi\} = \{0\}$",
    8: r"$\{u\}_{j+1} = e^{\,i\,2\pi k/N}\{u\}_j,\qquad k = 0, 1, \ldots, N/2$",
    9: r"$f_1 = c\,t/H^2,\qquad t_{min} = 1662\,H^2/c \approx 2.08\times10^{-3}\,H^2\ \mathrm{(mm)}$",
    10: r"$f_e = p\,n_{rpm}/60 = 639\ \mathrm{Hz},\qquad 2f_e = 1278\ \mathrm{Hz},\qquad f_{crit} = 1.3 \times 2f_e = 1662\ \mathrm{Hz}$",
}


def eq_png(k):
    fig = plt.figure(figsize=(0.01, 0.01))
    fig.text(0, 0, EQS[k], fontsize=12)
    return save(fig, f"eq{k}.png", dpi=300)


# ------------------------------------------------------------------ document helpers
doc = Document()
sec = doc.sections[0]
sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
sec.left_margin = sec.right_margin = Cm(2.5)
sec.top_margin, sec.bottom_margin = Cm(2.3), Cm(2.0)
TEXT_W = 16.0
st = doc.styles["Normal"]
st.font.name, st.font.size = "Arial", Pt(10.5)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Malgun Gothic")
st.paragraph_format.space_after = Pt(0)
st.paragraph_format.line_spacing = 1.12
for name, size in (("Heading 1", 14), ("Heading 2", 12)):
    s = doc.styles[name]
    s.font.name, s.font.size, s.font.bold = "Arial", Pt(size), True
    s.font.color.rgb = RGBColor(0, 0, 0)
    rf = s.element.rPr.rFonts
    for att in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        rf.attrib.pop(qn(att), None)
    rf.set(qn("w:ascii"), "Arial"); rf.set(qn("w:hAnsi"), "Arial")
    s.paragraph_format.space_before = Pt(10 if size == 12 else 0)
    s.paragraph_format.space_after = Pt(5)
    s.paragraph_format.keep_with_next = True
doc.styles["Heading 2"].paragraph_format.left_indent = Cm(0.4)

count = {"fig": 0, "tab": 0}


def run_fmt(r, size=None, bold=None, italic=None, color=None):
    if size: r.font.size = Pt(size)
    if bold is not None: r.bold = bold
    if italic is not None: r.italic = italic
    if color is not None: r.font.color.rgb = color


def para(text, indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=None, after=4):
    """Body paragraph. '[PENDING ...]' segments are printed red."""
    p = doc.add_paragraph()
    p.alignment = align
    if indent: p.paragraph_format.first_line_indent = Cm(0.75)
    p.paragraph_format.space_after = Pt(after)
    parts = text.replace("[PENDING", "\x00[PENDING").split("\x00")
    for part in parts:
        if part.startswith("[PENDING"):
            end = part.index("]") + 1
            r = p.add_run(part[:end]); run_fmt(r, size, color=RED, bold=True)
            r = p.add_run(part[end:]); run_fmt(r, size)
        else:
            r = p.add_run(part); run_fmt(r, size)
    return p


def h1(text, new_page=True):
    p = doc.add_heading(text, level=1)
    if new_page: p.paragraph_format.page_break_before = True
    return p


def h2(text, new_page=False):
    p = doc.add_heading(text, level=2)
    if new_page: p.paragraph_format.page_break_before = True
    return p


def caption(kind, text):
    count[kind] += 1
    label = "Figure" if kind == "fig" else "Table"
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(6 if kind == "fig" else 2)
    p.paragraph_format.space_before = Pt(2)
    if kind == "tab": p.paragraph_format.keep_with_next = True
    r = p.add_run(f"<{label} {count[kind]}. {text}>"); run_fmt(r, 9, bold=True)
    return count[kind]


def figure(path, width_cm, cap):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    return caption("fig", cap)


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def table(cap, header, rows, widths, size=8.5):
    caption("tab", cap)
    t = doc.add_table(rows=1 + len(rows), cols=len(header))
    t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate([header] + rows):
        for j, val in enumerate(row):
            c = t.cell(i, j); c.width = Cm(widths[j])
            c.text = ""
            p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing = 1.0
            val = str(val)
            r = p.add_run(val)
            run_fmt(r, size, bold=(i == 0), color=RED if val.startswith("[P") else None)
            if i == 0: shade(c, "DCE6F0")
    sp = doc.add_paragraph(); sp.paragraph_format.space_after = Pt(4)
    sp.runs or sp.add_run("").font.size
    sp.paragraph_format.line_spacing = 0.6
    return t


def equation(k, width_cm=None):
    path = eq_png(k)
    t = doc.add_table(rows=1, cols=2); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    a, b = t.cell(0, 0), t.cell(0, 1)
    a.width, b.width = Cm(14.6), Cm(1.4)
    pa = a.paragraphs[0]; pa.alignment = WD_ALIGN_PARAGRAPH.CENTER
    w, h = Image.open(path).size
    pa.add_run().add_picture(str(path), height=Cm(min(0.62, h / 300 * 2.54 * 0.92)))
    pb = b.paragraphs[0]; pb.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run_fmt(pb.add_run(f"({k})"), 10)


def page_break():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def toc():
    p = doc.add_paragraph()
    r = p.add_run()
    for tag, txt in (("begin", None), (None, 'TOC \\o "1-2" \\h \\z \\u'), ("separate", None), (None, None), ("end", None)):
        if tag:
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), tag); r._r.append(e)
        elif txt:
            e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt; r._r.append(e)
        else:
            e = OxmlElement("w:t"); e.text = "Right-click and choose Update Field to build the contents."; r._r.append(e)


def page_numbers():
    p = sec.footer.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run()
    for tag, txt in (("begin", None), (None, "PAGE"), ("end", None)):
        if tag:
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), tag); r._r.append(e)
        else:
            e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt; r._r.append(e)
    run_fmt(r, 9)


# ------------------------------------------------------------------ build figures
F1, F2, F3, F4 = fig_problem(), fig_cad(), fig_bc(), fig_design_space()

# ------------------------------------------------------------------ front page (guideline template, 2025 report layout)
sec.different_first_page_header_footer = True
for txt, size, bold, before in (
        ("[PENDING: university logos (SeoulTech, Northumbria) as in the 2025 report]", 9, False, 0),
        ("MSDE 327_ CAE", 13, True, 70),
        ("Thermal and Modal Design of the Flat Fins", 20, True, 40),
        ("on a Delivery-Drone Motor Housing", 20, True, 4),
        ("(Plettenberg NOVA 4, 25 kgf take-off weight)", 13, False, 8),
        ("Team [PENDING: number]", 13, False, 40),
        ("[PENDING: Registration No.  Student Name (team leader)]", 11, False, 22),
        ("[PENDING: Registration No.  Student Name]", 11, False, 2),
        ("[PENDING: Registration No.  Student Name]", 11, False, 2),
        ("[PENDING: Registration No.  Student Name]", 11, False, 2),
        ("[PENDING: Registration No.  Student Name]", 11, False, 2),
        ("Supervisor", 13, False, 60),
        ("Prof. [PENDING: Surname, Name]", 13, True, 6),
        ("Department of Manufacturing Systems and Design Engineering,\nSeoul National University of Science and "
         "Technology, Korea, in association with\nNorthumbria University at Newcastle Upon Tyne, United Kingdom.", 10, False, 70),
        ("6th December 2026", 10, False, 10)):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(before)
    r = p.add_run(txt); run_fmt(r, size, bold=bold, italic=(size == 10), color=RED if "PENDING" in txt else None)

# contents
pc = doc.add_paragraph(); pc.paragraph_format.page_break_before = True; pc.paragraph_format.space_after = Pt(8)
run_fmt(pc.add_run("Contents"), 14, bold=True)
toc()

# ================================================================== 1. Summary (page 1)
h1("1. Summary")
para("A delivery drone that lifts 25 kgf with four motors asks each motor for 6.25 kgf of thrust, which is half of the "
     "maximum thrust listed for the Plettenberg NOVA 4 inrunner motor [1]. At this hover point the motor turns at "
     "3,835 rpm, carries about 69 A and turns about 217 W into heat, roughly 4.6 times the loss measured in the "
     "manufacturer's 30 A test [2]. The NOVA 4 has a fixed aluminium housing with short cooling fins, so the fins are "
     "the only design freedom left on the housing. Taller fins add surface and lower the temperature, but a tall thin "
     "plate has a low natural frequency and can resonate with the electrical excitation of the motor at "
     "2f_e = 1,278 Hz. This project therefore designs the straight plate fins (height H, thickness t, number N) "
     "with two criteria at the same time: the housing must stay at or below 100 °C, and the lowest fin mode must stay "
     "at or above 1,662 Hz (1.3 × 2f_e). Among the designs that pass both, the lightest fin set is the optimum, because "
     "every gram saved on the fins is a gram of payload.")
para("The housing was modelled from the NOVA 4 drawing (Ø55 × 60.5 mm) as a 360°/N cyclic sector with one fin and a "
     "front cover. A steady-state thermal analysis (inner heat flux 24,163 W/m², outer h = 49 W/m²K at 25 °C) was "
     "linked to a static structural analysis with the imported temperature field and to a pre-stressed modal "
     "analysis with cyclic symmetry. Twenty-three (H, t) pairs from H = 10 to 50 mm were defined from a hand-calculated "
     "plate frequency, and for each pair the smallest passing fin number was searched with ANSYS. Mesh convergence was "
     "checked in seven levels [PENDING: M00], and the model was checked by an energy balance, by hand calculations, by "
     "a Fluent estimate of h [PENDING: F03] and by an alternative rear-end condition [PENDING: F04].")
para("The lightest design that passes both criteria is H = [PENDING: S01] mm, t = [PENDING: S01] mm and N = "
     "[PENDING: S01], with a fin mass of [PENDING: S01] g per motor. Its maximum housing temperature is "
     "[PENDING: S01] °C and its lowest fin mode is [PENDING: S01] Hz. At operating temperature the thermal stress gives "
     "a safety factor of [PENDING: F02] against yield, and the pre-stress changes the fin frequency by "
     "[PENDING: F02] %. The hand calculation predicts that the fin mass grows roughly with H² when t follows the "
     "frequency limit, so short, numerous fins should be favoured until the fin gap reaches its 3.3 mm limit; the FE "
     "results [PENDING: S01] this trend.")

# ================================================================== 2. Introduction (page 2)
h1("2. Introduction")
h2("2.1 Project background")
para("Multirotor delivery drones carry heavier parcels every year, and the motor is the part that pays for it. In hover "
     "the thrust scales with the square of the propeller speed (Eq. 1), the shaft torque follows the thrust, and the "
     "winding current follows the torque, so the copper loss I²R grows quickly with payload. Measurements on drone "
     "motors under heavy payloads show that the motor temperature, not the frame strength, becomes the first limit "
     "[12], and the heat transfer of small UAV motors depends strongly on the airflow around the housing [13].")
figure(F1, 11.8, "Problem: (a) the reference motor [1]; (b)–(d) 3D concept renders, not a real product. "
                 "Fin vibration in (d) is exaggerated")
h2("2.2 Identifying problem")
para("The NOVA 4-30-B8 is an inrunner motor for unmanned aircraft with a closed, non-rotating housing. Short fins run "
     "along the housing (root Ø55 mm, tip Ø79 mm), the stator limit is 100 °C, and the maximum thrust is 12.5 kg with "
     "a 22 × 7.4 in propeller [1]. Our extreme case is a 25 kgf take-off weight, which makes every motor produce 50 % "
     "of its maximum thrust for the whole flight. The resulting 217 W is far above the 47.2 W measured at 30 A [2], so "
     "the stock fins have to be re-designed. Making the fins taller is the obvious answer for heat, but the first "
     "bending frequency of a cantilever plate falls with t/H² (Eq. 9) and approaches the 2f_e excitation of the 20-pole "
     "motor (Eq. 10). The cited studies [12, 13] evaluate temperature only; the fin frequency is not part of their "
     "design criteria.")
h2("2.3 Project objectives")
para("(i) Keep the maximum housing temperature at or below 100 °C at 217 W; (ii) keep the lowest fin mode at or above "
     "1,662 Hz; (iii) among the designs that satisfy (i) and (ii), find the one with the smallest fin mass, and check "
     "its thermal stress at operating temperature.", indent=False)
h2("2.4 Methodology and structure of report")
para("Section 3 lists the equations behind the loads and the three analyses. Section 4 builds the cyclic sector model, "
     "the loads, the boundary conditions and the mesh, and validates the model. Section 5 reports the thermal, modal, "
     "combined and structural results with a parametric discussion. Section 6 concludes. All analyses use ANSYS "
     "Student 2026 R1 (Workbench Mechanical and Fluent); the 23 designs were run in parallel on the team laptops "
     "through a shared job queue.")

# ================================================================== 3. Theory (page 3)
h1("3. Theory")
para("Load chain. In hover each motor carries T = W/4. With a constant thrust coefficient C_T [4], the propeller speed n "
     "follows from Eq. (1); the induced velocity follows momentum theory [5]. The motor loss is estimated with the "
     "first-order DC motor model of Drela [3], Eq. (2), where the current comes from the shaft torque τ and the torque "
     "constant K_t = 60/(2π K_v), K_v = 279 rpm/V [1].", indent=False)
equation(1); equation(2)
para("Heat transfer. The housing is solved for steady conduction with convection on the outer surfaces, Eq. (3). "
     "The film coefficient h comes from the laminar flat-plate correlation, Eq. (4) [6, 8], with the fin length L as "
     "the running length. The fin efficiency, Eq. (5) [9], shows why t was tied to H²: then mH, and so the efficiency, "
     "is the same for every height.", indent=False)
equation(3); equation(4); equation(5)
para("Structure and vibration. The thermal stress follows from the stiffness equation with a thermal load vector, "
     "Eq. (6), for an isotropic linear-elastic material. The natural frequencies come from the generalized eigenvalue "
     "problem, Eq. (7); in the pre-stressed case the stress stiffness [K_σ] of the static solution is added. Because "
     "the housing repeats N times around the axis, one sector is solved with the cyclic condition of Eq. (8) for every "
     "harmonic index k [10].", indent=False)
equation(6); equation(7); equation(8)
para("Design rule. For a cantilever plate the first bending frequency is proportional to t/H², Eq. (9); the constant "
     "c = 798.8 m/s was calibrated against our earlier FE model with free fin ends. The electrical frequency of the "
     "20-pole (p = 10 pole pairs) motor and the resulting criterion are given in Eq. (10). The pole number is the "
     "manufacturer's value; taking 2f_e as the main excitation and the margin 1.3 are assumptions.", indent=False)
equation(9); equation(10)

# ================================================================== 4. Finite Element Model (pages 4-6)
h1("4. Finite Element Model")
h2("4.1 3D models")
para("The housing follows the NOVA 4 drawing: Ø55 mm root diameter and 60.5 mm body length [1]. The wall thickness is "
     "not published, so the wall/diameter ratio of our earlier housing (0.05) was used, giving 2.75 mm and a Ø49.5 mm "
     "bore; by hand calculation 217 W crosses this wall with a drop of only about 0.4 K. A 2.75 mm front cover closes "
     "the propeller side, because without it the free wall end ovalizes at low frequency and mixes with the fin modes. "
     "The fins are straight plates over the full body length, without root fillets, and the housing and fin share "
     "topology. The model is a 360°/N sector with one fin in the middle (Fig. 2), which keeps every design under the "
     "64,000-node limit that the student licence applies to a cyclic sector.")
figure(F2, 14.5, "CAD model: (a) housing cross-section with the solved sector, (b) one sector with front cover")
para("The design variables were split by Eq. (9): eight heights H = 10–50 mm and, for each height, t = t_min(H) × 1.0, "
     "1.25 and 1.5, rounded up to 0.1 mm. This gives 23 (H, t) pairs (D01–D23, Fig. 3 and Appendix A). For each pair the "
     "fin number N starts from a hand calculation and is searched in ANSYS until the smallest passing N is found. The "
     "fin gap πD/N − t must stay at or above 3.3 mm, twice the laminar boundary-layer thickness. Figure 3(b) already "
     "shows the expected trade-off: with t tied to H², the hand-estimated fin mass N·H·t·L rises from about "
     f"{fin_mass_g(10, 0.3, 43):.0f} g at H = 10 mm to about {fin_mass_g(50, 5.3, 9):.0f} g at H = 50 mm.")
figure(F4, 15.0, "Design space: (a) thickness of the 23 designs and t_min(H) from Eq. (9), (b) hand-estimated fin mass")
h2("4.2 Material properties", new_page=True)
table("Material properties of Al 6061-T6 (room-temperature values) [7, 11]",
      ["Property", "k (W/mK)", "E (GPa)", "ν", "ρ (kg/m³)", "α (10⁻⁶/K)", "σ_y (MPa)"],
      [["Al 6061-T6", "167", "68.9", "0.33", "2,700", "23.6", "276"]], [3.0, 2.0, 2.0, 1.4, 2.2, 2.4, 2.2])
h2("4.3 Load and boundary conditions")
para("Table 2 lists the load chain. The 217 W is applied as a uniform heat flux on the inner wall (217 W over "
     "π × 49.5 × 57.75 mm²). The air speed of 10 m/s is the manufacturer's test condition and agrees with the 10.3 m/s "
     "downwash calculated for 25 kgf; with Re_L ≈ 38,700 the flow is laminar and Eq. (4) gives h = 49 W/m²K at a 50 °C "
     "film temperature.")
table("Design point and loads (one motor)",
      ["Quantity", "Value", "Source / assumption"],
      [["Take-off weight", "25 kgf (fins included)", "team decision"],
       ["Thrust per motor", "6.25 kgf = 61.3 N", "50 % of max. thrust [1]"],
       ["Propeller speed", "3,835 rpm", "Eq. (1), 22 × 7.4 in, C_T = 0.13 (assumed)"],
       ["Torque / current", "2.24 Nm / 69 A", "Eq. (2), K_v = 279 rpm/V [1]"],
       ["Heat loss Q", "217 W", "Eq. (2), winding at 100 °C [3]"],
       ["Inner heat flux", "24,163 W/m²", "Q / inner wall area"],
       ["Air", "25 °C, 10 m/s axial", "test condition [1, 2]"],
       ["Film coefficient h", "49 W/m²K", "Eq. (4), Re_L ≈ 38,700"]],
      [3.6, 4.4, 7.2])
figure(F3, 15.0, "Boundary conditions of (a) the thermal model and (b) the structural and modal models")
para("The rear end touches the motor frame, so it is adiabatic in the thermal model: all heat must leave through the "
     "fins, which is conservative. Only the rear wall end is fixed in the structural and modal models. The fin end faces "
     "stay free because the fins are not bonded to the frame (Fig. 4b); fixing them raised the fin frequency above the plate "
     "theory in our earlier model, which is how this error was found. Cyclic Region with low/high faces in a "
     "cylindrical coordinate system is applied in both structural models, and all harmonic indices 0 to N/2 are solved.")
h2("4.4 Mesh sensitivity", new_page=True)
para("Quadratic hexahedra (SOLID186 for the structure, the same mesh for the thermal model) were swept with MultiZone, "
     "with at least two elements through the fin thickness. Seven cross-section sizes from 2.5 to 0.625 mm (ratio about "
     "1.25) were solved for design H10·t0.3·N43 with the full thermal → static → modal chain (Table 3, Fig. 5). The "
     "mesh is accepted when the last two levels change by 2 % or less and the change keeps decreasing; a quantity that "
     "keeps growing is treated as a singularity. A Richardson extrapolation over 2.5/1.25/0.625 mm gives the remaining "
     "error. The selected base mesh is [PENDING: M00].")
table("Mesh convergence levels (design H10·t0.3·N43)",
      ["Level", "1", "2", "3", "4", "5", "6", "7"],
      [["Element size (mm)", "2.5", "2.0", "1.6", "1.25", "1.0", "0.8", "0.625"],
       ["Elements through t", "2", "2", "2", "2", "3", "3", "4"],
       ["Nodes", *["[P]"] * 7], ["T_max (°C)", *["[P]"] * 7], ["f_fin,min (Hz)", *["[P]"] * 7],
       ["σ_vM, fin root mid (MPa)", *["[P]"] * 7]],
      [4.2, 1.6, 1.6, 1.6, 1.6, 1.6, 1.6, 1.6])
figure(fig_pending("fig5_m00.png", 15, 4.2, "[PENDING: M00]  four convergence plots versus node count:\n"
                   "T_max · von Mises (wall mid, fin root mid; global max separately) · displacement · lowest fin mode"),
       14.0, "Mesh convergence of temperature, stress, displacement and lowest fin frequency")
h2("4.5 FE model validation")
para("Five checks were fixed before the runs, each with a numerical acceptance limit (Table 4).")
table("Model validation checks",
      ["Check", "Compared quantities", "Limit", "Result"],
      [["Energy balance", "Σ convection reaction vs 217/N W", "≤ 0.5 %", "[PENDING: M00, D]"],
       ["Thermal hand calc.", "mean outer wall T vs ANSYS", "trend", "[PENDING: D]"],
       ["Plate formula", "c·t/H² vs lowest fin mode", "± 10 %", "[PENDING: D]"],
       ["Film coefficient", "Fluent area-mean h vs 49 W/m²K", "≥ 49", "[PENDING: F03]"],
       ["Rear end face", "adiabatic vs h = 49 W/m²K", "≈ 1 K (hand)", "[PENDING: F04]"]],
      [3.2, 5.6, 2.4, 3.8])

# ================================================================== 5. Analysis Results (pages 7-11)
HS = [10, 15, 20, 25, 30, 35, 40, 50]
BYH = {h: [d for d in DESIGNS if d[1] == h] for h in HS}


def t_of(h, k):                       # thickness for factor column k (0: x1.0, 1: x1.25, 2: x1.5)
    ds = BYH[h]
    if h == 10:                        # D01 serves x1.0 and x1.25
        return ds[0][2] if k < 2 else ds[1][2]
    return ds[k][2]


h1("5. Analysis Results")
h2("5.1 Thermal analysis: [PENDING: S01] fins keep each height below 100 °C")
para("The thermal analysis was run for every (H, t) pair with the hand-calculated N and N + 2, and N was then moved up or "
     "down by one until the smallest passing number was found. Figure 6 shows the temperature field of two "
     "representative designs expanded to 360°. The maximum temperature sits at [PENDING: D], where the adiabatic rear "
     "end forces the heat to travel along the wall to the fins.")
figure(fig_pending("fig6_temp.png", 15, 6.0, "[PENDING: D01–D23]  temperature contours (360° expansion) of\n"
                   "a short-fin design and a tall-fin design, with T_max location"),
       15.0, "Temperature distribution of representative designs")
table("Smallest passing fin number N_min and its maximum temperature",
      ["H (mm)", "t ×1.0 (mm)", "N_min / T_max", "t ×1.25 (mm)", "N_min / T_max", "t ×1.5 (mm)", "N_min / T_max"],
      [[h, f"{t_of(h, 0):.1f}", "[P]", f"{t_of(h, 1):.1f}", "[P]", f"{t_of(h, 2):.1f}", "[P]"] for h in HS],
      [1.6, 2.1, 2.6, 2.1, 2.6, 2.1, 2.6])
para("Figure 7 plots N_min against H. The hand calculation predicted that the required area N·H stays almost constant "
     "because the fin efficiency does not change with H (Eq. 5), so N should fall roughly with 1/H. The FE results "
     "[PENDING: D]. The hand estimate uses the mean outer wall temperature while the FE criterion uses the maximum, and "
     "the hand estimate has no adiabatic rear end, so the FE values were expected on the hotter side.")
figure(fig_pending("fig7_nmin.png", 15, 4.6, "[PENDING: D01–D23]  smallest passing N versus H\n(one series per t factor 1.0 / 1.25 / 1.5, data only)"),
       11.5, "Smallest fin number that keeps the housing at or below 100 °C")

h2("5.2 Modal analysis: [PENDING: D] of 23 designs stay above 1,662 Hz", new_page=True)
para("The modal analysis used N_min of each design and all harmonic indices 0 to N/2. A mode was classified as a fin "
     "mode when the fin-tip displacement was at least three times the largest wall displacement; wall modes are not "
     "judged because the stator fills the bore. Figure 8 shows the lowest fin modes, Table 6 lists the lowest fin "
     "frequency of every design next to the plate formula, and Figure 9 plots both against t/H².")
figure(fig_pending("fig8_modes.png", 15, 6.0, "[PENDING: D]  lowest fin mode shapes of three designs\n(360° expansion, harmonic index and frequency in each label)"),
       15.0, "Lowest fin mode shapes")
table("Lowest fin frequency (Hz): plate formula c·t/H² versus FE",
      ["H (mm)", "×1.0 hand", "×1.0 FE", "×1.25 hand", "×1.25 FE", "×1.5 hand", "×1.5 FE"],
      [[h, f"{f_plate(h, t_of(h, 0)):,.0f}", "[P]", f"{f_plate(h, t_of(h, 1)):,.0f}", "[P]",
        f"{f_plate(h, t_of(h, 2)):,.0f}", "[P]"] for h in HS],
      [1.6, 2.3, 2.3, 2.3, 2.3, 2.3, 2.3])
figure(fig_pending("fig9_ft.png", 15, 4.6, "[PENDING: D]  lowest fin frequency versus t/H² for the 23 designs,\nwith the hand-calculated line f = c·t/H²"),
       11.5, "Lowest fin frequency versus t/H²")
para("Because every t was chosen at or above t_min(H), all designs pass if Eq. (9) holds. The FE results "
     "[PENDING: D]. A deviation is expected for the tallest fins, where the fin no longer behaves like a plate clamped "
     "on a rigid base and the 2.75 mm wall bends with it. The number of modes per harmonic index was raised from 6 to "
     "[PENDING: D] until the cumulative effective mass of harmonic indices 0 and 1 stopped changing.")

h2("5.3 Combined result: the lightest passing design is [PENDING: S01]", new_page=True)
para("Figure 10 places every design on a fin-mass map and marks whether it passed both criteria, failed the thermal "
     "criterion or failed the modal criterion. Of the 23 designs, [PENDING: S01] passed the thermal criterion, "
     "[PENDING: S01] passed the modal criterion and [PENDING: S01] passed both. Table 7 compares the three lightest "
     "passing designs.")
figure(fig_pending("fig10_map.png", 15, 6.4, "[PENDING: S01]  fin mass versus H for the 23 designs\n(pass / thermal fail / modal fail; lightest design highlighted)"),
       14.5, "Design map: fin mass versus fin height")
table("The three lightest designs that pass both criteria",
      ["Rank", "H (mm)", "t (mm)", "N", "gap (mm)", "T_max (°C)", "f_min (Hz)", "Fin mass (g)", "Housing mass (g)"],
      [[str(i), *["[P]"] * 8] for i in (1, 2, 3)], [1.1, 1.5, 1.5, 1.1, 1.6, 2.0, 2.0, 2.3, 2.7])
para("The hand estimate of Fig. 3(b) predicted that the lightest designs sit at the short-fin end. The FE map "
     "[PENDING: S01] this prediction. The short-fin end is limited by the 3.3 mm gap, because a shorter fin needs more "
     "fins on the same Ø55 mm circumference; Appendix A lists the gap of every design. Between neighbouring designs the "
     "mass difference is [PENDING: S01] g, which shows how much the choice depends on the exact N.")

h2("5.4 Static structural analysis: thermal stress at operating temperature", new_page=True)
para("The temperature field of the lightest design was imported into a static structural analysis (reference 25 °C, "
     "rear wall end fixed, cyclic symmetry). The housing is free to expand except at the rear wall end, so the stress "
     "comes from the temperature difference across the part and from the fixed end. The sharp fin-root edges have no "
     "fillet, so the peak stress there does not converge with mesh refinement. Following the lecture method, the "
     "stress along a path through the root was plotted (Fig. 12): the diverging part is reported as not evaluable, and "
     "the safety factor uses the plateau value.")
figure(fig_pending("fig11_stress.png", 15, 5.6, "[PENDING: F02]  von Mises contour, averaged and unaveraged\n(360° expansion, deformation scaled)"),
       14.5, "Thermal stress of the lightest design")
figure(fig_pending("fig12_path.png", 15, 4.6, "[PENDING: F02]  von Mises along a path through the fin root\nfor three mesh sizes (diverging and plateau regions)"),
       11.5, "Stress along the fin-root path")
table("Stress, displacement and pre-stress effect of the lightest design",
      ["Quantity", "Averaged", "Unaveraged", "Converged?", "Safety factor"],
      [["σ_vM, wall mid-section (MPa)", "[P]", "[P]", "[P]", "[P]"],
       ["σ_vM, fin root mid-length (MPa)", "[P]", "[P]", "[P]", "[P]"],
       ["σ_vM, global max. (MPa)", "[P]", "[P]", "[P]", "not evaluated"],
       ["Axial displacement, front end (mm)", "[P]", "–", "[P]", "–"],
       ["Lowest fin mode, no pre-stress / pre-stress (Hz)", "[P]", "[P]", "–", "–"]],
      [5.8, 2.2, 2.2, 2.2, 2.6])

h2("5.5 Discussion", new_page=True)
para("What sets temperature and frequency. Temperature is driven mainly by the fin area N·H, while the frequency is "
     "driven by t/H². With t = t_min(H) ∝ H², the term mH in Eq. (5) is the same for every height, so the required area "
     "A = N·H·L is nearly constant and the fin mass ρ·A·t grows with t, that is with H². The thickness therefore costs "
     "mass without lowering the temperature, and the optimum sits at the smallest t that the frequency allows. The FE "
     "results [PENDING: S01] this reasoning.")
para("Hand calculation versus FE. Figure 13(a) compares the hand-calculated and FE values of N_min and the lowest fin "
     "frequency. The hand estimates were [PENDING: D] for temperature, mainly because of the mean-versus-maximum "
     "temperature and the adiabatic rear end, and [PENDING: D] for frequency at large H.")
figure(fig_pending("fig13_sens.png", 15, 5.0, "[PENDING: D, F03, F04]  (a) hand calculation versus FE (N_min, f_min)\n"
                   "(b) change of T_max of the lightest design: Fluent h versus 49, rear end h 49 versus adiabatic"),
       14.0, "Hand calculation versus FE, and sensitivity to the two main assumptions")
para("Sensitivity to the assumptions. The assumptions were chosen on the conservative side: the laminar flat-plate h "
     "ignores propeller turbulence, and the adiabatic rear end ignores conduction into the frame. Figure 13(b) shows "
     "their effect on the lightest design: [PENDING: F03] K for h and [PENDING: F04] K for the rear end, against about "
     "1 K expected by hand for the rear end.")
para("Payload. The take-off weight of 25 kgf includes the fins. Saving [PENDING: S01] g of fins on each of the four "
     "motors, compared with the heaviest passing design, adds [PENDING: S01] g of payload at the same thrust and the "
     "same 217 W per motor.")
para("Limits. The downwash is taken as a uniform 10 m/s axial flow, material properties are room-temperature values, "
     "the stator and its contact with the housing are not modelled, and the excitation order 2f_e and the margin 1.3 "
     "are assumptions. The continuous plate fins differ from the axially interrupted fins of the real NOVA 4.")

# ================================================================== 6. Conclusion (page 12)
h1("6. Conclusion")
para("This project re-designed the plate fins of a real UAV motor housing for an extreme delivery load, using a "
     "thermal → static structural → pre-stressed modal chain on a cyclic sector model.", indent=False)
table("Final check of the lightest design",
      ["Criterion", "Limit", "Lightest design", "Pass"],
      [["Max. housing temperature", "≤ 100 °C", "[PENDING: S01]", "[P]"],
       ["Lowest fin mode", "≥ 1,662 Hz", "[PENDING: S01]", "[P]"],
       ["Thermal stress (plateau)", "SF ≥ 1", "[PENDING: F02]", "[P]"],
       ["Fin mass", "minimum of passing set", "[PENDING: S01]", "–"]],
      [4.6, 3.6, 4.0, 2.0])
for i, s in enumerate((
        "At 25 kgf each NOVA 4 motor dissipates 217 W, 4.6 times the 30 A test loss, so the stock 12 mm fins need a re-design.",
        "Tying t to H² by the plate formula keeps every design above the excitation limit if Eq. (9) holds; the FE check "
        "shows [PENDING: D].",
        "The lightest passing design is [PENDING: S01]; short, numerous fins win because the fin mass grows with H².",
        "The thermal stress at operating temperature is [PENDING: F02], and the conservative assumptions shift the "
        "maximum temperature by at most [PENDING: F03, F04] K."), 1):
    para(f"({i}) {s}", indent=False)
figure(fig_pending("fig14_final.png", 15, 4.2, "[PENDING: S01]  lightest design: CAD view next to the stock NOVA 4 fins"),
       10.0, "Lightest design compared with the stock fins")
para("Further work: refine the (H, t, N) grid near the optimum, and compare the axially interrupted fins of the real "
     "NOVA 4 with the continuous plate fins used here.", indent=False)

# ================================================================== References, Appendix (outside the 12 pages)
h1("References")
REFS = [
    "Plettenberg Elektromotoren, \"NOVA 4-30-B8 P20 LW datasheet,\" Baunatal, Germany, 2024.",
    "Plettenberg Elektromotoren, \"Test report NOVA 4-30-B8 P20,\" Apr. 8, 2024.",
    "M. Drela, \"First-order DC electric motor model,\" MIT Aero & Astro, Feb. 2007.",
    "J. B. Brandt and M. S. Selig, \"Propeller performance data at low Reynolds numbers,\" AIAA Paper 2011-1255, 2011.",
    "J. G. Leishman, Principles of Helicopter Aerodynamics, 2nd ed. Cambridge, U.K.: Cambridge Univ. Press, 2006.",
    "F. P. Incropera, D. P. DeWitt, T. L. Bergman and A. S. Lavine, Fundamentals of Heat and Mass Transfer, 7th ed. Hoboken, NJ: Wiley, 2011.",
    "Y. A. Çengel and A. J. Ghajar, Heat and Mass Transfer, Table A-9 \"Properties of air at 1 atm pressure.\"",
    "University of Waterloo, ECE 309 lecture notes, ch. 6 \"Convection heat transfer.\"",
    "University of Waterloo, ECE 309 lecture notes, ch. 5 \"Conduction heat transfer.\"",
    "ANSYS Inc., \"Cyclic symmetry analysis,\" Ansys Mechanical User's Guide, Release 2026 R1. [PENDING: section]",
    "ASM Aerospace Specification Metals, \"Aluminum 6061-T6 material data sheet.\" [PENDING: check values]",
    "A. Milenin, \"Effects of FPV drone frame materials on thermal conditions of motors under extreme payloads: "
    "experimental and numerical analysis,\" Processes, vol. 13, no. 10, p. 3034, 2025, doi: 10.3390/pr13103034.",
    "F. Saemi, A. Whitson and M. Benedict, \"Heat transfer models and measurements of brushless DC motors for small "
    "UASs,\" Aerospace, vol. 11, no. 5, p. 401, 2024, doi: 10.3390/aerospace11050401.",
]
for i, r in enumerate(REFS, 1):
    p = para(f"[{i}]  {r}", indent=False, align=WD_ALIGN_PARAGRAPH.LEFT, after=5)
    p.paragraph_format.left_indent = Cm(0.9); p.paragraph_format.first_line_indent = Cm(-0.9)

h1("Appendix A. Design table (inputs and hand estimates)")
para("t factor = t / t_min(H). N (hand) is the starting value of the ANSYS search; fin mass and the plate frequency are "
     "hand estimates with N (hand), not FE results.", indent=False)
table("D01–D23 design inputs",
      ["ID", "H (mm)", "t (mm)", "t factor", "N (hand)", "gap (mm)", "f = c·t/H² (Hz)", "fin mass, hand (g)", "N_min (FE)"],
      [[d[0], d[1], f"{d[2]:.1f}", d[3], d[4], f"{gap_mm(d[2], d[4]):.2f}", f"{f_plate(d[1], d[2]):,.0f}",
        f"{fin_mass_g(d[1], d[2], d[4]):.0f}", "[P]"] for d in DESIGNS],
      [1.2, 1.3, 1.3, 1.6, 1.6, 1.6, 2.6, 2.6, 1.9], size=8)
para("Appendix B (to add): mesh quality statistics of M00, all fin mode shapes, the job-queue log of the 23 designs, and "
     "the Copykiller report including the GPT check.", indent=False)

page_numbers()
doc.save(OUT)
print("saved", OUT)
