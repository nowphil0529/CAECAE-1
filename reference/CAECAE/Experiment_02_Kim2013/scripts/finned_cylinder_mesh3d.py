"""3D structured hex mesh (quarter model) of the Kim et al. (2013) finned horizontal cylinder,
written as a Fluent ASCII .msh file.

Units: SI (m). Cylinder axis = z, gravity along -y, first fin centred at the top (+y).
Quarter model: x >= 0 (vertical mid-plane symmetry) and z >= 0 (mid-length symmetry).
  0 <= z <= L/2          : finned heat sink, base cylinder r = R isothermal
  L/2 < z <= L/2 + Ls    : Teflon supporting block = adiabatic cylinder r = R (no fins)
Air fills R <= r <= R_far. Far boundaries (r = R_far and z = z_far) are pressure outlets.

The cross-section uses the same construction as finned_cylinder_mesh.py (nodes on concentric
circles, fin side edges exact straight lines), restricted to the half plane x >= 0.

Zones: air (fluid), fins (solid); base_wall, fin_root (fixed T), support_wall (adiabatic),
fin_interface (coupled two-sided), sym_x, sym_z (symmetry), far_r, far_z (pressure outlet).
"""
import math

import numpy as np

from finned_cylinder_mesh import _cluster, _radii


def _half_angles(N, rr, t, n_fin, n_gap):
    """Node angles on circle rr in [-pi/2, pi/2] (x >= 0), with exact nodes at +-pi/2."""
    d = math.asin(t / 2 / rr)
    phi = math.pi / 2 + 2 * math.pi * np.arange(N) / N
    s_fin = np.linspace(0, 1, n_fin + 1)[:-1]
    s_gap = _cluster(n_gap, 2.0)[:-1]
    out = []
    for k in range(N):
        a0, a1 = phi[k] - d, phi[k] + d
        b1 = phi[(k + 1) % N] - d + (2 * math.pi if k == N - 1 else 0)
        out.extend(a0 + s_fin * (a1 - a0))
        out.extend(a1 + s_gap * (b1 - a1))
    th = (np.array(out) + math.pi) % (2 * math.pi) - math.pi        # map to (-pi, pi]
    th = np.sort(th[np.abs(th) <= math.pi / 2 + 1e-9])
    th[0], th[-1] = -math.pi / 2, math.pi / 2
    return th


def build(N, R=0.030, H=0.020, t=0.001, L=0.050, Ls=0.200, R_far=0.45, z_far_extra=0.0,
          n_fin=2, gap_ds=0.6e-3, n_gap_min=8, n_fin_rad=24, growth=1.12, nz_fin=12,
          dz_end=1.0e-3, z_growth=1.15):
    if n_fin % 2 or n_gap_min % 2:
        raise ValueError("n_fin and n_gap must be even so that nodes lie on x = 0")
    gap_mid = 2 * math.pi * (R + H / 2) / N - t
    n_gap = max(n_gap_min, math.ceil(gap_mid / gap_ds))
    n_gap += n_gap % 2
    r, i_tip = _radii(R, H, R_far, n_fin_rad, growth)

    th_tip = _half_angles(N, r[i_tip], t, n_fin, n_gap)
    M = len(th_tip) - 1                                    # angular cells in the half plane
    th_uni = np.linspace(-math.pi / 2, math.pi / 2, M + 1)
    blend = 2 * H
    rings = []
    for i, rr in enumerate(r):
        if i <= i_tip:
            th = _half_angles(N, rr, t, n_fin, n_gap)
            assert len(th) == M + 1, (len(th), M + 1)
        else:
            x = min(1.0, (rr - r[i_tip]) / blend)
            w = x * x * (3 - 2 * x)
            th = (1 - w) * th_tip + w * th_uni
        rings.append(np.column_stack([rr * np.cos(th), rr * np.sin(th)]))
    xy = np.vstack(rings)                                 # 2D node (i, m) -> i*(M+1)+m

    # z layers: uniform-ish over the heat sink half, refined toward the fin end, then growing
    z_hs = L / 2 * (1 - (1 - np.linspace(0, 1, nz_fin + 1)) ** 1.0)
    z_out, dz, z = [], dz_end, L / 2
    z_far = L / 2 + Ls + z_far_extra
    while z < z_far - 1e-12:
        z += dz
        z_out.append(min(z, z_far))
        dz *= z_growth
    z_out = np.array(z_out)
    z_out = L / 2 + (z_out - L / 2) * (z_far - L / 2) / (z_out[-1] - L / 2)
    zs = np.concatenate([z_hs, z_out])
    k_end = nz_fin                                         # z index of the fin end plane

    n2 = len(xy)
    nodes = np.column_stack([np.tile(xy, (len(zs), 1)), np.repeat(zs, n2)])

    def nid(i, m, k):
        return k * n2 + i * (M + 1) + m + 1

    # fin membership of a 2D cell (i, m): cell centre inside a fin strip
    phi = math.pi / 2 + 2 * math.pi * np.arange(N) / N
    fin2d = np.zeros((len(r) - 1, M), dtype=bool)
    for i in range(i_tip):
        rc = 0.5 * (r[i] + r[i + 1])
        for m in range(M):
            p = 0.25 * (rings[i][m] + rings[i][m + 1] + rings[i + 1][m] + rings[i + 1][m + 1])
            ang = math.atan2(p[1], p[0])
            dist = np.abs((ang - phi + math.pi) % (2 * math.pi) - math.pi) * rc
            fin2d[i, m] = dist.min() < t / 2

    cells, solid = [], []
    for k in range(len(zs) - 1):
        for i in range(len(r) - 1):
            for m in range(M):
                cells.append((nid(i, m, k), nid(i + 1, m, k), nid(i + 1, m + 1, k), nid(i, m + 1, k),
                              nid(i, m, k + 1), nid(i + 1, m, k + 1), nid(i + 1, m + 1, k + 1),
                              nid(i, m + 1, k + 1)))
                solid.append(k < k_end and fin2d[i, m])
    info = dict(N=N, M=M, n_gap=n_gap, n_rad=len(r) - 1, n_fin_rad=i_tip, nz=len(zs) - 1,
                nz_fin=nz_fin, cells=len(cells), nodes=len(nodes), solid_cells=int(np.sum(solid)),
                R_far=R_far, z_far=float(zs[-1]))
    geo = dict(R=R, H=H, t=t, L=L, R_far=R_far, z_far=float(zs[-1]))
    return nodes, cells, np.array(solid), geo, info


HEX_FACES = ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))


def write_msh(path, nodes, cells, solid, geo):
    """Fluent ASCII 3D mesh. Face node order is fixed so that the right-hand normal points to c0."""
    order = np.concatenate([np.where(~solid)[0], np.where(solid)[0]])
    new_id = np.empty(len(cells), dtype=np.int64)
    new_id[order] = np.arange(1, len(cells) + 1)
    n_fluid = int((~solid).sum())
    cells = np.asarray(cells, dtype=np.int64)
    centre = nodes[cells - 1].mean(axis=1)

    faces = {}
    for c in range(len(cells)):
        for f in HEX_FACES:
            q = tuple(int(cells[c][j]) for j in f)
            key = tuple(sorted(q))
            faces.setdefault(key, []).append((c, q))

    R, Lh, R_far, z_far = geo["R"], geo["L"] / 2, geo["R_far"], geo["z_far"]
    zones = {k: [] for k in ("interior-fluid", "interior-solid", "fin_interface", "base_wall",
                             "fin_root", "support_wall", "sym_x", "sym_z", "far_r", "far_z")}
    for owners in faces.values():
        c0, q = owners[0]
        p = nodes[np.array(q) - 1]
        n = np.cross(p[1] - p[0], p[2] - p[1]) + np.cross(p[3] - p[2], p[0] - p[3])
        fc = p.mean(axis=0)
        if np.dot(n, centre[c0] - fc) < 0:     # make the right-hand normal point into c0
            q = q[::-1]
        if len(owners) == 2:
            c1 = owners[1][0]
            s0, s1 = solid[c0], solid[c1]
            key = ("interior-solid" if s0 else "interior-fluid") if s0 == s1 else "fin_interface"
            zones[key].append(q + (new_id[c0], new_id[c1]))
            continue
        rr = math.hypot(fc[0], fc[1])
        if abs(fc[2]) < 1e-9:
            key = "sym_z"
        elif abs(fc[0]) < 1e-9 and np.all(np.abs(p[:, 0]) < 1e-9):
            key = "sym_x"
        elif abs(fc[2] - z_far) < 1e-9:
            key = "far_z"
        elif abs(rr - R_far) < 1e-3 * R_far:
            key = "far_r"
        elif abs(rr - R) < 1e-3 * R:
            key = "support_wall" if fc[2] > Lh else ("fin_root" if solid[c0] else "base_wall")
        else:
            raise ValueError(f"unclassified boundary face at {fc}")
        zones[key].append(q + (new_id[c0], 0))

    spec = [("interior-fluid", 0x2, "interior"), ("interior-solid", 0x2, "interior"),
            ("fin_interface", 0x3, "wall"), ("base_wall", 0x3, "wall"), ("fin_root", 0x3, "wall"),
            ("support_wall", 0x3, "wall"), ("sym_x", 0x7, "symmetry"), ("sym_z", 0x7, "symmetry"),
            ("far_r", 0x5, "pressure-outlet"), ("far_z", 0x5, "pressure-outlet")]
    spec = [s for s in spec if zones[s[0]]]
    n_faces = sum(len(zones[s[0]]) for s in spec)
    with open(path, "w") as fh:
        fh.write('(0 "finned horizontal cylinder 3D quarter")\n(2 3)\n')
        fh.write(f"(10 (0 1 {len(nodes):x} 0 3))\n(10 (1 1 {len(nodes):x} 1 3)(\n")
        fh.write("\n".join(f"{x:.12e} {y:.12e} {z:.12e}" for x, y, z in nodes))
        fh.write(f"\n))\n(12 (0 1 {len(cells):x} 0))\n(12 (2 1 {n_fluid:x} 1 4))\n")
        if n_fluid < len(cells):
            fh.write(f"(12 (3 {n_fluid + 1:x} {len(cells):x} 1 4))\n")
        fh.write(f"(13 (0 1 {n_faces:x} 0))\n")
        first = 1
        for zid, (name, bc, _) in enumerate(spec, start=4):
            fl = zones[name]
            last = first + len(fl) - 1
            fh.write(f"(13 ({zid:x} {first:x} {last:x} {bc:x} 4)(\n")
            fh.write("\n".join(" ".join(f"{v:x}" for v in f) for f in fl))
            fh.write("\n))\n")
            first = last + 1
        fh.write("(45 (2 fluid air)())\n")
        if n_fluid < len(cells):
            fh.write("(45 (3 solid fins)())\n")
        for zid, (name, _, ztype) in enumerate(spec, start=4):
            fh.write(f"(45 ({zid} {ztype} {name})())\n")
    return {k: len(v) for k, v in zones.items()}
