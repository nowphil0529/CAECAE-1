"""Experiment 02b: rebuild the progress README from the finished cases and the running case's log.

Reads results/exp02b_cases.csv (rows written by run_rad_case.py), the Experiment 02 no-radiation results
(Experiment_02_Kim2013/results/cfd3d_vs_experiment.csv), and the per-case convergence logs in the run folder
(~/ansys-work/exp02b_run/cases/3D_H20_N<N>/run_log.txt, copied to results/run_log_N<N>.txt).
Writes Experiment_02b_Radiation/README.md. Errors are only computed for finished cases.

Usage: python update_progress.py
"""
import csv
import shutil
import time
from pathlib import Path

EXP = Path(__file__).resolve().parents[1]
ROOT = EXP.parent
RUN = Path.home() / "ansys-work" / "exp02b_run" / "cases"
ORDER = [(18, 32.4), (72, 31.8), (36, 32.0), (9, 32.6), (12, 32.0)]     # run order
JUDGED = {9, 12, 18, 36}                                                # N72 = reference only
TOL = 10.0

exp02 = {}
with open(ROOT / "Experiment_02_Kim2013" / "results" / "cfd3d_vs_experiment.csv", newline="") as fh:
    for r in csv.DictReader(fh):
        if r["H_mm"] == "20":
            exp02[(int(r["N"]), float(r["dT_K"]))] = r

done = {}
p = EXP / "results" / "exp02b_cases.csv"
if p.exists():
    with open(p, newline="") as fh:
        for r in csv.DictReader(fh):
            done[int(r["N"])] = r


def last_line(N):
    """Copy the case's run log into results/ and return its last iteration line (or None)."""
    src = RUN / f"3D_H20_N{N}" / "run_log.txt"
    if not src.exists():
        return None
    dst = EXP / "results" / f"run_log_N{N}.txt"
    shutil.copyfile(src, dst)
    text = src.read_text(encoding="utf-8")
    its = [ln.strip() for ln in text.splitlines() if "] it " in ln]
    last = its[-1] if its else "설정 / 첫 200회 반복 중"
    return ("STOPPED " + last) if "STOPPED by user" in text else last


rows = []
for N, dT in ORDER:
    ref = exp02[(N, dT)]
    q_exp, q_norad = float(ref["q_exp_W"]), float(ref["q_cfd_W"])
    status = "대기"
    q_eps = q_rad = err = verdict = it = bal = mins = ""
    log = last_line(N)
    if N in done:
        r = done[N]
        q = float(r["q_eps01_W"])
        e = (q - q_exp) / q_exp * 100
        q_eps, q_rad, err = f"{q:.3f}", f"{float(r['q_rad_W']):.3f}", f"{e:+.1f}"
        it, bal = r["it_eps01"], f"{float(r['bal_eps01_pct']):.4f}"
        mins = r["min_eps01"]
        verdict = ("합격" if abs(e) <= TOL else "불합격") if N in JUDGED else "참고"
        status = "완료"
    elif log is not None and log.startswith("STOPPED "):
        status = f"중단 (사용자 요청, 수렴 전): {log[8:]}"
    elif log is not None:
        status = f"계산 중: {log}"
    rows.append((N, dT, q_exp, q_norad, q_eps, q_rad, err,
                 "판정" if N in JUDGED else "참고", verdict, it, bal, mins, status))

n_judged_done = sum(1 for r in rows if r[7] == "판정" and r[8])
fails = [r[0] for r in rows if r[8] == "불합격"]
if n_judged_done < 4:
    overall = f"아직 판정 전 (판정 케이스 4개 중 {n_judged_done}개 완료)."
elif fails:
    overall = f"불합격: N {', '.join(map(str, fails))} 이(가) ±10 % 밖."
else:
    overall = "합격: 판정 케이스 4개(N 9, 12, 18, 36) 모두 ±10 % 이내."

lines = [
    "# 실험 02b: Kim et al. (2013) 재현에 표면 복사(방사율 0.1) 추가",
    "",
    f"_진행 상황 페이지입니다. `scripts/update_progress.py`가 자동으로 다시 만듭니다 "
    f"(마지막 갱신 {time.strftime('%Y-%m-%d %H:%M')}). 정식 보고서(Experiment_02b_Report.md)는 5개 케이스가 "
    "모두 끝난 뒤 작성합니다._",
    "",
    "실험 02와 다른 점은 **표면 복사(DO 모델, 공기에 닿는 면의 방사율 0.1)** 하나뿐입니다. 형상, 메시"
    "(1/4 모델 527,472셀), 물성, 층류·Boussinesq 공기, 등온 원통, 솔버, 수렴 기준은 실험 02와 같습니다. "
    "H = 20 mm, ΔT ≈ 32 K, N = 9, 12, 18, 36, 72.",
    "",
    "- q_CFD = 1/4 모델 Fluent 열전달량 × 4, 오차 = (q_CFD − q_exp) / q_exp × 100",
    "- 합격 기준: N 9, 12, 18, 36에서 |오차| ≤ 10 %. N 72는 참고 케이스(판정 안 함)",
    "- '복사 없음' 열은 실험 02 결과입니다. N 18은 여기서 복사 없이도 다시 풀어 같은 값(6.408 W)을 확인했고, "
    "나머지 케이스는 사용자 요청으로 복사 없는 계산을 생략했습니다.",
    "- 수렴: 200회 반복 동안 열전달량 변화 ≤ 0.01 % 그리고 열 균형 ≤ 0.1 %",
    "",
    "| N | ΔT [K] | q_exp [W] | q_CFD 복사 없음 [W] | q_CFD ε 0.1 [W] | 그중 복사 [W] | 오차 [%] "
    "| 구분 | 판정 | 반복 | 열 균형 [%] | 시간 [분] | 상태 |",
    "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
]
for r in rows:
    lines.append("| " + " | ".join(str(x) for x in r) + " |")
lines += ["", f"**종합 판정:** {overall}", "",
          "파일: `results/exp02b_cases.csv` (끝난 케이스), `results/run_log_N<N>.txt` (케이스별 수렴 기록), "
          "`scripts/` (메시·케이스·캠페인 스크립트)"]
(EXP / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(overall)
