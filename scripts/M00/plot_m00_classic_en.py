"""M00 classic mesh convergence curves: result vs nodes (log scale), with the Richardson-extrapolated value
drawn as a separate point at the right ("extrapolated") and the selected 1.25 mm mesh circled.
Data: ANSYS분석결과/M00_메시수렴_H10_t0.3_N43/convergence.csv, richardson.csv.
Output: images/conv_9_classic_en.png
Usage: python plot_m00_classic_en.py
"""
import csv
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "ANSYS분석결과", "M00_메시수렴_H10_t0.3_N43")

rows = [r for r in csv.DictReader(open(os.path.join(OUT, "convergence.csv"), encoding="utf-8-sig")) if r["ok"] == "True"]
rows.sort(key=lambda r: int(r["nodes"]))
ext = {}
for r in csv.DictReader(open(os.path.join(OUT, "richardson.csv"), encoding="utf-8-sig")):
    try:
        ext[r["quantity"]] = float(r["extrapolated"])
    except (KeyError, ValueError):
        pass
nodes = [int(r["nodes"]) for r in rows]
size = [float(r["size_mm"]) for r in rows]
ic = size.index(1.25)
x_ext = nodes[-1] * 2.2                                   # where the extrapolated point is drawn

fig, axs = plt.subplots(1, 2, figsize=(12, 4.8))
for ax, key, ylab, title, fmt in ((axs[0], "f_fin_min_Hz", "Lowest fin mode frequency [Hz]", "(a) Frequency", "%.0f"),
                                  (axs[1], "Tmax_C", "Maximum housing temperature [°C]", "(b) Temperature", "%.2f")):
    y = [float(r[key]) for r in rows]
    ax.plot(nodes, y, "o-", color="C0", label="ANSYS result per mesh")
    ax.plot([x_ext], [ext[key]], "s", color="C2", ms=8, label="Extrapolated (Richardson)")
    ax.plot(nodes[ic], y[ic], "o", ms=15, mfc="none", mec="C3", mew=2, label="Selected mesh 1.25 mm")
    for n, s, v in zip(nodes, size, y):
        ax.annotate("%g mm" % s, (n, v), textcoords="offset points", xytext=(0, -16 if key == "f_fin_min_Hz" else 9),
                    ha="center", fontsize=8, color="0.3")
    ax.annotate(fmt % ext[key], (x_ext, ext[key]), textcoords="offset points", xytext=(0, 9), ha="center",
                fontsize=8, color="C2")
    ax.set_xscale("log")
    ax.set_xticks([2000, 5000, 10000, 20000, 50000])
    ax.set_xticklabels(["2,000", "5,000", "10,000", "20,000", "50,000"])
    ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.set_xlabel("Nodes (one sector, log scale)")
    ax.set_ylabel(ylab)
    ax.set_title(title, fontsize=10, loc="left")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend(fontsize=8, loc="best")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "images", "conv_9_classic_en.png"), dpi=150)
print("ok")
