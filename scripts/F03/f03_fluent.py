r"""F03 (plan 2.5): conjugate laminar forced convection of one housing sector, Fluent via PyFluent (batch).

Usage: python f03_fluent.py <case_dir> [processors]
  Reads <case_dir>\mesh.msh (scripts/F03/f03_mesh.py), solves, writes <case_dir>\result.json, iterations.csv,
  images\*.png and <case_dir>\f03.cas.h5/.dat.h5 (not committed).

Conditions = Mechanical D jobs (plan 2.2) except that the air is solved instead of h = 49:
  inner wall r = 24.75 mm, z 2.75 .. 60.5 mm: 24,163 W/m2 (217 W over the full housing)
  cover inner face, rear end face of the wall, support (frame) behind the housing: adiabatic
  inlet 10 m/s, 25 C, uniform; outlet 0 Pa gauge; outer boundary and sector sides symmetry (slip)
  laminar, steady, constant air properties at the 50 C film temperature (plan 7.7, Cengel A-9),
  Al6061-T6 k 167 W/m K (as in Mechanical).
h definitions: h = Q / (A x (T_area_avg - 25 C)) per surface group (solid side of the interface).
"""
import json
import math
import os
import sys
import time

os.environ["TEMP"] = os.environ["TMP"] = r"C:\cfdwork\tmp"
os.makedirs(r"C:\cfdwork\tmp", exist_ok=True)
CODE = os.environ.get("CAE_ANSYS_CODE") or "261"                 # worker sets it (261 = 2026 R1, 252 = 2025 R2)
ROOT = os.environ.get("CAE_ANSYS_ROOT") or r"C:\Program Files\ANSYS Inc\ANSYS Student\v%s" % CODE
os.environ["AWP_ROOT" + CODE] = ROOT
PRODUCT = "%s.%s.0" % (CODE[:2], CODE[2])
import ansys.fluent.core as pf  # noqa: E402

CASE = os.path.abspath(sys.argv[1])
NPROC = int(sys.argv[2]) if len(sys.argv) > 2 else 4
T_AMB = 298.15
U_IN = 10.0
FLUX = 24163.0
AIR = dict(rho=1.092, mu=1.963e-5, cp=1007.0, k=0.02735)
AL = dict(rho=2700.0, cp=896.0, k=167.0)
HS = ["hs_front", "hs_side_front", "hs_side_rear", "hs_fin_end"]
GROUPS = {"all": HS, "front_face": ["hs_front"], "front_half": ["hs_side_front"], "rear_half": ["hs_side_rear"],
          "fin_end": ["hs_fin_end"], "sides": ["hs_side_front", "hs_side_rear"]}
CHUNK, MIN_IT, MAX_IT = 50, 500, 3000
TOL_T, TOL_BAL = 0.01, 0.1      # strict steady convergence
AVG_FROM, AVG_N, AVG_DT, AVG_BAL = 1500, 20, 0.5, 0.5   # else: mean of the last AVG_N samples (1000 it)
if os.environ.get("F03_MAX_IT"):                         # quick test of the post-processing only
    MAX_IT = int(os.environ["F03_MAX_IT"])
LOG = os.path.join(CASE, "f03_log.txt")
MODEL = (os.environ.get("F03_MODEL") or "laminar").lower()       # laminar (plan 2.5) | sst (sensitivity check)
TU = float(os.environ.get("F03_TU") or 0.10)                    # inlet turbulence intensity (sst only)
TLEN = float(os.environ.get("F03_TLEN") or 0.010)               # inlet turbulent length scale [m] (sst only)


def setv(obj, name, val):
    """set a settings leaf that may be a plain value or have .value (PyFluent versions differ)."""
    leaf = getattr(obj, name)
    try:
        leaf.value = val
    except Exception:
        setattr(obj, name, val)


def log(msg):
    line = time.strftime("%Y-%m-%d %H:%M:%S  ") + msg
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


t_start = time.time()
log("F03 Fluent start: %s, %d processes" % (CASE, NPROC))
session = pf.launch_fluent(product_version=PRODUCT, dimension=3, precision="double", processor_count=NPROC,
                           mode="solver", ui_mode="hidden_gui", cwd=CASE, cleanup_on_exit=True,
                           start_timeout=300)
s = session.settings
try:
    s.file.read_case(file_name=os.path.join(CASE, "mesh.msh"))
    s.mesh.check()

    # ---- models and materials
    s.setup.models.energy.enabled = True
    vis = s.setup.models.viscous
    if MODEL == "sst":
        vis.model = "k-omega"
        try:
            vis.k_omega_model = "sst"
        except Exception as e:
            log("k_omega_model: %r; viscous children %s" % (e, vis.child_names))
            raise
    else:
        vis.model = "laminar"
    air = s.setup.materials.fluid["air"]
    air.density.option = "constant"
    air.density.value = AIR["rho"]
    air.viscosity.option = "constant"
    air.viscosity.value = AIR["mu"]
    air.specific_heat.option = "constant"
    air.specific_heat.value = AIR["cp"]
    air.thermal_conductivity.option = "constant"
    air.thermal_conductivity.value = AIR["k"]
    al = s.setup.materials.solid["aluminum"]
    al.density.value = AL["rho"]
    al.specific_heat.value = AL["cp"]
    al.thermal_conductivity.value = AL["k"]

    # ---- boundary conditions
    bc = s.setup.boundary_conditions
    vi = bc.velocity_inlet["inlet"]
    vi.momentum.velocity_magnitude.value = U_IN
    vi.thermal.temperature.value = T_AMB
    bc.pressure_outlet["outlet"].thermal.backflow_total_temperature.value = T_AMB
    th = bc.wall["inner_wall"].thermal
    th.thermal_condition = "Heat Flux"
    th.heat_flux.value = FLUX
    if MODEL == "sst":
        for bname, b in (("inlet", vi), ("outlet", bc.pressure_outlet["outlet"])):
            tb = b.turbulence
            try:
                tb.turbulence_specification = "Intensity and Length Scale"
                setv(tb, "turbulent_intensity", TU)
                setv(tb, "turbulent_length_scale", TLEN)
            except Exception as e:
                log("%s turbulence: %r; children %s" % (bname, e, tb.child_names))
                raise
    log("set: model %s (Tu %.3f, length %.4f m), air %s, Al %s, inlet %.1f m/s %.2f K, inner heat flux %.0f W/m2" % (MODEL, TU, TLEN, AIR, AL, U_IN, T_AMB, FLUX))

    # ---- numerics
    m = s.solution.methods
    m.p_v_coupling.flow_scheme = "Coupled"
    m.spatial_discretization.discretization_scheme = {
        "pressure": "second-order", "mom": "second-order-upwind", "temperature": "second-order-upwind",
        **({"k": "second-order-upwind", "omega": "second-order-upwind"} if MODEL == "sst" else {})}
    s.solution.monitor.residual.options.criterion_type = "none"

    # ---- report definitions
    rd = s.solution.report_definitions

    def flux_def(name, zones):
        if name not in rd.flux.keys():
            rd.flux.create(name)
        rd.flux[name].report_type = "flux-heattransfer"
        rd.flux[name].boundaries = zones

    def surf_def(name, rtype, zones, field=None):
        if name not in rd.surface.keys():
            rd.surface.create(name)
        rd.surface[name].report_type = rtype
        if field:
            rd.surface[name].field = field
        rd.surface[name].surface_names = zones

    flux_def("q_in", ["inner_wall"])
    flux_def("q_outlet", ["outlet", "inlet"])
    for g, zones in GROUPS.items():
        flux_def("q_" + g, zones)
        surf_def("a_" + g, "surface-area", zones)
        surf_def("t_" + g, "surface-areaavg", zones, "temperature")
    surf_def("t_inner_avg", "surface-areaavg", ["inner_wall"], "temperature")
    surf_def("t_rear_end_avg", "surface-areaavg", ["rear_end"], "temperature")
    surf_def("p_inlet", "surface-areaavg", ["inlet"], "pressure")
    if "t_max" not in rd.volume.keys():
        rd.volume.create("t_max")
    rd.volume["t_max"].report_type = "volume-max"
    rd.volume["t_max"].field = "temperature"
    rd.volume["t_max"].cell_zones = ["housing"]

    def rep(name):
        out = rd.compute(report_defs=[name])
        return float(list(out[0].values())[0][0])

    # ---- initialise and solve
    ini = s.solution.initialization
    ini.defaults["temperature"] = T_AMB
    ini.defaults["z-velocity"] = U_IN
    if MODEL == "sst":
        ini.hybrid_initialize()
    else:
        ini.standard_initialize()

    keys = ["t_max", "t_inner_avg", "t_rear_end_avg", "q_in", "q_outlet", "p_inlet"]
    for g in GROUPS:
        keys += ["q_" + g, "a_" + g, "t_" + g]

    def sample():
        v = {k: rep(k) for k in keys}
        v["balance_pct"] = (v["q_in"] + v["q_all"]) / v["q_in"] * 100.0
        for g in GROUPS:
            dt = v["t_" + g] - T_AMB
            v["h_" + g] = -v["q_" + g] / (v["a_" + g] * dt) if dt > 1e-6 else float("nan")
        return v

    hist = ["iteration,Tmax_C,q_in_W,q_all_W,balance_pct,h_all,h_front_half,h_rear_half"]
    samples, t_prev, it, mode = [], rep("t_max"), 0, "not converged"
    while it < MAX_IT:
        s.solution.run_calculation.iterate(iter_count=CHUNK)
        it += CHUNK
        v = sample()
        v["it"] = it
        samples.append(v)
        hist.append("%d,%.5f,%.6f,%.6f,%.5f,%.4f,%.4f,%.4f" % (it, v["t_max"] - 273.15, v["q_in"], v["q_all"],
                    v["balance_pct"], v["h_all"], v["h_front_half"], v["h_rear_half"]))
        log("it %d: Tmax %.4f C, q_in %.5f W, q_out(surfaces) %.5f W, balance %.4f %%, h_all %.3f"
            % (it, v["t_max"] - 273.15, v["q_in"], -v["q_all"], v["balance_pct"], v["h_all"]))
        if it >= MIN_IT and abs(v["t_max"] - t_prev) <= TOL_T and abs(v["balance_pct"]) <= TOL_BAL:
            mode = "steady"
            break
        t_prev = v["t_max"]
        if it >= AVG_FROM and len(samples) >= AVG_N:
            w = samples[-AVG_N:]
            h1 = sum(x["t_max"] for x in w[:AVG_N // 2]) / (AVG_N // 2)
            h2 = sum(x["t_max"] for x in w[AVG_N // 2:]) / (AVG_N - AVG_N // 2)
            mb = sum(x["balance_pct"] for x in w) / AVG_N
            log("  window: Tmax halves %.3f / %.3f C, mean balance %.3f %%" % (h1 - 273.15, h2 - 273.15, mb))
            if abs(h1 - h2) <= AVG_DT and abs(mb) <= AVG_BAL:
                mode = "averaged"
                break
    with open(os.path.join(CASE, "iterations.csv"), "w") as fh:
        fh.write("\n".join(hist) + "\n")

    # ---- results: last sample (steady) or mean of the last AVG_N samples (averaged / not converged)
    w = samples[-1:] if mode == "steady" else samples[-AVG_N:]
    mean = {k: sum(x[k] for x in w) / len(w) for k in w[0] if k != "it"}
    res = dict(ok=True, model=MODEL, inlet_tu=TU if MODEL == "sst" else None,
               inlet_length_m=TLEN if MODEL == "sst" else None, converged=mode != "not converged", convergence=mode, iterations=it, window_iterations=
               (w[0]["it"] - CHUNK, w[-1]["it"]), processors=NPROC, ansys_code=CODE, pyfluent=pf.__version__,
               Tmax_C=mean["t_max"] - 273.15, Tmax_min_C=min(x["t_max"] for x in w) - 273.15,
               Tmax_maxval_C=max(x["t_max"] for x in w) - 273.15,
               T_inner_avg_C=mean["t_inner_avg"] - 273.15, T_rear_end_avg_C=mean["t_rear_end_avg"] - 273.15,
               q_in_sector_W=mean["q_in"], q_outlet_enthalpy_W=mean["q_outlet"], balance_pct=mean["balance_pct"],
               balance_min_pct=min(x["balance_pct"] for x in w), balance_max_pct=max(x["balance_pct"] for x in w),
               p_inlet_Pa=mean["p_inlet"])
    for g in GROUPS:
        res["Q_%s_W" % g] = -mean["q_" + g]
        res["A_%s_mm2" % g] = mean["a_" + g] * 1e6
        res["T_%s_avg_C" % g] = mean["t_" + g] - 273.15
        res["h_%s" % g] = mean["h_" + g]
    res["h_all_min"] = min(x["h_all"] for x in w)
    res["h_all_max"] = max(x["h_all"] for x in w)
    res["Q_share_rear_half_pct"] = res["Q_rear_half_W"] / res["Q_all_W"] * 100.0
    res["minutes"] = (time.time() - t_start) / 60.0
    with open(os.path.join(CASE, "result.json"), "w") as fh:
        json.dump(res, fh, indent=2)
    log("result: " + json.dumps(res))

    s.file.write_case_data(file_name=os.path.join(CASE, "f03.cas.h5"))

    # ---- pictures (best effort)
    try:
        img = os.path.join(CASE, "images")
        os.makedirs(img, exist_ok=True)
        g = s.results.graphics
        g.picture.use_window_resolution = False
        g.picture.x_resolution, g.picture.y_resolution = 1600, 1000
        g.picture.driver_options.hardcopy_format = "png"
        pics = (("T_housing", "temperature", HS + ["rear_end", "sym_solid_lo"], "isometric", True),
                ("T_side_plane", "temperature", ["sym_air_lo", "sym_solid_lo"], "top", False),
                ("V_side_plane", "velocity-magnitude", ["sym_air_lo"], "top", False))
        for name, field, surfs, view, local in pics:
            if name not in g.contour.keys():
                g.contour.create(name)
            c = g.contour[name]
            c.field = field
            c.surfaces_list = surfs
            c.node_values = False
            c.range_option.option = "auto-range-on"
            c.range_option.auto_range_on.global_range = not local
            c.display()
            s.results.graphics.views.restore_view(view_name=view)
            s.results.graphics.views.auto_scale()
            g.picture.save_picture(file_name=os.path.join(img, name + ".png"))
            log("picture " + name)
    except Exception as e:  # pictures must not fail the run
        log("pictures failed: %r" % e)
except Exception as e:
    log("FAILED: %r" % e)
    with open(os.path.join(CASE, "result.json"), "w") as fh:
        json.dump(dict(ok=False, error=repr(e), minutes=(time.time() - t_start) / 60.0), fh, indent=2)
    raise
finally:
    try:
        session.exit()
    except Exception:
        pass
log("F03 Fluent end, %.1f min" % ((time.time() - t_start) / 60.0))
