# -*- coding: utf-8 -*-
# Ansys Mechanical (2026 R1): steady-state thermal of one 360/N deg sector (plan 2.2).
# Sent by wb_d_step.wbjn, which prepends P_<key> = u"..." for every step parameter.
#   inner wall cylinder        heat flux 24,163 W/m2 (217 W over pi x 49.5 x 57.75 mm)
#   cover inner face           adiabatic
#   every outer face           convection h 49 W/m2K, 25 C (wall outside, fin sides, fin tip, front face)
#   rear end faces (z = L)     adiabatic (plan 7.8); with step key rear_conv=1 convection h 49 like the outer faces
#                              (task F04: rear end adiabatic vs h 49 on the lightest design)
#   sector side faces          adiabatic (symmetry)
# Writes <stepdir>\mech_result.json, mech_log.txt, images, and the APDL file d_tmax.csv (in the solver folder).
import json
import math
import os
import traceback

STEP = P_stepdir
H, T, NF = float(P_H), float(P_t), int(P_N)
SIZE, TDIV = float(P_size_mm), int(P_fin_t_div)
HALF_DEG = 180.0 / NF
RIN, ROUT, LEN, TC = 24.75, 27.5, 60.5, 2.75
Q_TOTAL = 217.0
FLUX = 24163.0
H_CONV, T_AMB = 49.0, 25.0
REAR_CONV = (globals().get("P_rear_conv") or u"0") == u"1"
NODE_LIMIT = 128000 // 2  # same limit as the cyclic modal, so thermal and modal at one N use the same mesh

LOG = []
OUT = {"kind": "thermal", "H_mm": H, "t_mm": T, "N": NF, "size_mm": SIZE, "fin_t_div": TDIV, "rear_conv": REAR_CONV, "ok": False}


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


def qv(q, to):
    # value of a Quantity in the wanted unit (W or C); the active unit system may be mW or K
    v, u = q.Value, str(q.Unit)
    if to == "W":
        return v * {"W": 1.0, "mW": 1e-3, "kW": 1e3, "uW": 1e-6}[u]
    if to == "C":
        return v - 273.15 if u == "K" else v
    return v


def export(obj, name):
    try:
        st = Ansys.Mechanical.Graphics.GraphicsImageExportSettings()
        st.CurrentGraphicsDisplay = False
        st.Resolution = GraphicsResolutionType.EnhancedResolution
        st.Width, st.Height = 1600, 1000
        st.Capture = GraphicsCaptureType.ImageAndLegend
        obj.Activate()
        ExtAPI.Graphics.Camera.SetSpecificViewOrientation(ViewOrientationType.Iso)
        ExtAPI.Graphics.Camera.SetFit()
        ExtAPI.Graphics.ExportImage(STEP + u"\\" + name, GraphicsImageExportFormat.PNG, st)
        log("image %s" % name)
    except Exception:
        log("image %s FAILED\n%s" % (name, traceback.format_exc()))


APDL_TMAX = """
/POST1
SET,LAST
ALLSEL,ALL
NSORT,TEMP,,0,1
*GET,DTMX,SORT,0,MAX
*GET,DTND,SORT,0,IMAX
NUSORT
*GET,DTX,NODE,DTND,LOC,X
*GET,DTY,NODE,DTND,LOC,Y
*GET,DTZ,NODE,DTND,LOC,Z
*CFOPEN,d_tmax,csv
*VWRITE,DTMX,DTND,DTX,DTY,DTZ
(F16.6,',',F12.0,',',F16.6,',',F16.6,',',F16.6)
*CFCLOS
"""

try:
    log("thermal H %g t %g N %d, size %g mm, fin thickness divisions %d" % (H, T, NF, SIZE, TDIV))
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

    zmax = max(f.Centroid[2] for f in faces.values())
    u = zmax / LEN                                   # 1 if mm, 0.001 if m
    inner, cover_in, rear, sides, conv, internal = [], [], [], [], [], []
    for f in faces.values():
        c = f.Centroid
        r = math.hypot(c[0], c[1]) / u
        z = c[2] / u
        th = math.degrees(math.atan2(c[1], c[0]))
        planar = f.SurfaceType == GeoSurfaceTypeEnum.GeoSurfacePlane
        cyl = f.SurfaceType == GeoSurfaceTypeEnum.GeoSurfaceCylinder
        if cyl and r < (RIN + ROUT) / 2:
            inner.append(f)
        elif planar and abs(z - TC) < 1e-3 and r < RIN:
            cover_in.append(f)
        elif planar and abs(z - TC) < 1e-3:
            internal.append(f)                       # shared face between the cover and the main body
        elif planar and abs(z - LEN) < 1e-3:
            rear.append(f)
        elif planar and (abs(th + HALF_DEG) < 0.05 or abs(th - HALF_DEG) < 0.05):
            sides.append(f)
        else:
            conv.append(f)
        log("  face %d %s centroid r %.3f z %.3f th %.3f area %.5g" % (f.Id, f.SurfaceType, r, z, th, f.Area))
    log("inner %s, cover inner %s, rear %s, sides %s, convection %s, internal %s"
        % ([f.Id for f in inner], [f.Id for f in cover_in], [f.Id for f in rear], [f.Id for f in sides],
           [f.Id for f in conv], [f.Id for f in internal]))
    if len(inner) < 1 or len(cover_in) != 1 or len(sides) < 2 or len(rear) != 2 or len(conv) < 5:
        raise Exception("face classification not as expected")

    # ---- mesh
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
    cands = [(SIZE, max(TDIV, int(math.ceil(T / SIZE - 1e-9)))), (SIZE, TDIV)] + [(SIZE * f, TDIV) for f in (1.25, 1.6, 2.0)]
    body_cands = [(SIZE, TDIV)] + [(SIZE * f, TDIV) for f in (1.25, 1.6, 2.0)]
    attempts, state = [], None
    for dname, hard in (("Standard", True), ("ProgramControlled", True), ("ProgramControlled", False), ("Standard", False)):
        set_decomp(getattr(DecompositionType, dname))
        eh.Suppressed = not hard
        seen = set()
        for s_, td_ in (cands if hard else body_cands):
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

    # ---- boundary conditions
    hf = an.AddHeatFlux()
    hf.Location = sel([f.Id for f in inner])
    hf.Magnitude.Output.DiscreteValues = [Quantity("%g [W m^-1 m^-1]" % FLUX)]
    hf.Name = "Heat flux 24163 W/m2 - inner wall"
    cv = an.AddConvection()
    cv.Location = sel([f.Id for f in conv] + ([f.Id for f in rear] if REAR_CONV else []))
    cv.FilmCoefficient.Output.DiscreteValues = [Quantity("%g [W m^-1 m^-1 C^-1]" % H_CONV)]
    cv.AmbientTemperature.Output.DiscreteValues = [Quantity("%g [C]" % T_AMB)]
    cv.Name = "Convection h 49, 25 C - outer faces" + (" + rear end faces (F04)" if REAR_CONV else "")

    sol = an.Solution
    snip = sol.AddCommandSnippet()
    snip.Input = APDL_TMAX
    snip.Name = "APDL: max temperature node"
    t_all = sol.AddTemperature()
    t_in = sol.AddTemperature()
    t_in.Location = sel([f.Id for f in inner])
    t_in.Name = "Temperature - inner wall"
    rp = sol.AddReactionProbe()
    rp.BoundaryConditionSelection = cv
    rp.Name = "Reaction - convection"

    wd = an.WorkingDir
    for fn in ("d_tmax.csv",):
        try:
            os.remove(os.path.join(wd, fn))
        except Exception:
            pass
    n_msg = len(list(ExtAPI.Application.Messages))
    log("heat flux %s (state %s), convection h %s / %s (state %s)"
        % (hf.Magnitude.Output.DiscreteValues, hf.ObjectState, cv.FilmCoefficient.Output.DiscreteValues,
           cv.AmbientTemperature.Output.DiscreteValues, cv.ObjectState))
    an.Solve(True)
    log("after an.Solve: sol.Status %s, an.ObjectState %s, sol.ObjectState %s"
        % (sol.Status, an.ObjectState, sol.ObjectState))
    if str(sol.Status) != "Done":
        sol.Solve(True)
        log("after sol.Solve: sol.Status %s, sol.ObjectState %s" % (sol.Status, sol.ObjectState))
    for msg in list(ExtAPI.Application.Messages)[n_msg:]:
        log("solve message [%s]: %s" % (msg.Severity, msg.DisplayString))
    status = str(sol.Status)
    so = os.path.join(wd, "solve.out")
    done = os.path.exists(so) and ("RUN COMPLETED" in open(so).read().upper())
    OUT.update({"solve_status": status, "run_completed": done, "solver_dir": wd})
    log("solve status %s, run completed %s" % (status, done))
    if status != "Done" or not done:
        raise Exception("solve not done")

    OUT["Tmax_C"] = qv(t_all.Maximum, "C")
    OUT["Tmin_C"] = qv(t_all.Minimum, "C")
    OUT["T_inner_avg_C"] = qv(t_in.Average, "C")
    q_conv = None
    for nm in ("Heat", "HeatValue", "Reaction"):
        if hasattr(rp, nm):
            q_conv = qv(getattr(rp, nm), "W")
            log("convection reaction via .%s: %s %s" % (nm, getattr(rp, nm).Value, getattr(rp, nm).Unit))
            break
    q_in = FLUX * sum(f.Area for f in inner) / (u * u) * 1e-6     # tessellated area: approximate, for the log only
    OUT["Q_convection_sector_W"] = q_conv
    OUT["Q_heatflux_sector_W"] = q_in
    if q_conv is not None:
        OUT["energy_balance_pct"] = (abs(q_conv) / (Q_TOTAL / NF) - 1.0) * 100.0
    p = os.path.join(wd, "d_tmax.csv")
    if os.path.exists(p):
        v = [float(x) for x in open(p).read().strip().split(",")]
        OUT["Tmax_apdl_C"] = v[0]
        OUT["Tmax_node"] = int(v[1])
        OUT["Tmax_r_mm"] = math.hypot(v[2], v[3])
        OUT["Tmax_theta_deg"] = math.degrees(math.atan2(v[3], v[2]))
        OUT["Tmax_z_mm"] = v[4]
    log("Tmax %s C (APDL %s at r %s z %s), inner avg %s C, Q conv %s W (target %.4f), Q flux %s W"
        % (OUT["Tmax_C"], OUT.get("Tmax_apdl_C"), OUT.get("Tmax_r_mm"), OUT.get("Tmax_z_mm"),
           OUT["T_inner_avg_C"], q_conv, Q_TOTAL / NF, q_in))
    OUT["ok"] = True
    save()

    export(mesh, u"mesh.png")
    export(t_all, u"temperature.png")
    log("DONE")
except Exception:
    OUT["error"] = traceback.format_exc().splitlines()[-1]
    save()
    log("FAILED\n" + traceback.format_exc())
