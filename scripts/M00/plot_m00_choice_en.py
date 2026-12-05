"""M00: why 1.25 mm. Error of the result vs mesh size, and the cost (nodes) of each mesh, on one x axis.

Error = difference from the Richardson-extrapolated value (richardson.csv, 2.5 / 1.25 / 0.625 mm).
Data: ANSYS분석결과/M00_메시수렴_H10_t0.3_N43/convergence.csv, richardson.csv.
Output: images/conv_8_mesh_choice_en.png
Usage: python plot_m00_choice_en.py
"""
import csv
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "ANSYS분석결과", "M00_메시수렴_H10_t0.3_N43")
CHOSEN = 1.25

rows = [r for r in csv.DictReader(open(os.path.join(OUT, "convergence.csv"), encoding="utf-8-sig")) if r["ok"] == "True"]
rows.sort(key=lambda r: -float(r["size_mm"]))                      # coarse -> fine
ext = {}
for r in csv.DictReader(open(os.path.join(OUT, "richardson.csv"), encoding="utf-8-sig")):
    try:
        ext[r["quantity"]] = float(r["extrapolated"])
    except (KeyError, ValueError):
        pass

size = [float(r["size_mm"]) for r in rows]
x = list(range(len(rows)))
ic = size.index(CHOSEN)
f_err = [(float(r["f_fin_min_Hz"]) / ext["f_fin_min_Hz"] - 1) * 100 for r in rows]
t_err = [float(r["Tmax_C"]) - ext["Tmax_C"] for r in rows]
nodes = [int(r["nodes"]) for r in rows]

fig, axs = plt.subplots(3, 1, figsize=(7.5, 8.2), sharex=True)
panels = [(axs[0], f_err, "Frequency error [%]", "(a) Lowest fin mode frequency: error vs converged value", "%+.2f %%"),
          (axs[1], t_err, "Temperature error [K]", "(b) Maximum housing temperature: error vs converged value", "%+.3f K")]
for ax, y, ylab, title, fmt in panels:
    ax.plot(x, y, "o-", color="C0")
    ax.plot(x[ic], y[ic], "o", ms=14, mfc="none", mec="C3", mew=2)
    for xi, yi in zip(x, y):
        ax.annotate(fmt % yi, (xi, yi), textcoords="offset points", xytext=(0, 9), ha="center", fontsize=8)
    ax.set_ylabel(ylab)
    ax.set_title(title, fontsize=10, loc="left")
    ax.grid(True, alpha=0.3)
lo, hi = axs[0].get_ylim()
axs[0].set_ylim(lo, hi + 0.15 * (hi - lo))
lo, hi = axs[1].get_ylim()
axs[1].set_ylim(lo, hi + 0.15 * (hi - lo))

ax = axs[2]
bars = ax.bar(x, nodes, color=["C3" if i == ic else "0.6" for i in x], width=0.6)
for xi, n in zip(x, nodes):
    ax.annotate("{:,}".format(n), (xi, n), textcoords="offset points", xytext=(0, 3), ha="center", fontsize=8)
ax.set_ylabel("Nodes (one sector)")
ax.set_title("(c) Cost: nodes per sector", fontsize=10, loc="left")
ax.set_ylim(0, max(nodes) * 1.15)
ax.grid(True, axis="y", alpha=0.3)
ax.set_xticks(x)
ax.set_xticklabels(["%g" % s for s in size])
ax.set_xlabel("Element size [mm]  (coarse  ->  fine)")
axs[0].annotate("selected 1.25 mm", (x[ic], f_err[ic]), textcoords="offset points", xytext=(28, 22), color="C3",
                fontsize=9, arrowprops=dict(arrowstyle="->", color="C3"))
fig.tight_layout()
fig.savefig(os.path.join(OUT, "images", "conv_8_mesh_choice_en.png"), dpi=150)
print("f_err", ["%.3f" % v for v in f_err], "t_err", ["%.4f" % v for v in t_err])
