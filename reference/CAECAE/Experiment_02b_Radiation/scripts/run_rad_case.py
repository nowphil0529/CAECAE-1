"""Experiment 02b: one Kim et al. (2013) heat sink (3D quarter model, H = 20 mm), first WITHOUT radiation
(Experiment 02 set-up, solved from scratch because the Experiment 02 .dat files are not on this laptop),
then with surface radiation, emissivity 0.1, continued from that solution.

Usage: python run_rad_case.py <N> <dT_K>
Appends one row to Experiment_02b_Radiation/results/exp02b_cases.csv and writes the case/data files to
~/ansys-work/exp02b_run/cases/3D_H20_N<N>/.

Unchanged from Experiment_02_Kim2013/scripts/run_case.py (copied verbatim below): mesh, laminar,
Boussinesq air with the paper's properties, Al6061 fins k = 167, base cylinder (base_wall, fin_root)
isothermal at T_amb + dT, support_wall adiabatic, far field pressure outlets at T_amb = 298.15 K,
Coupled / body-force-weighted / second-order upwind, standard initialisation at T_amb, 200-iteration
chunks. Added (radiation only, code from Experiment_03 run_housing_rad.py): discrete ordinates 3x3 /
pixels 3x3, air absorption 0, fin solid does not participate (opaque), internal emissivity 0.1 on every
wall that faces the air (base_wall, fin_interface and its shadow, support_wall as in Experiment 03),
far boundaries left at the Fluent default (black, emissivity 1, at the boundary temperature T_amb).
Convergence (task 02b section 6): heat-rate change <= 0.01 % per 200 iterations AND heat balance
(cylinder + fins vs far boundaries) <= 0.1 %.
"""
import csv
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[2] / "Experiment_02_Kim2013" / "scripts"))
from fl_session import connect  # noqa: E402

EXP = HERE.parents[1]
RUN = Path.home() / "ansys-work" / "exp02b_run"
OUT_CSV = EXP / "results" / "exp02b_cases.csv"
EPS = 0.1
L = 0.050
T_AMB = 298.15
AIR = dict(k=0.026, nu=1.6e-5, alpha=2.23e-5, beta=0.0033, rho=1.165)
AIR["mu"] = AIR["nu"] * AIR["rho"]
AIR["cp"] = AIR["k"] / (AIR["rho"] * AIR["alpha"])
K_FIN = 167.0
CHUNK, MAX_ITER = 200, 6000
TOL_Q, TOL_BAL = 1e-4, 0.1          # 0.01 % heat-rate change per chunk, 0.1 % heat balance
FACTOR = 4.0                        # quarter model
FAR = ["far_r", "far_z"]

N, dT = int(sys.argv[1]), float(sys.argv[2])
# User request (after N18): skip the no-radiation solve; the no-radiation column of the summary takes the
# Experiment 02 values (results/cfd3d_vs_experiment.csv). Pass --with-norad to run it again as for N18.
WITH_NORAD = "--with-norad" in sys.argv[3:]
tag = f"3D_H20_N{N}"
case_dir = RUN / "cases" / tag
LOG = case_dir / "run_log.txt"


def log(msg):
    print(msg, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(msg + "\n")


solver = connect()                  # keep the session object alive
s = solver.settings
s.file.read_case(file_name=str(case_dir / "mesh.msh"))

# ---------------- Experiment 02 set-up (run_case.py, unchanged) ----------------
s.setup.models.energy.enabled = True
s.setup.models.viscous.model = "laminar"
oc = s.setup.general.operating_conditions
oc.gravity.enable = True
oc.gravity.components = [0.0, -9.81, 0.0]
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
m = s.solution.methods
m.p_v_coupling.flow_scheme = "Coupled"
m.spatial_discretization.discretization_scheme = {
    "pressure": "body-force-weighted", "mom": "second-order-upwind", "temperature": "second-order-upwind"}
s.solution.monitor.residual.options.criterion_type = "none"

rd = s.solution.report_definitions.flux
for name, zones, kind in (("q_base", ["base_wall", "fin_root"], "flux-heattransfer"),
                          ("q_far", FAR, "flux-heattransfer")):
    if name not in rd.keys():
        rd.create(name)
    rd[name].report_type = kind
    rd[name].boundaries = zones


def q(name):
    out = s.solution.report_definitions.compute(report_defs=[name])
    return float(list(out[0].values())[0][0])


for wall in ("base_wall", "fin_root"):
    th = bc.wall[wall].thermal
    th.thermal_condition = "Temperature"
    th.temperature.value = T_AMB + dT
s.solution.initialization.defaults["temperature"] = T_AMB
s.solution.initialization.standard_initialize()


def solve(label):
    """Iterate in 200-iteration chunks until the heat rate changes <= 0.01 % and |balance| <= 0.1 %."""
    it, q_old, q_prev = 0, None, q("q_base")
    t0 = time.time()
    while it < MAX_ITER:
        s.solution.run_calculation.iterate(iter_count=CHUNK)
        it += CHUNK
        q_new, q_far = q("q_base"), q("q_far")
        if q_new == q_prev:
            raise RuntimeError(f"{tag} {label}: heat rate unchanged after {CHUNK} iterations - Fluent did not iterate")
        q_prev = q_new
        bal = (q_new + q_far) / q_new * 100
        chg = None if q_old is None else abs(q_new - q_old) / abs(q_new)
        log(f"  [{label}] it {it}: q_base {q_new * FACTOR:.5f} W, q_far {-q_far * FACTOR:.5f} W, "
            f"change {'-' if chg is None else f'{chg * 100:.4f} %'}, balance {bal:.4f} %")
        if chg is not None and chg <= TOL_Q and abs(bal) <= TOL_BAL:
            break
        q_old = q_new
    return dict(iterations=it, converged=it < MAX_ITER, q_W=q_new * FACTOR, balance_pct=bal,
                minutes=(time.time() - t0) / 60)


log(f"=== {tag} dT = {dT} K, start {time.strftime('%Y-%m-%d %H:%M:%S')}")
if WITH_NORAD:
    r0 = solve("no radiation")
    log(f"no radiation: {json.dumps(r0)}")
    s.file.write_case_data(file_name=str(case_dir / f"{tag}_dT{dT:g}_norad.cas.h5"))
else:
    r0 = dict(iterations="", converged=True, q_W=None, balance_pct=None, minutes=None)
    log("no-radiation solve skipped (user request); eps 0.1 solved from the standard initialisation at T_amb")

# ---------------- radiation (Experiment 03 run_housing_rad.py) ----------------
rad = s.setup.models.radiation
rad.model = "discrete-ordinates"
ad = rad.discrete_ordinates.angular_discretization
ad.n_theta_divisions, ad.n_phi_divisions = 3, 3
ad.n_theta_pixels, ad.n_phi_pixels = 3, 3
s.setup.materials.fluid["air"].absorption_coefficient.value = 0.0
s.setup.cell_zone_conditions.solid["fins"].general.participates_in_radiation = False
w = bc.wall
wall_names = list(w.keys())
log(f"walls: {wall_names}")
for name in ("base_wall", "fin_interface", "fin_interface-shadow", "support_wall"):
    w[name].radiation.internal_emissivity.value = EPS
emis = {}
for name in wall_names:
    try:
        emis[name] = float(w[name].radiation.internal_emissivity.value())
    except Exception as ex:      # fin_root faces the solid only
        emis[name] = f"n/a ({type(ex).__name__})"
log(f"internal emissivity after set-up: {emis}")
far_rad = {}
for name in FAR:
    try:
        far_rad[name] = str(bc.pressure_outlet[name].radiation())
    except Exception as ex:
        far_rad[name] = f"n/a ({type(ex).__name__})"
log(f"far boundary radiation settings: {far_rad}")

for name, zones, kind in (("q_far_rad", FAR, "flux-radheattransfer"),
                          ("q_surf_rad", ["base_wall", "fin_interface", "fin_interface-shadow", "support_wall"],
                           "flux-radheattransfer")):
    if name not in rd.keys():
        rd.create(name)
    rd[name].report_type = kind
    rd[name].boundaries = zones

if not WITH_NORAD:
    s.solution.initialization.standard_initialize()     # same initialisation, now with the DO model on
r1 = solve("eps 0.1")
q_far_rad = -q("q_far_rad") * FACTOR
log(f"eps 0.1: {json.dumps(r1)}, radiation through far boundaries {q_far_rad:.5f} W")
s.file.write_case_data(file_name=str(case_dir / f"{tag}_dT{dT:g}_eps0.1.cas.h5"))

def rnd(v, d):
    return "" if v is None else round(v, d)


row = dict(H_mm=20, N=N, dT_K=dT, q_norad_W=rnd(r0["q_W"], 5), it_norad=r0["iterations"],
           bal_norad_pct=rnd(r0["balance_pct"], 5), min_norad=rnd(r0["minutes"], 1),
           q_eps01_W=round(r1["q_W"], 5), q_rad_W=round(q_far_rad, 5), it_eps01=r1["iterations"],
           bal_eps01_pct=round(r1["balance_pct"], 5), min_eps01=round(r1["minutes"], 1),
           converged=r0["converged"] and r1["converged"])
new = not OUT_CSV.exists()
OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
with open(OUT_CSV, "a", newline="") as fh:
    wr = csv.DictWriter(fh, fieldnames=list(row))
    if new:
        wr.writeheader()
    wr.writerow(row)
log(f"RESULT {json.dumps(row)}")
