# -*- coding: utf-8 -*-
"""Stress singularity: stress vs element size for points that diverge and points that converge.
Data: convergence.csv (M00, 7 levels) and F02 summary.csv (fin tip, 3 levels).
Output: images/conv_6_stress_singularity.png (Korean); run with "en" for images/conv_6_stress_singularity_en.png"""
import os
import sys
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker

EN = len(sys.argv) > 1 and sys.argv[1] == "en"


def T(ko, en):
    return en if EN else ko


H = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False

m = list(csv.DictReader(open(os.path.join(H, "convergence.csv"), encoding="utf-8")))
h = [float(r["size_mm"]) for r in m]
f02 = list(csv.DictReader(open(os.path.join(H, "..", "F02_열응력_예응력모달_D01_H10_t0.3_N43", "summary.csv"), encoding="utf-8")))
hf = [float(r["size_mm"]) for r in f02]

series = [
    (T(u"뒤 고정 모서리 최대 (비평균)", "Fixed rear corner, max (unaveraged)"), h, [float(r["seqv_max_unavg_MPa"]) for r in m], "#d62728", "o"),
    (T(u"뒤 고정 모서리 최대 (절점 평균)", "Fixed rear corner, max (nodal averaged)"), h, [float(r["seqv_max_avg_MPa"]) for r in m], "#ff7f0e", "o"),
    (T(u"핀 뿌리 직각 모서리, 길이 중앙", "Sharp fin-root corner, mid-length"), h, [float(r["seqv_fin_root_mid_avg_MPa"]) for r in m], "#9467bd", "s"),
    (T(u"핀 끝 (경로 최대)", "Fin tip (path max)"), hf, [float(r["path_finside_max_MPa"]) for r in f02], "#1f77b4", "^"),
    (T(u"벽 중앙 (모서리 제외)", "Wall mid-section (corner excluded)"), h, [float(r["seqv_wall_mid_nocorner_avg_MPa"]) for r in m], "#2ca02c", "D"),
]

fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 5.2))
for lab, x, y, c, mk in series:
    a1.plot(x, y, "-", color=c, marker=mk, label=lab)
    i0 = x.index(max(x))
    a2.plot(x, [v / y[i0] for v in y], "-", color=c, marker=mk, label=lab)
for a in (a1, a2):
    a.set_xscale("log")
    a.invert_xaxis()
    a.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    a.set_xticks([2.5, 2.0, 1.6, 1.25, 1.0, 0.8, 0.625])
    a.set_xticklabels(["2.5", "2.0", "1.6", "1.25", "1.0", "0.8", "0.625"])
    a.set_xlabel(T(u"요소 크기 (mm, 로그, 오른쪽으로 갈수록 촘촘)", "Element size (mm, log scale, finer to the right)"))
    a.grid(True, which="both", alpha=0.3)
a1.set_yscale("log")
a1.set_ylim(8, 700)
a1.set_ylabel(T(u"von Mises 응력 (MPa, 로그)", "von Mises stress (MPa, log scale)"))
a1.set_title(T(u"(a) 위치별 응력 vs 요소 크기", "(a) Stress vs element size"))
a1.annotate(T(u"254 MPa에서 441 MPa로\n멈추지 않고 증가 = 특이점", "254 MPa to 441 MPa,\nkeeps rising = singularity"),
            xy=(0.625, 441), xytext=(2.4, 140), arrowprops=dict(arrowstyle="->"), fontsize=9)
a1.annotate(T(u"39.5 MPa로 일정 (수렴)", "Constant 39.5 MPa (converged)"),
            xy=(1.25, 39.5), xytext=(2.4, 60), arrowprops=dict(arrowstyle="->"), fontsize=9)
a2.set_ylabel(T(u"가장 굵은 메시 값 대비 비율", "Ratio to the coarsest-mesh value"))
a2.set_title(T(u"(b) 굵은 메시 대비 증가율", "(b) Growth relative to the coarsest mesh"))
a2.axhline(1.0, color="k", lw=0.8)
a2.legend(fontsize=9, loc="upper left")
fig.suptitle(T(u"D01 (H10·t0.3·N43) 열응력: 뒤 고정 모서리는 메시를 줄일수록 발산, 핀 끝·벽 중앙은 수렴",
               "Thermal stress of D01 (H10·t0.3·N43): the fixed rear corner diverges with mesh refinement; the fin tip and wall converge"),
             fontsize=12)
fig.tight_layout()
out = os.path.join(H, "images", "conv_6_stress_singularity%s.png" % ("_en" if EN else ""))
fig.savefig(out, dpi=200)
print(out)
