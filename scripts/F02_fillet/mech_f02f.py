# -*- coding: utf-8 -*-
# Ansys Mechanical (2026 R1): one F02 run (plan 2.3, 2.4) on the sector of scripts/F02_fillet/sc_f02f_sector.py
# (= D sector + optional fin-root fillet R). Based on scripts/M00/mech_m00.py (same loads, same post-processing),
# plus: fillet arc edge divisions FDIV (fillet refinement), fin-root region widened by R, stress PATH across the fin
# root at mid-length (fin side -> root corner / fillet -> wall surface), and with modal = 1 two modal analyses:
# pre-stressed (static solution -> modal setup, supports inherited from the static) and unstressed (rear wall fixed).
# Model.Analyses: Steady-State Thermal, Static Structural (imported body temperature), [Modal pre-stressed, Modal].
# Sent by wb_f02f.wbjn, which prepends P_<key> = u"..." for every parameter.
#   thermal (plan 2.2): inner wall heat flux 24,163 W/m2; outer faces h 49 W/m2K, 25 C; rear end, cover inner face,
#                       sector sides adiabatic
#   thermal stress (plan 2.3): temperature from the thermal solution, reference 25 C; rear WALL end face fixed
#   modal (plan 2.4): rear WALL end face fixed, harmonic index 0 .. N/2, MODES modes each
#   one Cyclic Region for the model (sector side faces), so the thermal solve is cyclic too (axisymmetric load:
#   same as adiabatic sides)
# Writes <stepdir>\level_result.json, mesh_quality.csv, modes.csv, images\*.png, mech_log.txt
import json
import math
import os
import re
import traceback

STEP = P_stepdir
H, T, NF = float(P_H), float(P_t), int(P_N)
SIZE, TDIV = float(P_size_mm), int(P_fin_t_div)
MODES = int(globals().get("P_modes") or u"6")
EDGE_HARD = (globals().get("P_edge_hard") or u"1") == u"1"     # hard edge sizing on all edges (see mesh section)
MESH_ONLY = (globals().get("P_mesh_only") or u"0") == u"1"     # mesh, write node count, stop
FIGS = (globals().get("P_figs") or u"0") == u"1"               # extra explanation figures (symmetry, BCs, quality)
RF = float(globals().get("P_fillet_mm") or u"0")                 # fin-root fillet radius, mm (0 = sharp corner)
FDIV = int(globals().get("P_fillet_div") or u"4")                # divisions on each fillet arc edge (hard)
MODAL = (globals().get("P_modal") or u"0") == u"1"               # pre-stressed + unstressed modal
LOC = float(globals().get("P_local_mm") or u"0")                 # F06g: element size in a sphere at the root corner
LOC_R = min(0.5, 10.0 * LOC)                                     # sphere radius, mm (node budget of the student licence)
HALF_DEG = 180.0 / NF
HI_MAX = NF // 2
RIN, ROUT, LEN, TC = 24.75, 27.5, 60.5, 2.75
FLUX, H_CONV, T_AMB, Q_TOTAL = 24163.0, 49.0, 25.0, 217.0
R_TIP = ROUT + 0.9 * H
FIN_RATIO, F_LIMIT = 3.0, 1662.0
NODE_LIMIT = 128000 // 2
ZMID = LEN / 2.0
BAND = SIZE + 1e-3                  # half width of the band searched for the corner-node layer nearest to mid-length
IMG = STEP + u"\\images"

class MeshOnlyDone(Exception):
    pass


LOG = []
OUT = {"H_mm": H, "t_mm": T, "N": NF, "size_mm": SIZE, "fin_t_div": TDIV, "modes_per_HI": MODES, "fillet_mm": RF,
       "fillet_div": FDIV if RF > 0 else 0, "modal": MODAL, "ok": False}


def log(msg):
    LOG.append(msg)
    f = open(STEP + u"\\mech_log.txt", "w")
    f.write(u"\n".join(LOG).encode("utf-8"))
    f.close()


def save():
    f = open(STEP + u"\\level_result.json", "w")
    f.write(json.dumps(OUT, indent=2, sort_keys=True))
    f.close()


def sel(ids):
    s = ExtAPI.SelectionManager.CreateSelectionInfo(SelectionTypeEnum.GeometryEntities)
    s.Ids = ids
    return s


def qv(q, to):
    v, u = q.Value, str(q.Unit)
    if to == "W":
        return v * {"W": 1.0, "mW": 1e-3, "kW": 1e3, "uW": 1e-6}[u]
    if to == "C":
        return v - 273.15 if u == "K" else v
    if to == "MPa":
        return v * {"MPa": 1.0, "Pa": 1e-6, "kPa": 1e-3, "GPa": 1e3}[u]
    if to == "mm":
        return v * {"mm": 1.0, "m": 1e3, "um": 1e-3}[u]
    return v


def export(obj, name, view=ViewOrientationType.Iso):
    try:
        if not os.path.exists(IMG):
            os.makedirs(IMG)
        st = Ansys.Mechanical.Graphics.GraphicsImageExportSettings()
        st.CurrentGraphicsDisplay = False
        st.Resolution = GraphicsResolutionType.EnhancedResolution
        st.Width, st.Height = 1200, 800
        st.Capture = GraphicsCaptureType.ImageAndLegend
        obj.Activate()
        ExtAPI.Graphics.Camera.SetSpecificViewOrientation(view)
        ExtAPI.Graphics.Camera.SetFit()
        ExtAPI.Graphics.ExportImage(IMG + u"\\" + name, GraphicsImageExportFormat.PNG, st)
    except Exception:
        log("image %s FAILED: %s" % (name, traceback.format_exc().splitlines()[-1]))


def solve(an, files):
    wd = an.WorkingDir
    for fn in files + ["solve.out"]:
        try:
            os.remove(os.path.join(wd, fn))
        except Exception:
            pass
    an.Solve(True)
    status = str(an.Solution.Status)
    so = os.path.join(wd, "solve.out")
    txt = open(so).read() if os.path.exists(so) else ""
    done = "RUN COMPLETED" in txt.upper()
    log("%s: status %s, run completed %s, dir %s" % (an.Name, status, done, wd))
    if status != "Done" or not done:
        raise Exception("%s solve not done" % an.Name)
    return wd, txt


def csv_vals(path):
    if not os.path.exists(path):
        raise Exception("APDL output missing: %s" % path)
    return [float(x) for x in open(path).read().strip().splitlines()[-1].split(",")]


APDL_THERMAL = """
/POST1
/CYCEXPAND,,OFF
SET,LAST
ALLSEL,ALL
NSORT,TEMP,,0,1
*GET,DTMX,SORT,0,MAX
*GET,DTND,SORT,0,IMAX
NUSORT
*GET,DTX,NODE,DTND,LOC,X
*GET,DTY,NODE,DTND,LOC,Y
*GET,DTZ,NODE,DTND,LOC,Z
*CFOPEN,m_tmax,csv
*VWRITE,DTMX,DTND,DTX,DTY,DTZ
(F16.6,',',F12.0,',',F16.6,',',F16.6,',',F16.6)
*CFCLOS
"""

# static: averaged nodal values with NSORT (solver units mm, MPa); element-nodal (unaveraged) values via PRESOL
# listings of the elements attached to each node region, filtered by the region's node list in Python
APDL_STATIC = """
/POST1
/CYCEXPAND,,OFF
SET,LAST
ALLSEL,ALL
MTL = 1E-3
RSYS,0
CSYS,0
NSORT,S,EQV,0,1
*GET,MSMX,SORT,0,MAX
*GET,MSND,SORT,0,IMAX
NUSORT
*GET,MSX,NODE,MSND,LOC,X
*GET,MSY,NODE,MSND,LOC,Y
*GET,MSZ,NODE,MSND,LOC,Z
CSYS,1
! wall mid-length section: CORNER nodes (midside nodes carry no stress in POST1) with |z - zmid| <= element size
! and r <= Rout; Python keeps the node layer nearest to zmid
NSLE,S,CORNER
NSEL,R,LOC,Z,%(zmid)g-%(band)g,%(zmid)g+%(band)g
NSEL,R,LOC,X,0,%(rout)g+MTL
CM,M_WALLMID,NODE
! fin root, middle 30 - 70 %% of the length: r = Rout .. Rout + R, |y| <= t/2 + R (fillet included; R = 0: root line)
NSLE,S,CORNER
NSEL,R,LOC,Z,%(z30)g-MTL,%(z70)g+MTL
NSEL,R,LOC,X,%(rout)g-MTL,%(rout)g+%(rf)g+MTL
CSYS,0
NSEL,R,LOC,Y,-%(th)g-%(rf)g-MTL,%(th)g+%(rf)g+MTL
CSYS,1
CM,M_FINROOT,NODE
*GET,MCFR,NODE,0,COUNT
NSORT,S,EQV,0,1
*GET,MSFR,SORT,0,MAX
NUSORT
! displacements: front end face (z = 0) axial, fin tip radial
RSYS,0
NSEL,S,LOC,Z,-MTL,MTL
NSORT,U,Z,0,1
*GET,MUZ,SORT,0,MAX
NUSORT
RSYS,1
NSEL,S,LOC,X,%(rtip)g-MTL,1000
NSORT,U,X,0,1
*GET,MUR,SORT,0,MAX
NUSORT
RSYS,0
CSYS,0
ALLSEL,ALL
*CFOPEN,m_static,csv
*VWRITE,MSMX,MSND,MSX,MSY,MSZ,MSFR,MCFR,MUZ,MUR
(E16.8,',',F12.0,',',E16.8,',',E16.8,',',E16.8,',',E16.8,',',F10.0,',',E16.8,',',E16.8)
*CFCLOS
! node lists (coordinates), averaged nodal (PRNSOL) and element-nodal unaveraged (PRESOL) listings
CMSEL,S,M_WALLMID
/OUTPUT,m_nodes_wallmid,txt
NLIST,ALL,,,COORD
/OUTPUT
/OUTPUT,m_prnsol_wallmid,txt
PRNSOL,S,PRIN
/OUTPUT
ESLN,S,0
/OUTPUT,m_presol_wallmid,txt
PRESOL,S,PRIN
/OUTPUT
CMSEL,S,M_FINROOT
/OUTPUT,m_nodes_finroot,txt
NLIST,ALL,,,COORD
/OUTPUT
ESLN,S,0
/OUTPUT,m_presol_finroot,txt
PRESOL,S,PRIN
/OUTPUT
ALLSEL,ALL
/OUTPUT,m_presol_all,txt
PRESOL,S,PRIN
/OUTPUT
ALLSEL,ALL
%(path)s
""" % {"zmid": ZMID, "band": BAND, "rout": ROUT, "z30": 0.3 * LEN, "z70": 0.7 * LEN, "th": T / 2.0, "rtip": ROUT + H,
       "rf": RF, "path": "%(path)s"}
def path_points():
    # mid-length section, y > 0 side, points a hair inside the material:
    # fin side (r = Rout + 2 mm) -> root corner (R = 0) or tangent point, fillet arc, tangent point -> wall surface
    e = 1e-4
    pts = [(ROUT + 2.0, T / 2.0 - e)]
    if RF <= 0:
        pts.append((math.sqrt(ROUT ** 2 - (T / 2.0) ** 2) - e, T / 2.0 - e))
    else:
        yc = T / 2.0 + RF
        xc = math.sqrt((ROUT + RF) ** 2 - yc ** 2)
        pa = -math.pi / 2.0
        pb = math.atan2(-yc, -xc)
        for k in range(0, 9):
            ph = pa + (pb - pa) * k / 8.0
            pts.append((xc + (RF + e) * math.cos(ph), yc + (RF + e) * math.sin(ph)))
    th3 = math.radians(0.9 * HALF_DEG)
    pts.append(((ROUT - e) * math.cos(th3), (ROUT - e) * math.sin(th3)))
    return pts


def apdl_path():
    pts = path_points()
    lines = ["! stress path across the fin root at mid-length (averaged nodal SEQV)", "CSYS,0", "RSYS,0",
             "PATH,PROOT,%d,30,40" % len(pts)]
    for i, (x, y) in enumerate(pts):
        lines.append("PPATH,%d,,%.6f,%.6f,%.6f" % (i + 1, x, y, ZMID))
    lines += ["PDEF,SEQV,S,EQV,AVG", "/OUTPUT,m_path,txt", "PRPATH,XG,YG,SEQV", "/OUTPUT"]
    return "\n".join(lines)


APDL_STATIC = APDL_STATIC.replace("%(path)s", apdl_path())


def read_path(path):
    # PRPATH lines: S XG YG SEQV
    rows = []
    for line in open(path).read().splitlines():
        x = line.split()
        if len(x) == 4:
            try:
                rows.append(tuple(float(v) for v in x))
            except ValueError:
                pass
    return rows


STATIC_KEYS = ["seqv_max_avg_MPa", "seqv_max_node", "seqv_max_x_mm", "seqv_max_y_mm", "seqv_max_z_mm",
               "seqv_fin_root_mid_avg_MPa", "fin_root_mid_nodes", "uz_front_absmax_mm", "ur_fin_tip_absmax_mm"]


def node_coords(path):
    # NLIST,,,,COORD lines: NODE X Y Z ... (global cartesian) -> {id: (r, z)}
    out = {}
    for line in open(path).read().splitlines():
        x = line.split()
        if len(x) >= 4 and x[0].isdigit():
            try:
                out[int(x[0])] = (math.hypot(float(x[1]), float(x[2])), float(x[3]))
            except ValueError:
                pass
    return out


def node_list(path):
    return set(node_coords(path).keys())


def seqv_by_node(path):
    # PRNSOL,S,PRIN (one line per node): NODE S1 S2 S3 SINT SEQV -> {id: SEQV}
    out = {}
    for line in open(path).read().splitlines():
        x = line.split()
        if len(x) == 6 and x[0].isdigit():
            try:
                out[int(x[0])] = float(x[5])
            except ValueError:
                pass
    return out


def presol_max(path, nodes=None):
    # PRESOL,S,PRIN lines: NODE S1 S2 S3 SINT SEQV (element by element) -> max SEQV over the given nodes
    best, bnode = None, None
    for line in open(path).read().splitlines():
        x = line.split()
        if len(x) == 6 and x[0].isdigit():
            try:
                n, v = int(x[0]), float(x[5])
            except ValueError:
                continue
            if nodes is not None and n not in nodes:
                continue
            if best is None or v > best:
                best, bnode = v, n
    return best, bnode


def apdl_modes(nm):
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
*CFOPEN,m_modes,csv
*VWRITE,DMR(1,1),DMR(1,2),DMR(1,3),DMR(1,4)
(F6.0,',',F6.0,',',F16.6,',',F14.4)
*CFCLOS
""" % {"n": (HI_MAX + 1) * nm, "nls": HI_MAX + 1, "nm": nm, "rtip": R_TIP, "rw": ROUT + 0.001}


try:
    log("M00 level: H %g t %g N %d, size %g mm, fin thickness divisions %d, modes %d" % (H, T, NF, SIZE, TDIV, MODES))
    model = ExtAPI.DataModel.Project.Model
    ans = list(model.Analyses)
    log("analyses: %s" % [(a.Name, str(a.AnalysisType)) for a in ans])
    th_an = [a for a in ans if "Thermal" in str(a.AnalysisType) or "Thermal" in a.Name][0]
    st_an = [a for a in ans if a is not th_an and "Static" in str(a.AnalysisType)][0]
    mos = [a for a in ans if "Modal" in str(a.AnalysisType)]
    for a in mos:
        log("modal %s children: %s" % (a.Name, [(c.Name, str(type(c))) for c in a.Children]))
    # pre-stressed modal: its Pre-Stress object names the static environment (unstressed: "Pre-Stress (None)")
    pre = [a for a in mos if any("Pre-Stress" in c.Name and "None" not in c.Name for c in a.Children)]
    mp_an = pre[0] if pre else (mos[0] if mos else None)
    mf_an = ([a for a in mos if a is not mp_an] or [None])[0]
    if MODAL and (mp_an is None or mf_an is None):
        raise Exception("modal = 1 needs two modal analyses (pre-stressed and unstressed)")
    mo_an = mf_an
    try:
        ExtAPI.Application.ActiveUnitSystem = MechanicalUnitSystem.StandardNMM
    except Exception as ex:
        log("could not set the active unit system: %s" % ex)
    for a in [th_an, st_an] + mos:
        a.AnalysisSettings.SolverUnits = SolverUnitsControlType.Manual
        a.AnalysisSettings.SolverUnitSystem = WBUnitSystemType.ConsistentNMM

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
    zmax = max(f.Centroid[2] for f in faces.values())
    u = zmax / LEN
    inner, cover_in, rear_wall, rear_fin, low, high, conv, internal = [], [], [], [], [], [], [], []
    for f in faces.values():
        c = f.Centroid
        r = math.hypot(c[0], c[1]) / u
        z = c[2] / u
        th = math.degrees(math.atan2(c[1], c[0]))
        planar = f.SurfaceType == GeoSurfaceTypeEnum.GeoSurfacePlane
        cyl = f.SurfaceType == GeoSurfaceTypeEnum.GeoSurfaceCylinder
        if cyl and r < (RIN + ROUT) / 2:
            inner.append(f)
        elif planar and abs(z - TC) < 1e-3:
            (cover_in if r < RIN else internal).append(f)
        elif planar and abs(z - LEN) < 1e-3:
            (rear_wall if r < ROUT else rear_fin).append(f)
        elif planar and abs(th + HALF_DEG) < 0.05:
            low.append(f)
        elif planar and abs(th - HALF_DEG) < 0.05:
            high.append(f)
        else:
            conv.append(f)
    log("bodies %d; inner %s cover_in %s rear wall %s rear fin %s low %s high %s conv %s internal %s"
        % (len(bodies), [f.Id for f in inner], [f.Id for f in cover_in], [f.Id for f in rear_wall],
           [f.Id for f in rear_fin], [f.Id for f in low], [f.Id for f in high], [f.Id for f in conv],
           [f.Id for f in internal]))
    if (len(bodies) != 2 or not inner or len(cover_in) != 1 or len(rear_wall) != 1 or len(rear_fin) != 1
            or not low or len(low) != len(high) or len(conv) < 5):
        raise Exception("face classification not as expected")

    cs = model.CoordinateSystems.AddCoordinateSystem()
    cs.CoordinateSystemType = CoordinateSystemTypeEnum.Cylindrical
    cyc = model.AddSymmetry().AddCyclicRegion()
    cyc.LowBoundaryLocation = sel([f.Id for f in low])
    cyc.HighBoundaryLocation = sel([f.Id for f in high])
    cyc.CoordinateSystem = cs

    # ---- mesh
    mesh = model.Mesh
    mesh.ElementOrder = ElementOrder.Quadratic
    meth = mesh.AddAutomaticMethod()
    meth.Location = sel([g.Id for g in geos])
    meth.Method = MethodType.MultiZone
    if LOC > 0:
        # F06g: tetrahedra so that a sphere of influence can refine the fin-root corner at mid-length
        # (the swept MultiZone mesh cannot refine one cross-section only)
        meth.Method = MethodType.AllTriAllTet
        lcs = model.CoordinateSystems.AddCoordinateSystem()
        lcs.Name = "fin root corner at mid-length"
        # F06g try 1: without OriginDefineBy = Fixed the origin stayed at (0, 0, 0) (inside the bore: no refinement)
        try:
            lcs.OriginDefineBy = CoordinateSystemAlignmentType.Fixed
        except Exception:
            log("OriginDefineBy Fixed FAILED: %s" % traceback.format_exc().splitlines()[-1])
        try:
            lcs.OriginX = Quantity("%g [mm]" % ROUT)
            lcs.OriginY = Quantity("0 [mm]")
            lcs.OriginZ = Quantity("%g [mm]" % ZMID)
        except Exception:
            log("OriginX/Y/Z FAILED: %s" % traceback.format_exc().splitlines()[-1])
            lcs.Origin = [ROUT * u, 0.0, ZMID * u]
        try:
            log("local cs origin %s %s %s" % (lcs.OriginX, lcs.OriginY, lcs.OriginZ))
        except Exception:
            log("local cs origin %s" % (lcs.Origin,))
        sph = mesh.AddSizing()
        sph.Location = sel([g.Id for g in geos])
        sph.Type = SizingType.SphereOfInfluence
        sph.SphereCenter = lcs
        sph.SphereRadius = Quantity("%g [mm]" % LOC_R)
        sph.ElementSize = Quantity("%g [mm]" % LOC)
        log("local refinement: tetrahedra, sphere r %g mm at (%g, 0, %g) mm, element %g mm"
            % (LOC_R, ROUT, ZMID, LOC))
        OUT.update({"local_mm": LOC, "local_r_mm": LOC_R})
    bsz = mesh.AddSizing()
    bsz.Location = sel([g.Id for g in geos])
    bsz.ElementSize = Quantity("%g [mm]" % SIZE)
    tedges = [e.Id for e in edges.values() if e.CurveType == GeoCurveTypeEnum.GeoCurveLine
              and abs(e.Length / u - T) < 1e-3]
    # fillet arcs: circular edges off the symmetry line (|y| of the centroid > t/4); the imprint arc on the rear
    # face is centred on y = 0
    fedges = []
    if RF > 0 and FDIV > 0:
        fedges = [e.Id for e in edges.values() if e.CurveType == GeoCurveTypeEnum.GeoCurveCircle
                  and e.Length / u < 2.0 * RF and abs(e.Centroid[1] / u) > T / 4.0]
        log("fillet arc edges %s (lengths %s)" % (fedges, [round(edges[i].Length / u, 4) for i in fedges]))
        if not fedges:
            raise Exception("no fillet arc edges found")
        fs = mesh.AddSizing()
        fs.Location = sel(fedges)
        fs.Type = SizingType.NumberOfDivisions
        fs.NumberOfDivisions = FDIV
        fs.Behavior = SizingBehavior.Hard
    if tedges:
        es = mesh.AddSizing()
        es.Location = sel(tedges)
        es.Type = SizingType.NumberOfDivisions
        es.NumberOfDivisions = TDIV
        es.Behavior = SizingBehavior.Hard
    if EDGE_HARD and LOC <= 0:      # F06g: hard edge sizes on the root corner lines would block the sphere
        # every other edge: hard element size = SIZE, so each level refines the boundary by the same ratio
        # (with the body sizing alone MultiZone changed its decomposition between levels and the node count
        #  did not grow monotonically: 2.0 -> 1.6 -> 1.25 mm gave 6,154 -> 28,671 -> 21,981 nodes)
        oth = [e.Id for e in edges.values() if e.Id not in tedges and e.Id not in fedges]
        eh = mesh.AddSizing()
        eh.Location = sel(oth)
        eh.Type = SizingType.ElementSize
        eh.ElementSize = Quantity("%g [mm]" % SIZE)
        eh.Behavior = SizingBehavior.Hard
        log("hard edge sizing %g mm on %d edges" % (SIZE, len(oth)))
    mesh.GenerateMesh()
    state = str(mesh.ObjectState)
    OUT.update({"nodes": int(mesh.Nodes), "elements": int(mesh.Elements), "mesh_state": state})
    log("fin thickness edges %d; mesh state %s, nodes %d, elements %d" % (len(tedges), state, mesh.Nodes, mesh.Elements))
    for msg in ExtAPI.Application.Messages:
        if str(msg.Severity) in ("Error", "Warning"):
            log("message [%s]: %s" % (msg.Severity, msg.DisplayString))
    if state != "Solved":
        raise Exception("mesh failed (state %s)" % state)
    if MESH_ONLY:
        OUT["ok"] = True
        save()
        export(mesh, u"mesh.png")
        raise MeshOnlyDone()
    if mesh.Nodes > NODE_LIMIT:
        OUT["skipped"] = "sector %d nodes > %d (cyclic duplicate exceeds the student limit)" % (mesh.Nodes, NODE_LIMIT)
        save()
        raise Exception(OUT["skipped"])
    qrows = []
    for metric in ("ElementQuality", "Skewness", "AspectRatio", "JacobianRatio", "WarpingFactor"):
        try:
            mesh.MeshMetric = getattr(MeshMetricType, metric)
            stt = [getattr(x, "Value", x) for x in (mesh.Minimum, mesh.Maximum, mesh.Average, mesh.StandardDeviation)]
            qrows.append("%g,%d,%s,%s,%s,%s,%s" % ((SIZE, mesh.Nodes, metric) + tuple(stt)))
        except Exception:
            log("mesh metric %s FAILED: %s" % (metric, traceback.format_exc().splitlines()[-1]))
    try:
        mesh.MeshMetric = getattr(MeshMetricType, "None")
    except Exception:
        pass
    f = open(STEP + u"\\mesh_quality.csv", "w")
    f.write("size_mm,nodes,metric,min,max,average,std\n" + "\n".join(qrows) + "\n")
    f.close()

    # ---- 1) thermal
    hf = th_an.AddHeatFlux()
    hf.Location = sel([f.Id for f in inner])
    hf.Magnitude.Output.DiscreteValues = [Quantity("%g [W m^-1 m^-1]" % FLUX)]
    cv = th_an.AddConvection()
    cv.Location = sel([f.Id for f in conv])
    cv.FilmCoefficient.Output.DiscreteValues = [Quantity("%g [W m^-1 m^-1 C^-1]" % H_CONV)]
    cv.AmbientTemperature.Output.DiscreteValues = [Quantity("%g [C]" % T_AMB)]
    tsol = th_an.Solution
    sn = tsol.AddCommandSnippet()
    sn.Input = APDL_THERMAL
    t_all = tsol.AddTemperature()
    t_in = tsol.AddTemperature()
    t_in.Location = sel([f.Id for f in inner])
    rp = tsol.AddReactionProbe()
    rp.BoundaryConditionSelection = cv
    wd, txt = solve(th_an, ["m_tmax.csv"])
    v = csv_vals(os.path.join(wd, "m_tmax.csv"))
    q_conv = None
    for nm in ("Heat", "HeatValue", "Reaction"):
        if hasattr(rp, nm):
            q_conv = qv(getattr(rp, nm), "W")
            break
    OUT.update({"Tmax_C": qv(t_all.Maximum, "C"), "Tmax_apdl_C": v[0], "Tmax_r_mm": math.hypot(v[2], v[3]),
                "Tmax_z_mm": v[4], "T_inner_avg_C": qv(t_in.Average, "C"), "Q_convection_sector_W": q_conv,
                "energy_balance_pct": (abs(q_conv) / (Q_TOTAL / NF) - 1.0) * 100.0 if q_conv is not None else None})
    log("thermal: Tmax %.4f C (APDL %.4f at r %.3f z %.3f), inner avg %.4f C, Q %s W, balance %s %%"
        % (OUT["Tmax_C"], v[0], OUT["Tmax_r_mm"], v[4], OUT["T_inner_avg_C"], q_conv, OUT["energy_balance_pct"]))
    save()

    # ---- 2) thermal stress
    st_an.EnvironmentTemperature = Quantity("%g [C]" % T_AMB)
    grp = [c for c in st_an.Children if "Import" in str(type(c)) or "Imported" in c.Name]
    log("static children: %s" % [(c.Name, str(type(c))) for c in st_an.Children])
    if not grp:
        raise Exception("no imported load group in the static analysis")
    ibt = grp[0].AddImportedBodyTemperature()
    ibt.Location = sel([g.Id for g in geos])
    ibt.ImportLoad()
    log("imported body temperature: state %s" % ibt.ObjectState)
    fx = st_an.AddFixedSupport()
    fx.Location = sel([f.Id for f in rear_wall])
    fx.Name = "Fixed - rear wall end face (fin end free)"
    ssol = st_an.Solution
    sn2 = ssol.AddCommandSnippet()
    sn2.Input = APDL_STATIC
    seqv = ssol.AddEquivalentStress()
    seqv_u = ssol.AddEquivalentStress()
    seqv_u.Name = "Equivalent stress - unaveraged"
    try:
        seqv_u.DisplayOption = ResultAveragingType.Unaveraged
    except Exception:
        log("unaveraged display option not set: %s" % traceback.format_exc().splitlines()[-1])
    td = ssol.AddTotalDeformation()
    files = ["m_static.csv", "m_nodes_wallmid.txt", "m_prnsol_wallmid.txt", "m_presol_wallmid.txt",
             "m_nodes_finroot.txt", "m_presol_finroot.txt", "m_presol_all.txt", "m_path.txt"]
    wd, txt = solve(st_an, files)
    v = csv_vals(os.path.join(wd, "m_static.csv"))
    sv = dict(zip(STATIC_KEYS, v))
    sv["seqv_max_r_mm"] = math.hypot(sv["seqv_max_x_mm"], sv["seqv_max_y_mm"])
    # wall mid-length section = the corner-node layer nearest to zmid
    wc = node_coords(os.path.join(wd, "m_nodes_wallmid.txt"))
    if not wc:
        raise Exception("no corner nodes near the mid-length section")
    zl = min(set(round(c[1], 3) for c in wc.values()), key=lambda z: abs(z - ZMID))
    wn = set(n for n, c in wc.items() if abs(c[1] - zl) < 2e-3)
    wn_in = set(n for n in wn if wc[n][0] <= ROUT - 0.01)
    avg = seqv_by_node(os.path.join(wd, "m_prnsol_wallmid.txt"))
    sv["wall_mid_section_z_mm"] = zl
    sv["seqv_wall_mid_avg_MPa"] = max([avg[n] for n in wn if n in avg] or [0.0])
    sv["seqv_wall_mid_nocorner_avg_MPa"] = max([avg[n] for n in wn_in if n in avg] or [0.0])
    fn = node_list(os.path.join(wd, "m_nodes_finroot.txt"))
    sv["seqv_wall_mid_unavg_MPa"], _ = presol_max(os.path.join(wd, "m_presol_wallmid.txt"), wn)
    sv["seqv_wall_mid_nocorner_unavg_MPa"], _ = presol_max(os.path.join(wd, "m_presol_wallmid.txt"), wn_in)
    sv["seqv_fin_root_mid_unavg_MPa"], _ = presol_max(os.path.join(wd, "m_presol_finroot.txt"), fn)
    sv["seqv_max_unavg_MPa"], sv["seqv_max_unavg_node"] = presol_max(os.path.join(wd, "m_presol_all.txt"))
    sv["wall_mid_nodes"] = len(wn)
    try:
        sv["seqv_max_mech_avg_MPa"] = qv(seqv.Maximum, "MPa")
        sv["seqv_max_mech_unavg_MPa"] = qv(seqv_u.Maximum, "MPa")
        sv["usum_max_mech_mm"] = qv(td.Maximum, "mm")
    except Exception:
        log("mechanical result objects: %s" % traceback.format_exc().splitlines()[-1])
    for k in ("seqv_max_avg_MPa", "seqv_wall_mid_avg_MPa", "seqv_fin_root_mid_avg_MPa", "uz_front_absmax_mm",
              "ur_fin_tip_absmax_mm"):
        if not sv.get(k):
            raise Exception("static value %s is zero or missing (selection empty?)" % k)
    prow = read_path(os.path.join(wd, "m_path.txt"))
    f = open(STEP + u"\\path_root.csv", "w")
    f.write("s_mm,x_mm,y_mm,seqv_avg_MPa\n" + "\n".join("%.5f,%.5f,%.5f,%.4f" % r for r in prow) + "\n")
    f.close()
    if prow:
        sv["path_seqv_max_MPa"] = max(r[3] for r in prow)
        sv["path_points"] = len(prow)
    log("path: %d points, max %s" % (len(prow), sv.get("path_seqv_max_MPa")))
    OUT.update(sv)
    log("static: %s" % json.dumps(sv, sort_keys=True))
    save()

    # ---- 3) modal: unstressed (rear wall fixed) and pre-stressed (static -> modal; supports from the static)
    msol = None
    lf = None
    if MODAL:
        def run_modal(an, tag, fixed):
            if fixed:
                fx2 = an.AddFixedSupport()
                fx2.Location = sel([f.Id for f in rear_wall])
            aset = an.AnalysisSettings
            aset.MaximumModesToFind = MODES
            aset.HarmonicIndexRange = CyclicHarmonicIndex.Manual
            aset.MinimumHarmonicIndex = 0
            aset.MaximumHarmonicIndex = HI_MAX
            aset.HarmonicIndexInterval = 1
            so = an.Solution
            snm = so.AddCommandSnippet()
            snm.Input = apdl_modes(MODES)
            md = so.AddTotalDeformation()
            wdm, _ = solve(an, ["m_modes.csv"])
            rows = []
            for line in open(os.path.join(wdm, "m_modes.csv")).read().splitlines():
                x = [v_.strip() for v_ in line.split(",")]
                if len(x) == 4:
                    rows.append((int(float(x[0])), int(float(x[1])), float(x[2]), float(x[3])))
            if len(rows) != (HI_MAX + 1) * MODES or min(r[2] for r in rows) <= 0:
                raise Exception("%s mode list incomplete (%d rows)" % (tag, len(rows)))
            fins = [r for r in rows if r[3] >= FIN_RATIO]
            lf_ = min(fins, key=lambda r: r[2]) if fins else None
            la = min(rows, key=lambda r: r[2])
            OUT.update({"%s_f_fin_min_Hz" % tag: lf_[2] if lf_ else None, "%s_f_fin_min_HI" % tag: lf_[0] if lf_ else None,
                        "%s_f_fin_min_mode" % tag: lf_[1] if lf_ else None, "%s_f_lowest_Hz" % tag: la[2],
                        "%s_f_lowest_HI" % tag: la[0], "%s_n_fin_modes" % tag: len(fins)})
            f = open(STEP + u"\\modes_%s.csv" % tag, "w")
            f.write("harmonic_index,mode,freq_Hz,tip_wall_ratio,type\n")
            for r in sorted(rows):
                f.write("%d,%d,%.4f,%.4f,%s\n" % (r + ("fin" if r[3] >= FIN_RATIO else "housing",)))
            f.close()
            log("modal %s: lowest fin mode %s, lowest %s, fin modes %d of %d" % (tag, lf_, la, len(fins), len(rows)))
            save()
            return so, md, lf_, dict(((r[0], r[1]), r[2]) for r in rows)

        msol, mdef, lf, fr_free = run_modal(mf_an, "free", True)
        psol, pdef, lfp, fr_pre = run_modal(mp_an, "prestress", False)
        if lf and lfp:
            OUT["prestress_change_pct"] = (lfp[2] / lf[2] - 1.0) * 100.0
        ch = [(k, (fr_pre[k] / fr_free[k] - 1.0) * 100.0) for k in fr_free if k in fr_pre and fr_free[k] > 0]
        f = open(STEP + u"\\modes_compare.csv", "w")
        f.write("harmonic_index,mode,free_Hz,prestress_Hz,change_pct\n")
        for k, c in sorted(ch):
            f.write("%d,%d,%.4f,%.4f,%.4f\n" % (k[0], k[1], fr_free[k], fr_pre[k], c))
        f.close()
        if ch:
            OUT["prestress_change_minmax_pct"] = [min(c for _, c in ch), max(c for _, c in ch)]
        log("pre-stress effect on the lowest fin mode: %s %%, all modes %s %%"
            % (OUT.get("prestress_change_pct"), OUT.get("prestress_change_minmax_pct")))
    OUT["ok"] = True
    save()

    # ---- images (360 deg expansion for the cyclic results)
    export(mesh, u"mesh.png")
    try:
        mesh.Activate()
        ExtAPI.Graphics.Camera.SetSpecificViewOrientation(ViewOrientationType.Back)
        ExtAPI.Graphics.Camera.SetFit()
        st0 = Ansys.Mechanical.Graphics.GraphicsImageExportSettings()
        st0.CurrentGraphicsDisplay = False
        st0.Width, st0.Height = 1200, 800
        st0.Capture = GraphicsCaptureType.ImageAndLegend
        ExtAPI.Graphics.ExportImage(IMG + u"\\mesh_rear_section.png", GraphicsImageExportFormat.PNG, st0)
    except Exception:
        log("rear mesh image FAILED: %s" % traceback.format_exc().splitlines()[-1])
    for s_ in [x for x in (tsol, ssol, msol) if x is not None]:
        try:
            s_.CyclicSectorDisplayRangeBegin = 1
            s_.NumberofSectors = NF
        except Exception:
            pass
    try:
        tsol.EvaluateAllResults()
        ssol.EvaluateAllResults()
    except Exception:
        pass
    export(t_all, u"temperature.png")
    export(seqv, u"seqv_averaged.png")
    export(seqv_u, u"seqv_unaveraged.png")
    export(td, u"deformation.png")
    if lf:
        try:
            mdef.HarmonicIndex = lf[0]
            mdef.CyclicMode = lf[1]
            msol.EvaluateAllResults()
            export(mdef, u"mode_lowest_fin_HI%d_%.0fHz.png" % (lf[0], lf[2]))
        except Exception:
            log("mode image FAILED: %s" % traceback.format_exc().splitlines()[-1])
    for obj, nm in ((mesh, u"closeup_mesh_rear.png"), (seqv, u"closeup_seqv_rear.png")):
        try:
            obj.Activate()
            ExtAPI.Graphics.Camera.SetSpecificViewOrientation(ViewOrientationType.Back)
            ExtAPI.Graphics.Camera.SetFit()
            ExtAPI.Graphics.Camera.FocalPoint = Point([ROUT * u, 0.0, LEN * u], "mm" if u == 1.0 else "m")
            ExtAPI.Graphics.Camera.SceneHeight = Quantity(max(1.5, 8.0 * (T + 2 * RF)) * u, "mm" if u == 1.0 else "m")
            stc = Ansys.Mechanical.Graphics.GraphicsImageExportSettings()
            stc.CurrentGraphicsDisplay = False
            stc.Width, stc.Height = 1200, 800
            stc.Capture = GraphicsCaptureType.ImageAndLegend
            ExtAPI.Graphics.ExportImage(IMG + u"\\" + nm, GraphicsImageExportFormat.PNG, stc)
        except Exception:
            log("close-up %s FAILED: %s" % (nm, traceback.format_exc().splitlines()[-1]))
    if FIGS:
        # explanation figures: symmetry set-up, boundary conditions, mesh quality colours, fin-root close-up
        export(model.Geometry, u"fig_sector_geometry.png")
        export(cyc, u"fig_cyclic_region_low_high.png")
        export(hf, u"fig_bc_heat_flux_inner_wall.png")
        export(cv, u"fig_bc_convection_outer_faces.png")
        export(fx, u"fig_bc_fixed_rear_wall_end.png")
        for style, name in (("Skewness", u"fig_mesh_skewness.png"), ("ElementQuality", u"fig_mesh_element_quality.png")):
            try:
                mesh.DisplayStyle = getattr(MeshDisplayStyle, style)
                export(mesh, name)
                for view, vname in ((ViewOrientationType.Front, u"front"), (ViewOrientationType.Back, u"rear")):
                    mesh.Activate()
                    ExtAPI.Graphics.Camera.SetSpecificViewOrientation(view)
                    ExtAPI.Graphics.Camera.SetFit()
                    st1 = Ansys.Mechanical.Graphics.GraphicsImageExportSettings()
                    st1.CurrentGraphicsDisplay = False
                    st1.Width, st1.Height = 1200, 800
                    st1.Capture = GraphicsCaptureType.ImageAndLegend
                    ExtAPI.Graphics.ExportImage(IMG + u"\\" + name.replace(u".png", u"_%s.png" % vname),
                                                GraphicsImageExportFormat.PNG, st1)
            except Exception:
                log("mesh style %s FAILED: %s" % (style, traceback.format_exc().splitlines()[-1]))
        try:
            mesh.DisplayStyle = MeshDisplayStyle.GeometrySetting
        except Exception:
            pass
        # fin-root close-up on the rear end face (z = L)
        try:
            mesh.Activate()
            ExtAPI.Graphics.Camera.SetSpecificViewOrientation(ViewOrientationType.Back)
            ExtAPI.Graphics.Camera.SetFit()
            ExtAPI.Graphics.Camera.FocalPoint = Point([ROUT * u, 0.0, LEN * u], "mm" if u == 1.0 else "m")
            ExtAPI.Graphics.Camera.SceneHeight = Quantity(6.0 * u, "mm" if u == 1.0 else "m")
            st2 = Ansys.Mechanical.Graphics.GraphicsImageExportSettings()
            st2.CurrentGraphicsDisplay = False
            st2.Width, st2.Height = 1200, 800
            st2.Capture = GraphicsCaptureType.ImageAndLegend
            ExtAPI.Graphics.ExportImage(IMG + u"\\fig_mesh_fin_root_closeup_rear.png", GraphicsImageExportFormat.PNG, st2)
        except Exception:
            log("close-up FAILED: %s" % traceback.format_exc().splitlines()[-1])
        log("figures exported")
    if os.environ.get("CAE_CAPTURE") == "1" and os.environ.get("CAE_CAPTURE_FILE"):
        # report screenshots (task F06): scripts/F02/mech_capture.py, run here so it sees the solved model
        exec(open(os.environ["CAE_CAPTURE_FILE"]).read())
    log("DONE")
except MeshOnlyDone:
    log("DONE (mesh only)")
except Exception:
    OUT["error"] = traceback.format_exc().splitlines()[-1]
    save()
    log("FAILED\n" + traceback.format_exc())
