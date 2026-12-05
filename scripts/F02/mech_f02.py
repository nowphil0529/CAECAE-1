# -*- coding: utf-8 -*-
# Ansys Mechanical (2026 R1 / 2025 R2): one F02 mesh level (plan docs/(analysis plan)/ANSYS plan 2.3, 2.4, task F02)
# on the sector of scripts/D_design/sc_d_sector.py. Built from scripts/M00/mech_m00.py (same loads, same mesh rule).
# Model.Analyses: Steady-State Thermal, Static Structural (imported body temperature),
#   Modal with Pre-Stress from the static solution, Modal without pre-stress (same mesh, for the comparison).
# Sent by wb_f02_level.wbjn, which prepends P_<key> = u"..." for every parameter.
#   thermal (plan 2.2): inner wall heat flux 24,163 W/m2; outer faces h 49 W/m2K, 25 C; rear end, cover inner face,
#                       sector sides adiabatic
#   thermal stress (plan 2.3): temperature from the thermal solution, reference 25 C; rear WALL end face fixed
#   stress paths (plan 2.3): von Mises (nodal averaged) along 4 lines, to show where the fin-root corner value
#                       diverges and where it is flat (judged on the flat part)
#   modal (plan 2.4): rear WALL end face fixed, harmonic index 0 .. N/2, MODES modes each, with and without pre-stress
# Writes <stepdir>\level_result.json, mesh_quality.csv, modes_prestress.csv, modes_free.csv, path_*.csv,
#        images\*.png, mech_log.txt
import json
import math
import os
import re
import traceback

STEP = P_stepdir
H, T, NF = float(P_H), float(P_t), int(P_N)
SIZE, TDIV = float(P_size_mm), int(P_fin_t_div)
MODES = int(globals().get("P_modes") or u"6")
EPS = 1e-3                          # mm: path points just inside the solid
EDGE_HARD = (globals().get("P_edge_hard") or u"1") == u"1"     # hard edge sizing on all edges (see mesh section)
MESH_ONLY = False
FIGS = (globals().get("P_figs") or u"0") == u"1"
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
OUT = {"task": "F02", "H_mm": H, "t_mm": T, "N": NF, "size_mm": SIZE, "fin_t_div": TDIV, "modes_per_HI": MODES, "ok": False}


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
        # the reason: *** ERROR *** blocks of solve.out and the Mechanical messages (logs are not committed,
        # run_f02_job.ps1 prints the lines around FAILED)
        lines = txt.splitlines()
        for i, l in enumerate(lines):
            if "*** ERROR" in l:
                log("solve.out: " + " | ".join(x.strip() for x in lines[i:i + 6] if x.strip()))
        if not txt:
            log("solve.out missing in %s" % wd)
        for msg in ExtAPI.Application.Messages:
            sv = str(msg.Severity)
            if "Error" in sv or "Warning" in sv:
                log("message [%s]: %s" % (sv, msg.DisplayString))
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
! fin root, middle 30 - 70 %% of the length: r = Rout, |y| <= t/2
NSLE,S,CORNER
NSEL,R,LOC,Z,%(z30)g-MTL,%(z70)g+MTL
NSEL,R,LOC,X,%(rout)g-MTL,%(rout)g+MTL
CSYS,0
NSEL,R,LOC,Y,-%(th)g-MTL,%(th)g+MTL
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
""" % {"zmid": ZMID, "band": BAND, "rout": ROUT, "z30": 0.3 * LEN, "z70": 0.7 * LEN, "th": T / 2.0, "rtip": ROUT + H}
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


def apdl_paths():
    # 4 paths (APDL path names <= 8 characters), all in the base sector (fin centred on theta = 0, fin faces y = +-t/2), solver units mm / MPa
    #   PWALL (wallsurf) : wall outer surface at mid-length, from the fin-root corner along the arc to the sector edge
    #   PFIN (finside)   : fin side face at mid-length, from the fin root (r = Rout) to the fin tip
    #   PTHRU (wallthru) : through the wall thickness at mid-length, half-way between two fins (sector edge)
    #   PROOT (rootline) : along the fin-root corner line (wall surface next to the fin), front cover to rear end
    hr = T / 2.0
    th0 = math.degrees(math.asin((hr + EPS) / (ROUT - EPS)))
    xr = math.sqrt(ROUT ** 2 - hr ** 2)
    c = math.cos(math.radians(HALF_DEG - 0.01))
    s = math.sin(math.radians(HALF_DEG - 0.01))
    rw = ROUT - EPS
    c0, s0 = math.cos(math.radians(th0)), math.sin(math.radians(th0))
    v = {"z": ZMID, "x0": rw * c0, "y0": rw * s0, "x1": rw * c, "y1": rw * s,
         "xf0": xr, "xf1": ROUT + H - EPS, "yf": hr - EPS,
         "xt0": (RIN + EPS) * c, "yt0": (RIN + EPS) * s, "xt1": rw * c, "yt1": rw * s,
         "zr0": TC + EPS, "zr1": LEN - EPS}
    return """
/POST1
/CYCEXPAND,,OFF
SET,LAST
ALLSEL,ALL
RSYS,0
CSYS,0
PATH,PWALL,2,10,80
PPATH,1,,%(x0).6f,%(y0).6f,%(z).6f,1
PPATH,2,,%(x1).6f,%(y1).6f,%(z).6f,1
PDEF,SEQV,S,EQV,AVG
/OUTPUT,f02_path_wallsurf,txt
PRPATH,SEQV
/OUTPUT
PATH,PFIN,2,10,80
PPATH,1,,%(xf0).6f,%(yf).6f,%(z).6f,0
PPATH,2,,%(xf1).6f,%(yf).6f,%(z).6f,0
PDEF,SEQV,S,EQV,AVG
/OUTPUT,f02_path_finside,txt
PRPATH,SEQV
/OUTPUT
PATH,PTHRU,2,10,40
PPATH,1,,%(xt0).6f,%(yt0).6f,%(z).6f,0
PPATH,2,,%(xt1).6f,%(yt1).6f,%(z).6f,0
PDEF,SEQV,S,EQV,AVG
/OUTPUT,f02_path_wallthru,txt
PRPATH,SEQV
/OUTPUT
PATH,PROOT,2,10,120
PPATH,1,,%(x0).6f,%(y0).6f,%(zr0).6f,0
PPATH,2,,%(x0).6f,%(y0).6f,%(zr1).6f,0
PDEF,SEQV,S,EQV,AVG
/OUTPUT,f02_path_rootline,txt
PRPATH,SEQV
/OUTPUT
ALLSEL,ALL
""" % v


PATH_NAMES = ["wallsurf", "finside", "wallthru", "rootline"]


def read_path(path):
    # PRPATH listing: rows "S  SEQV" -> [(s_mm, seqv_MPa)]
    out = []
    if not os.path.exists(path):
        return out
    for line in open(path).read().splitlines():
        x = line.split()
        if len(x) == 2:
            try:
                out.append((float(x[0]), float(x[1])))
            except ValueError:
                pass
    return out


def apdl_modes(nm, tag):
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
*CFOPEN,m_modes_%(tag)s,csv
*VWRITE,DMR(1,1),DMR(1,2),DMR(1,3),DMR(1,4)
(F6.0,',',F6.0,',',F16.6,',',F14.4)
*CFCLOS
""" % {"n": (HI_MAX + 1) * nm, "nls": HI_MAX + 1, "nm": nm, "rtip": R_TIP, "rw": ROUT + 0.001, "tag": tag}


try:
    log("M00 level: H %g t %g N %d, size %g mm, fin thickness divisions %d, modes %d" % (H, T, NF, SIZE, TDIV, MODES))
    model = ExtAPI.DataModel.Project.Model
    ans = list(model.Analyses)
    log("analyses: %s" % [(a.Name, str(a.AnalysisType)) for a in ans])
    th_an = [a for a in ans if "Thermal" in str(a.AnalysisType) or "Thermal" in a.Name][0]
    st_an = [a for a in ans if a is not th_an and "Static" in str(a.AnalysisType)][0]
    modals = [a for a in ans if "Modal" in str(a.AnalysisType)]
    if len(modals) != 2:
        raise Exception("expected 2 modal analyses, found %d" % len(modals))

    def prestressed(a):
        # the linked modal has an initial condition "Pre-Stress (<static system>)"; the free one "Pre-Stress (None)"
        names = []
        for c in a.Children:
            names.append(c.Name)
            for cc in getattr(c, "Children", []):
                names.append(cc.Name)
        log("modal %s children: %s" % (a.Name, names))
        return any(("Pre-Stress" in n or "Prestress" in n) and "None" not in n for n in names)
    pre = [a for a in modals if prestressed(a)]
    if len(pre) != 1:
        # fall back on the creation order of the journal (pre-stressed modal created first)
        log("pre-stress link not recognised from the names; using the creation order")
        pre = [modals[0]]
    mp_an = pre[0]
    mf_an = [a for a in modals if a is not mp_an][0]
    log("pre-stressed modal: %s, free modal: %s" % (mp_an.Name, mf_an.Name))
    try:
        ExtAPI.Application.ActiveUnitSystem = MechanicalUnitSystem.StandardNMM
    except Exception as ex:
        log("could not set the active unit system: %s" % ex)
    for a in (th_an, st_an, mp_an, mf_an):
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
    bsz = mesh.AddSizing()
    bsz.Location = sel([g.Id for g in geos])
    bsz.ElementSize = Quantity("%g [mm]" % SIZE)
    tedges = [e.Id for e in edges.values() if e.CurveType == GeoCurveTypeEnum.GeoCurveLine
              and abs(e.Length / u - T) < 1e-3]
    if tedges:
        es = mesh.AddSizing()
        es.Location = sel(tedges)
        es.Type = SizingType.NumberOfDivisions
        es.NumberOfDivisions = TDIV
        es.Behavior = SizingBehavior.Hard
    if EDGE_HARD:
        # every other edge: hard element size = SIZE, so each level refines the boundary by the same ratio
        # (with the body sizing alone MultiZone changed its decomposition between levels and the node count
        #  did not grow monotonically: 2.0 -> 1.6 -> 1.25 mm gave 6,154 -> 28,671 -> 21,981 nodes)
        oth = [e.Id for e in edges.values() if e.Id not in tedges]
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
    snp = ssol.AddCommandSnippet()
    snp.Input = apdl_paths()
    files = ["f02_path_%s.txt" % n for n in PATH_NAMES] + ["m_static.csv", "m_nodes_wallmid.txt", "m_prnsol_wallmid.txt", "m_presol_wallmid.txt",
             "m_nodes_finroot.txt", "m_presol_finroot.txt", "m_presol_all.txt"]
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
    OUT.update(sv)
    log("static: %s" % json.dumps(sv, sort_keys=True))
    for n in PATH_NAMES:
        pts = read_path(os.path.join(wd, "f02_path_%s.txt" % n))
        f = open(STEP + u"\\path_%s.csv" % n, "w")
        f.write("s_mm,seqv_MPa\n" + "".join("%.5f,%.5f\n" % p for p in pts))
        f.close()
        if pts:
            OUT["path_%s_points" % n] = len(pts)
            OUT["path_%s_max_MPa" % n] = max(p[1] for p in pts)
            OUT["path_%s_end_MPa" % n] = pts[-1][1]
        log("path %s: %d points%s" % (n, len(pts), (", max %.3f MPa" % max(p[1] for p in pts)) if pts else " (EMPTY)"))
    save()

    # ---- 3) modal with pre-stress, 4) modal without pre-stress (same mesh)
    def run_modal(an, tag, support=True):
        # pre-stressed (linear perturbation) modal: the supports of the static are carried over, so the first try
        # adds none (F02b: with its own Fixed Support the pre-stressed modal did not solve); see the calls below
        if support:
            fxm = an.AddFixedSupport()
            fxm.Location = sel([f.Id for f in rear_wall])
            fxm.Name = "Fixed - rear wall end face (fin end free)"
        OUT["modal_own_support_%s" % tag] = support
        aset = an.AnalysisSettings
        aset.MaximumModesToFind = MODES
        aset.HarmonicIndexRange = CyclicHarmonicIndex.Manual
        aset.MinimumHarmonicIndex = 0
        aset.MaximumHarmonicIndex = HI_MAX
        aset.HarmonicIndexInterval = 1
        msol = an.Solution
        sn3 = msol.AddCommandSnippet()
        sn3.Input = apdl_modes(MODES, tag)
        mdef = msol.AddTotalDeformation()
        wd, txt = solve(an, ["m_modes_%s.csv" % tag])
        if tag == "prestress":
            OUT["prestress_in_solve_out"] = ("PSTRES" in txt.upper()) or ("PRESTRESS" in txt.upper()) or ("PRE-STRESS" in txt.upper())
        rows = []
        for line in open(os.path.join(wd, "m_modes_%s.csv" % tag)).read().splitlines():
            x = [s.strip() for s in line.split(",")]
            if len(x) == 4:
                rows.append((int(float(x[0])), int(float(x[1])), float(x[2]), float(x[3])))
        if len(rows) != (HI_MAX + 1) * MODES or min(r[2] for r in rows) < 1.0:   # < 1 Hz: rigid body (no support)
            raise Exception("%s mode list incomplete (%d rows)" % (tag, len(rows)))
        f = open(STEP + u"\\modes_%s.csv" % tag, "w")
        f.write("harmonic_index,mode,freq_Hz,tip_wall_ratio,type\n")
        for r in sorted(rows):
            f.write("%d,%d,%.4f,%.4f,%s\n" % (r + ("fin" if r[3] >= FIN_RATIO else "housing",)))
        f.close()
        fins = [r for r in rows if r[3] >= FIN_RATIO]
        lf = min(fins, key=lambda r: r[2]) if fins else None
        OUT.update({"f_fin_min_%s_Hz" % tag: lf[2] if lf else None, "f_fin_min_%s_HI" % tag: lf[0] if lf else None,
                    "f_fin_min_%s_mode" % tag: lf[1] if lf else None, "n_fin_modes_%s" % tag: len(fins)})
        log("modal %s: lowest fin mode %s, fin modes %d of %d" % (tag, lf, len(fins), len(rows)))
        return msol, mdef, rows, lf

    try:
        psol, pdef, prow, plf = run_modal(mp_an, "prestress", support=False)
    except Exception:
        log("pre-stressed modal without its own support failed: %s; retry with the Fixed Support"
            % traceback.format_exc().splitlines()[-1])
        for c in list(mp_an.Solution.Children):
            try:
                c.Delete()
            except Exception:
                pass
        psol, pdef, prow, plf = run_modal(mp_an, "prestress", support=True)
    fsol, fdef, frow, flf = run_modal(mf_an, "free")
    if plf and flf:
        OUT["f_change_pct"] = (plf[2] / flf[2] - 1.0) * 100.0
        fd = dict(((r[0], r[1]), r[2]) for r in frow)
        ch = [(r[2] / fd[(r[0], r[1])] - 1.0) * 100.0 for r in prow if (r[0], r[1]) in fd and r[3] >= FIN_RATIO]
        if ch:
            OUT["f_change_fin_modes_min_pct"], OUT["f_change_fin_modes_max_pct"] = min(ch), max(ch)
        log("pre-stress changes the lowest fin mode by %.4f %% (fin modes %s .. %s %%)"
            % (OUT["f_change_pct"], OUT.get("f_change_fin_modes_min_pct"), OUT.get("f_change_fin_modes_max_pct")))
        OUT["modal_pass_prestress"] = plf[2] >= F_LIMIT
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
    for s_ in (tsol, ssol, psol, fsol):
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
    for msol_, mdef_, lf_, tag in ((psol, pdef, plf, "prestress"), (fsol, fdef, flf, "free")):
        if lf_:
            try:
                mdef_.HarmonicIndex = lf_[0]
                mdef_.CyclicMode = lf_[1]
                msol_.EvaluateAllResults()
                export(mdef_, u"mode_lowest_fin_%s_HI%d_%.0fHz.png" % (tag, lf_[0], lf_[2]))
            except Exception:
                log("mode image %s FAILED: %s" % (tag, traceback.format_exc().splitlines()[-1]))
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
