# -*- coding: utf-8 -*-
# Report screenshots (task F06), run INSIDE mech_f02.py / mech_f02f.py after their solves when the job sets
# CAE_CAPTURE=1 (exec'd at module level, so it sees their variables: model, mesh, tsol, ssol, t_all, seqv, td,
# fsol/fdef/frow (F02) or msol/mdef (F02 fillet), NF, ROUT, LEN, ZMID, u, IMG, log, export).
# ASCII only (scripts sent to Mechanical with non-ASCII text failed before, see F02).
# Writes IMG\cap_*.png and IMG\cap_modes.csv:
#   (A) mesh metric screen capture removed after F06a/F06b: the window copy caught other applications; the real
#       Mechanical "Mesh Metrics" charts are ANSYS/M00_*/images/ansys_mesh_metric_*.png (taken by hand)
#   B) mode shapes: lowest 16 modes of the unstressed modal + harmonic index 0 modes 1..6, end view and iso view, 360 deg
#   C) sector-only (1 sector, no expansion) temperature, stress, deformation, lowest mode
#   D) stress scoped to a 5 mm slab of elements around mid-length (worksheet named selection): its legend ends at
#      the fin-tip value, so the fin-root concentration shows; end view, large image for cropping
#   E) whole-model stress with the legend limited to 0..40 MPa (if the legend API allows)
# F06a/F06b lesson: with CurrentGraphicsDisplay = False the export re-fitted an iso view (end view and zoom ignored),
# so every view is exported twice: _cgT (current display, camera kept) and _cgF.
# The log is written to IMG\cap_log.txt (logs\ is not committed).
import os as _os
import traceback as _tb

CAP_LOG = []


def _cl(msg):
    CAP_LOG.append(msg)
    log("capture: " + msg)
    try:
        f_ = open(IMG + "\\cap_log.txt", "w")
        f_.write("\n".join(CAP_LOG))
        f_.close()
    except Exception:
        pass


def _settings(w=1600, h=1000, legend=True, cg=False):
    st = Ansys.Mechanical.Graphics.GraphicsImageExportSettings()
    st.CurrentGraphicsDisplay = cg
    st.Width, st.Height = w, h
    st.Resolution = GraphicsResolutionType.EnhancedResolution
    st.Capture = GraphicsCaptureType.ImageAndLegend if legend else GraphicsCaptureType.ImageOnly
    return st


def _unit():
    return "mm" if abs(u - 1.0) < 1e-9 else "m"


def _view(view):
    ExtAPI.Graphics.Camera.SetSpecificViewOrientation(view or ViewOrientationType.Iso)
    if view in (ViewOrientationType.Front, ViewOrientationType.Back):
        # axial end view, set explicitly as well (z is the housing axis)
        try:
            ExtAPI.Graphics.Camera.ViewVector = Vector3D(0.0, 0.0, 1.0 if view == ViewOrientationType.Front else -1.0)
            ExtAPI.Graphics.Camera.UpVector = Vector3D(0.0, 1.0, 0.0)
        except Exception:
            _cl("ViewVector FAILED: %s" % _tb.format_exc().splitlines()[-1])


def _shot(obj, name, view=None, focal=None, height=None, w=1600, h=1000):
    for cg in (False,):
        nm = name
        try:
            if obj is not None:
                obj.Activate()
            _view(view)
            ExtAPI.Graphics.Camera.SetFit()
            if focal is not None:
                ExtAPI.Graphics.Camera.FocalPoint = Point([focal[0] * u, focal[1] * u, focal[2] * u], _unit())
            if height is not None:
                ExtAPI.Graphics.Camera.SceneHeight = Quantity(height * u, _unit())
            ExtAPI.Graphics.ExportImage(IMG + "\\" + nm, GraphicsImageExportFormat.PNG, _settings(w, h, cg=cg))
            _cl("image %s" % nm)
        except Exception:
            _cl("image %s FAILED: %s" % (nm, _tb.format_exc().splitlines()[-1]))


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
            if rank == 1 or md == 1 and hi == 0:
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

    # ---- D) stress on a slab of elements around mid-length (own legend), one sector, end view
    try:
        ns = model.AddNamedSelection()
        ns.Name = "slab around mid-length"
        ns.ScopingMethod = GeometryDefineByType.Worksheet
        crit = Ansys.ACT.Automation.Mechanical.NamedSelectionCriterion()
        crit.Active = True
        crit.Action = SelectionActionType.Add
        crit.EntityType = SelectionType.MeshElement
        crit.Criterion = SelectionCriterionType.LocationZ
        for _op in ("RangeInclude", "RangeIncluding", "Range"):
            if hasattr(SelectionOperatorType, _op):
                crit.Operator = getattr(SelectionOperatorType, _op)
                _cl("operator %s" % _op)
                break
        crit.LowerBound = Quantity("%g [mm]" % (ZMID - 2.5))
        crit.UpperBound = Quantity("%g [mm]" % (ZMID + 2.5))
        ns.GenerationCriteria.Add(crit)
        ns.Generate()
        _cl("slab named selection: %s" % ns.ObjectState)
        sq = _ssol.AddEquivalentStress()
        sq.Name = "Equivalent stress - mid-length slab"
        try:
            sq.ScopingMethod = GeometryDefineByType.Component
        except Exception:
            _cl("ScopingMethod Component FAILED: %s" % _tb.format_exc().splitlines()[-1])
        sq.Location = ns
        _ssol.EvaluateAllResults()
        _cl("slab stress: min %s max %s" % (sq.Minimum, sq.Maximum))
        _shot(sq, "cap_slab_seqv_end.png", ViewOrientationType.Back, w=3000, h=2000)
        _shot(sq, "cap_slab_seqv_iso.png", ViewOrientationType.Iso)
        _shot(sq, "cap_slab_seqv_root.png", ViewOrientationType.Back, (ROUT, 0.0, ZMID), 3.0)
        # F06f: legend 10..30 MPa on the slab (fin-root concentration range), min/max labels hidden, large axial image
        try:
            sq.Activate()
            vo = ExtAPI.Graphics.ViewOptions
            _cl("view options: %s" % [x for x in dir(vo) if ("Min" in x or "Max" in x or "Label" in x or "Probe" in x)])
            for nm_ in ("ShowMinimum", "ShowMaximum", "ShowMinMax", "ShowMinimumAndMaximum"):
                if hasattr(vo, nm_):
                    try:
                        setattr(vo, nm_, False)
                        _cl("view option %s = False" % nm_)
                    except Exception:
                        _cl("view option %s FAILED" % nm_)
            ls2 = Ansys.Mechanical.Graphics.Tools.CurrentLegendSettings()
            nb2 = ls2.NumberOfBands
            for i in range(nb2):
                ls2.SetLowerBound(i, Quantity("%g [MPa]" % (10.0 + 20.0 * i / nb2)))
                ls2.SetUpperBound(i, Quantity("%g [MPa]" % (10.0 + 20.0 * (i + 1) / nb2)))
            _shot(sq, "cap_slab_seqv_end_10-30MPa.png", ViewOrientationType.Back, w=3600, h=2400)
            _shot(sq, "cap_slab_seqv_endF_10-30MPa.png", ViewOrientationType.Front, w=3600, h=2400)
            try:
                ls2.Reset()
            except Exception:
                pass
        except Exception:
            _cl("slab legend 10..30 FAILED: %s" % _tb.format_exc().splitlines()[-1])
    except Exception:
        _cl("slab stress FAILED: %s" % _tb.format_exc().splitlines()[-1])

    # ---- F) F06g: local refinement at the fin-root corner (LOC > 0): thin slab of the fine elements at mid-length,
    #      legend 10..40 MPa, very large axial images (the export ignores zoom, so the root is cropped on the Mac)
    _loc = globals().get("LOC") or 0.0
    if _loc > 0:
        try:
            ns3 = model.AddNamedSelection()
            ns3.Name = "thin slab at the root corner"
            ns3.ScopingMethod = GeometryDefineByType.Worksheet
            c3 = Ansys.ACT.Automation.Mechanical.NamedSelectionCriterion()
            c3.Active = True
            c3.Action = SelectionActionType.Add
            c3.EntityType = SelectionType.MeshElement
            c3.Criterion = SelectionCriterionType.LocationZ
            c3.Operator = SelectionOperatorType.RangeInclude
            c3.LowerBound = Quantity("%g [mm]" % (ZMID - 1.5 * _loc))
            c3.UpperBound = Quantity("%g [mm]" % (ZMID + 1.5 * _loc))
            ns3.GenerationCriteria.Add(c3)
            ns3.Generate()
            _cl("thin slab named selection: %s" % ns3.ObjectState)
            sq3 = _ssol.AddEquivalentStress()
            sq3.Name = "Equivalent stress - root corner thin slab"
            sq3.ScopingMethod = GeometryDefineByType.Component
            sq3.Location = ns3
            _ssol.EvaluateAllResults()
            _cl("ROOT thin slab stress: min %s max %s (local %g mm)" % (sq3.Minimum, sq3.Maximum, _loc))
            OUT["root_slab_max_MPa"] = float(str(sq3.Maximum).split()[0])
            save()
            sq3.Activate()
            ls3 = Ansys.Mechanical.Graphics.Tools.CurrentLegendSettings()
            nb3 = ls3.NumberOfBands
            for i in range(nb3):
                ls3.SetLowerBound(i, Quantity("%g [MPa]" % (10.0 + 30.0 * i / nb3)))
                ls3.SetUpperBound(i, Quantity("%g [MPa]" % (10.0 + 30.0 * (i + 1) / nb3)))
            for (w_, h_) in ((9000, 6000), (7200, 4800), (3600, 2400)):
                nm3 = "cap_root_local_10-40MPa_%dpx.png" % w_
                _shot(sq3, nm3, ViewOrientationType.Back, w=w_, h=h_)
                if _os.path.exists(IMG + "\\" + nm3):
                    break
            _shot(sq3, "cap_root_local_iso.png", ViewOrientationType.Iso, w=2400, h=1600)
            try:
                ls3.Reset()
            except Exception:
                pass
        except Exception:
            _cl("root local FAILED: %s" % _tb.format_exc().splitlines()[-1])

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
        _shot(_seqv, "cap_seqv_0-40MPa_iso.png", ViewOrientationType.Iso)
        # mid-length section plane (cut display), legend still 0..40 MPa, axial view, large image for cropping
        try:
            sp = Ansys.Mechanical.Graphics.SectionPlane()
            sp.Name = "mid-length"
            sp.Center = Point([0.0, 0.0, ZMID * u], _unit())
            sp.Direction = Vector3D(0.0, 0.0, 1.0)
            sp.Active = True
            ExtAPI.Graphics.SectionPlanes.Add(sp)
            _cl("section plane added at z %g" % ZMID)
            _shot(_seqv, "cap_midsection_0-40MPa_end.png", ViewOrientationType.Back, w=3600, h=2400)
            _shot(_seqv, "cap_midsection_0-40MPa_endF.png", ViewOrientationType.Front, w=3600, h=2400)
            _shot(_seqv, "cap_midsection_0-40MPa_iso.png", ViewOrientationType.Iso, w=2400, h=1600)
            ExtAPI.Graphics.SectionPlanes.Clear()
        except Exception:
            _cl("section plane FAILED: %s" % _tb.format_exc().splitlines()[-1])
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
