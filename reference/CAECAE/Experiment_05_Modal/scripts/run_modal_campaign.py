"""Experiment 05 campaign: modal + pre-stressed modal of all 27 housing designs (H x t x N).

Operating temperature for the prestress = max housing temperature with emissivity 0.1 from
Experiment 04 (Fluent). The 16 designs without a Fluent run (t = 1 or 3 mm except at H20/N16)
use the t = 2 mm value of the same H and N: Experiment 04 showed that t changes the temperature
by only 1-2 K. Such temperatures are flagged T_source = "estimated_from_t2".

Usage: python run_modal_campaign.py   (cases with an existing modes_classified.csv are reused)
Writes results/modal_summary.csv.
"""
import math
from pathlib import Path

import pandas as pd

from run_housing_modal import RUN, run

EXP = Path(__file__).resolve().parents[1]
THERMAL = EXP.parent / "Experiment_04_Design_Study" / "results" / "design_summary.csv"
R, R_IN, L, RHO = 0.040, 0.036, 0.100, 2700.0
F_EXC, F_REQ = 800.0, 1040.0

temps = pd.read_csv(THERMAL).set_index("design")["Tmax_eps0.1_C"].to_dict()


def op_temperature(H, t, N):
    tag = f"H{H}_t{t}_N{N}"
    if tag in temps:
        return temps[tag], "cfd"
    return temps[f"H{H}_t2_N{N}"], "estimated_from_t2"


def summary(tag):
    m = pd.read_csv(RUN / tag / "modes_classified.csv")
    fin = m[m.type == "fin"]
    hou = m[m.type == "housing"]
    return dict(f_low_Hz=m.freq_Hz.min(),
                f_fin_Hz=fin.freq_Hz.min() if len(fin) else math.nan,
                f_fin_hi=int(fin.loc[fin.freq_Hz.idxmin(), "harmonic_index"]) if len(fin) else -1,
                f_housing_Hz=hou.freq_Hz.min() if len(hou) else math.nan)


rows = []
for H in (10, 20, 30):
    for t in (1, 2, 3):
        for N in (8, 16, 24):
            T_op, src = op_temperature(H, t, N)
            r = dict(design=f"H{H}_t{t}_N{N}", H_mm=H, t_mm=t, N=N,
                     mass_g=RHO * (math.pi * (R ** 2 - R_IN ** 2) * L + N * H / 1000 * t / 1000 * L) * 1000,
                     T_op_C=T_op, T_source=src)
            for label, pre in (("free", None), ("pre", T_op)):
                tag = f"H{H:g}_t{t:g}_N{N}" + (f"_pre{pre:g}" if pre is not None else "")
                if not (RUN / tag / "modes_classified.csv").exists():
                    run(H, t, N, prestress=pre, tag=tag)
                for k, v in summary(tag).items():
                    r[f"{k}_{label}"] = v
            r["prestress_change_pct"] = (r["f_fin_Hz_pre"] - r["f_fin_Hz_free"]) / r["f_fin_Hz_free"] * 100
            r["fin_pass_1040"] = bool(min(r["f_fin_Hz_pre"], r["f_fin_Hz_free"]) >= F_REQ)
            r["any_mode_near_800"] = bool(min(abs(r["f_low_Hz_pre"] - F_EXC), abs(r["f_low_Hz_free"] - F_EXC))
                                          < 0.3 * F_EXC)
            rows.append(r)
            # f_housing is NaN when no housing-dominated mode lies among the computed modes
            print(r["design"], f"{r['f_fin_Hz_free']:.0f} {r['f_fin_Hz_pre']:.0f} "
                  f"{r['f_housing_Hz_free']:.0f}", flush=True)

out = EXP / "results" / "modal_summary.csv"
pd.DataFrame(rows).to_csv(out, index=False, float_format="%.5g")
print("written", out)
