# -*- coding: utf-8 -*-
# Ansys Mechanical (2026 R1) script for Experiment 09: cyclic-symmetry modal of ONE 15 deg sector (1/24).
# Sent from wb_exp09.wbjn via model.SendCommand; the journal prepends
#   OUTDIR = u"<results folder>"   IMGDIR = u"<images folder>"   TAG = u"H30_t2_N24"
#   LEVELS = ["coarse", "fine", "base"]  (mesh levels to solve, the last one stays in the project)
#   DO_IMAGES = True / False
# Steps: material -> cylindrical CS (z axis) -> Symmetry / Cyclic Region (low = theta -7.5 deg face,
#        high = theta +7.5 deg face) -> quadratic MultiZone hex mesh -> fixed support on the two WALL end
#        faces only (fin end faces free) -> modal, harmonic index 0..12, 6 modes each -> export.
# Frequencies of every (harmonic index, mode) pair are written by an APDL post command snippet
# (load step = harmonic index + 1, substep = mode; same addressing as Experiment 05) and cross-checked
# against Mechanical's own Total Deformation result for the lowest mode.
import json
import math
import os
import re
import traceback

NMODES = 6
# design from the tag "H<h>_t<t>_N<n>": sector = 360/N deg, harmonic index 0..N/2 (P7: N = 8, 16, 24)
_m = re.match(r"H([0-9.]+)_t([0-9.]+)_N([0-9]+)", TAG)
H_FIN, T_FIN, NF = float(_m.group(1)), float(_m.group(2)), int(_m.group(3))
HI_MAX = NF // 2
HALF_DEG = 180.0 / NF
# P7 mode (27 designs): separate log / json names so the P1-P6 files are not overwritten, and every
# mode gets a fin / housing label: fin-tip max |U| (nodes r > 40 + 0.9 H mm) / wall max |U| (r <= 40 mm)
# >= 3 -> fin mode (same 3.0 threshold as Experiment 05)
try:
    P7
except NameError:
    P7 = False
# QUALITY mode: mesh every level, write the mesh metrics (min / max / average / std) to
# mesh_quality_<tag>.csv and skip the solve; separate log name so the solved-run log is kept
try:
    QUALITY
except NameError:
    QUALITY = False
# UNIFORM mode (mesh convergence curve): levels "u<size>" scale every direction with the in-plane size
# (reference 1.25 mm = 40 axial, 2 fin-thickness, 2 wall-radial divisions; divisions rounded half up,
# at least 1); a level above the student node limit is skipped, never coarsened. ELEM = "hex" (MultiZone,
# SOLID186) or "tet" (patch-conforming tetrahedra, SOLID187). Rows go to mesh_convergence_uniform.csv.
try:
    UNIFORM
except NameError:
    UNIFORM = False
try:
    ELEM
except NameError:
    ELEM = "hex"
QUALITY_METRICS = ("ElementQuality", "Skewness", "AspectRatio", "JacobianRatioGaussPoints", "JacobianRatio",
                   "WarpingFactor", "ParallelDeviation", "MaximumCornerAngle", "OrthogonalQuality")
FIN_MODE_RATIO = 3.0
R_TIP = 40.0 + 0.9 * H_FIN
# Student MAPDL limit is 128,000 nodes, and the cyclic solver builds a DUPLICATE sector (cosine + sine
# parts), so the sector mesh itself must stay below 64,000 nodes. The planned fine level
# (0.625 mm, 80 axial, 4 thickness = 105,441 nodes) was refused ("would be exceeded by creation of the
# duplicate sector"), so the fine level keeps 40 axial divisions and the axial refinement is checked
# separately (level "axial80").
STUDENT_NODE_LIMIT = 128000 // 2
# level: (in-plane element size mm, axial divisions, fin-thickness divisions, wall-radial divisions)
LEVEL_DEF = {"coarse": (2.5, 20, 2, 2), "base": (1.25, 40, 2, 2), "fine": (0.625, 40, 4, 4),
             "axial80": (1.25, 80, 2, 2)}



def level_def(lev):
    if not lev.startswith("u"):
        return LEVEL_DEF[lev]
    size = float(lev[1:])
    div = lambda n: max(1, int(math.floor(n * 1.25 / size + 0.5)))
    return size, div(40), div(2), div(2)


LOG = []


def log(msg):
    LOG.append(msg)
    name = (u"\\mech_log_uniform_" + ELEM + u"_%s.txt" if UNIFORM else u"\\mech_log_quality_%s.txt" if QUALITY
            else (u"\\mech_log_p7_%s.txt" if P7 else u"\\mech_log_%s.txt"))
    f = open(OUTDIR + name % TAG, "w")
    f.write(u"\n".join(LOG).encode("utf-8"))
    f.close()


def sel(ids):
    s = ExtAPI.SelectionManager.CreateSelectionInfo(SelectionTypeEnum.GeometryEntities)
    s.Ids = ids
    return s


def img_settings():
    st = Ansys.Mechanical.Graphics.GraphicsImageExportSettings()
    st.CurrentGraphicsDisplay = False    # required for a custom resolution
    st.Resolution = GraphicsResolutionType.EnhancedResolution
    st.Width = 1600
    st.Height = 1000
    st.Capture = GraphicsCaptureType.ImageAndLegend
    return st


def export(obj, name, view=ViewOrientationType.Iso, fit=True):
    try:
        obj.Activate()
        ExtAPI.Graphics.Camera.SetSpecificViewOrientation(view)
        if fit:
            ExtAPI.Graphics.Camera.SetFit()
        ExtAPI.Graphics.ExportImage(IMGDIR + u"\\" + name, GraphicsImageExportFormat.PNG, img_settings())
        log("image %s" % name)
    except Exception:
        log("image %s FAILED\n%s" % (name, traceback.format_exc()))


APDL_POST = """
! Exp09: list every (harmonic index, mode) frequency of the cyclic modal result, with the
! fin-tip / wall displacement ratio (max |U| of nodes r > %(rtip)g mm over max |U| of nodes r <= 40 mm,
! sector + duplicate sector nodes, global cylindrical CSYS 1, solver units mm)
/POST1
/CYCEXPAND,,OFF
SET,LIST
*DIM,E9R,ARRAY,%(n)d,4
E9I = 0
*DO,E9L,1,%(nls)d
*DO,E9S,1,%(nm)d
E9I = E9I+1
SET,E9L,E9S
*GET,E9F,ACTIVE,0,SET,FREQ
CSYS,1
NSEL,S,LOC,X,%(rtip)g,1000
NSORT,U,SUM,0,1
*GET,E9UF,SORT,0,MAX
NSEL,S,LOC,X,0,40.001
NSORT,U,SUM,0,1
*GET,E9UW,SORT,0,MAX
NUSORT
ALLSEL,ALL
CSYS,0
E9R(E9I,1) = E9L-1
E9R(E9I,2) = E9S
E9R(E9I,3) = E9F
E9R(E9I,4) = E9UF/MAX(E9UW,1E-30)
*ENDDO
*ENDDO
*CFOPEN,exp09_modes,csv
*VWRITE,E9R(1,1),E9R(1,2),E9R(1,3),E9R(1,4)
(F6.0,',',F6.0,',',F16.6,',',F14.4)
*CFCLOS
""" % {"n": (HI_MAX + 1) * NMODES, "nls": HI_MAX + 1, "nm": NMODES, "rtip": R_TIP}


try:
    log("tag %s, levels %s, images %s" % (TAG, LEVELS, DO_IMAGES))
    model = ExtAPI.DataModel.Project.Model
    analysis = model.Analyses[0]
    body = model.Geometry.GetChildren(DataModelObjectCategory.Body, True)[0]
    body.Material = "Al6061_T6"
    geo = body.GetGeoBody()
    log("body: %s, faces %d, edges %d, CAD volume %s, CAD mass %s" % (body.Name, geo.Faces.Count, geo.Edges.Count,
                                                                     body.Volume, body.Mass))

    # ---- face selection by centroid (face ids change between runs); geometry length unit -> u
    zmax = max(f.Centroid[2] for f in geo.Faces)
    u = zmax / 100.0                       # 1.0 if mm, 0.001 if m
    log("zmax %g -> length unit factor %g (1 = mm)" % (zmax, u))
    planar = [f for f in geo.Faces if f.SurfaceType == GeoSurfaceTypeEnum.GeoSurfacePlane]
    walls, fin_ends = [], []
    for z in (0.0, zmax):
        ends = [f for f in planar if abs(f.Centroid[2] - z) < 1e-6 * zmax]
        for f in ends:
            r = math.hypot(f.Centroid[0], f.Centroid[1]) / u
            log("  end face z=%g: id %d, centroid r %.2f mm, area %.4g" % (z, f.Id, r, f.Area))
            (walls if r < 40.0 else fin_ends).append(f)
    log("wall end faces %s, fin end faces %s" % ([f.Id for f in walls], [f.Id for f in fin_ends]))
    if len(walls) != 2 or len(fin_ends) != 2:
        raise Exception("end-face split not as expected (need 2 wall + 2 fin end faces)")

    low, high = None, None
    for f in planar:
        c = f.Centroid
        if abs(c[2] - zmax / 2) > 1e-3 * zmax:
            continue
        th = math.degrees(math.atan2(c[1], c[0]))
        if abs(th + HALF_DEG) < 0.2:
            low = f
        elif abs(th - HALF_DEG) < 0.2:
            high = f
    log("low face %s, high face %s" % (low.Id if low else None, high.Id if high else None))

    # ---- cylindrical coordinate system on the z axis
    cs = model.CoordinateSystems.AddCoordinateSystem()
    cs.CoordinateSystemType = CoordinateSystemTypeEnum.Cylindrical
    cs.Name = "Cylindrical (z = cyclic axis)"
    log("cylindrical CS origin (%s, %s, %s)" % (cs.OriginX, cs.OriginY, cs.OriginZ))

    # ---- cyclic region
    sym = model.AddSymmetry()
    cyc = sym.AddCyclicRegion()
    cyc.LowBoundaryLocation = sel([low.Id])
    cyc.HighBoundaryLocation = sel([high.Id])
    cyc.CoordinateSystem = cs
    cyc.Name = "Cyclic Region (low -%g deg, high +%g deg)" % (HALF_DEG, HALF_DEG)
    log("API used: model.AddSymmetry().AddCyclicRegion(); LowBoundaryLocation / HighBoundaryLocation / "
        "CoordinateSystem")

    # ---- mesh controls (values set per level)
    mesh = model.Mesh
    mesh.ElementOrder = ElementOrder.Quadratic
    method = mesh.AddAutomaticMethod()
    method.Location = sel([geo.Id])
    method.Method = MethodType.AllTriAllTet if ELEM == "tet" else MethodType.MultiZone
    log("mesh method %s, element order quadratic" % method.Method)
    bsz = mesh.AddSizing()
    bsz.Location = sel([geo.Id])
    lines = [e for e in geo.Edges if e.CurveType == GeoCurveTypeEnum.GeoCurveLine]
    tf = None
    for e in lines:                       # fin thickness = shortest straight edge
        L = e.Length / u
        if tf is None or L < tf:
            tf = L
    groups = {"axial": [e.Id for e in lines if abs(e.Length / u - 100.0) < 0.01],
              "thickness": [e.Id for e in lines if abs(e.Length / u - tf) < 0.01],
              "wall": [e.Id for e in lines if abs(e.Length / u - 4.0) < 0.01]}
    log("fin thickness from geometry %.3f mm; edge groups: axial %d, thickness %d, wall radial %d"
        % (tf, len(groups["axial"]), len(groups["thickness"]), len(groups["wall"])))
    esz = {}
    for k in ("axial", "thickness", "wall"):
        s = mesh.AddSizing()
        s.Location = sel(groups[k])
        s.Type = SizingType.NumberOfDivisions
        s.Behavior = SizingBehavior.Hard
        esz[k] = s

    # ---- BC and analysis settings
    fix = analysis.AddFixedSupport()
    fix.Location = sel([f.Id for f in walls])
    fix.Name = "Fixed - wall end faces (fin ends free)"
    aset = analysis.AnalysisSettings
    aset.MaximumModesToFind = NMODES
    aset.HarmonicIndexRange = CyclicHarmonicIndex.Manual
    aset.MinimumHarmonicIndex = 0
    aset.MaximumHarmonicIndex = HI_MAX
    aset.HarmonicIndexInterval = 1
    log("API used: AnalysisSettings.HarmonicIndexRange = CyclicHarmonicIndex.Manual, Minimum/Maximum"
        "HarmonicIndex, HarmonicIndexInterval; MaximumModesToFind = %d" % NMODES)

    sol = analysis.Solution
    snip = sol.AddCommandSnippet()
    snip.Input = APDL_POST
    snip.Name = "APDL post: list all harmonic-index frequencies"
    tdef = sol.AddTotalDeformation()
    tdef.Name = "Total Deformation - lowest mode"

    summary = {"tag": TAG, "levels": {}}
    jpath = OUTDIR + (u"\\all27_results.json" if P7 else u"\\mechanical_results.json")
    if os.path.exists(jpath):
        summary_all = json.loads(open(jpath).read())
    else:
        summary_all = {}

    qrows = []
    upath = OUTDIR + u"\\mesh_convergence_uniform.csv"
    uhead = "element,element_size_mm,axial_div,thickness_div,wall_div,nodes,elements,f_lowest_Hz,lowest_type,change_pct,status"
    urows = []
    if UNIFORM and os.path.exists(upath):       # keep every row this run does not redo (change_pct is per run)
        redo = set((ELEM, "%g" % level_def(l)[0]) for l in LEVELS)
        urows = [l for l in open(upath).read().splitlines()[1:]
                 if l and tuple(l.split(",")[:2]) not in redo]
    uprev = None
    for lev in LEVELS:
        size, nz, nt, nw = level_def(lev)
        while True:
            bsz.ElementSize = Quantity("%g [mm]" % size)
            bsz.Name = "Body sizing %g mm" % size
            for k, n in (("axial", nz), ("thickness", nt), ("wall", nw)):
                esz[k].NumberOfDivisions = n
                esz[k].Name = "Edge divisions - %s (%d)" % (k, n)
            mesh.GenerateMesh()
            log("[%s] size %g mm, axial %d, thickness %d, wall %d -> nodes %d, elements %d"
                % (lev, size, nz, nt, nw, mesh.Nodes, mesh.Elements))
            if mesh.Nodes <= STUDENT_NODE_LIMIT or nz <= 20 or UNIFORM:
                break
            nz -= 10
            log("[%s] above the student node limit -> axial divisions reduced to %d" % (lev, nz))

        if QUALITY:
            for metric in QUALITY_METRICS:
                if not hasattr(MeshMetricType, metric):
                    log("[%s] metric %s not available in this release" % (lev, metric))
                    continue
                try:
                    mesh.MeshMetric = getattr(MeshMetricType, metric)
                    # the statistics come back as Quantity (angle metrics) or plain numbers
                    st = [getattr(x, "Value", x) for x in (mesh.Minimum, mesh.Maximum, mesh.Average,
                                                           mesh.StandardDeviation)]
                    qrows.append("%s,%g,%d,%d,%s,%s,%s,%s,%s" % ((lev, size, mesh.Nodes, mesh.Elements, metric)
                                                                 + tuple(st)))
                    log("[%s] %s: min %s, max %s, avg %s, std %s (raw %r)" % ((lev, metric) + tuple(st)
                                                                              + (mesh.Minimum,)))
                except Exception:
                    log("[%s] metric %s FAILED\n%s" % (lev, metric, traceback.format_exc()))
            if lev == LEVELS[-1]:
                # mesh coloured by element metric (Mechanical has no per-element metric API for a histogram);
                # date line off as in mech_static_exp09.py
                for holder_name in ("ViewOptions", "GlobalLegendSettings"):
                    holder = getattr(ExtAPI.Graphics, holder_name, None)
                    for a in (dir(holder) if holder else []):
                        if "Date" in a or "Time" in a:
                            try:
                                setattr(holder, a, False)
                            except Exception:
                                pass
                for style, name in ((MeshDisplayStyle.Skewness, u"wb_mesh_skewness.png"),
                                    (MeshDisplayStyle.ElementQuality, u"wb_mesh_element_quality.png")):
                    try:
                        mesh.DisplayStyle = style
                        export(mesh, name)
                    except Exception:
                        log("display style %s FAILED\n%s" % (name, traceback.format_exc()))
                mesh.DisplayStyle = MeshDisplayStyle.GeometrySetting
            f = open(OUTDIR + u"\\mesh_quality_%s.csv" % TAG, "w")
            f.write("level,element_size_mm,nodes,elements,metric,min,max,average,std\n" + "\n".join(qrows) + "\n")
            f.close()
            continue
        if mesh.Nodes > STUDENT_NODE_LIMIT:
            log("[%s] SKIPPED: %d nodes x 2 (duplicate cyclic sector) exceeds the student limit"
                % (lev, mesh.Nodes))
            if UNIFORM:
                urows.append("%s,%g,%d,%d,%d,%d,%d,,,,skipped (node limit)"
                             % (ELEM, size, nz, nt, nw, mesh.Nodes, mesh.Elements))
                open(upath, "w").write(uhead + "\n" + "\n".join(urows) + "\n")
            continue
        log("[%s] solving ..." % lev)
        try:                                     # no stale frequency list from the previous level
            os.remove(os.path.join(analysis.WorkingDir, "exp09_modes.csv"))
        except Exception:
            pass
        analysis.Solve(True)
        log("[%s] solve status: %s" % (lev, sol.Status))
        wd = analysis.WorkingDir
        rows = []
        p = os.path.join(wd, "exp09_modes.csv")
        if os.path.exists(p):
            for line in open(p).read().splitlines():
                parts = [x.strip() for x in line.split(",")]
                if len(parts) == 4:
                    rows.append((int(float(parts[0])), int(float(parts[1])), float(parts[2]), float(parts[3])))
        log("[%s] %d frequencies read from %s" % (lev, len(rows), p))
        fins = [r for r in rows if r[3] >= FIN_MODE_RATIO]
        low_fin = min(fins, key=lambda r: r[2]) if fins else None
        log("[%s] fin modes (tip/wall ratio >= %g, tip nodes r > %g mm): %d of %d; lowest fin mode %s"
            % (lev, FIN_MODE_RATIO, R_TIP, len(fins), len(rows), low_fin))
        mass = None
        so = os.path.join(wd, "solve.out")
        if os.path.exists(so):
            txt = open(so).read()
            m = re.findall(r"TOTAL MASS\s*=\s*([0-9.Ee+-]+)", txt)
            if m:
                mass = float(m[0])
                # solver units are NMM (tonne); the cyclic solver carries two copies of the sector
                # (cosine and sine parts), so TOTAL MASS = 2 sectors
                log("[%s] solver TOTAL MASS %g t = 2 sectors -> 360 deg mass %.2f g"
                    % (lev, mass, mass * 1e6 / 2 * NF))
            for w in re.findall(r"\*\*\* WARNING \*\*\*.*?\n(.*?)\n", txt)[:10]:
                log("[%s] solver warning: %s" % (lev, w.strip()))
            log("[%s] solve.out RUN COMPLETED: %s" % (lev, "RUN COMPLETED" in txt or "Run completed" in txt))
        low_row = min(rows, key=lambda r: r[2]) if rows else None
        if UNIFORM:
            if low_row:
                chg = "%.3f" % ((low_row[2] / uprev - 1) * 100) if uprev else ""
                urows.append("%s,%g,%d,%d,%d,%d,%d,%.3f,%s,%s,solved"
                             % (ELEM, size, nz, nt, nw, mesh.Nodes, mesh.Elements, low_row[2],
                                "fin" if low_row[3] >= FIN_MODE_RATIO else "housing", chg))
                uprev = low_row[2]
            else:
                urows.append("%s,%g,%d,%d,%d,%d,%d,,,,solve failed (%s)"
                             % (ELEM, size, nz, nt, nw, mesh.Nodes, mesh.Elements, sol.Status))
            open(upath, "w").write(uhead + "\n" + "\n".join(urows) + "\n")
            log("[%s] uniform row: %s" % (lev, urows[-1]))
            continue

        # cross-check with Mechanical's own result for the lowest mode
        mech_f = None
        if low_row:
            try:
                tdef.HarmonicIndex = low_row[0]
                try:
                    tdef.CyclicMode = low_row[1]
                    log("[%s] used DeformationResult.HarmonicIndex + CyclicMode" % lev)
                except Exception:
                    tdef.Mode = low_row[1]
                    log("[%s] used DeformationResult.HarmonicIndex + Mode" % lev)
                sol.EvaluateAllResults()
                mech_f = tdef.ReportedFrequency.Value
                log("[%s] Mechanical Total Deformation HI %d mode %d: %s Hz (APDL list %.3f Hz)"
                    % (lev, low_row[0], low_row[1], mech_f, low_row[2]))
            except Exception:
                log("[%s] cross-check failed\n%s" % (lev, traceback.format_exc()))

        res = {"element_size_mm": size, "axial_div": nz, "thickness_div": nt, "wall_radial_div": nw,
               "nodes": int(mesh.Nodes), "elements": int(mesh.Elements),
               "solver_total_mass_raw": mass,
               "mass_360_g": (mass * 1e6 / 2 * NF) if mass else None,
               "solver_working_dir": wd,
               "fin_mode_rule": "fin-tip (r > %g mm) / wall (r <= 40 mm) max |U| ratio >= %g" % (R_TIP, FIN_MODE_RATIO),
               "lowest": {"harmonic_index": low_row[0], "mode": low_row[1], "freq_Hz": low_row[2],
                          "tip_wall_ratio": low_row[3],
                          "type": "fin" if low_row[3] >= FIN_MODE_RATIO else "housing"} if low_row else None,
               "lowest_fin": {"harmonic_index": low_fin[0], "mode": low_fin[1], "freq_Hz": low_fin[2],
                              "tip_wall_ratio": low_fin[3]} if low_fin else None,
               "lowest_mechanical_result_Hz": mech_f,
               "modes": [{"harmonic_index": r[0], "mode": r[1], "freq_Hz": r[2], "tip_wall_ratio": r[3],
                          "type": "fin" if r[3] >= FIN_MODE_RATIO else "housing"} for r in rows]}
        summary["levels"][lev] = res
        f = open(OUTDIR + ((u"\\sector_modes_%s.csv" % TAG) if P7 else (u"\\sector_modes_%s_%s.csv" % (TAG, lev))), "w")
        f.write("harmonic_index,mode,freq_Hz,tip_wall_ratio,type\n")
        for r in sorted(rows):
            f.write("%d,%d,%.4f,%.4f,%s\n" % (r + ("fin" if r[3] >= FIN_MODE_RATIO else "housing",)))
        f.close()
        summary_all[TAG] = summary
        f = open(jpath, "w")
        f.write(json.dumps(summary_all, indent=2))
        f.close()
        log("[%s] results written" % lev)

    for msg in ExtAPI.Application.Messages:
        log("message [%s]: %s" % (msg.Severity, msg.DisplayString))

    # ---- images (final state = last level in LEVELS)
    if DO_IMAGES:
        export(model.Geometry, u"wb_sector_geometry.png")
        export(cyc, u"wb_cyclic_region.png")
        export(fix, u"wb_sector_fixed_support.png")
        export(mesh, u"wb_sector_mesh.png")
        try:
            mesh.Activate()
            ExtAPI.Graphics.Camera.SetSpecificViewOrientation(ViewOrientationType.Front)
            ExtAPI.Graphics.Camera.SetFit()
            ExtAPI.Graphics.Camera.FocalPoint = Point([44.0 * u, 0.0, 0.0], "mm" if u == 1.0 else "m")
            ExtAPI.Graphics.Camera.SceneHeight = Quantity(14.0 * u, "mm" if u == 1.0 else "m")
            ExtAPI.Graphics.ExportImage(IMGDIR + u"\\wb_sector_mesh_front.png", GraphicsImageExportFormat.PNG,
                                        img_settings())
            log("image wb_sector_mesh_front.png")
        except Exception:
            log("front mesh image FAILED\n%s" % traceback.format_exc())
        # lowest mode, expanded to 360 deg if the property exists
        cands = [a for a in dir(sol) if "ector" in a or "yclic" in a]
        log("Solution cyclic/sector properties: %s" % cands)
        for name, val in (("CyclicSectorDisplayRangeBegin", 1), ("CyclicSectorDisplayRangeEnd", 24),
                          ("NumberOfSectors", 24), ("NumberOfSectorsToDisplay", 24)):
            if hasattr(sol, name):
                try:
                    setattr(sol, name, val)
                    log("set Solution.%s = %s" % (name, val))
                except Exception:
                    log("could not set Solution.%s: %s" % (name, traceback.format_exc().splitlines()[-1]))
        try:
            sol.EvaluateAllResults()
        except Exception:
            pass
        export(tdef, u"wb_sector_mode_lowest.png")
        try:
            tdef.Activate()
            ExtAPI.Graphics.Camera.SetSpecificViewOrientation(ViewOrientationType.Iso)
            ExtAPI.Graphics.Camera.SetFit()
            ExtAPI.Graphics.ExportScreenToImage(IMGDIR + u"\\wb_tree_screen.png")
            log("image wb_tree_screen.png")
        except Exception:
            log("screen image FAILED\n%s" % traceback.format_exc())
    log("DONE")
except Exception:
    log("FAILED\n" + traceback.format_exc())
