"""English versions of the M00 mesh convergence graphs (same data and layout as make_m00_report.py).

Reads ANSYS분석결과/M00_메시수렴_H10_t0.3_N43/convergence.csv and mesh_quality.csv and writes
images/conv_1_temperature_en.png ... conv_5_mesh_quality_en.png next to the Korean ones.
Usage: python plot_m00_en.py
"""
import csv
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "ANSYS분석결과", "M00_메시수렴_H10_t0.3_N43")

LAB = {  # key: (label, unit)
    "Tmax_C": ("Maximum housing temperature", "°C"),
    "seqv_wall_mid_avg_MPa": ("von Mises, wall mid-length section max (averaged)", "MPa"),
    "seqv_wall_mid_nocorner_avg_MPa": ("von Mises, wall mid-length section, fin-root corner excluded (averaged)", "MPa"),
    "seqv_fin_root_mid_avg_MPa": ("von Mises, fin root 30-70 % of length max (averaged)", "MPa"),
    "seqv_max_avg_MPa": ("von Mises, model max (averaged)", "MPa"),
    "seqv_max_unavg_MPa": ("von Mises, model max (unaveraged)", "MPa"),
    "uz_front_absmax_mm": ("Front end axial displacement (abs. max)", "mm"),
    "ur_fin_tip_absmax_mm": ("Fin tip radial displacement (abs. max)", "mm"),
    "f_fin_min_Hz": ("Lowest fin mode frequency", "Hz"),
}
GROUPS = [("conv_1_temperature_en.png", ["Tmax_C"]),
          ("conv_2_stress_sections_en.png", ["seqv_wall_mid_avg_MPa", "seqv_wall_mid_nocorner_avg_MPa",
                                             "seqv_fin_root_mid_avg_MPa"]),
          ("conv_2b_stress_overall_max_en.png", ["seqv_max_avg_MPa", "seqv_max_unavg_MPa"]),
          ("conv_3_displacement_en.png", ["uz_front_absmax_mm", "ur_fin_tip_absmax_mm"]),
          ("conv_4_frequency_en.png", ["f_fin_min_Hz"])]
XLABEL = "Nodes (one sector)"

rows = [r for r in csv.DictReader(open(os.path.join(OUT, "convergence.csv"), encoding="utf-8-sig"))
        if r["ok"] == "True"]
rows.sort(key=lambda r: int(r["nodes"]))
os.makedirs(os.path.join(OUT, "images"), exist_ok=True)

for name, keys in GROUPS:
    fig, ax = plt.subplots(figsize=(7, 4.5))
    for k in keys:
        pts = [(int(r["nodes"]), abs(float(r[k]))) for r in rows if r.get(k) not in (None, "")]
        if pts:
            ax.plot([p[0] for p in pts], [p[1] for p in pts], "o-", label=LAB[k][0])
    ax.set_xlabel(XLABEL)
    ax.set_ylabel("%s [%s]" % (LAB[keys[0]][0], LAB[keys[0]][1]) if len(keys) == 1 else LAB[keys[0]][1])
    if len(keys) > 1:
        ax.legend(fontsize=8)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "images", name), dpi=150)
    plt.close(fig)

# mesh quality: min / average +- std / max of each metric vs nodes
qd = {}
for r in csv.DictReader(open(os.path.join(OUT, "mesh_quality.csv"), encoding="utf-8-sig")):
    qd.setdefault(r["metric"], []).append((int(r["nodes"]), float(r["min"]), float(r["max"]),
                                           float(r["average"]), float(r["std"])))
metrics = [m for m in ("ElementQuality", "Skewness", "AspectRatio", "JacobianRatio", "WarpingFactor") if m in qd]
names = {"ElementQuality": "Element Quality", "Skewness": "Skewness", "AspectRatio": "Aspect Ratio",
         "JacobianRatio": "Jacobian Ratio", "WarpingFactor": "Warping Factor"}
if metrics:
    fig, axs = plt.subplots(1, len(metrics), figsize=(3.6 * len(metrics), 3.8), squeeze=False)
    for ax, m in zip(axs[0], metrics):
        d = sorted(qd[m])
        n = [p[0] for p in d]
        ax.plot(n, [p[2] for p in d], "v-", label="Max")
        ax.errorbar(n, [p[3] for p in d], yerr=[p[4] for p in d], fmt="o-", capsize=3, label="Average ± std")
        ax.plot(n, [p[1] for p in d], "^-", label="Min")
        ax.set_title(names[m], fontsize=10)
        ax.set_xlabel(XLABEL)
        ax.grid(True, alpha=0.3)
    axs[0][0].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "images", "conv_5_mesh_quality_en.png"), dpi=150)
    plt.close(fig)
print("done")
