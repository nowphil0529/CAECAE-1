# -*- coding: utf-8 -*-
# Report screenshots (task F06), run INSIDE mech_f02.py / mech_f02f.py after their solves when the job sets
# CAE_CAPTURE=1 (exec'd at module level, so it sees their variables: model, mesh, tsol, ssol, t_all, seqv, td,
# fsol/fdef/frow (F02) or msol/mdef (F02 fillet), NF, ROUT, LEN, ZMID, u, IMG, log, export).
# ASCII only (scripts sent to Mechanical with non-ASCII text failed before, see F02).
# Writes IMG\cap_*.png and IMG\cap_modes.csv:
#   A) mesh metric bar chart of Mechanical (Skewness, Element Quality): screen captures of the Mechanical window
#   B) mode shapes: lowest 16 modes of the unstressed modal + harmonic index 0 modes 1..6, end view and iso view, 360 deg
#   C) sector-only (1 sector, no expansion) temperature, stress, deformation, lowest mode
#   D) stress on the mid-length section (surface scoping -> legend of that section only), fin-root close-up
#   E) whole-model stress with the legend limited to 0..40 MPa, fin-root close-ups (mid-length section, rear end)
import os as _os
import traceback as _tb

CAP_LOG = []


def _cl(msg):
    CAP_LOG.append(msg)
    log("capture: " + msg)


def _settings(w=1600, h=1000, legend=True):
    st = Ansys.Mechanical.Graphics.GraphicsImageExportSettings()
    st.CurrentGraphicsDisplay = False
    st.Width, st.Height = w, h
    st.Resolution = GraphicsResolutionType.EnhancedResolution
    st.Capture = GraphicsCaptureType.ImageAndLegend if legend else GraphicsCaptureType.ImageOnly
    return st


def _unit():
    return "mm" if abs(u - 1.0) < 1e-9 else "m"


def _shot(obj, name, view=None, focal=None, height=None, w=1600, h=1000):
    try:
        if obj is not None:
            obj.Activate()
        ExtAPI.Graphics.Camera.SetSpecificViewOrientation(view or ViewOrientationType.Iso)
        ExtAPI.Graphics.Camera.SetFit()
        if focal is not None:
            ExtAPI.Graphics.Camera.FocalPoint = Point([focal[0] * u, focal[1] * u, focal[2] * u], _unit())
        if height is not None:
            ExtAPI.Graphics.Camera.SceneHeight = Quantity(height * u, _unit())
        ExtAPI.Graphics.ExportImage(IMG + "\\" + name, GraphicsImageExportFormat.PNG, _settings(w, h))
        _cl("image %s" % name)
    except Exception:
        _cl("image %s FAILED: %s" % (name, _tb.format_exc().splitlines()[-1]))


def _sectors(sols, n):
    for s_ in sols:
        if s_ is None:
            continue
        try:
            s_.CyclicSectorDisplayRangeBegin = 1
            s_.NumberofSectors = n
        except Exception:
            _cl("sector display %d FAILED: %s" % (n, _tb.format_exc().splitlines()[-1]))
        try:
            s_.EvaluateAllResults()
        except Exception:
            pass


def _screen(name):
    # 1) Mechanical's own screen export; 2) Windows screen copy of the Mechanical main window
    ok = False
    try:
        ExtAPI.Graphics.ExportScreenToImage(IMG + "\\" + name.replace(".png", "_app.png"))
        _cl("screen (ExportScreenToImage) %s" % name)
        ok = True
    except Exception:
        _cl("ExportScreenToImage FAILED: %s" % _tb.format_exc().splitlines()[-1])
    try:
        import clr
        clr.AddReference("System.Drawing")
        clr.AddReference("System.Windows.Forms")
        import System
        import System.Drawing
        import System.Windows.Forms
        import ctypes
        hwnd = System.Diagnostics.Process.GetCurrentProcess().MainWindowHandle
        h = int(hwnd.ToInt64()) if hasattr(hwnd, "ToInt64") else int(hwnd)
        u32 = ctypes.windll.user32
        if h:
            u32.ShowWindow(h, 3)          # maximise
            u32.SetForegroundWindow(h)
        for _i in range(20):
            System.Windows.Forms.Application.DoEvents()
            System.Threading.Thread.Sleep(100)

        class RECT(ctypes.Structure):
            _fields_ = [("l", ctypes.c_long), ("t", ctypes.c_long), ("r", ctypes.c_long), ("b", ctypes.c_long)]
        rc = RECT()
        if h and u32.GetWindowRect(h, ctypes.byref(rc)) and rc.r - rc.l > 200:
            x, y, w, hh = rc.l, rc.t, rc.r - rc.l, rc.b - rc.t
        else:
            b = System.Windows.Forms.Screen.PrimaryScreen.Bounds
            x, y, w, hh = b.X, b.Y, b.Width, b.Height
        bmp = System.Drawing.Bitmap(w, hh)
        g = System.Drawing.Graphics.FromImage(bmp)
        g.CopyFromScreen(x, y, 0, 0, System.Drawing.Size(w, hh))
        bmp.Save(IMG + "\\" + name.replace(".png", "_screen.png"), System.Drawing.Imaging.ImageFormat.Png)
        g.Dispose()
        bmp.Dispose()
        _cl("screen (window copy %dx%d at %d,%d) %s" % (w, hh, x, y, name))
        ok = True
    except Exception:
        _cl("window copy FAILED: %s" % _tb.format_exc().splitlines()[-1])
    return ok


try:
    if not _os.path.exists(IMG):
        _os.makedirs(IMG)
    _tsol = globals().get("tsol")
    _ssol = globals().get("ssol")
    _msol = globals().get("fsol") or globals().get("msol")
    _mdef = globals().get("fdef") or globals().get("mdef")
    _seqv = globals().get("seqv")
    _rows = globals().get("frow")
    if _rows is None and globals().get("fr_free"):
        _rows = [(k[0], k[1], f_) for k, f_ in globals().get("fr_free").items()]

    # ---- A) mesh metric bar charts (Mechanical GUI)
    for _m in ("Skewness", "ElementQuality"):
        try:
            mesh.MeshMetric = getattr(MeshMetricType, _m)
            try:
                Tree.Activate([mesh])
            except Exception:
                mesh.Activate()
            _cl("%s: min %s max %s avg %s" % (_m, mesh.Minimum, mesh.Maximum, mesh.Average))
            _screen("cap_meshmetric_%s.png" % _m.lower())
        except Exception:
            _cl("mesh metric %s FAILED: %s" % (_m, _tb.format_exc().splitlines()[-1]))

    # ---- B) mode shapes (360 deg)
    if _msol is not None and _mdef is not None and _rows:
        _sectors([_msol], NF)
        rs = sorted([(r[2], r[0], r[1]) for r in _rows])
        pick = rs[:16] + sorted([x for x in rs if x[1] == 0])[:6]
        seen = []
        f = open(IMG + "\\cap_modes.csv", "w")
        f.write("rank_by_freq,harmonic_index,mode,freq_Hz\n")
        for fr, hi, md in pick:
            if (hi, md) in seen:
                continue
            seen.append((hi, md))
            rank = rs.index((fr, hi, md)) + 1
            f.write("%d,%d,%d,%.4f\n" % (rank, hi, md, fr))
            try:
                _mdef.HarmonicIndex = hi
                _mdef.CyclicMode = md
                _msol.EvaluateAllResults()
            except Exception:
                _cl("mode HI%d m%d FAILED: %s" % (hi, md, _tb.format_exc().splitlines()[-1]))
                continue
            nm = "cap_mode_r%02d_HI%02d_m%d_%.0fHz" % (rank, hi, md, fr)
            _shot(_mdef, nm + "_end.png", ViewOrientationType.Front)
            _shot(_mdef, nm + "_iso.png", ViewOrientationType.Iso)
        f.close()

    # ---- C) one sector, no expansion
    _sectors([_tsol, _ssol, _msol], 1)
    _shot(globals().get("t_all"), "cap_sector_temperature.png")
    _shot(_seqv, "cap_sector_seqv.png")
    _shot(globals().get("td"), "cap_sector_deformation.png")
    if _msol is not None and _mdef is not None and _rows:
        fr, hi, md = sorted([(r[2], r[0], r[1]) for r in _rows])[0]
        try:
            _mdef.HarmonicIndex = hi
            _mdef.CyclicMode = md
            _msol.EvaluateAllResults()
            _shot(_mdef, "cap_sector_mode_HI%d_m%d_%.0fHz.png" % (hi, md, fr))
        except Exception:
            _cl("sector mode FAILED: %s" % _tb.format_exc().splitlines()[-1])
    _shot(mesh, "cap_sector_mesh.png")

    # ---- D) mid-length section, stress scoped to the section surface (own legend)
    try:
        csm = model.CoordinateSystems.AddCoordinateSystem()
        csm.Name = "mid-length section"
        csm.OriginZ = Quantity("%g [mm]" % ZMID)
        cg = model.AddConstructionGeometry()
        sf = cg.AddSurface()
        sf.CoordinateSystem = csm
        try:
            cg.UpdateAllSolids()
        except Exception:
            pass
        sq = _ssol.AddEquivalentStress()
        sq.Name = "Equivalent stress - mid-length section"
        done = False
        for prop, val in (("ScopingMethod", "Surface"),):
            try:
                sq.ScopingMethod = getattr(GeometryDefineByType, val)
                done = True
            except Exception:
                _cl("ScopingMethod Surface FAILED: %s" % _tb.format_exc().splitlines()[-1])
        for prop in ("Surface", "SurfaceSelection", "ConstructionGeometry"):
            try:
                setattr(sq, prop, sf)
                _cl("section result scoped with %s" % prop)
                break
            except Exception:
                pass
        _ssol.EvaluateAllResults()
        _cl("section stress: min %s max %s" % (sq.Minimum, sq.Maximum))
        _shot(sq, "cap_section_seqv_sector.png", ViewOrientationType.Back)
        _shot(sq, "cap_section_seqv_finroot.png", ViewOrientationType.Back, (ROUT, 0.0, ZMID), 3.0)
        _shot(sq, "cap_section_seqv_fin.png", ViewOrientationType.Back, (ROUT + 0.5 * H, 0.0, ZMID), 12.0)
    except Exception:
        _cl("section stress FAILED: %s" % _tb.format_exc().splitlines()[-1])

    # ---- E) whole-model stress, legend 0..40 MPa, fin-root close-ups
    try:
        _seqv.Activate()
        ls = Ansys.Mechanical.Graphics.Tools.CurrentLegendSettings()
        _cl("legend settings: %s" % [x for x in dir(ls) if not x.startswith("_")][:60])
        nb = ls.NumberOfBands
        top = 40.0
        for i in range(nb):
            lo, hi_ = top * i / nb, top * (i + 1) / nb
            try:
                ls.SetLowerBound(i, Quantity("%g [MPa]" % lo))
                ls.SetUpperBound(i, Quantity("%g [MPa]" % hi_))
            except Exception:
                _cl("legend band %d FAILED: %s" % (i, _tb.format_exc().splitlines()[-1]))
                break
        _shot(None, "cap_seqv_0-40MPa_iso.png", ViewOrientationType.Iso)
        _shot(None, "cap_seqv_0-40MPa_root_rear.png", ViewOrientationType.Back, (ROUT, 0.0, LEN), 3.0)
        try:
            ls.Reset()
        except Exception:
            pass
    except Exception:
        _cl("legend 0..40 MPa FAILED: %s" % _tb.format_exc().splitlines()[-1])
    _sectors([_tsol, _ssol, _msol], NF)
    _cl("done")
except Exception:
    _cl("FAILED: %s" % _tb.format_exc())
