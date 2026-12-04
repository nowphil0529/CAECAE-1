# -*- coding: utf-8 -*-
# Ansys Mechanical (2026 R1): cyclic-symmetry modal of one 360/N deg sector (plan 2.4).
# Sent by wb_d_step.wbjn, which prepends P_<key> = u"..." for every step parameter.
#   Cyclic Region (low / high = sector side faces), cylindrical CS on z
#   Fixed Support on the rear (wire side, z = L) WALL end face only; fin end faces and everything else free
#   harmonic index 0 .. N/2; modes per harmonic index 6, then 12, 24 until the cumulative effective mass
#   fraction of harmonic index 0 and 1 changes by less than 1 %p in every direction (plan 2.4)
#   fin / housing: fin-tip (r > Rout + 0.9 H) max |U| / wall (r <= Rout) max |U| >= 3 -> fin mode
# Writes <stepdir>\mech_result.json, modes.csv, mech_log.txt, images\mode_*.png
import json
import math
import os
import re
import traceback

STEP = P_stepdir
H, T, NF = float(P_H), float(P_t), int(P_N)
SIZE, TDIV = float(P_size_mm), int(P_fin_t_div)
MODE_STEPS = [int(x) for x in (globals().get("P_mode_steps") or u"6,12,24").split(",")]
# images: "lowest" = lowest fin mode of every harmonic index (default), "all" = every fin mode, "0" = none
IMAGE_MODE = globals().get("P_images") or u"lowest"
# mesh stages to try, in order (job param modal_methods): Standard, ProgramControlled, ProgramControlled_body,
# Standard_body, Tet. Default = all five. D14 (H30 t2.9) hung inside GenerateMesh on "Standard, 1.25 mm / 2 cells"
# (no return, no CPU) on two laptops, so its re-run job uses "Tet" only.
ALL_STAGES = [("Standard", True), ("ProgramControlled", True), ("ProgramControlled", False), ("Standard", False), ("Tet", True)]
_mm = [x.strip() for x in (globals().get("P_modal_methods") or u"").split(",") if x.strip()]
STAGES = [((n.replace("_body", "")), not n.endswith("_body")) for n in _mm] if _mm else ALL_STAGES
IMAGES = IMAGE_MODE != u"0"
HALF_DEG = 180.0 / NF
HI_MAX = NF // 2
RIN, ROUT, LEN, TC = 24.75, 27.5, 60.5, 2.75
R_TIP = ROUT + 0.9 * H
FIN_RATIO = 3.0
F_LIMIT = 1662.0
NODE_LIMIT = 128000 // 2           # the cyclic solver duplicates the sector
MASS_TOL = 0.01                    # 1 %p

LOG = []
OUT = {"kind": "modal", "H_mm": H, "t_mm": T, "N": NF, "size_mm": SIZE, "fin_t_div": TDIV, "ok": False}


def log(msg):
    LOG.append(msg)
    f = open(STEP + u"\\mech_log.txt", "w")
    f.write(u"\n".join(LOG).encode("utf-8"))
    f.close()


def save():
    f = open(STEP + u"\\mech_result.json", "w")
    f.write(json.dumps(OUT, indent=2))
    f.close()


def sel(ids):
    s = ExtAPI.SelectionManager.CreateSelectionInfo(SelectionTypeEnum.GeometryEntities)
    s.Ids = ids
    return s


def apdl_post(nm):
    return """
/POST1
/CYCEXPAND,,OFF
*DIM,DMR,ARRAY,%(n)d,4
DMI = 0
*DO,DML,1,%(nls)d
*DO,DMS,1,%(nm)d
DMI = DMI+1
SET,DML,DMS
*GET,DMF,ACTIVE,0,SET,FREQ
CSYS,1
NSEL,S,LOC,X,%(rtip)g,1000
NSORT,U,SUM,0,1
*GET,DMUF,SORT,0,MAX
NSEL,S,LOC,X,0,%(rw)g
NSORT,U,SUM,0,1
*GET,DMUW,SORT,0,MAX
NUSORT
ALLSEL,ALL
CSYS,0
DMR(DMI,1) = DML-1
DMR(DMI,2) = DMS
DMR(DMI,3) = DMF
DMR(DMI,4) = DMUF/MAX(DMUW,1E-30)
*ENDDO
*ENDDO
*CFOPEN,d_modes,csv
*VWRITE,DMR(1,1),DMR(1,2),DMR(1,3),DMR(1,4)
(F6.0,',',F6.0,',',F16.6,',',F14.4)
*CFCLOS
""" % {"n": (HI_MAX + 1) * nm, "nls": HI_MAX + 1, "nm": nm, "rtip": R_TIP, "rw": ROUT + 0.001}


def mass_fractions(txt):
    # summed "RATIO EFF.MASS TO TOTAL MASS" of the found modes, per harmonic index and direction (X, Y, Z;
    # the rotation tables have no ratio), from the participation factor tables in solve.out.
    # The "CUMULATIVE MASS FRACTION" column is NOT used: it is relative to the found modes and always ends at 1.
    # The solver prints these tables only for some harmonic indices (seen: 0, 4, 8, 12). Returns {(HI, dir): ratio}.
    res, hi, d = {}, None, None
    for line in txt.splitlines():
        m = re.search(r"CYCLIC SYMMETRY HARMONIC INDEX[ .]+(\d+)", line)
        if m:
            hi = int(m.group(1))
        m = re.search(r"PARTICIPATION FACTOR CALCULATION \*+\s*(ROTX|ROTY|ROTZ|X|Y|Z)\s+DIRECTION", line)
        if m:
            d = m.group(1)
        if line.strip().startswith("sum") and d in ("X", "Y", "Z") and hi is not None:
            nums = line.split()[1:]
            if len(nums) == 2:
                res[(hi, d)] = float(nums[1])
            d = None
    return res


try:
    log("modal H %g t %g N %d, size %g mm, fin thickness divisions %d, mode steps %s"
        % (H, T, NF, SIZE, TDIV, MODE_STEPS))
    model = ExtAPI.DataModel.Project.Model
    an = model.Analyses[0]
    try:
        ExtAPI.Application.ActiveUnitSystem = MechanicalUnitSystem.StandardNMM
    except Exception as ex:
        log("could not set the active unit system: %s" % ex)
    an.AnalysisSettings.SolverUnits = SolverUnitsControlType.Manual
    an.AnalysisSettings.SolverUnitSystem = WBUnitSystemType.ConsistentNMM
    bodies = model.Geometry.GetChildren(DataModelObjectCategory.Body, True)
    geos = [b.GetGeoBody() for b in bodies]
    for b in bodies:
        b.Material = "Al6061_T6"
    faces, edges = {}, {}
    for g in geos:
        for f in g.Faces:
            faces[f.Id] = f
        for e in g.Edges:
            edges[e.Id] = e
    log("bodies %d (%s), faces %d, edges %d" % (len(bodies), [b.Name for b in bodies], len(faces), len(edges)))
    if not bodies:
        log("geometry children: %s, state %s" % ([c.Name for c in model.Geometry.Children], model.Geometry.ObjectState))
        for msg in ExtAPI.Application.Messages:
            log("message [%s]: %s" % (msg.Severity, msg.DisplayString))
        raise Exception("no bodies in Mechanical")

    zmax = max(f.Centroid[2] for f in faces.values())
    u = zmax / LEN
    wall_end, fin_end, low, high = [], [], [], []
    for f in faces.values():
        if f.SurfaceType != GeoSurfaceTypeEnum.GeoSurfacePlane:
            continue
        c = f.Centroid
        r = math.hypot(c[0], c[1]) / u
        z = c[2] / u
        th = math.degrees(math.atan2(c[1], c[0]))
        if abs(z - LEN) < 1e-3:
            (wall_end if r < ROUT else fin_end).append(f)
        elif abs(th + HALF_DEG) < 0.05:
            low.append(f)
        elif abs(th - HALF_DEG) < 0.05:
            high.append(f)
    log("rear wall end %s, rear fin end %s, low %s, high %s"
        % ([f.Id for f in wall_end], [f.Id for f in fin_end], [f.Id for f in low], [f.Id for f in high]))
    if len(wall_end) != 1 or len(fin_end) != 1 or not low or len(low) != len(high):
        raise Exception("face classification not as expected")

    cs = model.CoordinateSystems.AddCoordinateSystem()
    cs.CoordinateSystemType = CoordinateSystemTypeEnum.Cylindrical
    cs.Name = "Cylindrical (z = cyclic axis)"
    cyc = model.AddSymmetry().AddCyclicRegion()
    cyc.LowBoundaryLocation = sel([f.Id for f in low])
    cyc.HighBoundaryLocation = sel([f.Id for f in high])
    cyc.CoordinateSystem = cs

    mesh = model.Mesh
    mesh.ElementOrder = ElementOrder.Quadratic
    meth = mesh.AddAutomaticMethod()
    meth.Location = sel([g.Id for g in geos])
    meth.Method = MethodType.MultiZone
    # MultiZone decomposition: Standard is tried first (with hard edge sizes ProgramControlled gave a non-conformal
    # mesh on the shared topology, D18), ProgramControlled next (Standard failed on some cyclic sectors, D05 modal).
    _dattr = [x for x in dir(meth) if "ecompos" in x]

    def set_decomp(dt):
        for _a in _dattr:
            try:
                setattr(meth, _a, dt)
            except Exception:
                log("MultiZone %s not set: %s" % (_a, traceback.format_exc().splitlines()[-1]))

    bsz = mesh.AddSizing()
    bsz.Location = sel([g.Id for g in geos])
    tedges = [e.Id for e in edges.values() if e.CurveType == GeoCurveTypeEnum.GeoCurveLine
              and abs(e.Length / u - T) < 1e-3]
    es = mesh.AddSizing()
    es.Location = sel(tedges)
    es.Type = SizingType.NumberOfDivisions
    es.Behavior = SizingBehavior.Hard
    # every other edge: hard element size (same as M00, scripts/M00/mech_m00.py; with the body sizing alone
    # MultiZone changed its decomposition between sizes)
    eh = mesh.AddSizing()
    eh.Location = sel([e.Id for e in edges.values() if e.Id not in tedges])
    eh.Type = SizingType.ElementSize
    eh.Behavior = SizingBehavior.Hard
    # attempts (plan 3.3): sizes 1) size, fin thickness cells max(TDIV, ceil(t / size)) (near-square cells, as in M00)
    # 2) size, TDIV cells  3) section size x1.25, x1.6, x2.0 with TDIV cells; each size list is tried with
    # (Standard, hard edges) -> (ProgramControlled, hard edges) -> (ProgramControlled, body sizing only)
    # -> (Standard, body sizing only) until the mesh is made and the sector stays under the limit.
    # The mesh used is recorded (mesh_size_used, fin_t_div_used, edge_hard, decomposition).
    # D10 (H25 t1.7 N17) failed all 16 of these with the mesh made but state NotSolved (cyclic low / high match):
    # the first stage also tries nearby sizes (x0.8, x0.88, x1.12, x1.4) and one more fin thickness cell, and a last
    # stage meshes with patch-conforming tetrahedra (decomposition "Tet"), which match cyclic faces more easily.
    td0 = max(TDIV, int(math.ceil(T / SIZE - 1e-9)))
    cands = [(SIZE, td0), (SIZE, TDIV)] + [(SIZE * f, TDIV) for f in (1.25, 1.6, 2.0)]
    std_cands = cands + [(SIZE, td0 + 1)] + [(SIZE * f, td0) for f in (0.8, 0.88, 1.12, 1.4)]
    body_cands = [(SIZE, TDIV)] + [(SIZE * f, TDIV) for f in (1.25, 1.6, 2.0)]
    tet_cands = [(SIZE, td0), (SIZE * 0.8, td0 + 1), (SIZE * 1.25, td0)]
    attempts, state = [], None
    log("modal mesh stages: %s" % STAGES)
    for dname, hard in STAGES:
        if dname == "Tet":
            meth.Method = MethodType.AllTriAllTet
            try:
                meth.Algorithm = MeshMethodAlgorithm.PatchConforming
            except Exception:
                log("tet algorithm not set: %s" % traceback.format_exc().splitlines()[-1])
        else:
            set_decomp(getattr(DecompositionType, dname))
        eh.Suppressed = not hard
        seen = set()
        for s_, td_ in (tet_cands if dname == "Tet" else std_cands if dname == "Standard" and hard else cands if hard else body_cands):
            if (s_, td_) in seen:
                continue
            seen.add((s_, td_))
            bsz.ElementSize = Quantity("%g [mm]" % s_)
            if hard:
                eh.ElementSize = Quantity("%g [mm]" % s_)
            es.NumberOfDivisions = td_
            n_msg = len(list(ExtAPI.Application.Messages))
            mesh.GenerateMesh()
            state = str(mesh.ObjectState)
            attempts.append("%s, %s, %g mm / %d cells: %s, %d nodes" % (dname, "hard edges" if hard else "body sizing only",
                                                                       s_, td_, state, mesh.Nodes))
            log("mesh attempt " + attempts[-1])
            if state != "Solved":
                for msg in list(ExtAPI.Application.Messages)[n_msg:]:
                    sv = str(msg.Severity)
                    if "Error" in sv or "Warning" in sv:
                        log("  message [%s]: %s" % (sv, msg.DisplayString))
            if state == "Solved" and mesh.Nodes <= NODE_LIMIT:
                OUT.update({"mesh_size_used": s_, "fin_t_div_used": td_, "edge_hard": hard, "decomposition": dname})
                break
        if "mesh_size_used" in OUT:
            break
    OUT.update({"nodes": int(mesh.Nodes), "elements": int(mesh.Elements), "mesh_state": state,
                "mesh_attempts": attempts})
    for msg in ExtAPI.Application.Messages:
        sv = str(msg.Severity)
        if "Error" in sv or "Warning" in sv:
            log("message [%s]: %s" % (sv, msg.DisplayString))
    if "mesh_size_used" not in OUT:
        raise Exception("no mesh within %d nodes: %s" % (NODE_LIMIT, "; ".join(attempts)))
    # mesh quality (plan 3.2 metrics; same method as Exp09 mech_exp09.py QUALITY mode)
    qrows = []
    for metric in ("ElementQuality", "Skewness", "AspectRatio", "JacobianRatio", "WarpingFactor", "OrthogonalQuality"):
        try:
            mesh.MeshMetric = getattr(MeshMetricType, metric)
            st = [getattr(x, "Value", x) for x in (mesh.Minimum, mesh.Maximum, mesh.Average, mesh.StandardDeviation)]
            qrows.append("%s,%s,%s,%s,%s" % ((metric,) + tuple(st)))
        except Exception:
            log("mesh metric %s FAILED: %s" % (metric, traceback.format_exc().splitlines()[-1]))
    try:
        mesh.MeshMetric = getattr(MeshMetricType, "None")
    except Exception:
        pass
    f = open(STEP + u"\\mesh_quality.csv", "w")
    f.write("metric,min,max,average,std\n" + "\n".join(qrows) + "\n")
    f.close()
    log("mesh quality: %s" % "; ".join(qrows))

    fix = an.AddFixedSupport()
    fix.Location = sel([f.Id for f in wall_end])
    fix.Name = "Fixed - rear wall end face (fin end free)"
    aset = an.AnalysisSettings
    aset.HarmonicIndexRange = CyclicHarmonicIndex.Manual
    aset.MinimumHarmonicIndex = 0
    aset.MaximumHarmonicIndex = HI_MAX
    aset.HarmonicIndexInterval = 1
    try:
        aset.CalculateParticipationFactorResult = True
    except Exception:
        pass
    sol = an.Solution
    snip = sol.AddCommandSnippet()
    snip.Name = "APDL: all harmonic-index frequencies and fin/wall ratio"
    tdef = sol.AddTotalDeformation()

    wd = an.WorkingDir
    prev, rows, mf, used = None, [], {}, None
    for nm in MODE_STEPS:
        aset.MaximumModesToFind = nm
        snip.Input = apdl_post(nm)
        for fn in ("d_modes.csv", "solve.out"):
            try:
                os.remove(os.path.join(wd, fn))
            except Exception:
                pass
        an.Solve(True)
        status = str(sol.Status)
        so = os.path.join(wd, "solve.out")
        txt = open(so).read() if os.path.exists(so) else ""
        done = "RUN COMPLETED" in txt.upper()
        log("[%d modes] solve status %s, run completed %s" % (nm, status, done))
        if status != "Done" or not done:
            raise Exception("solve not done (%d modes)" % nm)
        rows = []
        p = os.path.join(wd, "d_modes.csv")
        if os.path.exists(p):
            for line in open(p).read().splitlines():
                x = [s.strip() for s in line.split(",")]
                if len(x) == 4:
                    rows.append((int(float(x[0])), int(float(x[1])), float(x[2]), float(x[3])))
        if len(rows) != (HI_MAX + 1) * nm or min(r[2] for r in rows) <= 0:
            raise Exception("mode list incomplete (%d rows)" % len(rows))
        mf = mass_fractions(txt)
        cur = dict((k, v) for k, v in mf.items() if k[0] in (0, 1))
        log("[%d modes] effective mass / total mass, summed (HI 0, 1): %s; tables printed for HI %s"
            % (nm, ", ".join("HI%d %s %.4f" % (k[0], k[1], v) for k, v in sorted(cur.items())),
               sorted(set(k[0] for k in mf))))
        used = nm
        if not cur:
            log("[%d modes] no participation factor table for HI 0 / 1 in solve.out" % nm)
            OUT["mass_fraction_note"] = "solver printed no participation factors for HI 0 / 1"
            break
        if 1 not in set(k[0] for k in cur):
            OUT["mass_fraction_note"] = "solver printed participation factors for HI %s only (no HI 1)" % sorted(set(k[0] for k in mf))
        if prev is not None:
            dmax = max(abs(cur.get(k, 0) - prev.get(k, 0)) for k in set(cur) | set(prev))
            log("[%d modes] largest change from the previous step %.4f" % (nm, dmax))
            if dmax < MASS_TOL:
                break
        prev = cur
    OUT["modes_per_HI"] = used
    OUT["mass_ratio_sum"] = dict(("HI%d_%s" % (k[0], k[1]), v) for k, v in sorted(mf.items()))
    OUT["solver_dir"] = wd

    fins = [r for r in rows if r[3] >= FIN_RATIO]
    low_fin = min(fins, key=lambda r: r[2]) if fins else None
    low_all = min(rows, key=lambda r: r[2])
    OUT.update({"n_modes": len(rows), "n_fin_modes": len(fins),
                "f_lowest_Hz": low_all[2], "f_lowest_HI": low_all[0], "f_lowest_type": "fin" if low_all[3] >= FIN_RATIO else "housing",
                "f_fin_min_Hz": low_fin[2] if low_fin else None, "f_fin_min_HI": low_fin[0] if low_fin else None,
                "f_fin_min_mode": low_fin[1] if low_fin else None,
                "modal_pass": (low_fin[2] >= F_LIMIT) if low_fin else None})
    log("lowest fin mode %s; lowest of all %s; fin modes %d of %d" % (low_fin, low_all, len(fins), len(rows)))
    f = open(STEP + u"\\modes.csv", "w")
    f.write("harmonic_index,mode,freq_Hz,tip_wall_ratio,type\n")
    for r in sorted(rows):
        f.write("%d,%d,%.4f,%.4f,%s\n" % (r + ("fin" if r[3] >= FIN_RATIO else "housing",)))
    f.close()
    m = re.findall(r"TOTAL MASS\s*=\s*([0-9.Ee+-]+)", txt)
    if m:
        OUT["solver_total_mass_t"] = float(m[0])     # N-mm units: tonne, two sector copies
    OUT["ok"] = True
    save()

    # ---- one picture per fin mode, expanded to 360 deg
    if IMAGES:
        imgdir = STEP + u"\\images"
        if not os.path.exists(imgdir):
            os.makedirs(imgdir)
        st = Ansys.Mechanical.Graphics.GraphicsImageExportSettings()
        st.CurrentGraphicsDisplay = False
        st.Resolution = GraphicsResolutionType.EnhancedResolution
        st.Width, st.Height = 800, 600
        st.Capture = GraphicsCaptureType.ImageAndLegend
        try:
            sol.CyclicSectorDisplayRangeBegin = 1
            sol.NumberofSectors = NF             # 360 deg expansion (name as in 2026 R1, see Exp09 log)
        except Exception:
            log("360 deg expansion property not set: %s" % traceback.format_exc().splitlines()[-1])
        if IMAGE_MODE == "all":
            pick = sorted(fins, key=lambda r: r[2])
        else:                                    # lowest fin mode of every harmonic index
            pick = []
            for hi in range(HI_MAX + 1):
                c = [r for r in fins if r[0] == hi]
                if c:
                    pick.append(min(c, key=lambda r: r[2]))
        log("images: %s, %d pictures" % (IMAGE_MODE, len(pick)))
        for r in pick:
            try:
                tdef.HarmonicIndex = r[0]
                tdef.CyclicMode = r[1]
                sol.EvaluateAllResults()
                tdef.Activate()
                ExtAPI.Graphics.Camera.SetSpecificViewOrientation(ViewOrientationType.Iso)
                ExtAPI.Graphics.Camera.SetFit()
                ExtAPI.Graphics.ExportImage(imgdir + u"\\mode_HI%02d_m%02d_%.0fHz.png" % (r[0], r[1], r[2]),
                                            GraphicsImageExportFormat.PNG, st)
            except Exception:
                log("image HI %d mode %d FAILED: %s" % (r[0], r[1], traceback.format_exc().splitlines()[-1]))
        log("fin mode images: %d" % len(os.listdir(imgdir)))
    log("DONE")
except Exception:
    OUT["error"] = traceback.format_exc().splitlines()[-1]
    save()
    log("FAILED\n" + traceback.format_exc())
