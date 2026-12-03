# Python Script, API Version = V261
# -*- coding: utf-8 -*-
# Experiment 10, laptop B: the Experiment 09 cyclic sector (H30 t2 N24, 15 deg) with a fin-root fillet of
# radius R on both sides of the fin. Copied from Experiment_09_Workbench_Cyclic/scripts/sc_sector_geometry.py;
# changes: (1) fillet, (2) end-face imprint arc widened to the wall/fillet tangent points.
#
# Fillet (built from primitives, the cross-section is constant along z):
#   fin side face y = a (a = t/2), wall outer circle r = ROUT. Fillet circle: radius R, centre
#   (xc, yc) = (sqrt((ROUT + R)^2 - (a + R)^2), a + R)  (tangent to y = a and externally tangent to r = ROUT).
#   Wall tangent point T: on the line origin -> centre, y_T = ROUT (a + R) / (ROUT + R).
#   Fillet material = box [x0, xc] x [a, y_T] minus the fillet cylinder; the part of the box inside the wall
#   merges with the wall. Mirrored for y < 0.
# Imprint arc on both end faces (r = ROUT): +-d with d = asin((a + R) / (ROUT + R)), i.e. it ends exactly at
#   the tangent points (Experiment 09: d = asin(a / ROUT), which with a fillet would end inside the face).
#
# Parameters: logs\B_sc_params.txt  "H,t,N,R" (mm), written by B_wb_geometry.wbjn.
import math
import traceback
import System
from System.Collections.Generic import List

ROOT = System.Environment.GetEnvironmentVariable("FIN_CAE_ROOT") or u"C:\\cfdwork\\fin-housing-cae"
BASE = ROOT + u"\\Experiment_10_Stress_Concentration"
PARAMS = BASE + u"\\logs\\B_sc_params.txt"
vals = [float(v) for v in System.IO.File.ReadAllText(PARAMS).strip().split(",")]
H_MM, T_MM, NF, R_MM = vals[0], vals[1], int(vals[2]), vals[3]
TAG = u"H%g_t%g_N%d_R%g" % (H_MM, T_MM, NF, R_MM)
OUT = BASE + u"\\geometry\\sector_" + TAG + u".scdoc"
LOG = BASE + u"\\logs\\B_sc_geometry_log.txt"

RIN, ROUT, L = 0.036, 0.040, 0.100
HF, TF, RF = H_MM / 1000.0, T_MM / 1000.0, R_MM / 1000.0
HALF = math.pi / NF
DENS = 2700.0


def log(msg):
    System.IO.File.AppendAllText(LOG, msg + u"\r\n", System.Text.Encoding.UTF8)


def build():
    ClearAll()
    plane = Plane.PlaneXY
    # tube sector (Experiment 09)
    body = Body.ExtrudeProfile(CircleProfile(plane, ROUT, PointUV.Create(0, 0), 0), L)
    body.Subtract(List[Body]([Body.ExtrudeProfile(CircleProfile(plane, RIN, PointUV.Create(0, 0), 0), L)]))
    R = 0.2
    pts = List[Point]([Point.Create(0, 0, 0),
                       Point.Create(R * math.cos(-HALF), R * math.sin(-HALF), 0),
                       Point.Create(R * math.cos(HALF), R * math.sin(HALF), 0)])
    body.Intersect(List[Body]([Body.ExtrudeProfile(PolygonProfile(plane, pts), L)]))
    # fin on theta = 0 (Experiment 09)
    r0 = (RIN + ROUT) / 2
    w = ROUT + HF - r0
    body.Unite(List[Body]([Body.ExtrudeProfile(RectangleProfile(plane, w, TF, PointUV.Create(r0 + w / 2, 0), 0), L)]))
    v_nofillet = body.Volume
    log(u"sector + fin (Experiment 09 shape): faces %d, volume %.6e m3" % (body.Faces.Count, v_nofillet))

    # fin-root fillets
    a = TF / 2
    yc = a + RF
    xc = math.sqrt((ROUT + RF) ** 2 - yc ** 2)
    yt = ROUT * yc / (ROUT + RF)
    x0 = ROUT - 0.001
    log(u"fillet R %g mm: centre (%.5f, %.5f) mm, wall tangent y %.5f mm" % (R_MM, xc * 1e3, yc * 1e3, yt * 1e3))
    for s in (1, -1):
        bw, bh = xc - x0, yt - a
        box = Body.ExtrudeProfile(RectangleProfile(plane, bw, bh, PointUV.Create(x0 + bw / 2, s * (a + bh / 2)), 0), L)
        cyl = Body.ExtrudeProfile(CircleProfile(plane, RF, PointUV.Create(xc, s * yc), 0), L)
        box.Subtract(List[Body]([cyl]))
        body.Unite(List[Body]([box]))
    v = body.Volume
    log(u"fillets united: faces %d, volume %.6e m3, added %.4f mm3" % (body.Faces.Count, v, (v - v_nofillet) * 1e9))

    # imprint arc on the two end faces, ending at the wall/fillet tangent points
    d = math.asin((a + RF) / (ROUT + RF))
    log(u"imprint arc half angle %.4f deg" % math.degrees(d))
    for z in (0.0, L):
        circ = Circle.Create(Frame.Create(Point.Create(0, 0, z), Direction.DirX, Direction.DirY), ROUT)
        arc = CurveSegment.Create(circ, Interval.Create(-d, d))
        end = [f for f in body.Faces if isinstance(f.Geometry, Plane)
               and abs(f.Geometry.Frame.Origin.Z - z) < 1e-9 and abs(abs(f.Geometry.Frame.DirZ.Z) - 1) < 1e-9]
        log(u"end faces at z=%g before imprint: %d" % (z, len(end)))
        end[0].ImprintCurves(List[ITrimmedCurve]([arc]))
        end = [f for f in body.Faces if isinstance(f.Geometry, Plane)
               and abs(f.Geometry.Frame.Origin.Z - z) < 1e-9 and abs(abs(f.Geometry.Frame.DirZ.Z) - 1) < 1e-9]
        log(u"end faces at z=%g after imprint: %d, areas mm2 %s" % (z, len(end), [round(f.Area * 1e6, 4) for f in end]))

    DesignBody.Create(GetRootPart(), "Sector", body)
    log(u"faces %d, edges %d, volume %.6e m3, mass sector %.4f g, x %d = %.3f g"
        % (body.Faces.Count, body.Edges.Count, v, v * DENS * 1e3, NF, v * DENS * 1e3 * NF))
    DocumentSave.Execute(OUT, ExportOptions.Create())
    DocumentSave.Execute(OUT.replace(u".scdoc", u".stp"), ExportOptions.Create())
    log(u"saved %s" % OUT)


try:
    log(u"start %s  tag %s" % (System.DateTime.Now, TAG))
    build()
except:
    log(u"FAILED\r\n" + traceback.format_exc())
