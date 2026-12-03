"""Experiment 02b: write the Experiment 02 3D quarter-model meshes (H = 20 mm, scale 1) into the
Experiment 02b run folder. Same function and the same arguments as Experiment_02_Kim2013/scripts/
make_meshes3d.py with scale = 1 (nothing changed), only the output folder differs.

Usage: python make_meshes.py [N ...]      (default 9 12 18 36 72)
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Experiment_02_Kim2013" / "scripts"))
from finned_cylinder_mesh3d import build, write_msh  # noqa: E402

RUN = Path.home() / "ansys-work" / "exp02b_run"

for N in [int(a) for a in sys.argv[1:]] or [9, 12, 18, 36, 72]:
    t0 = time.time()
    # make_meshes3d.py with scale = 1: gap_ds 0.6 mm, n_gap_min 8, n_fin_rad 24, growth 1.12,
    # nz_fin 12, dz_end 1 mm, z_growth 1.15 (all other arguments = build() defaults)
    nodes, cells, solid, geo, info = build(N, gap_ds=0.6e-3, n_gap_min=8, n_fin_rad=24, growth=1.12,
                                           nz_fin=12, dz_end=1.0e-3, z_growth=1.15)
    out = RUN / "cases" / f"3D_H20_N{N}"
    out.mkdir(parents=True, exist_ok=True)
    counts = write_msh(out / "mesh.msh", nodes, cells, solid, geo)
    print(f"N={N}: {info}\n  written {out / 'mesh.msh'} in {time.time() - t0:.0f} s, faces {counts}", flush=True)
