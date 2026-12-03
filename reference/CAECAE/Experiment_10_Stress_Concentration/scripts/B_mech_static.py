# -*- coding: utf-8 -*-
# Ansys Mechanical (2026 R1) script, Experiment 10 laptop B: static thermal stress of the H30 t2 N24 cyclic
# sector WITH a fin-root fillet of radius R, three support cases on ONE shared mesh.
# Copied from Experiment_09_Workbench_Cyclic/scripts/mech_static_exp09.py (load, material, cyclic region,
# MultiZone mesh, Experiment 09 APDL post values unchanged). Added: fillet checks, fillet edge sizing,
# named selection FILLET, support cases, the new TASK.md 2.2 values.
# Sent from B_wb_static.wbjn via model.SendCommand; the journal prepends
#   OUTDIR, IMGDIR, TAG ("H30_t2_N24_R1"), R_MM, LEVELS (["R2","R4","R8"]), CASES (["fixed","relaxed"] or
#   ["one_end"]; analysis i of the project = case i), DO_IMAGES, RUN (label of this run).
# Cases (cylindrical CS of the cyclic axis; fin end faces and fillet end sections free in every case):
#   fixed    (P3)  : wall end faces z = 0 and 100 (r <= 40): Fixed Support
#   relaxed  (P4)  : wall end faces z = 0 and 100: Displacement Y (tangential) = 0, Z = 0, X (radial) free
#   one_end  (P4b) : wall end face z = 0 only: Displacement Y = 0, Z = 0, X free; z = 100 free
import System
import json
import math
import os
import re
import traceback

T_OP = 74.86
T_REF = 25.0
STUDENT_NODE_LIMIT = 128000 // 2
NF = 24
HALF_DEG = 180.0 / NF
T_FIN = 2.0
A_HALF = T_FIN / 2.0
ROUT = 40.0
AREA_TOL = 0.02                     # mm2, TASK.md P3
BASE_SIZE = 1.25                                                    # Experiment 09 "base" level
# THICK_DIV (Experiment 09: 2) is set by the journal header too
# WALL_DIV (Experiment 09: 2) and AXIAL_DIV (Experiment 09: 40) are set by the journal header
# AXIAL_DIV (Experiment 09: 40) is set by the journal header (student node limit with the fillet refinement)
SURFACE_MESH_METHOD = int(System.Environment.GetEnvironmentVariable("EXP10_SURF") or "2")  # 2 Pave, 1 Uniform
WALL_SOFT = (System.Environment.GetEnvironmentVariable("EXP10_WALL_SOFT") or "0") == "1"
SPHERE_ON_FIN_ONLY = (System.Environment.GetEnvironmentVariable("EXP10_SPHERE_FIN") or "0") == "1"
FILLET_SOFT = (System.Environment.GetEnvironmentVariable("EXP10_FILLET_SOFT") or "0") == "1"                # fillet arc divisions soft (hard ones clash with the sphere sizing when paving)
SPHERE_EXTRA = float(System.Environment.GetEnvironmentVariable("EXP10_SPHERE_EXTRA") or "0.6")  #                # sphere of influence radius = R + 0.6 mm, centred on each fillet circle
LEVEL_K = {"R2": 2, "R3": 3, "R4": 4, "R5": 5, "R6": 6, "R8": 8}                               # fillet face element size R/k

LOG = []


def log(msg):
    LOG.append(msg)
    f = open(OUTDIR + u"\\B_mech_log_%s.txt" % RUN, "w")
    f.write(u"\n".join(LOG).encode("utf-8"))
    f.close()


def sel(ids):
    s = ExtAPI.SelectionManager.CreateSelectionInfo(SelectionTypeEnum.GeometryEntities)
    s.Ids = ids
    return s


def img_settings():
    st = Ansys.Mechanical.Graphics.GraphicsImageExportSettings()
    st.CurrentGraphicsDisplay = False
    st.Resolution = GraphicsResolutionType.EnhancedResolution
    st.Width = 1600
    st.Height = 1000
    st.Capture = GraphicsCaptureType.ImageAndLegend
    return st


APDL_POST = """
! Exp10 B: thermal-stress values of the cyclic sector (solver units mm, MPa)
/POST1
/CYCEXPAND,,OFF
SET,LAST
ALLSEL,ALL
E8TL = 1E-3
*GET,E8NN,NODE,0,COUNT
RSYS,0
NSORT,S,EQV,0,1
*GET,E8SMX,SORT,0,MAX
*GET,E8NSM,SORT,0,IMAX
NUSORT
E8XS = NX(E8NSM)
E8YS = NY(E8NSM)
E8ZS = NZ(E8NSM)
CSYS,1
! (Exp09) wall (r <= 40 mm) at mid-length
NSEL,S,LOC,Z,50-E8TL,50+E8TL
NSEL,R,LOC,X,0,40+E8TL
NSORT,S,EQV,0,1
*GET,E8WM,SORT,0,MAX
NUSORT
! (Exp09) fin (r > 40 mm) at mid-length; also r >= 41 mm
E8FM = 0
E8FM1 = 0
NSEL,S,LOC,Z,50-E8TL,50+E8TL
NSEL,R,LOC,X,40+E8TL,1000
*GET,E8C,NODE,0,COUNT
*IF,E8C,GT,0,THEN
NSORT,S,EQV,0,1
*GET,E8FM,SORT,0,MAX
NUSORT
NSEL,R,LOC,X,41-E8TL,1000
NSORT,S,EQV,0,1
*GET,E8FM1,SORT,0,MAX
NUSORT
*ENDIF
! (Exp09) end corner: z = 0 or 100, r = 40 mm, within the fin width (|y| <= t/2)
E8CM = 0
NSEL,S,LOC,Z,-E8TL,E8TL
NSEL,A,LOC,Z,100-E8TL,100+E8TL
NSEL,R,LOC,X,40-E8TL,40+E8TL
CSYS,0
NSEL,R,LOC,Y,-%(th)g-E8TL,%(th)g+E8TL
CSYS,1
*GET,E8C,NODE,0,COUNT
*IF,E8C,GT,0,THEN
NSORT,S,EQV,0,1
*GET,E8CM,SORT,0,MAX
NUSORT
*ENDIF
! (Exp09) displacements: radial at the bore (r = 36) mid-length, axial max at z = 100 (fin end face)
RSYS,1
NSEL,S,LOC,X,36-E8TL,36+E8TL
NSEL,R,LOC,Z,50-E8TL,50+E8TL
NSORT,U,X,0,1
*GET,E8UR,SORT,0,MAX
NUSORT
NSEL,S,LOC,Z,100-E8TL,100+E8TL
NSORT,U,Z,0,1
*GET,E8UZ,SORT,0,MAX
NUSORT
! (new) wall end face z = 100 (r <= 40): axial displacement, |max|
NSEL,S,LOC,Z,100-E8TL,100+E8TL
NSEL,R,LOC,X,0,40+E8TL
NSORT,U,Z,0,1
*GET,E8UZW,SORT,0,MAX
NUSORT
RSYS,0
! (new) end sections z >= 99.5 and z <= 0.5
NSEL,S,LOC,Z,99.5-E8TL,100+E8TL
NSEL,A,LOC,Z,-E8TL,0.5+E8TL
NSORT,S,EQV,0,1
*GET,E8ES,SORT,0,MAX
NUSORT
! (new) wall between fins: z = 50, theta = +-7.5 deg, r = 36..40
NSEL,S,LOC,Y,%(hd)g-1E-3,%(hd)g+1E-3
NSEL,A,LOC,Y,-%(hd)g-1E-3,-%(hd)g+1E-3
NSEL,R,LOC,Z,50-E8TL,50+E8TL
NSEL,R,LOC,X,36-E8TL,40+E8TL
NSORT,S,EQV,0,1
*GET,E8WB,SORT,0,MAX
NUSORT
! (new) fillet faces (component FILLET from the named selection)
E8FMID = 0
E8FMX = 0
E8FMXZ = 0
E8F298 = 0
E8F298Z = 0
E8FALL = 0
E8FALLZ = 0
CMSEL,S,FILLET
*GET,E8C,NODE,0,COUNT
*IF,E8C,GT,0,THEN
NSORT,S,EQV,0,1
*GET,E8FALL,SORT,0,MAX
*GET,E8N,SORT,0,IMAX
E8FALLZ = NZ(E8N)
NUSORT
CMSEL,S,FILLET
NSEL,R,LOC,Z,30-E8TL,70+E8TL
NSORT,S,EQV,0,1
*GET,E8FMID,SORT,0,MAX
NUSORT
CMSEL,S,FILLET
NSEL,R,LOC,Z,-E8TL,98+E8TL
NSORT,S,EQV,0,1
*GET,E8FMX,SORT,0,MAX
*GET,E8N,SORT,0,IMAX
E8FMXZ = NZ(E8N)
NUSORT
CMSEL,S,FILLET
NSEL,R,LOC,Z,2-E8TL,98+E8TL
NSORT,S,EQV,0,1
*GET,E8F298,SORT,0,MAX
*GET,E8N,SORT,0,IMAX
E8F298Z = NZ(E8N)
NUSORT
*ENDIF
! (new) stress components (cylindrical: SX radial, SY hoop, SZ axial) at z = 50: wall between fins
! (r = 38, theta = +7.5 deg) and fin centre (r = 55, theta = 0)
CSYS,1
RSYS,1
ALLSEL,ALL
E8NW = NODE(38,%(hd)g,50)
E8SRW = 0
E8STW = 0
E8SZW = 0
E8SZF = 0
*GET,E8SRW,NODE,E8NW,S,X
*GET,E8STW,NODE,E8NW,S,Y
*GET,E8SZW,NODE,E8NW,S,Z
E8NF = NODE(55,0,50)
*GET,E8SZF,NODE,E8NF,S,Z
RSYS,0
CSYS,0
ALLSEL,ALL
*CFOPEN,exp10_static,csv
*VWRITE,E8NN,E8SMX,E8XS,E8YS,E8ZS,E8WM,E8FM,E8FM1,E8CM,E8UR,E8UZ,E8UZW,E8ES,E8WB,E8FMID
(F10.0,',',E16.8,',',E16.8,',',E16.8,',',E16.8,',',E16.8,',',E16.8,',',E16.8,',',E16.8,',',E16.8,',',E16.8,',',E16.8,',',E16.8,',',E16.8,',',E16.8)
*VWRITE,E8FMX,E8FMXZ,E8F298,E8F298Z,E8FALL,E8FALLZ
(E16.8,',',E16.8,',',E16.8,',',E16.8,',',E16.8,',',E16.8)
*VWRITE,E8SRW,E8STW,E8SZW,E8SZF
(E16.8,',',E16.8,',',E16.8,',',E16.8)
*CFCLOS
""" % {"th": A_HALF, "hd": HALF_DEG}
KEYS = ["solver_nodes", "overall_max_MPa", "overall_max_x_mm", "overall_max_y_mm", "overall_max_z_mm",
        "wall_mid_max_MPa", "fin_mid_max_MPa", "fin_mid_r41_max_MPa", "corner_max_MPa",
        "bore_radial_mm", "fin_end_axial_mm", "wall_end_axial_mm", "end_section_max_MPa",
        "wall_mid_between_fins_MPa", "fillet_mid_max_MPa",
        "fillet_max_MPa", "fillet_max_z_mm", "fillet_max_2_98_MPa", "fillet_max_2_98_z_mm",
        "fillet_all_max_MPa", "fillet_all_max_z_mm",
        "wall_mid_sr_MPa", "wall_mid_st_MPa", "wall_mid_sz_MPa", "fin_mid_sz_MPa"]


def hide_date():
    for holder_name in ("ViewOptions", "GlobalLegendSettings"):
        holder = getattr(ExtAPI.Graphics, holder_name, None)
        if holder is None:
            continue
        for a in dir(holder):
            if "Date" in a or "Time" in a:
                try:
                    setattr(holder, a, False)
                except Exception:
                    pass


def export(name, focal=None, height=None, view=ViewOrientationType.Iso):
    try:
        ExtAPI.Graphics.Camera.SetSpecificViewOrientation(view)
        ExtAPI.Graphics.Camera.SetFit()
        if focal is not None:
            ExtAPI.Graphics.Camera.FocalPoint = Point([c * U for c in focal], UNIT)
            ExtAPI.Graphics.Camera.SceneHeight = Quantity(height * U, UNIT)
        ExtAPI.Graphics.ExportImage(IMGDIR + u"\\" + name, GraphicsImageExportFormat.PNG, img_settings())
        log("image %s" % name)
    except Exception:
        log("image %s FAILED\n%s" % (name, traceback.format_exc()))


try:
    log("run %s: tag %s, R %g mm, levels %s, cases %s, images %s" % (RUN, TAG, R_MM, LEVELS, CASES, DO_IMAGES))
    model = ExtAPI.DataModel.Project.Model
    analyses = list(model.Analyses)
    if len(analyses) != len(CASES):
        raise Exception("analyses %d != cases %d" % (len(analyses), len(CASES)))
    body = model.Geometry.GetChildren(DataModelObjectCategory.Body, True)[0]
    body.Material = "Al6061_T6"
    geo = body.GetGeoBody()
    log("body: faces %d, edges %d, CAD volume %s" % (geo.Faces.Count, geo.Edges.Count, body.Volume))

    zmax = max(f.Centroid[2] for f in geo.Faces)
    U = zmax / 100.0
    UNIT = "mm" if abs(U - 1.0) < 1e-9 else "m"

    for f in geo.Faces:
        c = [x / U for x in f.Centroid]
        log("  face id %d: %s, centroid (%.3f, %.3f, %.3f) mm, r %.3f mm, area %.4f mm2"
            % (f.Id, f.SurfaceType, c[0], c[1], c[2], math.hypot(c[0], c[1]), f.Area / U / U))
    if DUMP_ONLY:
        raise Exception("face dump only")
    # ---- end faces: classification and area check (TASK.md P3)
    # Mechanical's GeoFace.Area is the area of the display tessellation (a fillet arc of 87 deg is ONE chord:
    # 137.9 instead of 152.2 mm2), so the +-0.02 mm2 check is made with the EXACT areas that SpaceClaim logs
    # (B_sc_geometry_log.txt, "after imprint") against exact targets; the Mechanical areas are logged only.
    def exact_targets(R):
        n = 20000
        h = 2.0 * A_HALF / n
        inside = sum(math.sqrt(ROUT ** 2 - (-A_HALF + (i + 0.5) * h) ** 2) - 38.0 for i in range(n)) * h
        fin0 = 2.0 * A_HALF * (ROUT + 30.0 - 38.0) - inside            # fin rectangle part with r > 40
        sec = 0.0
        if R > 0:
            yc = A_HALF + R
            xc = math.sqrt((ROUT + R) ** 2 - yc ** 2)
            yt = ROUT * yc / (ROUT + R)
            h = (yt - A_HALF) / n
            for i in range(n):
                y = A_HALF + (i + 0.5) * h
                sec += (xc - math.sqrt(max(R * R - (y - yc) ** 2, 0.0)) - math.sqrt(ROUT ** 2 - y * y)) * h
        wall = math.radians(HALF_DEG) * (ROUT ** 2 - 36.0 ** 2)          # 15 deg annular sector
        return wall, fin0 + 2.0 * sec, sec

    t_wall, t_fin, t_sec = exact_targets(R_MM)
    log("exact targets: wall end %.4f mm2, fin end %.4f mm2 (fillet section %.4f mm2 each)" % (t_wall, t_fin, t_sec))
    sc_areas = []
    sclog = OUTDIR.replace(u"\\results", u"\\logs") + u"\\B_sc_geometry_log.txt"
    if os.path.exists(sclog):
        lines_ = [l for l in open(sclog).read().splitlines() if "after imprint" in l]
        for l in lines_[-2:]:
            sc_areas.append([float(x) for x in re.findall(r"[0-9.]+", l.split("[")[1])])
    log("SpaceClaim exact end-face areas (last build): %s" % sc_areas)
    area_ok = len(sc_areas) == 2
    for pair in sc_areas:
        pair = sorted(pair)                       # [wall, fin]
        ok = abs(pair[0] - t_wall) <= AREA_TOL and abs(pair[1] - t_fin) <= AREA_TOL
        log("  SpaceClaim wall %.4f (target %.4f), fin %.4f (target %.4f): %s"
            % (pair[0], t_wall, pair[1], t_fin, "ok" if ok else "OUT OF TOLERANCE"))
        area_ok = area_ok and ok
    planar = [f for f in geo.Faces if f.SurfaceType == GeoSurfaceTypeEnum.GeoSurfacePlane]
    walls, fin_ends, wall_z0 = [], [], []
    for z in (0.0, zmax):
        for f in [f for f in planar if abs(f.Centroid[2] - z) < 1e-6 * zmax]:
            r = math.hypot(f.Centroid[0], f.Centroid[1]) / U
            is_wall = r < ROUT
            log("  end face z=%g: id %d, centroid r %.2f mm, Mechanical (tessellated) area %.4f mm2 -> %s"
                % (z / U, f.Id, r, f.Area / U / U, "wall" if is_wall else "fin"))
            (walls if is_wall else fin_ends).append(f)
            if is_wall and z == 0.0:
                wall_z0.append(f)
    log("wall end faces %s (z=0: %s), fin end faces %s" % ([f.Id for f in walls], [f.Id for f in wall_z0],
                                                          [f.Id for f in fin_ends]))
    if len(walls) != 2 or len(fin_ends) != 2 or len(wall_z0) != 1:
        raise Exception("end-face split not as expected")
    if not area_ok:
        raise Exception("end-face area check failed: stop before solving (TASK.md P3)")

    # ---- fillet faces: cylinders next to the fin root (centroid 40 < r < 42 mm, |y| < 3 mm)
    phi = math.asin((A_HALF + R_MM) / (ROUT + R_MM))
    arc_len = R_MM * (math.pi / 2 - phi)
    fillets = []
    for f in geo.Faces:
        if f.SurfaceType != GeoSurfaceTypeEnum.GeoSurfaceCylinder:
            continue
        c = [x / U for x in f.Centroid]
        r = math.hypot(c[0], c[1])
        log("  cylinder face id %d: centroid r %.3f mm, y %.3f mm, area %.3f mm2" % (f.Id, r, c[1], f.Area / U / U))
        if ROUT < r < ROUT + 2.0 and abs(c[1]) < 3.0:
            fillets.append(f)
    log("fillet faces %s, expected area each %.3f mm2 (arc %.4f mm x 100 mm)" % ([f.Id for f in fillets],
                                                                                 arc_len * 100, arc_len))
    if len(fillets) != 2:
        raise Exception("fillet faces not found")
    ns = model.AddNamedSelection()
    ns.Location = sel([f.Id for f in fillets])
    ns.Name = "FILLET"
    try:
        ns.SendToSolver = True
    except Exception:
        pass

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

    cs = model.CoordinateSystems.AddCoordinateSystem()
    cs.CoordinateSystemType = CoordinateSystemTypeEnum.Cylindrical
    cs.Name = "Cylindrical (z = cyclic axis)"
    sym = model.AddSymmetry()
    cyc = sym.AddCyclicRegion()
    cyc.LowBoundaryLocation = sel([low.Id])
    cyc.HighBoundaryLocation = sel([high.Id])
    cyc.CoordinateSystem = cs

    # ---- mesh: Experiment 09 MultiZone sweep along z + divisions, and around each fillet a sphere of
    # influence on the source end face (z = 0) so that the fillet region is refined in BOTH in-plane directions
    # (edge divisions on the fillet arc alone only slice the fin into thin columns, see B_notes.md).
    # The source face is paved (free quads) so the local size is not propagated through mapped blocks.
    mesh = model.Mesh
    mesh.ElementOrder = ElementOrder.Quadratic
    method = mesh.AddAutomaticMethod()
    method.Location = sel([geo.Id])
    method.Method = MethodType.MultiZone

    def set_enum(obj, prop, name):
        p = obj.GetType().GetProperty(prop)
        if p is None:
            log("property %s not found" % prop)
            return False
        try:
            et = getattr(obj, prop).GetType()           # the value's enum type (property type may be nullable)
            names = list(System.Enum.GetNames(et))
            log("%s: current %s, values %s" % (prop, getattr(obj, prop), names))
            setattr(obj, prop, System.Enum.Parse(et, name))
            log("%s = %s" % (prop, getattr(obj, prop)))
            return True
        except Exception as ex:
            log("could not set %s = %s: %s" % (prop, name, ex))
            return False
    log("MultiZone properties: %s" % [a for a in dir(method) if "Source" in a or "Surface" in a or "Free" in a
                                      or "Mapped" in a])
    # integer-valued in this API: Surface Mesh Method 0 Program Controlled, 1 Uniform, 2 Pave
    method.SurfaceMeshMethod = SURFACE_MESH_METHOD
    log("MultiZone SurfaceMeshMethod = %s (2 = Pave), SourceTargetSelection = %s (automatic)"
        % (method.SurfaceMeshMethod, method.SourceTargetSelection))
    spheres = []
    for s_ in (1, -1):
        yc_ = A_HALF + R_MM
        xc_ = math.sqrt((ROUT + R_MM) ** 2 - yc_ ** 2)
        csl = model.CoordinateSystems.AddCoordinateSystem()
        csl.OriginX = Quantity(xc_ * U, UNIT)
        csl.OriginY = Quantity(s_ * yc_ * U, UNIT)
        csl.OriginZ = Quantity(0.0, UNIT)
        csl.Name = "Fillet centre y %+g (z = 0)" % (s_ * yc_)
        sp = mesh.AddSizing()
        sp.Location = sel([f.Id for f in (fin_ends if SPHERE_ON_FIN_ONLY else planar)
                           if abs(f.Centroid[2]) < 1e-6 * zmax])
        sp.Type = SizingType.SphereOfInfluence
        sp.SphereCenter = csl
        sp.SphereRadius = Quantity((R_MM + SPHERE_EXTRA) * U, UNIT)
        spheres.append(sp)
    bsz = mesh.AddSizing()
    bsz.Location = sel([geo.Id])
    bsz.ElementSize = Quantity("%g [mm]" % BASE_SIZE)
    lines = [e for e in geo.Edges if e.CurveType == GeoCurveTypeEnum.GeoCurveLine]
    arcs = [e for e in geo.Edges if e.CurveType == GeoCurveTypeEnum.GeoCurveCircle]
    groups = {"axial": [e.Id for e in lines if abs(e.Length / U - 100.0) < 0.01],
              "wall": [e.Id for e in lines if abs(e.Length / U - 4.0) < 0.01],
              "thickness": [e.Id for e in lines if abs(e.Length / U - T_FIN) < 0.01],
              "fillet": [e.Id for e in arcs if abs(e.Length / U - arc_len) < 0.02]}
    log("edge groups: %s; circle edge lengths mm %s" % (dict((k, len(v)) for k, v in groups.items()),
                                                         sorted(set(round(e.Length / U, 4) for e in arcs))))
    if len(groups["fillet"]) != 4:
        raise Exception("fillet arc edges: expected 4")
    esz = {}
    for k in groups:
        s = mesh.AddSizing()
        s.Location = sel(groups[k])
        s.Type = SizingType.NumberOfDivisions
        # wall radial divisions soft: a hard 2 keeps the wall block mapped with 2 elements through the wall,
        # which leaves 2 mm x 0.1 mm slivers under the refined fillet (see B_notes.md)
        s.Behavior = SizingBehavior.Soft if ((k == "wall" and WALL_SOFT) or (k == "fillet" and FILLET_SOFT)) \
            else SizingBehavior.Hard
        esz[k] = s
    log("edge sizing behaviour: wall %s, fillet %s" % (esz["wall"].Behavior, esz["fillet"].Behavior))
    esz["axial"].NumberOfDivisions = AXIAL_DIV
    esz["wall"].NumberOfDivisions = WALL_DIV
    esz["thickness"].NumberOfDivisions = THICK_DIV

    # ---- the analyses: load + support per case
    sols = []
    for an, case in zip(analyses, CASES):
        an.Name = "Static %s" % case
        an.EnvironmentTemperature = Quantity("%g [C]" % T_REF)
        tc = an.AddThermalCondition()
        tc.Location = sel([geo.Id])
        tc.Magnitude.Output.DiscreteValues = [Quantity("%g [C]" % T_OP)]
        if case == "fixed":
            bc = an.AddFixedSupport()
            bc.Location = sel([f.Id for f in walls])
            bc.Name = "Fixed - wall end faces z = 0, 100 (fin ends and fillet sections free)"
        else:
            bc = an.AddDisplacement()
            bc.Location = sel([f.Id for f in (walls if case == "relaxed" else wall_z0)])
            bc.CoordinateSystem = cs
            bc.YComponent.Output.DiscreteValues = [Quantity("0 [mm]")]
            bc.ZComponent.Output.DiscreteValues = [Quantity("0 [mm]")]
            bc.Name = ("Wall end faces z = 0, 100" if case == "relaxed" else "Wall end face z = 0 only") + \
                ": tangential + axial fixed, radial free (cylindrical CS)"
        log("analysis '%s': BC '%s', X (radial) %s" % (an.Name, bc.Name,
                                                       "" if case == "fixed" else bc.XComponent.Output.DefinitionType))
        sol = an.Solution
        snip = sol.AddCommandSnippet()
        snip.Input = APDL_POST
        snip.Name = "APDL post: Exp10 values"
        seqv = sol.AddEquivalentStress()
        seqv.Name = "Equivalent stress (averaged)"
        sequ = sol.AddEquivalentStress()
        sequ.Name = "Equivalent stress (unaveraged)"
        sequf = sol.AddEquivalentStress()
        sequf.Location = ns
        sequf.Name = "Equivalent stress on FILLET (unaveraged)"
        for o in (sequ, sequf):
            try:
                o.DisplayOption = ResultAveragingType.Unaveraged
            except Exception as ex:
                log("unaveraged option not set: %s" % ex)
        td = sol.AddTotalDeformation()
        sols.append((case, an, sol, seqv, sequ, sequf, td))

    jpath = OUTDIR + u"\\B_static_results.json"
    allres = json.loads(open(jpath).read()) if os.path.exists(jpath) else {}
    last = {}
    for lev in LEVELS:
        k = LEVEL_K[lev]
        nf = max(1, int(round(arc_len / (R_MM / k))))
        esz["fillet"].NumberOfDivisions = nf
        esz["fillet"].Name = "Fillet arc divisions %d (R/%d)" % (nf, k)
        for sp in spheres:
            sp.ElementSize = Quantity(R_MM / k * U, UNIT)
            sp.Name = "Sphere R+%g mm, size %g mm (R/%d)" % (SPHERE_EXTRA, R_MM / k, k)
        for attempt in (1, 2, 3):
            n_msg = ExtAPI.Application.Messages.Count
            try:
                mesh.ClearGeneratedData()      # each level meshed from scratch
            except Exception as ex:
                log("ClearGeneratedData: %s" % ex)
            mesh.GenerateMesh()
            new_msgs = [m_.DisplayString for m_ in list(ExtAPI.Application.Messages)[n_msg:]
                        if str(m_.Severity) in ("Error", "Warning")]
            state = str(mesh.ObjectState)
            mesh_failed = state != "Solved"    # messages are not repeated, so judge by the mesh state
            log("[%s] mesh object state %s" % (lev, state))
            log("[%s] mesh attempt %d messages: %s -> %s" % (lev, attempt, new_msgs, "FAILED" if mesh_failed else "ok"))
            if not mesh_failed:
                break
        log("[%s] fillet arc %d divisions (%.4f mm), sphere radius %g mm size %g mm, body %g mm, axial %d, "
            "thickness %d, wall %d -> nodes %d, elements %d"
            % (lev, nf, arc_len / nf, R_MM + SPHERE_EXTRA, R_MM / k, BASE_SIZE, AXIAL_DIV, THICK_DIV, WALL_DIV,
               mesh.Nodes, mesh.Elements))
        if DO_IMAGES or MESH_ONLY:
            hide_date()
            mesh.Activate()
            export(u"B_mesh_fillet_end_%s_%s.png" % (RUN, lev), focal=[ROUT + 0.5, 0.0, 0.0], height=7.0,
                   view=ViewOrientationType.Front)
        if MESH_ONLY or mesh_failed:
            continue
        if mesh.Nodes > STUDENT_NODE_LIMIT:
            log("[%s] SKIPPED: above the cyclic student limit" % lev)
            continue
        for case, an, sol, seqv, sequ, sequf, td in sols:
            log("[%s] %s: solving ..." % (lev, case))
            wd = an.WorkingDir
            p = os.path.join(wd, "exp10_static.csv")
            if os.path.exists(p):
                os.remove(p)                   # never read a previous level's values
            an.Solve(True)
            sol.EvaluateAllResults()
            vals = None
            if os.path.exists(p) and str(sol.Status) == "Done":
                nums = [float(x) for x in open(p).read().replace("\n", ",").split(",") if x.strip()]
                vals = dict(zip(KEYS, nums))
            so = os.path.join(wd, "solve.out")
            warn, done = [], False
            if os.path.exists(so):
                txt = open(so).read()
                done = "RUN COMPLETED" in txt or "NORMAL COMPLETION" in txt
                warn = [w.strip() for w in re.findall(r"\*\*\* WARNING \*\*\*.*?\n(.*?)\n", txt)[:10]]
            mech = {}
            for name, obj in (("seqv_avg", seqv), ("seqv_unavg", sequ), ("fillet_unavg", sequf), ("usum", td)):
                try:
                    mech[name] = {"min": obj.Minimum.Value, "max": obj.Maximum.Value, "unit": str(obj.Maximum.Unit)}
                except Exception:
                    mech[name] = None
            log("[%s] %s: status %s, solve.out completed %s, warnings %s" % (lev, case, sol.Status, done, warn))
            log("[%s] %s: APDL %s" % (lev, case, vals))
            log("[%s] %s: Mechanical (base sector) %s" % (lev, case, mech))
            allres.setdefault(TAG, {}).setdefault(case, {})[lev] = {
                "fillet_arc_div": nf, "fillet_element_mm": arc_len / nf, "body_size_mm": BASE_SIZE,
                "axial_div": AXIAL_DIV, "thickness_div": THICK_DIV, "wall_div": WALL_DIV,
                "nodes": int(mesh.Nodes), "elements": int(mesh.Elements), "apdl": vals, "mechanical": mech,
                "solver_warnings": warn, "solver_working_dir": wd}
            f = open(jpath, "w")
            f.write(json.dumps(allres, indent=2, sort_keys=True))
            f.close()
            last[case] = vals

    for msg in ExtAPI.Application.Messages:
        log("message [%s]: %s" % (msg.Severity, msg.DisplayString))

    if DO_IMAGES and last:
        hide_date()
        lev = LEVELS[-1]
        for case, an, sol, seqv, sequ, sequf, td in sols:
            v = last.get(case)
            if not v:
                continue
            if case == "one_end":
                sol.NumberofSectors = NF
                sol.EvaluateAllResults()
                td.Activate()
                export(u"B_%s_%s_deformation.png" % (case, lev))
                sol.NumberofSectors = 1
                sol.EvaluateAllResults()
                seqv.Activate()
                export(u"B_%s_%s_seqv.png" % (case, lev))
            else:
                seqv.Activate()
                export(u"B_%s_%s_seqv_corner.png" % (case, lev),
                       focal=[v["overall_max_x_mm"], v["overall_max_y_mm"], v["overall_max_z_mm"]], height=12.0)
                sequf.Activate()
                export(u"B_%s_%s_fillet_unavg_mid.png" % (case, lev), focal=[ROUT + 0.3, A_HALF + 0.5, 50.0],
                       height=8.0)
    log("DONE")
except Exception:
    log("FAILED\n" + traceback.format_exc())
