"""Experiment 05 step 1: single-fin cantilever-plate modal analysis (MAPDL batch) vs theory.

For each fin (H, t) and mesh level a driver.inp sets the parameters and /INPUTs
apdl/fin_modal.inp. Results are compared with two analytical bounds for the first
(bending) mode of a cantilever of length H:
  beam  : f = (1.8751^2 / (2 pi H^2)) sqrt(E I / (rho A))           (no Poisson stiffening)
  strip : same with the plate stiffness D = E t^3 / (12 (1 - nu^2)) (infinitely wide plate)
A 100 mm long fin clamped along its long edge lies between the two, close to the strip value.

Usage: python run_fin_modal.py
Writes results/fin_modal_verification.csv.
"""
import csv
import math
import re
import subprocess
import time
from pathlib import Path

ANSYS_EXE = Path(r"C:\Program Files\ANSYS Inc\ANSYS Student\v261\ansys\bin\winx64\ANSYS261.exe")
EXP = Path(__file__).resolve().parents[1]
RUN = Path.home() / "ansys-work" / "exp05_run" / "fin"     # ASCII path for MAPDL
E, NU, RHO = 68.9e9, 0.33, 2700.0

FINS = [(0.020, 0.002), (0.030, 0.001), (0.030, 0.003), (0.010, 0.001)]
# elements through thickness / along height / along length (refinement ratio 2)
MESHES = {"coarse": (1, 8, 20), "medium": (2, 16, 40), "fine": (4, 32, 80)}


def theory(H, t):
    k = 1.87510407 ** 2 / (2 * math.pi * H ** 2)
    beam = k * math.sqrt(E * t ** 2 / 12 / RHO)
    strip = k * math.sqrt(E * t ** 2 / (12 * (1 - NU ** 2)) / RHO)
    return beam, strip


def run(H, t, mesh):
    ndt, ndh, ndl = MESHES[mesh]
    tag = f"H{H * 1000:g}_t{t * 1000:g}_{mesh}"
    wd = RUN / tag
    wd.mkdir(parents=True, exist_ok=True)
    (wd / "driver.inp").write_text(
        f"FH = {H}\nFT = {t}\nNDT = {ndt}\nNDH = {ndh}\nNDL = {ndl}\n"
        # relative path to the ASCII copy of the APDL file (RUN.parent / fin_apdl)
        "/INPUT,fin_modal,inp,..\\..\\fin_apdl\\\n/EXIT,NOSAVE\n")
    out = wd / "solve.out"
    cmd = [str(ANSYS_EXE), "-b", "-smp", "-np", "2", "-j", "fin", "-dir", str(wd),
           "-i", str(wd / "driver.inp"), "-o", str(out)]
    t0 = time.time()
    subprocess.run(cmd, cwd=wd, capture_output=True, text=True)
    log = out.read_text(errors="replace") if out.exists() else ""
    n_err = len(re.findall(r"\*\*\* ERROR \*\*\*", log))
    f = wd / "frequencies.csv"
    if n_err or not f.exists():
        raise RuntimeError(f"{tag}: MAPDL failed ({n_err} errors), see {out}")
    lines = f.read_text().splitlines()
    nn, ne = [float(v) for v in re.findall(r"[\d.]+", lines[0].split("=")[1])]
    freqs = [float(l.split(",")[1]) for l in lines[2:] if l.strip()]
    print(f"{tag}: {time.time() - t0:.0f} s, nodes {nn:.0f}, f = {[round(x, 1) for x in freqs]}")
    return dict(tag=tag, H_mm=H * 1000, t_mm=t * 1000, mesh=mesh, n_nodes=int(nn), n_elements=int(ne),
                **{f"f{i + 1}_Hz": v for i, v in enumerate(freqs)})


if __name__ == "__main__":
    # MAPDL /INPUT cannot take the Korean project path: copy the APDL file to an ASCII folder
    apdl_dir = RUN.parent / "fin_apdl"
    apdl_dir.mkdir(parents=True, exist_ok=True)
    (apdl_dir / "fin_modal.inp").write_bytes((EXP / "apdl" / "fin_modal.inp").read_bytes())
    rows = []
    for H, t in FINS:
        beam, strip = theory(H, t)
        for mesh in MESHES:
            r = run(H, t, mesh)
            r.update(f1_beam_theory_Hz=beam, f1_strip_theory_Hz=strip,
                     f1_vs_strip_pct=(r["f1_Hz"] - strip) / strip * 100)
            rows.append(r)
    out = EXP / "results" / "fin_modal_verification.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("written", out)
