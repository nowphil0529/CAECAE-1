"""Write 3D quarter-model meshes for the H = 20 mm heat sinks into the Fluent run folder.

Usage: python make_meshes3d.py [N ...] [--scale s] [--info-only]
"""
import sys
import time
from pathlib import Path

from finned_cylinder_mesh3d import build, write_msh
from fl_session import RUN

args = sys.argv[1:]
scale, info_only = 1.0, "--info-only" in args
args = [a for a in args if a != "--info-only"]
if "--scale" in args:
    i = args.index("--scale")
    scale = float(args[i + 1])
    del args[i:i + 2]
for N in [int(a) for a in args] or [9, 12, 18, 36, 72]:
    t0 = time.time()
    even = lambda v: max(2, 2 * round(v / 2))  # noqa: E731
    nodes, cells, solid, geo, info = build(
        N, gap_ds=0.6e-3 / scale, n_gap_min=even(8 * scale), n_fin_rad=round(24 * scale),
        growth=1.12 ** (1 / scale), nz_fin=round(12 * scale), dz_end=1.0e-3 / scale,
        z_growth=1.15 ** (1 / scale))
    print(f"N={N} scale={scale}: {info}")
    if info_only:
        continue
    tag = f"3D_H20_N{N}" + ("" if scale == 1 else f"_s{scale:g}")
    out = Path(RUN) / "cases" / tag
    out.mkdir(parents=True, exist_ok=True)
    counts = write_msh(out / "mesh.msh", nodes, cells, solid, geo)
    print(f"  written {out / 'mesh.msh'} in {time.time() - t0:.0f} s, faces {counts}")
