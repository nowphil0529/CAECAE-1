# -*- coding: utf-8 -*-
# Ansys Mechanical (2026 R1) script for Experiment 09 P8: static thermal stress of ONE cyclic sector.
# Sent from wb_static_exp09.wbjn via model.SendCommand; the journal prepends
#   OUTDIR, IMGDIR, TAG ("H30_t2_N24" or "tube_N24"), LEVELS (e.g. ["coarse", "fine", "base"]), DO_IMAGES
# P8-1 (finned sector, MAPDL Experiment 07 case A): uniform 74.86 C, stress free at 25 C, wall end faces
#   (z = 0, 100 mm) fixed in all directions, fin end faces free.
# P8-2 (tube_N24, Experiment 07 case C): same load; both end faces: axial and tangential fixed, radial free
#   (Displacement in the cylindrical CS). Analytic: sz = -E alpha dT = -81.074 MPa, others 0,
#   bore radial displacement (1 + nu) alpha dT r = 56.340 um.
# Values are read by an APDL post command snippet (solver units mm, MPa) and cross-checked with
# Mechanical result objects (which show the base sector only).
import json
import math
import os
import re
import traceback

T_OP = 74.86
T_REF = 25.0
E_MPA, NU, ALPHA = 68900.0, 0.33, 23.6e-6
TUBE = TAG.startswith("tube")
_m = re.search(r"N([0-9]+)", TAG)
NF = int(_m.group(1))
HALF_DEG = 180.0 / NF
_t = re.search(r"_t([0-9.]+)_", TAG)
T_FIN = float(_t.group(1)) if _t else 0.0
STUDENT_NODE_LIMIT = 128000 // 2
LEVEL_DEF = {"coarse": (2.5, 20, 2, 2), "base": (1.25, 40, 2, 2), "fine": (0.625, 40, 4, 4)}

LOG = []


def log(msg):
    LOG.append(msg)
    f = open(OUTDIR + u"\\mech_log_p8_%s.txt" % TAG, "w")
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
! Exp09 P8: thermal-stress values of the cyclic sector (solver units mm, MPa)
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
! wall (r <= 40 mm) at mid-length
NSEL,S,LOC,Z,50-E8TL,50+E8TL
NSEL,R,LOC,X,0,40+E8TL
NSORT,S,EQV,0,1
*GET,E8WM,SORT,0,MAX
NUSORT
! fin (r > 40 mm) at mid-length; also r >= 41 mm (Experiment 07 definition)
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
! end corner: z = 0 or 100, r = 40 mm, within the fin width (|y| <= t/2)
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
! displacements: radial at the bore (r = 36) mid-length, axial at z = 100 (fin end face)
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
! stresses in cylindrical result axes over all nodes: sz signed min, |sz| / |sr| / |sh| max
ALLSEL,ALL
NSORT,S,Z,0,0
*GET,E8SZN,SORT,0,MIN
NUSORT
NSORT,S,Z,0,1
*GET,E8SZA,SORT,0,MAX
NUSORT
NSORT,S,X,0,1
*GET,E8SXA,SORT,0,MAX
NUSORT
NSORT,S,Y,0,1
*GET,E8SYA,SORT,0,MAX
NUSORT
RSYS,0
CSYS,0
ALLSEL,ALL
*CFOPEN,exp09_static,csv
*VWRITE,E8NN,E8SMX,E8XS,E8YS,E8ZS,E8WM,E8FM,E8FM1,E8CM,E8UR,E8UZ,E8SZN,E8SZA,E8SXA,E8SYA
(F10.0,',',E16.8,',',E16.8,',',E16.8,',',E16.8,',',E16.8,',',E16.8,',',E16.8,',',E16.8,',',E16.8,',',E16.8,',',E16.8,',',E16.8,',',E16.8,',',E16.8)
*CFCLOS
""" % {"th": T_FIN / 2.0}
KEYS = ["solver_nodes", "seqv_max_MPa", "seqv_max_x_mm", "seqv_max_y_mm", "seqv_max_z_mm",
        "seqv_wall_mid_max_MPa", "seqv_fin_mid_max_MPa", "seqv_fin_mid_r41_max_MPa", "seqv_corner_max_MPa",
        "ur_bore_mid_mm", "uz_end_max_mm", "sz_min_MPa", "sz_absmax_MPa", "sr_absmax_MPa", "sh_absmax_MPa"]


def hide_date():
    # (optional) date / time line on exported pictures: switch it off if the API offers it
    found = []
    for holder_name in ("ViewOptions", "GlobalLegendSettings"):
        holder = getattr(ExtAPI.Graphics, holder_name, None)
        if holder is None:
            continue
        for a in dir(holder):
            if "Date" in a or "Time" in a:
                found.append("%s.%s" % (holder_name, a))
                try:
                    setattr(holder, a, False)
                    log("set Graphics.%s.%s = False" % (holder_name, a))
                except Exception as ex:
                    log("could not set Graphics.%s.%s: %s" % (holder_name, a, ex))
    log("date/time display properties found: %s" % found)


try:
    log("tag %s, levels %s, images %s, tube %s" % (TAG, LEVELS, DO_IMAGES, TUBE))
    model = ExtAPI.DataModel.Project.Model
    static = model.Analyses[0]
    body = model.Geometry.GetChildren(DataModelObjectCategory.Body, True)[0]
    body.Material = "Al6061_T6"
    geo = body.GetGeoBody()
    log("body: faces %d, edges %d, CAD volume %s" % (geo.Faces.Count, geo.Edges.Count, body.Volume))

    zmax = max(f.Centroid[2] for f in geo.Faces)
    u = zmax / 100.0
    planar = [f for f in geo.Faces if f.SurfaceType == GeoSurfaceTypeEnum.GeoSurfacePlane]
    walls, fin_ends = [], []
    for z in (0.0, zmax):
        for f in [f for f in planar if abs(f.Centroid[2] - z) < 1e-6 * zmax]:
            r = math.hypot(f.Centroid[0], f.Centroid[1]) / u
            log("  end face z=%g: id %d, centroid r %.2f mm, area %.4g" % (z, f.Id, r, f.Area))
            (walls if r < 40.0 else fin_ends).append(f)
    log("wall end faces %s, fin end faces %s" % ([f.Id for f in walls], [f.Id for f in fin_ends]))
    if len(walls) != 2 or len(fin_ends) != (0 if TUBE else 2):
        raise Exception("end-face split not as expected")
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
    cyc.Name = "Cyclic Region (low -%g deg, high +%g deg)" % (HALF_DEG, HALF_DEG)

    mesh = model.Mesh
    mesh.ElementOrder = ElementOrder.Quadratic
    method = mesh.AddAutomaticMethod()
    method.Location = sel([geo.Id])
    method.Method = MethodType.MultiZone
    bsz = mesh.AddSizing()
    bsz.Location = sel([geo.Id])
    lines = [e for e in geo.Edges if e.CurveType == GeoCurveTypeEnum.GeoCurveLine]
    groups = {"axial": [e.Id for e in lines if abs(e.Length / u - 100.0) < 0.01],
              "wall": [e.Id for e in lines if abs(e.Length / u - 4.0) < 0.01]}
    if not TUBE:
        groups["thickness"] = [e.Id for e in lines if abs(e.Length / u - T_FIN) < 0.01]
    log("edge groups: %s" % dict((k, len(v)) for k, v in groups.items()))
    esz = {}
    for k in groups:
        s = mesh.AddSizing()
        s.Location = sel(groups[k])
        s.Type = SizingType.NumberOfDivisions
        s.Behavior = SizingBehavior.Hard
        esz[k] = s

    # ---- load and supports
    static.EnvironmentTemperature = Quantity("%g [C]" % T_REF)
    tc = static.AddThermalCondition()
    tc.Location = sel([geo.Id])
    tc.Magnitude.Output.DiscreteValues = [Quantity("%g [C]" % T_OP)]
    tc.Name = "Thermal condition %g C (reference %g C)" % (T_OP, T_REF)
    if TUBE:
        bc = static.AddDisplacement()
        bc.Location = sel([f.Id for f in walls])
        bc.CoordinateSystem = cs
        bc.YComponent.Output.DiscreteValues = [Quantity("0 [mm]")]
        bc.ZComponent.Output.DiscreteValues = [Quantity("0 [mm]")]
        bc.Name = "End faces: tangential + axial fixed, radial free (cylindrical CS)"
        log("displacement BC: X (radial) %s, Y %s, Z %s" % (bc.XComponent.Output.DefinitionType,
                                                           bc.YComponent.Output.DiscreteValues,
                                                           bc.ZComponent.Output.DiscreteValues))
    else:
        bc = static.AddFixedSupport()
        bc.Location = sel([f.Id for f in walls])
        bc.Name = "Fixed - wall end faces (fin ends free)"
    log("environment (reference) temperature %s, thermal condition %g C, BC '%s'"
        % (static.EnvironmentTemperature, T_OP, bc.Name))

    sol = static.Solution
    snip = sol.AddCommandSnippet()
    snip.Input = APDL_POST
    snip.Name = "APDL post: P8 values"
    seqv = sol.AddEquivalentStress()
    seqv.Name = "Equivalent stress"
    szr = sol.AddNormalStress()
    szr.NormalOrientation = NormalOrientationType.ZAxis
    szr.Name = "Axial stress (Z)"
    srr = sol.AddNormalStress()
    srr.NormalOrientation = NormalOrientationType.XAxis
    srr.CoordinateSystem = cs
    srr.Name = "Radial stress (cylindrical X)"
    shr = sol.AddNormalStress()
    shr.NormalOrientation = NormalOrientationType.YAxis
    shr.CoordinateSystem = cs
    shr.Name = "Hoop stress (cylindrical Y)"
    urr = sol.AddDirectionalDeformation()
    urr.NormalOrientation = NormalOrientationType.XAxis
    urr.CoordinateSystem = cs
    urr.Name = "Radial deformation (cylindrical X)"
    td = sol.AddTotalDeformation()

    jpath = OUTDIR + u"\\static_results.json"
    allres = json.loads(open(jpath).read()) if os.path.exists(jpath) else {}
    allres[TAG] = {"levels": {}}
    last = None
    for lev in LEVELS:
        size, nz, nt, nw = LEVEL_DEF[lev]
        bsz.ElementSize = Quantity("%g [mm]" % size)
        bsz.Name = "Body sizing %g mm" % size
        for k, n in (("axial", nz), ("thickness", nt), ("wall", nw)):
            if k in esz:
                esz[k].NumberOfDivisions = n
                esz[k].Name = "Edge divisions - %s (%d)" % (k, n)
        mesh.GenerateMesh()
        log("[%s] size %g mm, axial %d, thickness %d, wall %d -> nodes %d, elements %d"
            % (lev, size, nz, nt, nw, mesh.Nodes, mesh.Elements))
        if mesh.Nodes > STUDENT_NODE_LIMIT:
            log("[%s] SKIPPED: above the cyclic student limit" % lev)
            continue
        log("[%s] solving ..." % lev)
        static.Solve(True)
        sol.EvaluateAllResults()
        log("[%s] solve status: %s" % (lev, sol.Status))
        wd = static.WorkingDir
        vals = None
        p = os.path.join(wd, "exp09_static.csv")
        if os.path.exists(p):
            line = open(p).read().strip().splitlines()[-1]
            vals = dict(zip(KEYS, [float(x) for x in line.split(",")]))
        log("[%s] APDL values: %s" % (lev, vals))
        so = os.path.join(wd, "solve.out")
        warn = []
        if os.path.exists(so):
            txt = open(so).read()
            warn = [w.strip() for w in re.findall(r"\*\*\* WARNING \*\*\*.*?\n(.*?)\n", txt)[:10]]
            log("[%s] solve.out RUN COMPLETED: %s; warnings %s" % (lev, "RUN COMPLETED" in txt, warn))
        mech = {}
        for name, obj in (("seqv", seqv), ("sz", szr), ("sr", srr), ("sh", shr), ("ur", urr), ("usum", td)):
            try:
                mech[name] = {"min": obj.Minimum.Value, "max": obj.Maximum.Value, "unit": str(obj.Maximum.Unit)}
            except Exception:
                mech[name] = None
        log("[%s] Mechanical result objects (base sector): %s" % (lev, mech))
        allres[TAG]["levels"][lev] = {"element_size_mm": size, "axial_div": nz, "thickness_div": nt,
                                      "wall_radial_div": nw, "nodes": int(mesh.Nodes),
                                      "elements": int(mesh.Elements), "apdl": vals, "mechanical": mech,
                                      "solver_warnings": warn, "solver_working_dir": wd}
        f = open(jpath, "w")
        f.write(json.dumps(allres, indent=2))
        f.close()
        last = vals

    for msg in ExtAPI.Application.Messages:
        log("message [%s]: %s" % (msg.Severity, msg.DisplayString))

    if DO_IMAGES and last:
        hide_date()
        st = img_settings()
        try:
            if TUBE:
                szr.Activate()
                name = u"wb_static_tube_sz.png"
            else:
                sol.NumberofSectors = NF
                sol.EvaluateAllResults()
                seqv.Activate()
                name = u"wb_static_sector_seqv.png"
            ExtAPI.Graphics.Camera.SetSpecificViewOrientation(ViewOrientationType.Iso)
            ExtAPI.Graphics.Camera.SetFit()
            ExtAPI.Graphics.ExportImage(IMGDIR + u"\\" + name, GraphicsImageExportFormat.PNG, st)
            log("image %s" % name)
        except Exception:
            log("image FAILED\n%s" % traceback.format_exc())
        if not TUBE:
            try:
                sol.NumberofSectors = 1
                sol.EvaluateAllResults()
                seqv.Activate()
                ExtAPI.Graphics.Camera.SetSpecificViewOrientation(ViewOrientationType.Iso)
                ExtAPI.Graphics.Camera.SetFit()
                ExtAPI.Graphics.Camera.FocalPoint = Point([last["seqv_max_x_mm"] * u, last["seqv_max_y_mm"] * u,
                                                           last["seqv_max_z_mm"] * u], "mm" if u == 1.0 else "m")
                ExtAPI.Graphics.Camera.SceneHeight = Quantity(12.0 * u, "mm" if u == 1.0 else "m")
                ExtAPI.Graphics.ExportImage(IMGDIR + u"\\wb_static_corner_zoom.png", GraphicsImageExportFormat.PNG, st)
                log("image wb_static_corner_zoom.png (focal point = max von Mises node %.2f, %.2f, %.2f mm)"
                    % (last["seqv_max_x_mm"], last["seqv_max_y_mm"], last["seqv_max_z_mm"]))
                sol.NumberofSectors = NF
            except Exception:
                log("corner image FAILED\n%s" % traceback.format_exc())
    log("DONE")
except Exception:
    log("FAILED\n" + traceback.format_exc())
