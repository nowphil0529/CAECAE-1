"""F03 (plan docs/해석계획/ANSYS_해석계획.md 2.5): structured hex mesh of ONE 360/N deg sector of the NOVA 4
plate-fin housing plus the surrounding air, written as a Fluent ASCII .msh file. Pure Python (no numpy).

Units SI (m). Axis z, flow +z (propeller side z = 0 -> wire side z = L). Sector -pi/N .. +pi/N, fin centred on
theta = 0. Same solid as the Mechanical D jobs (scripts/D_design/sc_d_sector.py):
  cover    z 0 .. TC,   r < ROUT   (solid disc; a 1 mm axis hole r < R0 is left out, adiabatic)
  wall     z TC .. L,   RIN < r < ROUT
  fin      z 0 .. L,    ROUT < r < ROUT + H, |y| < t/2 (flat plate, cell faces lie exactly on y = +-t/2)
Not meshed: the stator cavity (z TC .. L, r < RIN; its wall r = RIN gets the motor heat flux) and the frame /
motor mount behind the housing (z > L, r < ROUT: adiabatic "support_wall"; the rear end face z = L of the wall is
adiabatic like in Mechanical).
Air: inlet z = -Lin (velocity inlet), outlet z = L + Lout (pressure outlet), outer r = Rfar (slip wall =
symmetry), axis r = R0 in front of the cover (symmetry). Sector sides: symmetry (the sector is mirror-symmetric
about theta = 0 and about its sides, so for a steady solution symmetry = rotational periodic).

Face zones (solid side is c0 on every solid/air interface, so the zone itself belongs to the solid):
  hs_front      z = 0 front faces of cover + fin              (coupled)
  hs_side_front housing / fin surface, 0 < z < L/2            (coupled)
  hs_side_rear  housing / fin surface, L/2 < z < L            (coupled)
  hs_fin_end    fin rear end z = L (touches the air behind)    (coupled, about 0.3 x H mm2)
  inner_wall    r = RIN, z TC .. L     -> heat flux
  cover_inner   z = TC, r < RIN        -> adiabatic
  rear_end      z = L, RIN < r < ROUT  -> adiabatic
  axis_solid    r = R0, z 0 .. TC      -> adiabatic
  support_wall  r = ROUT, z > L        -> adiabatic (air side)
  inlet, outlet, far (symmetry), axis_air (symmetry), sym_air_lo/hi, sym_solid_lo/hi (symmetry)

Usage: python f03_mesh.py out.msh H_mm t_mm N [--scale s] [--domain d] [--nose mm] [--info-only]
  nose : length of a half-ellipsoid spinner (base = housing outer diameter, adiabatic, no cells) in front of z = 0
         (0 = flat front face, plan 2.5). Under the spinner the cover front face is adiabatic (spinner_contact).
  scale : mesh density factor (1 = base). domain : multiplies Rfar - tip, Lin and Lout (1 = plan 2.5).
Prints a JSON line with the mesh info.
"""
import json
import math
import sys

RIN, ROUT, L, TC, R0 = 0.02475, 0.0275, 0.0605, 0.00275, 0.001


def spacing(a, b, da, db, dmax, g):
    """Node list a..b: spacing starts at da (None = free), grows by g, capped at dmax, and shrinks to db at b."""
    length = b - a
    m = 1
    while True:
        s = []
        for k in range(m):
            v = dmax
            if da is not None:
                v = min(v, da * g ** k)
            if db is not None:
                v = min(v, db * g ** (m - 1 - k))
            s.append(v)
        if sum(s) >= length or m > 2000:
            break
        m += 1
    f = length / sum(s)
    out, x = [a], a
    for v in s[:-1]:
        x += v * f
        out.append(x)
    out.append(b)
    return out


def tanh_side(n, beta):
    """n+1 fractions 0..1, clustered at 0."""
    tb = math.tanh(beta)
    return [1.0 - math.tanh(beta * (1.0 - i / n)) / tb for i in range(n + 1)]


def build(H, t, N, scale=1.0, domain=1.0, nose=0.0):
    s = scale
    TIP = ROUT + H
    HALF = math.pi / N
    rfar = TIP + domain * TIP          # plan: outer radius = 2 x fin tip radius
    lin, lout = domain * L, domain * 3 * L
    dbl = 0.04e-3 / s                  # first cell at the air / solid surfaces
    g = 1.15 ** (1 / s)

    # ---- radial nodes
    r = spacing(R0, RIN, None, 0.3e-3 / s, 1.0e-3 / s, g)
    r += spacing(RIN, ROUT, None, dbl * 2, 0.4e-3 / s, 1.3)[1:]
    i_rout = len(r) - 1
    r += spacing(ROUT, TIP, dbl, dbl, 0.4e-3 / s, g)[1:]
    i_tip = len(r) - 1
    r += spacing(TIP, rfar, dbl, None, 4.0e-3 / s, 1.12 ** (1 / s))[1:]
    i_rin = r.index(RIN)

    # ---- z nodes
    if nose > 0:                       # finer z steps along the spinner
        zu = spacing(0.0, nose, dbl, None, 0.8e-3 / s, g)
        zu += spacing(nose, lin, zu[-1] - zu[-2], None, 3.0e-3 / s, 1.12 ** (1 / s))[1:]
    else:
        zu = spacing(0.0, lin, dbl, None, 3.0e-3 / s, 1.12 ** (1 / s))
    z = [-v for v in reversed(zu)]
    z += spacing(0.0, TC, dbl, None, 0.5e-3 / s, g)[1:]
    d_tc = z[-1] - z[-2]
    z += spacing(TC, L / 2, d_tc, None, 1.2e-3 / s, g)[1:]
    z += spacing(L / 2, L, None, 0.1e-3 / s, 1.2e-3 / s, g)[1:]
    z += spacing(L, L + lout, 0.1e-3 / s, None, 6.0e-3 / s, 1.12 ** (1 / s))[1:]
    k0, k_tc, k_mid, k_l = z.index(0.0), z.index(TC), z.index(L / 2), z.index(L)

    # ---- theta per ring: fin-fitted between ROUT and TIP, blended to uniform outside
    n_fin = 2 if s < 1.5 else 4
    n_gap = max(8, 2 * round(8 * s))
    fr = tanh_side(n_gap, 1.8)

    def fitted(rr):
        a = math.asin(t / 2 / rr)
        fin = [-a + 2 * a * j / n_fin for j in range(n_fin + 1)]
        side = [a + (HALF - a) * f for f in fr]
        return [-x for x in reversed(side)] + fin[1:-1] + side

    M = 2 * n_gap + n_fin
    uni = [-HALF + 2 * HALF * j / M for j in range(M + 1)]
    th_rout, th_tip = fitted(ROUT), fitted(TIP)
    rings = []
    for i, rr in enumerate(r):
        if i_rout <= i <= i_tip:
            th = fitted(rr)
        elif i > i_tip:
            x = min(1.0, (rr - TIP) / (2 * H))
            w = x * x * (3 - 2 * x)
            th = [(1 - w) * a + w * b for a, b in zip(th_tip, uni)]
        else:
            x = min(1.0, (ROUT - rr) / (ROUT - RIN))
            w = x * x * (3 - 2 * x)
            th = [(1 - w) * a + w * b for a, b in zip(th_rout, uni)]
        rings.append(th)
    m_fin0, m_fin1 = n_gap, n_gap + n_fin

    NR, NZ = len(r) - 1, len(z) - 1

    def rb(zz):
        """spinner radius (half ellipsoid, length `nose`, base radius ROUT, tangent to the wall at z = 0)."""
        if nose <= 0 or zz >= 0:
            return ROUT
        if zz <= -nose:
            return R0
        return max(R0, ROUT * math.sqrt(max(0.0, 1 - (zz / nose) ** 2)))

    def rad(i, k):
        """node radius: with a spinner, the band ROUT..TIP is stretched to rb(z)..TIP in front of the housing."""
        if nose <= 0 or z[k] >= 0 or i < i_rout or i > i_tip:
            return r[i]
        b = rb(z[k])
        return b + (r[i] - ROUT) * (TIP - b) / (TIP - ROUT)

    def ctype(i, m, k):            # 0 none, 1 air, 2 solid
        if i < 0 or i >= NR or m < 0 or m >= M or k < 0 or k >= NZ:
            return -1
        zc, rc = 0.5 * (z[k] + z[k + 1]), 0.5 * (r[i] + r[i + 1])
        if nose > 0 and zc < 0 and i < i_rout:       # inside the spinner
            return 0
        if 0 < zc < TC and rc < ROUT:
            return 2
        if TC < zc < L and rc < RIN:
            return 0
        if TC < zc < L and rc < ROUT:
            return 2
        if zc > L and rc < ROUT:
            return 0
        if 0 < zc < L and ROUT < rc < TIP and m_fin0 <= m < m_fin1:
            return 2
        return 1

    ct = {}
    for k in range(NZ):
        for i in range(NR):
            for m in range(M):
                ct[(i, m, k)] = ctype(i, m, k)
    geo = dict(H=H, t=t, N=N, TIP=TIP, rfar=rfar, lin=lin, lout=lout, r=r, z=z, rings=rings, M=M, NR=NR, NZ=NZ,
               i_rin=i_rin, i_rout=i_rout, i_tip=i_tip, k0=k0, k_tc=k_tc, k_mid=k_mid, k_l=k_l, nose=nose, rb=rb, rad=rad)
    n_air = sum(1 for v in ct.values() if v == 1)
    n_sol = sum(1 for v in ct.values() if v == 2)
    info = dict(H_mm=H * 1e3, t_mm=t * 1e3, N=N, scale=scale, domain=domain, cells=n_air + n_sol, cells_air=n_air,
                cells_solid=n_sol, n_r=NR, n_theta=M, n_z=NZ, n_fin_theta=n_fin, n_gap_theta=n_gap,
                first_cell_mm=dbl * 1e3, rfar_mm=rfar * 1e3, inlet_mm=lin * 1e3, outlet_mm=lout * 1e3,
                spinner_mm=nose * 1e3)
    return geo, ct, info


def write_msh(path, geo, ct):
    r, z, rings, M, NR, NZ = geo["r"], geo["z"], geo["rings"], geo["M"], geo["NR"], geo["NZ"]
    TIP = geo["TIP"]

    # cell ids: air first, then solid
    cid = {}
    n = 0
    for typ in (1, 2):
        for k in range(NZ):
            for i in range(NR):
                for m in range(M):
                    if ct[(i, m, k)] == typ:
                        n += 1
                        cid[(i, m, k)] = n
    n_air = sum(1 for v in ct.values() if v == 1)
    n_cells = n

    # nodes: only those used by cells
    nid = {}
    nodes = []

    def node(i, m, k):
        key = (i, m, k)
        v = nid.get(key)
        if v is None:
            th = rings[i][m]
            rr = geo["rad"](i, k)
            nodes.append((rr * math.cos(th), rr * math.sin(th), z[k]))
            v = len(nodes)
            nid[key] = v
        return v

    def cell_of(i, m, k):
        return ct.get((i, m, k), -1)

    zones = {}

    def add(name, quad, c_from, c_to):
        """quad: 4 node keys; c_from = cell the face belongs to (c0), c_to = other cell or None.
        Orientation: right-hand normal points into c0 (Fluent convention)."""
        ids = [node(*q) for q in quad]
        zones.setdefault(name, []).append((ids, c_from, c_to))

    # face definitions per direction: quad corners on the face, in a fixed order whose right-hand normal points
    # to +direction; reversed when c0 lies on the minus side.
    def classify(lo, hi, key_lo, key_hi, fc):
        """lo / hi: cell types on the minus / plus side. Returns (zone, c0_key, c1_key, c0_on_plus)."""
        zc, rc = fc
        L_ = L
        if lo > 0 and hi > 0:
            if lo == hi:
                return ("interior_air" if lo == 1 else "interior_solid"), key_lo, key_hi, False
            # interface: solid is c0
            sol_plus = hi == 2
            ks, ka = (key_hi, key_lo) if sol_plus else (key_lo, key_hi)
            if abs(zc) < 1e-12:
                nm = "hs_front"
            elif abs(zc - L_) < 1e-12:
                nm = "hs_fin_end"
            elif zc < L_ / 2:
                nm = "hs_side_front"
            else:
                nm = "hs_side_rear"
            return nm, ks, ka, sol_plus
        # boundary
        if lo > 0:
            typ, key, plus = lo, key_lo, False
        else:
            typ, key, plus = hi, key_hi, True
        return typ, key, None, plus

    total_faces = 0
    for k in range(NZ + 1):
        for i in range(NR + 1):
            for m in range(M + 1):
                # z-normal face at node plane k, spanning (i..i+1, m..m+1)
                if i < NR and m < M:
                    lo, hi = cell_of(i, m, k - 1), cell_of(i, m, k)
                    if lo > 0 or hi > 0:
                        quad = [(i, m, k), (i + 1, m, k), (i + 1, m + 1, k), (i, m + 1, k)]   # normal +z
                        fc = (z[k], 0.5 * (r[i] + r[i + 1]))
                        res = classify(lo, hi, (i, m, k - 1), (i, m, k), fc)
                        if isinstance(res[0], str):
                            nm, c0, c1, plus = res
                        else:
                            typ, c0, c1, plus = res
                            rc = fc[1]
                            if k == 0:
                                nm = "inlet"
                            elif k == NZ:
                                nm = "outlet"
                            elif typ == 2 and abs(z[k]) < 1e-12:
                                nm = "spinner_contact"
                            elif typ == 2 and abs(z[k] - TC) < 1e-12:
                                nm = "cover_inner"
                            elif typ == 2 and abs(z[k] - L) < 1e-12:
                                nm = "rear_end"
                            else:
                                raise ValueError("unclassified z face at z %g r %g" % (z[k], rc))
                        add(nm, quad if plus else quad[::-1], c0, c1)
                        total_faces += 1
                # r-normal face at ring i, spanning (m..m+1, k..k+1)
                if m < M and k < NZ:
                    lo, hi = cell_of(i - 1, m, k), cell_of(i, m, k)
                    if lo > 0 or hi > 0:
                        quad = [(i, m, k), (i, m + 1, k), (i, m + 1, k + 1), (i, m, k + 1)]   # normal +r
                        zc = 0.5 * (z[k] + z[k + 1])
                        res = classify(lo, hi, (i - 1, m, k), (i, m, k), (zc, r[i]))
                        if isinstance(res[0], str):
                            nm, c0, c1, plus = res
                        else:
                            typ, c0, c1, plus = res
                            if i == NR:
                                nm = "far"
                            elif i == 0:
                                nm = "axis_air" if typ == 1 else "axis_solid"
                            elif typ == 2 and i == geo["i_rin"]:
                                nm = "inner_wall"
                            elif typ == 1 and i == geo["i_rout"] and zc > L:
                                nm = "support_wall"
                            elif typ == 1 and i == geo["i_rout"] and zc < 0 and geo["nose"] > 0:
                                nm = "spinner" if geo["rb"](zc) > 1.5 * R0 else "axis_air"
                            else:
                                raise ValueError("unclassified r face at r %g z %g" % (r[i], zc))
                        add(nm, quad if plus else quad[::-1], c0, c1)
                        total_faces += 1
                # theta-normal face at column m, spanning (i..i+1, k..k+1)
                if i < NR and k < NZ:
                    lo, hi = cell_of(i, m - 1, k), cell_of(i, m, k)
                    if lo > 0 or hi > 0:
                        quad = [(i, m, k), (i, m, k + 1), (i + 1, m, k + 1), (i + 1, m, k)]   # normal +theta
                        zc = 0.5 * (z[k] + z[k + 1])
                        rc = 0.5 * (r[i] + r[i + 1])
                        res = classify(lo, hi, (i, m - 1, k), (i, m, k), (zc, rc))
                        if isinstance(res[0], str):
                            nm, c0, c1, plus = res
                        else:
                            typ, c0, c1, plus = res
                            side = "lo" if m == 0 else "hi"
                            if m not in (0, M):
                                raise ValueError("unclassified theta face at r %g z %g m %d" % (rc, zc, m))
                            nm = ("sym_air_" if typ == 1 else "sym_solid_") + side
                        add(nm, quad if plus else quad[::-1], c0, c1)
                        total_faces += 1

    # Fluent: right-hand normal of the node order points to c0? Fluent 3D convention: for face nodes n1..n4
    # the right-hand rule normal points toward c0 ... we built the normal toward the c0 side above ("plus"
    # means c0 is on the plus side and the quad normal points +), so it holds.
    spec = [("interior_air", 0x2, "interior"), ("interior_solid", 0x2, "interior"),
            ("hs_front", 0x3, "wall"), ("hs_side_front", 0x3, "wall"), ("hs_side_rear", 0x3, "wall"),
            ("hs_fin_end", 0x3, "wall"), ("inner_wall", 0x3, "wall"), ("cover_inner", 0x3, "wall"),
            ("rear_end", 0x3, "wall"), ("axis_solid", 0x3, "wall"), ("support_wall", 0x3, "wall"),
            ("spinner", 0x3, "wall"), ("spinner_contact", 0x3, "wall"),
            ("inlet", 0xa, "velocity-inlet"), ("outlet", 0x5, "pressure-outlet"), ("far", 0x7, "symmetry"),
            ("axis_air", 0x7, "symmetry"), ("sym_air_lo", 0x7, "symmetry"), ("sym_air_hi", 0x7, "symmetry"),
            ("sym_solid_lo", 0x7, "symmetry"), ("sym_solid_hi", 0x7, "symmetry")]
    unknown = set(zones) - set(s[0] for s in spec)
    if unknown:
        raise ValueError("zones without spec: %s" % unknown)
    spec = [s for s in spec if zones.get(s[0])]
    n_faces = sum(len(zones[s[0]]) for s in spec)
    with open(path, "w") as fh:
        fh.write('(0 "F03 NOVA 4 plate-fin housing sector + air")\n(2 3)\n')
        fh.write("(10 (0 1 %x 0 3))\n(10 (1 1 %x 1 3)(\n" % (len(nodes), len(nodes)))
        fh.write("\n".join("%.12e %.12e %.12e" % p for p in nodes))
        fh.write("\n))\n(12 (0 1 %x 0))\n(12 (2 1 %x 1 4))\n" % (n_cells, n_air))
        fh.write("(12 (3 %x %x 1 4))\n" % (n_air + 1, n_cells))
        fh.write("(13 (0 1 %x 0))\n" % n_faces)
        first = 1
        for zid, (name, bc, _) in enumerate(spec, start=4):
            fl = zones[name]
            last = first + len(fl) - 1
            fh.write("(13 (%x %x %x %x 4)(\n" % (zid, first, last, bc))
            fh.write("\n".join("%x %x %x %x %x %x" % (q[0], q[1], q[2], q[3], cid[c0], cid[c1] if c1 else 0)
                               for q, c0, c1 in fl))
            fh.write("\n))\n")
            first = last + 1
        fh.write("(45 (2 fluid air)())\n(45 (3 solid housing)())\n")
        for zid, (name, _, ztype) in enumerate(spec, start=4):
            fh.write("(45 (%d %s %s)())\n" % (zid, ztype, name))
    return {k: len(v) for k, v in zones.items()}, len(nodes)


if __name__ == "__main__":
    a = sys.argv[1:]
    info_only = "--info-only" in a
    a = [x for x in a if x != "--info-only"]
    opts = {}
    for key in ("--scale", "--domain", "--nose"):
        if key in a:
            j = a.index(key)
            opts[key[2:]] = float(a[j + 1]) / (1000.0 if key == "--nose" else 1.0)
            del a[j:j + 2]
    out, H, t, N = a[0], float(a[1]) / 1000, float(a[2]) / 1000, int(a[3])
    geo, ct, info = build(H, t, N, **opts)
    if not info_only:
        counts, nn = write_msh(out, geo, ct)
        info["nodes"] = nn
        info["faces"] = counts
    print(json.dumps(info))
