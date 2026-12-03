# Python Script, API Version = V261
# -*- coding: utf-8 -*-
# SpaceClaim: ONE 360/N deg cyclic-symmetry sector (1/N; N = 24 -> 15 deg, P7 also N = 8, 16) of the finned housing, same geometry as the MAPDL
# sector of Experiment 05 (housing_modal.inp) and the 360 deg model of Experiment 06:
#   tube RIN 36 / ROUT 40 mm, length 100 mm along z; one fin = rectangle from the wall mid-radius (38 mm)
#   to ROUT + H, thickness t, centred on theta = 0 (the +x axis); sector theta = -7.5 .. +7.5 deg.
# The two side faces (theta = +-7.5 deg) become the Low / High boundaries of the Mechanical Cyclic Region.
# The fin-root arc (r = ROUT) is imprinted on both end faces, so that Mechanical can fix the wall ends
# without fixing the fin ends (same boundary condition as Experiments 05 and 06).
#
# Fin height / thickness in mm: logs\sc_params.txt ("H,t", written by wb_geometry_exp09.wbjn), otherwise
# environment variables EXP09_H, EXP09_T (default 30, 2).
import math
import traceback
import System
from System.Collections.Generic import List

# repo root: FIN_CAE_ROOT, or <Desktop>\fin-housing-cae
ROOT = System.Environment.GetEnvironmentVariable("FIN_CAE_ROOT") or System.IO.Path.Combine(
    System.Environment.GetFolderPath(System.Environment.SpecialFolder.Desktop), u"fin-housing-cae")
BASE = ROOT + u"\\Experiment_09_Workbench_Cyclic"

PARAMS = BASE + u"\\logs\\sc_params.txt"     # "H,t[,N]" (mm, mm, fins), written by wb_geometry_exp09.wbjn
NF = 24
if System.IO.File.Exists(PARAMS):
    vals = [float(v) for v in System.IO.File.ReadAllText(PARAMS).strip().split(",")]
    H_MM, T_MM = vals[0], vals[1]
    if len(vals) > 2:
        NF = int(vals[2])
else:
    H_MM = float(System.Environment.GetEnvironmentVariable("EXP09_H") or "30")
    T_MM = float(System.Environment.GetEnvironmentVariable("EXP09_T") or "2")
    NF = int(System.Environment.GetEnvironmentVariable("EXP09_N") or "24")
NOFIN = H_MM <= 0               # P8-2: H = 0 -> plain tube sector without a fin (tag tube_N<n>)
TAG = (u"tube_N%d" % NF) if NOFIN else (u"H%g_t%g_N%d" % (H_MM, T_MM, NF))
OUT = BASE + u"\\geometry\\sector_" + TAG + u".scdoc"
LOG = BASE + u"\\logs\\sc_geometry_log.txt"

RIN, ROUT, L = 0.036, 0.040, 0.100
HF, TF = H_MM / 1000.0, T_MM / 1000.0
HALF = math.pi / NF            # half sector angle (7.5 deg for N = 24)
DENS = 2700.0


def log(msg):
    System.IO.File.AppendAllText(LOG, msg + u"\r\n", System.Text.Encoding.UTF8)


def build():
    ClearAll()
    plane = Plane.PlaneXY
    # tube
    body = Body.ExtrudeProfile(CircleProfile(plane, ROUT, PointUV.Create(0, 0), 0), L)
    body.Subtract(List[Body]([Body.ExtrudeProfile(CircleProfile(plane, RIN, PointUV.Create(0, 0), 0), L)]))
    # cut to the 360/N deg sector with a wedge (apex on the axis, far edge well outside the fin tip)
    R = 0.2
    pts = List[Point]([Point.Create(0, 0, 0),
                       Point.Create(R * math.cos(-HALF), R * math.sin(-HALF), 0),
                       Point.Create(R * math.cos(HALF), R * math.sin(HALF), 0)])
    wedge = Body.ExtrudeProfile(PolygonProfile(plane, pts), L)
    body.Intersect(List[Body]([wedge]))
    log(u"wall sector ok, faces %d, volume %.6e m3" % (body.Faces.Count, body.Volume))

    # fin on theta = 0
    if not NOFIN:
        r0 = (RIN + ROUT) / 2
        w = ROUT + HF - r0
        fin = Body.ExtrudeProfile(RectangleProfile(plane, w, TF, PointUV.Create(r0 + w / 2, 0), 0), L)
        body.Unite(List[Body]([fin]))
        log(u"fin united, faces %d" % body.Faces.Count)

    # fin-root arc on the two end faces
    d = math.asin(TF / 2 / ROUT)
    for z in (() if NOFIN else (0.0, L)):
        circ = Circle.Create(Frame.Create(Point.Create(0, 0, z), Direction.DirX, Direction.DirY), ROUT)
        arc = CurveSegment.Create(circ, Interval.Create(-d, d))
        end = [f for f in body.Faces if isinstance(f.Geometry, Plane)
               and abs(f.Geometry.Frame.Origin.Z - z) < 1e-9 and abs(abs(f.Geometry.Frame.DirZ.Z) - 1) < 1e-9]
        log(u"end faces at z=%g: %d" % (z, len(end)))
        end[0].ImprintCurves(List[ITrimmedCurve]([arc]))

    DesignBody.Create(GetRootPart(), "Sector", body)
    vol = body.Volume
    log(u"faces %d, edges %d, volume %.6e m3" % (body.Faces.Count, body.Edges.Count, vol))
    log(u"mass check: sector %.3f g, x %d = %.2f g (target for t2: 646.7 g)" % (vol * DENS * 1e3, NF,
                                                                                vol * DENS * 1e3 * NF))
    if NOFIN:
        log(u"tube check: sector volume %.6e m3, analytic %.6e m3" % (vol, math.pi * (ROUT ** 2 - RIN ** 2) * L / NF))
    DocumentSave.Execute(OUT, ExportOptions.Create())
    DocumentSave.Execute(OUT.replace(u".scdoc", u".stp"), ExportOptions.Create())
    log(u"saved %s" % OUT)


try:
    log(u"start %s  tag %s" % (System.DateTime.Now, TAG))
    build()
except:
    log(u"FAILED\r\n" + traceback.format_exc())
