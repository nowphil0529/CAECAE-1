# -*- coding: utf-8 -*-
# Ansys Mechanical (2026 R1) script for Experiment 10, laptop A (P1, P2): static thermal stress of ONE
# cyclic sector of H30_t2_N24 WITHOUT fillet. Copied from Experiment_09 mech_static_exp09.py (P8-1).
# Sent from A_wb_static.wbjn via model.SendCommand; the journal prepends
#   OUTDIR, IMGDIR, DUMPDIR, RUNTAG ("P1" or "P2"), CASES (list of case names), DO_IMAGES,
#   SPHERE_R (mm, P2 sphere of influence radius), MESH_METHOD ("multizone" or "tet")
# Conditions are those of Experiment 09 P8-1 (TASK.md 2.1): uniform 74.86 C, stress free at 25 C,
#   wall end faces (z = 0, 100 mm, r <= 40 mm) fixed in all directions, fin end faces free.
# Values:
#   - the Experiment 09 APDL snippet (unchanged) -> exp09_static.csv (same definitions as P8-1)
#   - Experiment 10 additions in the same snippet: full node dump (A_nodes.csv: x, y, z, averaged SEQV,
#     radial and axial displacement), element-nodal (unaveraged) principal stresses (A_presol.txt,
#     PRESOL,S,PRIN) and the three paths A, B, C (PATH/PDEF averaged and NOAV, PAGET -> A_path_*.csv).
#   The new TASK.md 2.2 values are computed from these dumps by A_make_tables.py.
import json
import math
import os
import re
import shutil
import traceback

TAG = "H30_t2_N24"
T_OP = 74.86
T_REF = 25.0
E_MPA, NU, ALPHA = 68900.0, 0.33, 23.6e-6
TUBE = False
NF = 24
HALF_DEG = 180.0 / NF
T_FIN = 2.0
STUDENT_NODE_LIMIT = 128000 // 2
# case -> (global element size mm, axial divisions, fin thickness divisions, wall radial divisions, sphere size mm)
CASE_DEF = {"P1_1.25": (1.25, 40, 2, 2, None),
            "P1_0.625": (0.625, 40, 4, 4, None),
            "P2_0.625": (1.25, 40, 2, 2, 0.625),
            "P2_0.3125": (1.25, 40, 2, 2, 0.3125),
            "P2_0.156": (1.25, 40, 2, 2, 0.15625)}
# P2 (WORK_A 4, method b): MultiZone kept; the sphere of influence refines the swept cross-section, and the
# axial (100 mm) edge divisions get a two-sided bias so that the element length at both fixed end faces is
# about the sphere element size. Sphere radius per case: SPHERE_R may be a list (one per case).
def bias_factor(n_half, half_len, s_min):
    """geometric growth over n_half elements from s_min, total half_len -> largest/smallest ratio"""
    if s_min * n_half >= half_len:
        return 1.0
    lo, hi = 1.0 + 1e-9, 2.0
    for _ in range(200):
        q = 0.5 * (lo + hi)
        tot = s_min * (q ** n_half - 1) / (q - 1)
        if tot > half_len:
            hi = q
        else:
            lo = q
    return q ** (n_half - 1)


# P2 refinement point: fin root edge at the fixed end, x = sqrt(40^2 - 1^2), y = +t/2, z = 100 mm
SPHERE_CENTER = (math.sqrt(40.0 ** 2 - 1.0 ** 2), T_FIN / 2.0, 100.0)

LOG = []


def log(msg):
    LOG.append(msg)
    f = open(OUTDIR + u"\\A_mech_log_%s.txt" % RUNTAG, "w")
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


# ---- Experiment 09 P8 snippet, unchanged (values for the WORK_A 3 check table)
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

# ---- Experiment 10 A additions (appended to the same snippet)
APDL_A = """
! Exp10 A: node dump (global x, y, z; averaged SEQV; radial and axial displacement in RSYS 1)
ALLSEL,ALL
CSYS,0
RSYS,1
*GET,A8NMX,NODE,0,NUM,MAXD
*DEL,A8ND,,NOPR
*DIM,A8ND,ARRAY,A8NMX,8
*VFILL,A8ND(1,1),RAMP,1,1
*VGET,A8ND(1,2),NODE,1,LOC,X
*VGET,A8ND(1,3),NODE,1,LOC,Y
*VGET,A8ND(1,4),NODE,1,LOC,Z
*VGET,A8ND(1,5),NODE,1,S,EQV
*VGET,A8ND(1,6),NODE,1,U,X
*VGET,A8ND(1,7),NODE,1,U,Z
*VGET,A8ND(1,8),NODE,1,NSEL
*CFOPEN,A_nodes,csv
*VWRITE,A8ND(1,1),A8ND(1,2),A8ND(1,3),A8ND(1,4),A8ND(1,5),A8ND(1,6),A8ND(1,7),A8ND(1,8)
(F10.0,',',E16.8,',',E16.8,',',E16.8,',',E16.8,',',E16.8,',',E16.8,',',F5.0)
*CFCLOS
! Exp10 A: element-nodal (unaveraged) stresses of every element
RSYS,0
ALLSEL,ALL
/PAGE,99999999,256,99999999,256
/OUTPUT,A_presol,txt
PRESOL,S,PRIN
/OUTPUT
! Exp10 A: paths (global CS); PDEF averaged (AVG) and unaveraged (NOAV)
CSYS,0
RSYS,0
PATH,A8PA,2,30,136
PPATH,1,,36,0,50
PPATH,2,,70,0,50
PDEF,A8EQ,S,EQV,AVG
PDEF,A8EN,S,EQV,NOAV
*DEL,A8TA,,NOPR
PAGET,A8TA,TABLE
*CFOPEN,A_path_A,csv
*VWRITE,A8TA(1,1),A8TA(1,2),A8TA(1,3),A8TA(1,4),A8TA(1,5),A8TA(1,6)
(E16.8,',',E16.8,',',E16.8,',',E16.8,',',E16.8,',',E16.8)
*CFCLOS
PATH,A8PB,2,30,200
PPATH,1,,%(xr)g,%(yr)g,50
PPATH,2,,%(xr)g,%(yr)g,100
PDEF,A8EQ,S,EQV,AVG
PDEF,A8EN,S,EQV,NOAV
*DEL,A8TA,,NOPR
PAGET,A8TA,TABLE
*CFOPEN,A_path_B,csv
*VWRITE,A8TA(1,1),A8TA(1,2),A8TA(1,3),A8TA(1,4),A8TA(1,5),A8TA(1,6)
(E16.8,',',E16.8,',',E16.8,',',E16.8,',',E16.8,',',E16.8)
*CFCLOS
PATH,A8PC,2,30,200
PPATH,1,,%(xc)g,%(yc)g,50
PPATH,2,,%(xc)g,%(yc)g,100
PDEF,A8EQ,S,EQV,AVG
PDEF,A8EN,S,EQV,NOAV
*DEL,A8TA,,NOPR
PAGET,A8TA,TABLE
*CFOPEN,A_path_C,csv
*VWRITE,A8TA(1,1),A8TA(1,2),A8TA(1,3),A8TA(1,4),A8TA(1,5),A8TA(1,6)
(E16.8,',',E16.8,',',E16.8,',',E16.8,',',E16.8,',',E16.8)
*CFCLOS
ALLSEL,ALL
""" % {"xr": math.sqrt(40.0 ** 2 - 1.0 ** 2), "yr": T_FIN / 2.0,
       "xc": 38.0 * math.cos(math.radians(HALF_DEG)), "yc": 38.0 * math.sin(math.radians(HALF_DEG))}
DUMP_FILES = ["exp09_static.csv", "A_nodes.csv", "A_presol.txt", "A_path_A.csv", "A_path_B.csv", "A_path_C.csv"]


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


def element_type_counts():
    try:
        md = ExtAPI.DataModel.MeshDataByName(ExtAPI.DataModel.MeshDataNames[0])
        cnt = {}
        for eid in md.ElementIds:
            k = str(md.ElementById(eid).Type)
            cnt[k] = cnt.get(k, 0) + 1
        return cnt
    except Exception as ex:
        return {"error": str(ex)}


def export_zoom(obj, name, center, height_mm, u, st):
    obj.Activate()
    ExtAPI.Graphics.Camera.SetSpecificViewOrientation(ViewOrientationType.Iso)
    ExtAPI.Graphics.Camera.SetFit()
    if center is not None:
        ExtAPI.Graphics.Camera.FocalPoint = Point([center[0] * u, center[1] * u, center[2] * u],
                                                  "mm" if u == 1.0 else "m")
        ExtAPI.Graphics.Camera.SceneHeight = Quantity(height_mm * u, "mm" if u == 1.0 else "m")
    ExtAPI.Graphics.ExportImage(IMGDIR + u"\\" + name, GraphicsImageExportFormat.PNG, st)
    log("image %s" % name)


try:
    log("run %s, cases %s, images %s, sphere radius %s mm, mesh method %s"
        % (RUNTAG, CASES, DO_IMAGES, SPHERE_R, MESH_METHOD))
    model = ExtAPI.DataModel.Project.Model
    static = model.Analyses[0]
    # The APDL snippet uses mm and MPa (as in Experiment 09). On this laptop Mechanical defaulted to SI (m, Pa),
    # so the solver unit system is set explicitly to N-mm (units only; no condition changes).
    try:
        ExtAPI.Application.ActiveUnitSystem = MechanicalUnitSystem.StandardNMM
    except Exception as ex:
        log("could not set the active unit system: %s" % ex)
    static.AnalysisSettings.SolverUnits = SolverUnitsControlType.Manual
    static.AnalysisSettings.SolverUnitSystem = WBUnitSystemType.ConsistentNMM
    log("units: active %s, solver %s / %s" % (ExtAPI.Application.ActiveUnitSystem,
                                              static.AnalysisSettings.SolverUnits,
                                              static.AnalysisSettings.SolverUnitSystem))
    body = model.Geometry.GetChildren(DataModelObjectCategory.Body, True)[0]
    body.Material = "Al6061_T6"
    geo = body.GetGeoBody()
    log("body: faces %d, edges %d, CAD volume %s" % (geo.Faces.Count, geo.Edges.Count, body.Volume))

    zmax = max(f.Centroid[2] for f in geo.Faces)
    u = zmax / 100.0
    log("length unit factor %g (1 = mm)" % u)
    planar = [f for f in geo.Faces if f.SurfaceType == GeoSurfaceTypeEnum.GeoSurfacePlane]
    walls, fin_ends = [], []
    for z in (0.0, zmax):
        for f in [f for f in planar if abs(f.Centroid[2] - z) < 1e-6 * zmax]:
            r = math.hypot(f.Centroid[0], f.Centroid[1]) / u
            log("  end face z=%g: id %d, centroid r %.2f mm, area %.4g" % (z, f.Id, r, f.Area / u ** 2))
            (walls if r < 40.0 else fin_ends).append(f)
    log("wall end faces %s, fin end faces %s" % ([f.Id for f in walls], [f.Id for f in fin_ends]))
    if len(walls) != 2 or len(fin_ends) != 2:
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
    if MESH_METHOD == "tet":
        method.Method = MethodType.AllTriAllTet
        method.Algorithm = MeshMethodAlgorithm.PatchConforming
    else:
        method.Method = MethodType.MultiZone
    log("mesh method: %s" % method.Method)
    bsz = mesh.AddSizing()
    bsz.Location = sel([geo.Id])
    lines = [e for e in geo.Edges if e.CurveType == GeoCurveTypeEnum.GeoCurveLine]
    groups = {"axial": [e.Id for e in lines if abs(e.Length / u - 100.0) < 0.01],
              "wall": [e.Id for e in lines if abs(e.Length / u - 4.0) < 0.01],
              "thickness": [e.Id for e in lines if abs(e.Length / u - T_FIN) < 0.01]}
    log("edge groups: %s" % dict((k, len(v)) for k, v in groups.items()))
    esz = {}
    if MESH_METHOD != "tet":
        for k in groups:
            s = mesh.AddSizing()
            s.Location = sel(groups[k])
            s.Type = SizingType.NumberOfDivisions
            s.Behavior = SizingBehavior.Hard
            esz[k] = s

    # sphere of influence for P2 (centre = coordinate system at the corner point)
    radii = SPHERE_R if isinstance(SPHERE_R, list) else [SPHERE_R] * len(CASES)
    log("BiasType members: %s" % [b for b in dir(BiasType) if not b.startswith("_")])
    sph = None
    if any(CASE_DEF[c][4] for c in CASES):
        ccs = model.CoordinateSystems.AddCoordinateSystem()
        ccs.Name = "P2 sphere centre (fin root, z = 100)"
        ccs.OriginDefineBy = CoordinateSystemAlignmentType.Fixed
        ccs.OriginX = Quantity(SPHERE_CENTER[0] * u, "mm" if u == 1.0 else "m")
        ccs.OriginY = Quantity(SPHERE_CENTER[1] * u, "mm" if u == 1.0 else "m")
        ccs.OriginZ = Quantity(SPHERE_CENTER[2] * u, "mm" if u == 1.0 else "m")
        log("sphere centre CS origin: %s, %s, %s" % (ccs.OriginX, ccs.OriginY, ccs.OriginZ))
        sph = mesh.AddSizing()
        sph.Location = sel([geo.Id])
        sph.Type = SizingType.SphereOfInfluence
        sph.SphereCenter = ccs
        sph.SphereRadius = Quantity("%g [mm]" % radii[0])

    # ---- load and supports (Experiment 09 P8-1)
    static.EnvironmentTemperature = Quantity("%g [C]" % T_REF)
    tc = static.AddThermalCondition()
    tc.Location = sel([geo.Id])
    tc.Magnitude.Output.DiscreteValues = [Quantity("%g [C]" % T_OP)]
    tc.Name = "Thermal condition %g C (reference %g C)" % (T_OP, T_REF)
    bc = static.AddFixedSupport()
    bc.Location = sel([f.Id for f in walls])
    bc.Name = "Fixed - wall end faces (fin ends free)"
    log("environment (reference) temperature %s, thermal condition %g C, BC '%s'"
        % (static.EnvironmentTemperature, T_OP, bc.Name))

    sol = static.Solution
    snip = sol.AddCommandSnippet()
    snip.Input = APDL_POST + APDL_A
    snip.Name = "APDL post: Exp09 P8 values + Exp10 A dumps and paths"
    seqv = sol.AddEquivalentStress()
    seqv.Name = "Equivalent stress (averaged)"
    sequn = sol.AddEquivalentStress()
    sequn.DisplayOption = ResultAveragingType.Unaveraged
    sequn.Name = "Equivalent stress (unaveraged)"
    serr = sol.AddStructuralError()
    serr.Name = "Structural error"
    td = sol.AddTotalDeformation()

    jpath = OUTDIR + u"\\A_static_results.json"
    allres = json.loads(open(jpath).read()) if os.path.exists(jpath) else {}
    last, lastcase = None, None
    for ic, case in enumerate(CASES):
        size, nz, nt, nw, ssz = CASE_DEF[case]
        rad = radii[ic] if ic < len(radii) else radii[-1]
        bsz.ElementSize = Quantity("%g [mm]" % size)
        bsz.Name = "Body sizing %g mm" % size
        for k, n in (("axial", nz), ("thickness", nt), ("wall", nw)):
            if k in esz:
                esz[k].NumberOfDivisions = n
                esz[k].Name = "Edge divisions - %s (%d)" % (k, n)
        if sph is not None:
            if ssz:
                sph.Suppressed = False
                sph.ElementSize = Quantity("%g [mm]" % ssz)
                sph.SphereRadius = Quantity("%g [mm]" % rad)
                sph.Name = "Sphere of influence r %g mm, %g mm" % (rad, ssz)
            else:
                sph.Suppressed = True
        if "axial" in esz:
            ax = esz["axial"]
            if ssz and AXIAL_BIAS == "probe":
                # find which BiasType refines both ends: mesh with each member and log the end spacing
                bf = bias_factor(nz // 2, 50.0, ssz)
                ax.BiasFactor = bf
                for bname in [b for b in dir(BiasType) if not b.startswith("_") and b != "NoBias"]:
                    try:
                        ax.BiasType = getattr(BiasType, bname)
                        ax.BiasFactor = bf
                        mesh.GenerateMesh()
                        md = ExtAPI.DataModel.MeshDataByName(ExtAPI.DataModel.MeshDataNames[0])
                        zs = sorted(set([round(md.NodeById(i).Z / u, 4) for i in md.NodeIds]))
                        log("[probe %s] %s factor %.4g -> nodes %d, z planes %d, first %s, mid %s, last %s"
                            % (case, bname, bf, mesh.Nodes, len(zs), zs[:3], zs[len(zs) // 2 - 1:len(zs) // 2 + 2],
                               zs[-3:]))
                    except Exception as ex:
                        log("[probe %s] %s failed: %s" % (case, bname, ex))
                ax.BiasType = BiasType.NoBias
            elif ssz and AXIAL_BIAS:
                bf = bias_factor(nz // 2, 50.0, ssz)
                ax.BiasType = getattr(BiasType, AXIAL_BIAS)
                ax.BiasFactor = bf
                ax.Name = "Edge divisions - axial (%d), bias %s factor %.3g" % (nz, AXIAL_BIAS, bf)
            else:
                ax.BiasType = BiasType.NoBias
        mesh.GenerateMesh()
        etypes = element_type_counts()
        log("[%s] size %g mm, axial %d, thickness %d, wall %d, sphere %s -> nodes %d, elements %d, types %s"
            % (case, size, nz, nt, nw, ssz, mesh.Nodes, mesh.Elements, etypes))
        try:
            md = ExtAPI.DataModel.MeshDataByName(ExtAPI.DataModel.MeshDataNames[0])
            zs = sorted(set([round(md.NodeById(i).Z / u, 4) for i in md.NodeIds]))
            log("[%s] axial node planes %d: first %s ... last %s" % (case, len(zs), zs[:4], zs[-4:]))
        except Exception as ex:
            log("[%s] axial spacing check failed: %s" % (case, ex))
        if MESH_ONLY:
            log("[%s] mesh only (no solve)" % case)
            continue
        if mesh.Nodes > STUDENT_NODE_LIMIT:
            log("[%s] SKIPPED: above the cyclic student limit %d" % (case, STUDENT_NODE_LIMIT))
            continue
        log("[%s] solving ..." % case)
        static.Solve(True)
        sol.EvaluateAllResults()
        log("[%s] solve status: %s" % (case, sol.Status))
        wd = static.WorkingDir
        vals = None
        p = os.path.join(wd, "exp09_static.csv")
        if os.path.exists(p):
            line = open(p).read().strip().splitlines()[-1]
            vals = dict(zip(KEYS, [float(x) for x in line.split(",")]))
        log("[%s] Exp09 APDL values: %s" % (case, vals))
        ddir = os.path.join(DUMPDIR, case)
        if not os.path.isdir(ddir):
            os.makedirs(ddir)
        copied = []
        for fn in DUMP_FILES:
            src = os.path.join(wd, fn)
            if os.path.exists(src):
                shutil.copy(src, os.path.join(ddir, fn))
                copied.append("%s (%d bytes)" % (fn, os.path.getsize(src)))
        log("[%s] dumps copied to %s: %s" % (case, ddir, copied))
        so = os.path.join(wd, "solve.out")
        warn = []
        if os.path.exists(so):
            txt = open(so).read()
            warn = [w.strip() for w in re.findall(r"\*\*\* WARNING \*\*\*.*?\n(.*?)\n", txt)[:10]]
            log("[%s] solve.out RUN COMPLETED: %s; warnings %s" % (case, "RUN COMPLETED" in txt, warn))
        mech = {}
        for name, obj in (("seqv", seqv), ("seqv_unavg", sequn), ("structural_error", serr), ("usum", td)):
            try:
                mech[name] = {"min": obj.Minimum.Value, "max": obj.Maximum.Value, "unit": str(obj.Maximum.Unit)}
            except Exception:
                mech[name] = None
        log("[%s] Mechanical result objects (base sector): %s" % (case, mech))
        allres[case] = {"element_size_mm": size, "sphere_element_size_mm": ssz,
                        "sphere_radius_mm": rad if ssz else None,
                        "axial_bias": (AXIAL_BIAS + " %.4g" % bias_factor(nz // 2, 50.0, ssz)) if (ssz and AXIAL_BIAS) else None, "mesh_method": str(method.Method),
                        "axial_div": nz, "thickness_div": nt, "wall_radial_div": nw,
                        "nodes": int(mesh.Nodes), "elements": int(mesh.Elements), "element_types": etypes,
                        "apdl_exp09": vals, "mechanical": mech, "solver_warnings": warn,
                        "dump_dir": ddir}
        f = open(jpath, "w")
        f.write(json.dumps(allres, indent=2, sort_keys=True))
        f.close()
        last, lastcase = vals, case

    for msg in ExtAPI.Application.Messages:
        log("message [%s]: %s" % (msg.Severity, msg.DisplayString))

    if DO_IMAGES and last:
        hide_date()
        st = img_settings()
        sol.NumberofSectors = 1
        sol.EvaluateAllResults()
        pmax = (last["seqv_max_x_mm"], last["seqv_max_y_mm"], last["seqv_max_z_mm"])
        jobs = [(seqv, u"A_%s_seqv_iso.png" % lastcase, None, None),
                (seqv, u"A_%s_seqv_corner_zoom.png" % lastcase, pmax, 12.0),
                (sequn, u"A_%s_seqv_unavg_corner_zoom.png" % lastcase, pmax, 12.0),
                (serr, u"A_%s_structural_error_iso.png" % lastcase, None, None),
                (serr, u"A_%s_structural_error_corner_zoom.png" % lastcase, pmax, 12.0)]
        if sph is not None:
            jobs.append((mesh, u"A_%s_mesh_corner_zoom.png" % lastcase, SPHERE_CENTER, 2.0 * radii[-1] + 2.0))
        for obj, name, ctr, hgt in jobs:
            try:
                export_zoom(obj, name, ctr, hgt, u, st)
            except Exception:
                log("image %s FAILED\n%s" % (name, traceback.format_exc()))
        sol.NumberofSectors = NF
    log("DONE")
except Exception:
    log("FAILED\n" + traceback.format_exc())
