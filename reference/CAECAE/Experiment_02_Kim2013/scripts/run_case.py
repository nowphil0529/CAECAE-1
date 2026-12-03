"""Set up and solve the 2D conjugate natural-convection model for one Kim et al. (2013) heat sink.

Usage: python run_case.py <tag> [dT ...]
  tag : cases/<tag>/mesh.msh in the Fluent run folder (e.g. H20_N18)
  dT  : base-to-ambient temperature differences [K]; default = the 5 measured values from
        Table 2 for that heat sink. Each dT continues from the previous solution.

Model: laminar, steady, Boussinesq air with the constant properties listed in the paper
(Fig. 7 caption), Al6061 fins (k = 167 W/m K), base cylinder isothermal at T_amb + dT,
far field = pressure outlet at ambient. 2D planar: Fluent reports W per metre of depth;
the heat rate of the 50 mm long heat sink is q = q' * L.
"""
import json
import sys
from pathlib import Path

import pandas as pd

from fl_session import RUN, connect

EXP = Path(__file__).resolve().parents[1]
L = 0.050                     # heat-sink length [m]
T_AMB = 298.15                # ambient [K] (not given in the paper; irrelevant without radiation)
AIR = dict(k=0.026, nu=1.6e-5, alpha=2.23e-5, beta=0.0033, rho=1.165)
AIR["mu"] = AIR["nu"] * AIR["rho"]
AIR["cp"] = AIR["k"] / (AIR["rho"] * AIR["alpha"])
K_FIN = 167.0
CHUNK, MAX_ITER, TOL = 200, 4000, 1e-4   # convergence: relative change of q per chunk

tag = sys.argv[1]
is3d = tag.startswith("3D_")
N = int(tag.split("_N")[1].split("_")[0])
H_mm = int(tag.split("H")[1].split("_")[0])
# 2D: Fluent reports W per metre of depth -> x L.  3D quarter model -> x 4.
FACTOR = 4.0 if is3d else L
FAR = ["far_r", "far_z"] if is3d else ["far_field"]
table = pd.read_csv(EXP / "paper_data" / "kim2013_table2.csv")
rows = table[(table.N == N) & (table.H_mm == H_mm)]
dTs = [float(x) for x in sys.argv[2:]] or list(rows.dT_K)

solver = connect()
s = solver.settings
s.file.read_case(file_name=rf"{RUN}\cases\{tag}\mesh.msh")

# ---- physics
s.setup.models.energy.enabled = True
s.setup.models.viscous.model = "laminar"
oc = s.setup.general.operating_conditions
oc.gravity.enable = True
oc.gravity.components = [0.0, -9.81, 0.0] if is3d else [0.0, -9.81]
oc.operating_temperature = T_AMB
air = s.setup.materials.fluid["air"]
air.density.option = "boussinesq"
air.density.value = AIR["rho"]
air.viscosity.value = AIR["mu"]
air.specific_heat.value = AIR["cp"]
air.thermal_conductivity.value = AIR["k"]
air.therm_exp_coeff.value = AIR["beta"]
s.setup.materials.solid["aluminum"].thermal_conductivity.value = K_FIN

bc = s.setup.boundary_conditions
for name in FAR:
    bc.pressure_outlet[name].thermal.backflow_total_temperature.value = T_AMB
# support_wall (Teflon block, 3D only) keeps Fluent's default: adiabatic wall

# ---- numerics
m = s.solution.methods
m.p_v_coupling.flow_scheme = "Coupled"
m.spatial_discretization.discretization_scheme = {
    "pressure": "body-force-weighted", "mom": "second-order-upwind", "temperature": "second-order-upwind"}
res = s.solution.monitor.residual
res.options.criterion_type = "none"      # stop on the heat-rate criterion below instead

rd = s.solution.report_definitions.flux
for name, zones in (("q_base", ["base_wall", "fin_root"]), ("q_far", FAR)):
    if name not in rd.keys():
        rd.create(name)
    rd[name].report_type = "flux-heattransfer"
    rd[name].boundaries = zones


def q(name):
    out = s.solution.report_definitions.compute(report_defs=[name])
    return float(list(out[0].values())[0][0])


s.solution.initialization.defaults["temperature"] = T_AMB
s.solution.initialization.standard_initialize()

results = []
for dT in dTs:
    T_w = T_AMB + dT
    for wall in ("base_wall", "fin_root"):
        th = bc.wall[wall].thermal
        th.thermal_condition = "Temperature"
        th.temperature.value = T_w
    q_old, it = None, 0
    q_prev = q("q_base")
    while it < MAX_ITER:
        s.solution.run_calculation.iterate(iter_count=CHUNK)
        it += CHUNK
        q_new = q("q_base")
        # Fluent reports iterate errors (e.g. "uninitialized flow field") without raising;
        # a bit-identical heat rate after a whole chunk means no iteration was performed.
        if q_new == q_prev:
            raise RuntimeError(f"{tag} dT={dT}: heat rate unchanged after {CHUNK} iterations "
                               "- Fluent did not iterate")
        q_prev = q_new
        if q_old is not None and abs(q_new - q_old) <= TOL * abs(q_new):
            break
        q_old = q_new
    q_far = q("q_far")
    r = dict(tag=tag, N=N, H_mm=H_mm, dT_K=dT, iterations=it, converged=it < MAX_ITER,
             q_model=q_new, q_far_model=q_far, balance_pct=(q_new + q_far) / q_new * 100,
             q_W=q_new * FACTOR, Rth_cfd=dT / (q_new * FACTOR))
    results.append(r)
    print(json.dumps(r))

out_dir = Path(RUN) / "cases" / tag
s.file.write_case_data(file_name=str(out_dir / f"{tag}_dT{dTs[-1]:g}.cas.h5"))
pd.DataFrame(results).to_csv(out_dir / "results.csv", index=False)

# temperature contour in the GUI
g = s.results.graphics
if "temp" not in g.contour.keys():
    g.contour.create("temp")
g.contour["temp"].field = "temperature"
g.contour["temp"].surfaces_list = g.contour["temp"].surfaces_list.allowed_values()
g.contour["temp"].display()
