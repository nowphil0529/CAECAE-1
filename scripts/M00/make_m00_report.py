# -*- coding: utf-8 -*-
"""M00 report: convergence table, Richardson extrapolation, graphs (plan docs/해석계획/ANSYS_해석계획.md 3.2).

    python make_m00_report.py <out folder of run_m00.ps1>

Reads <out>/levels/L<size>_level_result.json and mesh_quality.csv, writes
  convergence.csv     one row per level (values vs nodes)
  richardson.csv      2.5 / 1.25 / 0.625 mm: observed order p, extrapolated value, remaining mesh error
  mesh_quality.csv    all levels
  images/conv_*.png   graphs (data only: points and lines, no reference lines)
  summary.md          table + judgement per quantity (last two steps <= 2 % and shrinking -> converged)
"""
import csv
import glob
import json
import math
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = sys.argv[1]
plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False

QTY = [  # key, label, unit
    ("Tmax_C", "하우징 최대 온도", "°C"),
    ("seqv_wall_mid_avg_MPa", "von Mises 벽 길이 중앙 단면 최대 (평균)", "MPa"),
    ("seqv_wall_mid_unavg_MPa", "von Mises 벽 길이 중앙 단면 최대 (비평균)", "MPa"),
    ("seqv_wall_mid_nocorner_avg_MPa", "von Mises 벽 중앙 단면, 핀 뿌리 모서리 제외 (평균)", "MPa"),
    ("seqv_fin_root_mid_avg_MPa", "von Mises 핀 뿌리 길이 30~70 % 최대 (평균)", "MPa"),
    ("seqv_fin_root_mid_unavg_MPa", "von Mises 핀 뿌리 길이 30~70 % 최대 (비평균)", "MPa"),
    ("seqv_max_avg_MPa", "von Mises 전체 최대 (평균)", "MPa"),
    ("seqv_max_unavg_MPa", "von Mises 전체 최대 (비평균)", "MPa"),
    ("uz_front_absmax_mm", "앞 끝 축 방향 변위 (절댓값 최대)", "mm"),
    ("ur_fin_tip_absmax_mm", "핀 끝 반경 방향 변위 (절댓값 최대)", "mm"),
    ("f_fin_min_Hz", "가장 낮은 핀 모드 진동수", "Hz"),
]

rows = []
for p in glob.glob(os.path.join(OUT, "levels", "L*_level_result.json")):
    r = json.load(open(p))
    rows.append(r)
rows.sort(key=lambda r: -r["size_mm"])
ok = [r for r in rows if r.get("ok")]

# ---- convergence.csv
cols = ["size_mm", "fin_t_div", "nodes", "elements", "ok", "Tmax_C", "Tmax_r_mm", "Tmax_z_mm", "T_inner_avg_C",
        "energy_balance_pct", "seqv_wall_mid_avg_MPa", "seqv_wall_mid_unavg_MPa", "seqv_wall_mid_nocorner_avg_MPa",
        "seqv_wall_mid_nocorner_unavg_MPa", "wall_mid_section_z_mm", "seqv_fin_root_mid_avg_MPa",
        "seqv_fin_root_mid_unavg_MPa", "seqv_max_avg_MPa", "seqv_max_unavg_MPa", "seqv_max_r_mm", "seqv_max_z_mm",
        "uz_front_absmax_mm", "ur_fin_tip_absmax_mm", "f_fin_min_Hz", "f_fin_min_HI", "modes_per_HI", "error"]
with open(os.path.join(OUT, "convergence.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(cols)
    for r in rows:
        w.writerow([r.get(c, r.get("skipped", "")) if c == "error" else r.get(c, "") for c in cols])

# ---- mesh quality (all levels)
mq = []
for p in sorted(glob.glob(os.path.join(OUT, "levels", "L*_mesh_quality.csv"))):
    lines = open(p, encoding="utf-8").read().splitlines()
    mq += lines[1:]
    head = lines[0]
if mq:
    open(os.path.join(OUT, "mesh_quality.csv"), "w", encoding="utf-8").write(head + "\n" + "\n".join(mq) + "\n")


def by_size(s):
    for r in ok:
        if abs(r["size_mm"] - s) < 1e-9:
            return r
    return None


# ---- Richardson (2.5 / 1.25 / 0.625: refinement ratio 2)
rich = []
r1, r2, r3 = by_size(2.5), by_size(1.25), by_size(0.625)
for key, label, unit in QTY:
    row = {"quantity": key, "label": label, "unit": unit}
    if r1 and r2 and r3 and all(r.get(key) not in (None, "") for r in (r1, r2, r3)):
        f1, f2, f3 = abs(r1[key]), abs(r2[key]), abs(r3[key])
        row.update({"f_2.5": f1, "f_1.25": f2, "f_0.625": f3})
        d12, d23 = f1 - f2, f2 - f3
        if d23 != 0 and d12 / d23 > 0:
            p = math.log(d12 / d23) / math.log(2.0)
            fe = f3 + (f3 - f2) / (2.0 ** p - 1.0) if abs(2.0 ** p - 1.0) > 1e-12 else None
            row.update({"order_p": p, "extrapolated": fe,
                        "mesh_error_pct": abs(f3 - fe) / abs(fe) * 100.0 if fe else None, "note": ""})
        else:
            row["note"] = "변화 부호가 바뀜(진동 수렴) 또는 변화 0: 외삽하지 않음"
    else:
        row["note"] = "세 단계 중 빠진 값이 있음"
    rich.append(row)
rc = ["quantity", "label", "unit", "f_2.5", "f_1.25", "f_0.625", "order_p", "extrapolated", "mesh_error_pct", "note"]
with open(os.path.join(OUT, "richardson.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=rc)
    w.writeheader()
    for row in rich:
        w.writerow(dict((k, row.get(k, "")) for k in rc))


# ---- judgement: last two steps change <= 2 % and the change shrinks
def judge(key, p=None):
    # plan 3.2: last two changes <= 2 % and shrinking -> converged. Added (2026-12-04, M00 run):
    #  - both changes < 0.1 %: converged (the "shrinking" test is noise at that level)
    #  - Richardson order p < 0.5 while the value keeps growing: not converged, singularity suspected
    #    (corner lines without fillet), even if the last step happened to be small
    v = [(r["nodes"], abs(r[key])) for r in ok if r.get(key) not in (None, "")]
    if len(v) < 3:
        return "단계 부족", None, None
    ch = [(v[i][1] - v[i - 1][1]) / v[i - 1][1] * 100.0 for i in range(1, len(v))]
    last, prev = ch[-1], ch[-2]
    grows = v[-1][1] > v[0][1] * 1.05
    if max(abs(last), abs(prev)) < 0.1:
        return "수렴", last, prev
    if p is not None and p < 0.5 and grows:
        return "발산 (특이점 의심, 차수 p = %.2f)" % p, last, prev
    if p is None and grows and last > 0 and prev > 0 and abs(last) >= 0.8 * abs(prev):
        return "발산 (특이점 의심)", last, prev
    if abs(last) <= 2.0 and abs(last) <= abs(prev):
        return "수렴", last, prev
    return "미수렴", last, prev


# ---- graphs (data only)
os.makedirs(os.path.join(OUT, "images"), exist_ok=True)
groups = [("conv_1_temperature.png", ["Tmax_C"]),
          ("conv_2_stress_sections.png", ["seqv_wall_mid_avg_MPa", "seqv_wall_mid_nocorner_avg_MPa",
                                          "seqv_fin_root_mid_avg_MPa"]),
          ("conv_2b_stress_overall_max.png", ["seqv_max_avg_MPa", "seqv_max_unavg_MPa"]),
          ("conv_3_displacement.png", ["uz_front_absmax_mm", "ur_fin_tip_absmax_mm"]),
          ("conv_4_frequency.png", ["f_fin_min_Hz"])]
lab = dict((k, (l, u)) for k, l, u in QTY)
for name, keys in groups:
    fig, ax = plt.subplots(figsize=(7, 4.5))
    for k in keys:
        pts = [(r["nodes"], abs(r[k])) for r in ok if r.get(k) not in (None, "")]
        if pts:
            ax.plot([p[0] for p in pts], [p[1] for p in pts], "o-", label=lab[k][0])
    ax.set_xlabel("절점 수 (조각)")
    ax.set_ylabel(lab[keys[0]][1])
    if len(keys) > 1:
        ax.legend(fontsize=8)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "images", name), dpi=150)
    plt.close(fig)

# ---- mesh quality graphs: min / average / max of each metric vs nodes (std as error bar on the average)
if mq:
    qd = {}
    for line in mq:
        x = line.split(",")
        if len(x) == 7:
            qd.setdefault(x[2], []).append((int(x[1]), float(x[3]), float(x[4]), float(x[5]), float(x[6])))
    metrics = [m for m in ("ElementQuality", "Skewness", "AspectRatio", "JacobianRatio", "WarpingFactor") if m in qd]
    names = {"ElementQuality": "Element Quality", "Skewness": "Skewness", "AspectRatio": "Aspect Ratio",
             "JacobianRatio": "Jacobian Ratio", "WarpingFactor": "Warping Factor"}
    fig, axs = plt.subplots(1, len(metrics), figsize=(3.6 * len(metrics), 3.8))
    for ax, m in zip(axs, metrics):
        d = sorted(qd[m])
        n = [p[0] for p in d]
        ax.plot(n, [p[2] for p in d], "v-", label="최대")
        ax.errorbar(n, [p[3] for p in d], yerr=[p[4] for p in d], fmt="o-", capsize=3, label="평균 ± 표준편차")
        ax.plot(n, [p[1] for p in d], "^-", label="최소")
        ax.set_title(names[m], fontsize=10)
        ax.set_xlabel("절점 수 (조각)")
        ax.grid(True, alpha=0.3)
    axs[0].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "images", "conv_5_mesh_quality.png"), dpi=150)
    plt.close(fig)

# ---- summary.md
L = ["# M00 메시 수렴 요약 (H10, t0.3, N43)", "",
     "자동 생성(make_m00_report.py). 판정: 마지막 두 단계 변화 ≤ 2 %이고 변화가 줄면 수렴 (계획 3.2).", "",
     "| 단면 크기 mm | 핀 두께 칸 | 절점 | Tmax °C | 벽 중앙 MPa | 벽 중앙(모서리 제외) MPa | 핀 뿌리 중앙 MPa | 전체 최대 MPa (평균/비평균) | 앞 끝 uz mm | 핀 끝 ur mm | 핀 모드 Hz | 상태 |",
     "|---|---|---|---|---|---|---|---|---|---|---|---|"]
for r in rows:
    if r.get("ok"):
        L.append("| %g | %d | %d | %.4f | %.3f | %.3f | %.3f | %.1f / %.1f | %.5f | %.5f | %.1f | 풀림 |" % (
            r["size_mm"], r["fin_t_div"], r["nodes"], r["Tmax_C"], r["seqv_wall_mid_avg_MPa"],
            r["seqv_wall_mid_nocorner_avg_MPa"], r["seqv_fin_root_mid_avg_MPa"], r["seqv_max_avg_MPa"],
            r["seqv_max_unavg_MPa"], abs(r["uz_front_absmax_mm"]), abs(r["ur_fin_tip_absmax_mm"]), r["f_fin_min_Hz"]))
    else:
        L.append("| %g | %s | %s | | | | | | | | | %s |" % (r["size_mm"], r.get("fin_t_div", ""), r.get("nodes", ""),
                                                          r.get("skipped") or r.get("error") or "실패"))
L += ["", "| 값 | 마지막 변화 % | 그 전 변화 % | 판정 | Richardson 외삽 | 남은 메시 오차 % |", "|---|---|---|---|---|---|"]
rd = dict((x["quantity"], x) for x in rich)
for key, label, unit in QTY:
    x = rd.get(key, {})
    j, last, prev = judge(key, x.get("order_p"))
    L.append("| %s (%s) | %s | %s | %s | %s | %s |" % (
        label, unit, "%.3f" % last if last is not None else "", "%.3f" % prev if prev is not None else "", j,
        "%.6g" % x["extrapolated"] if x.get("extrapolated") else x.get("note", ""),
        "%.3f" % x["mesh_error_pct"] if x.get("mesh_error_pct") is not None else ""))
open(os.path.join(OUT, "summary.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))
