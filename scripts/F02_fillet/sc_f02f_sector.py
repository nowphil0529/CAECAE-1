# Python Script, API Version = V261
# -*- coding: utf-8 -*-
# SpaceClaim: ONE 360/N deg sector of the NOVA 4 straight plate-fin housing (plan docs/해석계획/ANSYS_해석계획.md 1.2):
#   wall Rin 24.75 / Rout 27.5 mm, length 60.5 mm along z; front cover (propeller side) = solid disc
#   z = 0 .. 2.75 mm, part of the 60.5 mm; rear (wire side, z = 60.5) open.
#   one fin centred on theta = 0: from the wall mid-radius to Rout + H, thickness t, full length.
# Built as TWO bodies with shared topology (conformal mesh, no contact): "Cover" z 0 .. 2.75 (disc sector + fin)
# and "Main" z 2.75 .. 60.5 (wall + fin). One body could not be meshed with MultiZone together with the
# cyclic region (the cover reaches the axis); the split changes neither the shape nor the conditions.
# The fin-root arc (r = Rout) is imprinted on the rear end face, so Mechanical can fix the wall end only.
# F02 copy (scripts/F02_fillet/sc_f02f_sector.py): optional fin-root fillet, key fillet_mm (0 or missing = none, same as D).
#   The fillet is built exactly in the cross-section: arc of radius R tangent to the fin side (y = +-t/2) and to the
#   wall outer circle (r = Rout); the fill (triangle A-C-B minus the fillet disc) is extruded and united with both
#   bodies, so the two-body / shared-topology / cyclic-face layout of the D sector is unchanged.
# Parameters: file named by environment variable D_STEP_FILE (key=value lines: H, t, N, stepdir, fillet_mm).
# Writes <stepdir>\sector.scdocx, <stepdir>\geometry.txt (exact SpaceClaim volumes), log <stepdir>\sc_log.txt.
import math
import traceback
import System
from System.Collections.Generic import List

P = {}
for line in System.IO.File.ReadAllLines(System.Environment.GetEnvironmentVariable("D_STEP_FILE")):
    if "=" in line:
        k, v = line.split("=", 1)
        P[k.strip()] = v.strip()
H_MM, T_MM, NF = float(P["H"]), float(P["t"]), int(P["N"])
STEP = P["stepdir"]
LOG = STEP + u"\\sc_log.txt"

RIN, ROUT, L, TC = 0.02475, 0.0275, 0.0605, 0.00275
HF, TF = H_MM / 1000.0, T_MM / 1000.0
HALF = math.pi / NF
RF = float(P.get("fillet_mm") or "0") / 1000.0


def log(msg):
    System.IO.File.AppendAllText(LOG, msg + u"\r\n", System.Text.Encoding.UTF8)


def zplane(z):
    return Plane.Create(Frame.Create(Point.Create(0, 0, z), Direction.DirX, Direction.DirY))


def wedge(z0, length):
    R = 0.3
    pts = List[Point]([Point.Create(0, 0, z0),
                       Point.Create(R * math.cos(-HALF), R * math.sin(-HALF), z0),
                       Point.Create(R * math.cos(HALF), R * math.sin(HALF), z0)])
    return Body.ExtrudeProfile(PolygonProfile(zplane(z0), pts), length)


def fin(z0, length):
    r0 = (RIN + ROUT) / 2
    w = ROUT + HF - r0
    return Body.ExtrudeProfile(RectangleProfile(zplane(z0), w, TF, PointUV.Create(r0 + w / 2, 0), 0), length)


def fillet_fill(z0, length):
    # fill between fin side, wall circle and the fillet arc, both sides of the fin (y > 0 and mirrored)
    out = []
    yc = TF / 2 + RF
    xc = math.sqrt((ROUT + RF) ** 2 - yc ** 2)
    xC = math.sqrt(ROUT ** 2 - (TF / 2) ** 2)
    s = ROUT / (ROUT + RF)
    for sg in (1, -1):
        pts = List[Point]([Point.Create(xc, sg * TF / 2, z0), Point.Create(xC, sg * TF / 2, z0),
                           Point.Create(xc * s, sg * yc * s, z0)])
        tri = Body.ExtrudeProfile(PolygonProfile(zplane(z0), pts), length)
        disc = Body.ExtrudeProfile(CircleProfile(zplane(z0), RF, PointUV.Create(xc, sg * yc), 0), length)
        tri.Subtract(List[Body]([disc]))
        out.append(tri)
    return out


def build():
    ClearAll()
    # cover: z 0 .. TC
    cover = Body.ExtrudeProfile(CircleProfile(zplane(0), ROUT, PointUV.Create(0, 0), 0), TC)
    cover.Intersect(List[Body]([wedge(0, TC)]))
    v_plain = cover.Volume
    cover.Unite(List[Body]([fin(0, TC)]))
    if RF > 0:
        cover.Unite(List[Body](fillet_fill(0, TC)))
    # main: z TC .. L
    main = Body.ExtrudeProfile(CircleProfile(zplane(TC), ROUT, PointUV.Create(0, 0), 0), L - TC)
    main.Subtract(List[Body]([Body.ExtrudeProfile(CircleProfile(zplane(TC), RIN, PointUV.Create(0, 0), 0), L - TC)]))
    main.Intersect(List[Body]([wedge(TC, L - TC)]))
    v_plain += main.Volume
    main.Unite(List[Body]([fin(TC, L - TC)]))
    if RF > 0:
        main.Unite(List[Body](fillet_fill(TC, L - TC)))
    log(u"cover faces %d, main faces %d" % (cover.Faces.Count, main.Faces.Count))

    d = math.asin(TF / 2 / ROUT)
    if RF > 0:   # imprint from tangent point to tangent point: fin + fillet end face stays free
        d = math.atan2(TF / 2 + RF, math.sqrt((ROUT + RF) ** 2 - (TF / 2 + RF) ** 2))
    circ = Circle.Create(Frame.Create(Point.Create(0, 0, L), Direction.DirX, Direction.DirY), ROUT)
    arc = CurveSegment.Create(circ, Interval.Create(-d, d))
    rear = [f for f in main.Faces if isinstance(f.Geometry, Plane)
            and abs(f.Geometry.Frame.Origin.Z - L) < 1e-9 and abs(abs(f.Geometry.Frame.DirZ.Z) - 1) < 1e-9]
    log(u"rear end faces before imprint: %d" % len(rear))
    rear[0].ImprintCurves(List[ITrimmedCurve]([arc]))

    v = cover.Volume + main.Volume
    part = GetRootPart()
    DesignBody.Create(part, "Cover", cover)
    DesignBody.Create(part, "Main", main)
    shared = False
    try:
        from SpaceClaim.Api.V261 import ShareTopologyType
        part.ShareTopology = ShareTopologyType.Share
        shared = str(part.ShareTopology) == "Share"
    except Exception:
        log(u"ShareTopology failed: " + traceback.format_exc().splitlines()[-1])
    log(u"share topology set: %s (%s)" % (shared, part.ShareTopology))
    v_fin = v - v_plain
    lines = [u"sector_volume_m3=%.9e" % v, u"plain_sector_volume_m3=%.9e" % v_plain,
             u"fin_volume_m3=%.9e" % v_fin, u"fillet_mm=%g" % (RF * 1000), u"share_topology=%s" % shared]
    System.IO.File.WriteAllText(STEP + u"\\geometry.txt", u"\r\n".join(lines) + u"\r\n")
    log(u"sector volume %.6e m3, fin part %.6e m3 (fin H*t*L = %.6e)" % (v, v_fin, HF * TF * L))
    DocumentSave.Execute(STEP + u"\\sector.scdocx", ExportOptions.Create())   # not STEP: it would lose the shared topology
    log(u"saved sector.scdocx")


try:
    log(u"start %s  H %g t %g N %d fillet %g mm" % (System.DateTime.Now, H_MM, T_MM, NF, RF * 1000))
    build()
except:
    log(u"FAILED\r\n" + traceback.format_exc())
