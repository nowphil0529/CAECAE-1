# Python Script, API Version = V261
# SpaceClaim, image only (report Fig. 3): D01 housing (H 10, t 0.3, N 43; dimensions as scripts/D_design/sc_d_sector.py).
#   split.scdocx : full 360 deg housing as two bodies, "Sector" = the 360/N deg sector of the fin at the top
#                  (theta = 90 deg) and "Housing" = the rest
#   half.scdocx  : half housing x >= 0, so the cut plane x = 0 shows the wall, front cover and the top fin
# Which file: environment variable FIG3_KIND = split | half.
import math
import traceback
import System
from System.Collections.Generic import List

OUT = u"C:\\cfdwork\\render_fig3"
LOG = OUT + u"\\sc_log.txt"
KIND = System.Environment.GetEnvironmentVariable("FIG3_KIND") or "split"
H_MM, T_MM, NF = 10.0, 0.3, 43
RIN, ROUT, L, TC = 0.02475, 0.0275, 0.0605, 0.00275
HF, TF = H_MM / 1000.0, T_MM / 1000.0
HALF = math.pi / NF


def log(msg):
    System.IO.File.AppendAllText(LOG, msg + u"\r\n", System.Text.Encoding.UTF8)


def zplane(z):
    return Plane.Create(Frame.Create(Point.Create(0, 0, z), Direction.DirX, Direction.DirY))


def fin(angle):
    r0 = (RIN + ROUT) / 2
    w = ROUT + HF - r0
    rc = r0 + w / 2
    return Body.ExtrudeProfile(RectangleProfile(zplane(0), w, TF, PointUV.Create(rc * math.cos(angle), rc * math.sin(angle)),
                                                angle), L)


def housing():
    b = Body.ExtrudeProfile(CircleProfile(zplane(0), ROUT, PointUV.Create(0, 0), 0), L)
    b.Subtract(List[Body]([Body.ExtrudeProfile(CircleProfile(zplane(TC), RIN, PointUV.Create(0, 0), 0), L - TC)]))
    b.Unite(List[Body]([fin(math.pi / 2 + 2 * math.pi * i / NF) for i in range(NF)]))
    return b


def wedge():
    R = 0.3
    a0, a1 = math.pi / 2 - HALF, math.pi / 2 + HALF
    pts = List[Point]([Point.Create(0, 0, 0), Point.Create(R * math.cos(a0), R * math.sin(a0), 0),
                       Point.Create(R * math.cos(a1), R * math.sin(a1), 0)])
    return Body.ExtrudeProfile(PolygonProfile(zplane(0), pts), L)


try:
    log(u"start %s kind %s" % (System.DateTime.Now, KIND))
    ClearAll()
    part = GetRootPart()
    if KIND == "split":
        rest = housing()
        sector = housing()
        sector.Intersect(List[Body]([wedge()]))
        rest.Subtract(List[Body]([wedge()]))
        DesignBody.Create(part, "Housing", rest)
        DesignBody.Create(part, "Sector", sector)
        log(u"split: housing %.6e m3, sector %.6e m3" % (rest.Volume, sector.Volume))
    else:
        b = housing()
        box = Body.ExtrudeProfile(RectangleProfile(zplane(0), 0.1, 0.2, PointUV.Create(0.05, 0), 0), L)
        b.Intersect(List[Body]([box]))
        DesignBody.Create(part, "Half", b)
        log(u"half: %.6e m3" % b.Volume)
    DocumentSave.Execute(OUT + u"\\%s.scdocx" % KIND, ExportOptions.Create())
    log(u"saved %s" % KIND)
except:
    log(u"FAILED\r\n" + traceback.format_exc())
