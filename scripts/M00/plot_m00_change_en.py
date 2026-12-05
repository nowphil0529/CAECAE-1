"""M00 mesh convergence shown as change between successive meshes (English).

(a) each quantity divided by its value on the finest mesh (0.625 mm): converged quantities settle at 1,
    the singular model maximum keeps rising;
(b) change from the previous (coarser) mesh in %, log scale.
Data: ANSYS분석결과/M00_메시수렴_H10_t0.3_N43/convergence.csv. Output: images/conv_7_change_en.png
Usage: python plot_m00_change_en.py
"""
import csv
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "ANSYS분석결과", "M00_메시수렴_H10_t0.3_N43")
Q = [("Tmax_C", "Maximum housing temperature", "o"),
     ("f_fin_min_Hz", "Lowest fin mode frequency", "s"),
     ("seqv_wall_mid_nocorner_avg_MPa", "Wall stress, mid-length (corner excluded)", "^"),
     ("seqv_max_avg_MPa", "Model maximum stress (sharp corner)", "D")]

rows = [r for r in csv.DictReader(open(os.path.join(OUT, "convergence.csv"), encoding="utf-8-sig")) if r["ok"] == "True"]
rows.sort(key=lambda r: int(r["nodes"]))
nodes = [int(r["nodes"]) for r in rows]

fig, (a, b) = plt.subplots(1, 2, figsize=(12, 4.6))
for key, label, m in Q:
    v = [abs(float(r[key])) for r in rows]
    a.plot(nodes, [x / v[-1] for x in v], m + "-", label=label)
    ch = [abs(v[i] / v[i - 1] - 1) * 100 for i in range(1, len(v))]
    b.plot(nodes[1:], ch, m + "-", label=label)
a.set_xlabel("Nodes (one sector)")
a.set_ylabel("Value / value on the finest mesh")
a.set_title("(a) Normalised to the finest mesh (0.625 mm)", fontsize=10)
b.set_xlabel("Nodes (one sector)")
b.set_ylabel("Change from the previous mesh [%]")
b.set_yscale("log")
b.set_title("(b) Change between successive meshes", fontsize=10)
for ax in (a, b):
    ax.grid(True, which="both", alpha=0.3)
b.legend(fontsize=8)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "images", "conv_7_change_en.png"), dpi=150)
for key, label, m in Q:
    v = [abs(float(r[key])) for r in rows]
    print(label, ["%.3f" % (abs(v[i] / v[i - 1] - 1) * 100) for i in range(1, len(v))])
