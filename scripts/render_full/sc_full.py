# Python Script, API Version = V261
# SpaceClaim: full 360 deg NOVA 4 straight plate-fin housing, design D01 (H 10 mm, t 0.3 mm, N 43),
# image only. Same dimensions as scripts/D_design/sc_d_sector.py: wall Rin 24.75 / Rout 27.5 mm,
# length 60.5 mm, front cover disc z 0 .. 2.75 mm, rear open, fins from the wall mid-radius to Rout + H.
import math
import traceback
import System
from System.Collections.Generic import List

OUT = u"C:\\cfdwork\\render_full"
LOG = OUT + u"\\sc_log.txt"
H_MM, T_MM, NF = 10.0, 0.3, 43
RIN, ROUT, L, TC = 0.02475, 0.0275, 0.0605, 0.00275
HF, TF = H_MM / 1000.0, T_MM / 1000.0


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


try:
    log(u"start %s" % System.DateTime.Now)
    ClearAll()
    body = Body.ExtrudeProfile(CircleProfile(zplane(0), ROUT, PointUV.Create(0, 0), 0), L)
    body.Subtract(List[Body]([Body.ExtrudeProfile(CircleProfile(zplane(TC), RIN, PointUV.Create(0, 0), 0), L - TC)]))
    body.Unite(List[Body]([fin(2 * math.pi * i / NF) for i in range(NF)]))
    log(u"faces %d, volume %.6e m3" % (body.Faces.Count, body.Volume))
    DesignBody.Create(GetRootPart(), "Housing_D01", body)
    DocumentSave.Execute(OUT + u"\\housing_D01_full.scdocx", ExportOptions.Create())
    log(u"saved")
except:
    log(u"FAILED\r\n" + traceback.format_exc())
