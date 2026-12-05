# -*- coding: utf-8 -*-
"""S01: collect the D01-D24 results (D24 = H10 t0.2, 24th grid cell added 2026-12-05) (plan docs/해석계획/ANSYS_해석계획.md 6.1, report checklist
docs/해석계획/리포트용_결과_체크리스트.md 3) into ANSYS분석결과/S01_결과모음/.

    python scripts/S01/make_s01.py            (run in the repo root or anywhere: paths are from this file)

Input : ANSYS분석결과/D??_H*_t*/ (approved and organized results: summary.csv, result.json, notes.md)
        report/통합안_이재필/data/design_space.csv (hand calculation: N0, plate-formula frequency, fin mass)
Output: D_all.csv            one row per design (S-1)
        T5_top3.csv          the three lightest designs that pass both checks (S-3)
        T6_hand_vs_fem.csv   hand calculation vs FEM (S-4)
        T8_thermal_all.csv   every thermal run (all N)
        T9_modal_all.csv     modal result per design
        images/F9_nmin_vs_H.png, F11_fem_vs_plate.png, F12_selection_map.png (S-2; data only, no reference lines)
        summary.md           table, flags, selection steps, designs still missing
"""
import csv
import glob
import json
import math
import os
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
RES = os.path.join(ROOT, u"ANSYS분석결과")
OUT = os.path.join(RES, u"S01_결과모음")
HAND = os.path.join(ROOT, u"report", u"통합안_이재필", u"data", u"design_space.csv")
T_LIMIT, F_LIMIT, GAP_MIN = 100.0, 1662.0, 3.3
F_RECHECK = 1670.0              # plan 3.2: below this the 1.25 mm mesh (+0.44 %) must be rechecked finer
os.makedirs(os.path.join(OUT, "images"), exist_ok=True)
plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False

# ---- hand calculation
hand = {}
with open(HAND, encoding="utf-8") as f:
    for r in csv.DictReader(f):
        hand[r["id"]] = r
ALL_IDS = ["D%02d" % i for i in range(1, 25)]

# ---- organized D results
rows, thermal_rows, missing = [], [], []
for did in ALL_IDS:
    folders = sorted(glob.glob(os.path.join(RES, did + "_H*")))
    folders = [p for p in folders if u"재해석" not in p] + [p for p in folders if u"재해석" in p]
    if not folders:
        missing.append(did)
        continue
    d = folders[-1]                                   # a re-run folder (_재해석2) wins
    res = json.load(open(os.path.join(d, "result.json"), encoding="utf-8-sig"))
    with open(os.path.join(d, "summary.csv"), encoding="utf-8") as f:
        summ = list(csv.DictReader(f))
    notes = open(os.path.join(d, "notes.md"), encoding="utf-8").read()
    for s in summ:
        thermal_rows.append({"id": did, "H_mm": s["H_mm"], "t_mm": s["t_mm"], "N": s["N"], "gap_mm": s["gap_mm"],
                             "nodes": s["nodes"], "Tmax_C": s["Tmax_C"], "Tmax_location": s["Tmax_location"],
                             "energy_balance_pct": s["energy_balance_pct"], "thermal_pass": s["thermal_pass"],
                             "fin_mass_g": s["fin_mass_g"], "run_by": s["run_by"]})
    h = hand.get(did, {})
    H, t = float(res["H_mm"]), float(res["t_mm"])
    nmin = res.get("N_min")
    row_n = [s for s in summ if nmin is not None and int(s["N"]) == int(nmin)]
    gap = float(row_n[0]["gap_mm"]) if row_n else None
    f = res.get("f_fin_min_Hz")
    f_plate = 798.8e3 * t / (H * H)
    if res.get("thermal_fail"):
        verdict = u"열 탈락"
    elif f is not None and f < F_LIMIT:
        verdict = u"모달 탈락"
    elif f is not None:
        verdict = u"통과"
    else:
        verdict = u"확인 필요"
    flags = []
    tm = res.get("Tmax_C_at_N_min")
    if tm is not None and T_LIMIT - tm < 0.2:
        flags.append(u"열 여유 %.2f K" % (T_LIMIT - tm))
    if gap is not None and gap < 4.0:
        flags.append(u"핀 간격 %.2f mm (하한 3.3 근접, h 확인)" % gap)
    if f is not None and F_LIMIT <= f < F_RECHECK:
        flags.append(u"진동수 1,662~1,670 Hz: 더 촘촘한 메시로 재확인")
    if u"대체 규칙" in notes or (u"대체" in str(res.get("mesh_used"))):
        flags.append(u"대체 메시(계획 3.3)")
    rows.append({
        "id": did, "H_mm": H, "t_mm": t, "t_factor": h.get("t_factor", ""), "t_min_mm": h.get("t_min_mm", ""),
        "N0_hand": h.get("N_hand", res.get("N0")), "N_min": nmin, "N_run": " ".join(str(x) for x in res.get("N_run", [])),
        "Tmax_C": tm, "thermal_margin_K": (T_LIMIT - tm) if tm is not None else None, "gap_mm": gap,
        "f_fin_min_Hz": f, "f_fin_min_HI": res.get("f_fin_min_HI"), "modes_per_HI": res.get("modes_per_HI"),
        "f_plate_Hz": f_plate, "f_fem_over_plate": (f / f_plate) if f else None,
        "modal_margin_pct": ((f / F_LIMIT - 1) * 100) if f else None,
        "fin_mass_g": res.get("fin_mass_g"), "housing_mass_g": res.get("housing_mass_g"),
        "fin_mass_hand_g": h.get("fin_mass_hand_g", ""), "verdict": verdict,
        "mesh_used": " / ".join(res.get("mesh_used") or []), "nodes_max": res.get("nodes_max"),
        "flags": "; ".join(flags), "folder": os.path.basename(d)})


def write_csv(name, data, cols):
    with open(os.path.join(OUT, name), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in data:
            w.writerow(dict((k, ("%.6g" % v) if isinstance(v, float) else ("" if v is None else v)) for k, v in r.items()))


COLS = ["id", "H_mm", "t_mm", "t_factor", "t_min_mm", "N0_hand", "N_min", "N_run", "Tmax_C", "thermal_margin_K", "gap_mm",
        "f_fin_min_Hz", "f_fin_min_HI", "modes_per_HI", "f_plate_Hz", "f_fem_over_plate", "modal_margin_pct",
        "fin_mass_g", "housing_mass_g", "fin_mass_hand_g", "verdict", "mesh_used", "nodes_max", "flags", "folder"]
write_csv("D_all.csv", rows, COLS)
write_csv("T8_thermal_all.csv", thermal_rows, list(thermal_rows[0].keys()) if thermal_rows else ["id"])
write_csv("T9_modal_all.csv", rows, ["id", "H_mm", "t_mm", "N_min", "f_fin_min_Hz", "f_fin_min_HI", "modes_per_HI",
                                     "f_plate_Hz", "f_fem_over_plate", "modal_margin_pct", "verdict"])
passing = sorted([r for r in rows if r["verdict"] == u"통과"], key=lambda r: r["fin_mass_g"])
write_csv("T5_top3.csv", passing[:3], ["id", "H_mm", "t_mm", "N_min", "Tmax_C", "thermal_margin_K", "gap_mm", "f_fin_min_Hz",
                                       "modal_margin_pct", "fin_mass_g", "housing_mass_g", "flags"])
t6 = []
for r in rows:
    t6.append({"id": r["id"], "N0_hand": r["N0_hand"], "N_min_fem": r["N_min"],
               "dN": (int(r["N_min"]) - int(r["N0_hand"])) if r["N_min"] is not None and r["N0_hand"] not in ("", None) else "",
               "f_plate_Hz": r["f_plate_Hz"], "f_fem_Hz": r["f_fin_min_Hz"],
               "f_diff_pct": ((r["f_fin_min_Hz"] / r["f_plate_Hz"] - 1) * 100) if r["f_fin_min_Hz"] else None,
               "fin_mass_hand_g": r["fin_mass_hand_g"], "fin_mass_fem_g": r["fin_mass_g"]})
write_csv("T6_hand_vs_fem.csv", t6, list(t6[0].keys()) if t6 else ["id"])

# ---- figures (data only: points / lines, legend, no reference lines or shading)
FACTORS = [("x1.0", "×1.0", "#1f77b4", "o"), ("x1.25", "×1.25", "#ff7f0e", "s"), ("x1.5", "×1.5", "#2ca02c", "^")]


def in_factor(r, key):
    return key in [x.strip() for x in str(r["t_factor"]).split("/")]


if rows:
    # F9: N_min vs H, one line per thickness factor, hand N0 as hollow markers
    fig, ax = plt.subplots(figsize=(7, 4.5))
    for key, lab, col, mk in FACTORS:
        pts = sorted([(r["H_mm"], r["N_min"], r["N0_hand"]) for r in rows if in_factor(r, key) and r["N_min"] is not None])
        if not pts:
            continue
        ax.plot([p[0] for p in pts], [p[1] for p in pts], marker=mk, color=col, label=u"FEM N_min, 두께 %s" % lab)
        ax.plot([p[0] for p in pts], [float(p[2]) for p in pts], marker=mk, color=col, ls="none", mfc="none", ms=10,
                label=u"손계산 N0, 두께 %s" % lab)
    ax.set_xlabel(u"핀 높이 H (mm)")
    ax.set_ylabel(u"열 통과 최소 핀 개수")
    ax.legend(fontsize=7, ncol=2)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "images", "F9_nmin_vs_H.png"), dpi=200)
    plt.close(fig)

    # F11: FEM lowest fin mode vs plate formula, labelled by design; ratio vs H beside it
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))
    for key, lab, col, mk in FACTORS:
        pts = [r for r in rows if in_factor(r, key) and r["f_fin_min_Hz"]]
        ax1.plot([r["f_plate_Hz"] for r in pts], [r["f_fin_min_Hz"] for r in pts], marker=mk, color=col, ls="none",
                 label=u"두께 %s" % lab)
        ax2.plot([r["H_mm"] for r in sorted(pts, key=lambda r: r["H_mm"])],
                 [r["f_fem_over_plate"] for r in sorted(pts, key=lambda r: r["H_mm"])], marker=mk, color=col,
                 label=u"두께 %s" % lab)
    for r in rows:
        if r["f_fin_min_Hz"]:
            ax1.annotate(r["id"], (r["f_plate_Hz"], r["f_fin_min_Hz"]), fontsize=6, xytext=(3, 3), textcoords="offset points")
    ax1.set_xlabel(u"판 식 f = 798.8e3·t/H² (Hz)")
    ax1.set_ylabel(u"FEM 가장 낮은 핀 모드 (Hz)")
    ax2.set_xlabel(u"핀 높이 H (mm)")
    ax2.set_ylabel(u"FEM / 판 식")
    for a in (ax1, ax2):
        a.grid(True, alpha=0.3)
        a.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "images", "F11_fem_vs_plate.png"), dpi=200)
    plt.close(fig)

    # F12: selection map, H vs fin mass, marker / colour by verdict, lightest pass labelled
    VER = [(u"통과", "#2ca02c", "o"), (u"모달 탈락", "#d62728", "x"), (u"열 탈락", "#9467bd", "s"), (u"확인 필요", "#7f7f7f", "d")]
    fig, ax = plt.subplots(figsize=(7, 4.5))
    for v, col, mk in VER:
        pts = [r for r in rows if r["verdict"] == v]
        if pts:
            ax.plot([r["H_mm"] for r in pts], [r["fin_mass_g"] for r in pts], marker=mk, color=col, ls="none", ms=8,
                    label="%s (%d)" % (v, len(pts)))
    for r in rows:
        ax.annotate(r["id"], (r["H_mm"], r["fin_mass_g"]), fontsize=6, xytext=(4, -2), textcoords="offset points")
    if passing:
        b = passing[0]
        ax.annotate(u"최경량 통과: %s, %.1f g" % (b["id"], b["fin_mass_g"]), (b["H_mm"], b["fin_mass_g"]),
                    xytext=(12, 30), textcoords="offset points", fontsize=8, arrowprops=dict(arrowstyle="->"))
    ax.set_xlabel(u"핀 높이 H (mm)")
    ax.set_ylabel(u"핀 무게 (g, 하우징 전체 N개)")
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "images", "F12_selection_map.png"), dpi=200)
    plt.close(fig)

# ---- summary.md
L = [u"# S01 결과 모음 (D01~D24)", "",
     u"자동 생성: `scripts/S01/make_s01.py`. 입력은 승인·정리된 `ANSYS분석결과/D??_*/` 폴더와 손계산 `report/통합안_이재필/data/design_space.csv`.", "",
     u"- 모은 설계: %d / 24" % len(rows),
     u"- 아직 없는 설계: %s" % (", ".join(missing) if missing else u"없음"), "",
     u"## 전체 결과 (핀 무게순)", "",
     u"| 설계 | H mm | t mm | 배율 | 손계산 N₀ | N_min | Tmax °C | 열 여유 K | 간격 mm | 핀 모드 Hz (조화 지수) | 판 식 Hz | FEM/판 식 | 핀 g | 하우징 g | 판정 | 표시 |",
     "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for r in sorted(rows, key=lambda r: r["fin_mass_g"]):
    L.append(u"| %s | %g | %g | %s | %s | %s | %.2f | %.2f | %s | %s | %.0f | %s | %.1f | %.1f | %s | %s |" % (
        r["id"], r["H_mm"], r["t_mm"], r["t_factor"], r["N0_hand"], r["N_min"], r["Tmax_C"], r["thermal_margin_K"],
        "%.2f" % r["gap_mm"] if r["gap_mm"] else "", ("%.0f (%s)" % (r["f_fin_min_Hz"], r["f_fin_min_HI"])) if r["f_fin_min_Hz"] else "",
        r["f_plate_Hz"], ("%.3f" % r["f_fem_over_plate"]) if r["f_fem_over_plate"] else "", r["fin_mass_g"], r["housing_mass_g"],
        r["verdict"], r["flags"]))
L += ["", u"## 선정 단계 (계획 1.1: 열·모달을 모두 통과한 안 중 핀 무게가 가장 작은 안)", "",
      u"1. 열 통과: %d개 (열 탈락 %d개)" % (len([r for r in rows if r["verdict"] != u"열 탈락"]), len([r for r in rows if r["verdict"] == u"열 탈락"])),
      u"2. 모달 통과: %d개 (모달 탈락 %d개)" % (len(passing), len([r for r in rows if r["verdict"] == u"모달 탈락"])),
      u"3. 핀 무게순 상위 3안 (`T5_top3.csv`):"]
for i, r in enumerate(passing[:3]):
    L.append(u"   %d. %s: H%g t%g N%s, 핀 %.1f g, Tmax %.2f °C, %.0f Hz%s" % (
        i + 1, r["id"], r["H_mm"], r["t_mm"], r["N_min"], r["fin_mass_g"], r["Tmax_C"], r["f_fin_min_Hz"],
        (u" — 주의: " + r["flags"]) if r["flags"] else ""))
L += [u"4. 최경량안 확정 전 확인: 위 '표시' 칸. 핀 간격이 3.3 mm에 가까운 안은 h 49 가정에 민감하다. 팀 결정 2026-12-05: Fluent h 확인(F03)은 연구에서 제외하고 h 49 가정으로 확정한다.",
      "", u"## 그림", "", u"- `images/F9_nmin_vs_H.png`: 열 통과 최소 핀 개수 vs H (두께 배율별 FEM 선 + 손계산 N0 빈 표시)",
      u"- `images/F11_fem_vs_plate.png`: FEM 가장 낮은 핀 모드 vs 판 식, FEM/판 식 비 vs H",
      u"- `images/F12_selection_map.png`: 판정 지도 (H vs 핀 무게, 통과/모달 탈락/열 탈락)"]
open(os.path.join(OUT, "summary.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("S01: %d designs, missing %s, passing %d, lightest %s" % (len(rows), missing, len(passing), passing[0]["id"] if passing else None))
