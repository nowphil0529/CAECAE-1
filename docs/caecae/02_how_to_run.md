# 따라 하기: 설치부터 실험별 실행까지

이 문서대로 하면 저장소의 결과(CSV, 그래프, ANSYS 그림)를 직접 다시 만들 수 있습니다. 원래 작업 환경은 Windows 11 노트북(i5-1235U 4코어, 16 GB)입니다.

---

## 1. 준비

### 1.1 ANSYS Student 2026 R1 설치
- Ansys 홈페이지에서 **ANSYS Student 2026 R1**을 기본 경로에 설치합니다.
  `C:\Program Files\ANSYS Inc\ANSYS Student\v261`
- 스크립트가 이 경로를 그대로 씁니다. 다른 버전이나 경로라면 스크립트 안의 `ANSYS_EXE`, `AWP_ROOT261`, `v261` 경로를 바꿔야 합니다.
- 학생판 한도: 구조해석 약 12.8만 절점, Fluent 약 100만 셀. 이 프로젝트의 모델은 모두 이 안에 들어갑니다.

### 1.2 ⚠️ 한국어 Windows라면 먼저 할 일
Windows 언어가 한국어면 Workbench Mechanical이 열리자마자 꺼집니다. 아래 파일을 열어 `lang=ko`를 `lang=en-us`로 바꿉니다(원본은 백업해 두세요).

```
%APPDATA%\Ansys\v261\languagesettings.txt
```
자세한 내용: [03_troubleshooting.md](03_troubleshooting.md#1-mechanical이-켜지자마자-꺼짐)

### 1.3 Python 환경
스크립트는 가상환경을 `%USERPROFILE%\ansys-work\.venv`에서 찾습니다. 이 위치에 만드세요.

```powershell
py -3.11 -m venv $env:USERPROFILE\ansys-work\.venv
& "$env:USERPROFILE\ansys-work\.venv\Scripts\python.exe" -m pip install -r requirements.txt
```

이후 명령에서 `$py`는 이 Python을 뜻합니다.
```powershell
$py = "$env:USERPROFILE\ansys-work\.venv\Scripts\python.exe"
```

### 1.4 저장소 위치
- **영어로만 된 경로**에 받으세요(예: `C:\Users\<이름>\Desktop\fin-housing-cae`). MAPDL은 한글 경로를 제대로 읽지 못합니다.
- Workbench·SpaceClaim 스크립트는 저장소 위치를 환경변수 `FIN_CAE_ROOT`로 받습니다. 값이 없으면 `바탕화면\fin-housing-cae`를 씁니다.

```powershell
git clone https://github.com/<계정>/fin-housing-cae.git
cd fin-housing-cae
$env:FIN_CAE_ROOT = (Get-Location).Path      # 이 창에서만 유효
```

### 1.5 작업 폴더
Fluent와 MAPDL의 큰 계산 파일은 저장소가 아니라 `%USERPROFILE%\ansys-work\exp0X_run\`에 만들어집니다(스크립트가 자동으로 만듦). 결과 CSV와 그림만 저장소 폴더로 복사됩니다.

### 1.6 규칙: 솔버는 한 번에 하나
학생 라이선스는 해석 세션을 하나만 허용합니다. **Fluent가 켜져 있으면 MAPDL과 Mechanical이 실행되지 않습니다.** Fluent 실험(02, 03, 04, 08)이 끝나면 `fl_session.py stop`으로 꼭 닫으세요.

---

## 2. 실행 순서와 의존 관계

```
01 ──> 01_Workbench (비교에 01 결과 사용)
02 ──> 03 ──> 04 ──> 05 ──> 06 ──> 07
               └──> 08
```

| 실험 | 앞 단계에서 필요한 것 | 대략적인 시간 (4코어 노트북) |
|---|---|---|
| 01 | 없음 | 1분 |
| 01_Workbench | 01 결과 | 5분 |
| 02 | 없음 | 약 6시간 30분 |
| 03 | 02의 Fluent 세션 스크립트 | 1건 25~60분, 복사 포함 시 2배 |
| 04 | 03 스크립트 | 22건, 하루 이상 |
| 05 | 04의 `design_summary.csv` (저장소에 있음) | 54건, 수십 분 |
| 06 | 05의 작업 폴더 결과(비교용) | 10~20분 |
| 07 | 06의 Workbench 프로젝트 | MAPDL 약 3분 + Workbench |
| 08 | 04의 H30·t2·N24 메시 | 8건, 수 시간 |

저장소에 각 실험의 결과가 이미 들어 있으므로, **보고 싶은 실험만 골라서** 돌려도 됩니다. 단, 위 표의 앞 단계 산출물이 작업 폴더에 있어야 합니다.

---

## 3. 실험별 명령

### 실험 01: 단일 핀 열해석 (MAPDL 배치)
```powershell
& $py Experiment_01\scripts\run_exp01.py           # coarse/medium/fine 3단계 메시
& $py Experiment_01\scripts\postprocess_exp01.py   # 이론 비교 표, 그래프
```
- `run_exp01.py`는 메시마다 `run\<메시>\driver.inp`를 만들고 `ANSYS261.exe -b`로 `apdl\exp01_fin_thermal.inp`를 실행합니다.
- 확인: `logs\exp01_fine.out`에 ERROR가 없고, `results\exp01_theory_vs_ansys.csv`의 열량이 2.2172 W 근처면 정상입니다.

### 실험 01_Workbench: 같은 핀을 Workbench로
```powershell
$v = 'C:\Program Files\ANSYS Inc\ANSYS Student\v261'
$e = "$env:FIN_CAE_ROOT\Experiment_01_Workbench"
# 1) SpaceClaim으로 형상 생성 (화면 없이)
& "$v\scdm\SpaceClaim.exe" /RunScript="$e\scripts\sc_fin_geometry.py" /Headless=True /Splash=False /Welcome=False /ExitAfterScript=True
# 2) Workbench 저널: 재료 → 형상 → Mechanical (메시, 경계조건, 해석, 그림)
& "$v\Framework\bin\Win64\RunWB2.exe" -I -R "$e\scripts\wb_exp01.wbjn"
# 3) 이론·MAPDL·Workbench 비교표
& $py "$e\scripts\postprocess_wb.py"
```
- `-I`를 붙이면 Workbench 창이 열린 채로 남아서 결과를 GUI에서 볼 수 있습니다.
- Mechanical 쪽 작업은 `scripts\mech_exp01.py`가 합니다. 저널이 Mechanical을 열고 이 스크립트를 실행합니다.

### 실험 02: Kim 2013 논문 재현 (Fluent)
```powershell
cd Experiment_02_Kim2013\scripts
& $py fl_session.py start 4 3                # Fluent GUI 시작 (프로세서 4개, 3D)
& $py make_meshes3d.py 9 12 18 36 72         # 1/4 모델 메시 → ansys-work\exp02_run\cases\
.\run_campaign.ps1                           # 15건 + 메시 검증 2건 (약 6.5시간)
& $py compare_results.py                     # 논문 Table 2와 비교, 그래프
& $py fl_session.py stop
```
- Fluent는 GUI로 한 번 켜 두고, 각 Python 스크립트가 그 세션에 붙어 명령합니다. 계산 중인 화면을 직접 볼 수 있습니다.
- 메시는 Fluent Meshing이 아니라 **직접 작성한 구조 격자 생성기**(`finned_cylinder_mesh3d.py`)로 만듭니다. 모든 셀이 육면체이고 핀 사이를 촘촘하게 나눕니다([04_symmetry_mesh.md](04_symmetry_mesh.md)).
- 논문 데이터: `paper_data\kim2013_table2.csv`. `check_kim2013_data.py`로 옮겨 적은 값을 검사할 수 있습니다.

### 실험 03: 기준 하우징 (Fluent)
```powershell
cd Experiment_03_Baseline_Housing\scripts
& $py ..\..\Experiment_02_Kim2013\scripts\fl_session.py start 4 3
& $py make_housing_mesh.py 20 2 16                 # H t N → ansys-work\exp03_run\cases\H20_t2_N16\
& $py -u run_housing.py H20_t2_N16                 # 복사 없음 (40 W, 25 °C)
& $py -u run_housing_rad.py H20_t2_N16 0.1         # 방사율 0.1, 위 결과에서 이어서 계산
& $py -u run_housing_rad.py H20_t2_N16 0.2
& $py fl_pictures.py H20_t2_N16                    # 온도 그림
```
- 메시 검증용 성긴 메시: `make_housing_mesh.py 20 2 16 --scale 0.75`
- `run_housing.py <tag> [발열W] [주위°C]`: 인자를 생략하면 40 W, 25 °C입니다.
- 수렴 조건: 200회마다 최고 온도 변화 ≤ 0.01 K이면서 열 수지 오차 ≤ 0.1%. 스크립트가 자동 판정합니다.

### 실험 04: 설계 11개 비교 (Fluent)
```powershell
# Fluent 세션이 켜져 있어야 함 (실험 03 참고)
.\Experiment_04_Design_Study\scripts\run_campaign.ps1     # 복사 없음 11건 → 방사율 0.1 11건
& $py Experiment_04_Design_Study\scripts\collect_results.py
```
- 이미 끝난 케이스는 건너뛰므로 중간에 멈췄다가 다시 실행해도 됩니다.
- 진행 상황: `%USERPROFILE%\ansys-work\exp03_run\exp04_campaign_log.txt`

### 실험 05: 모달 해석 27개 (MAPDL 배치)
```powershell
& $py ..\Experiment_02_Kim2013\scripts\fl_session.py stop   # Fluent를 먼저 닫기
cd Experiment_05_Modal\scripts
& $py run_fin_modal.py            # 단일 핀 검증 (보·판 이론과 비교)
& $py run_modal_campaign.py       # 27개 설계 × (예응력 없음 / 있음)
& $py make_plots.py
& $py view_modes.py H30_t2_N24    # 진동 모양 그림 (--gui 를 붙이면 MAPDL 창에서 보기)
```
- 설계 1개만: `run_housing_modal.py 30 2 24 [--full] [--prestress 74.86]`
  `--full`은 순환 대칭 대신 360° 전체 모델입니다(검증용).

### 실험 06: 추천안 Workbench 모달
```powershell
$v = 'C:\Program Files\ANSYS Inc\ANSYS Student\v261'
$e = "$env:FIN_CAE_ROOT\Experiment_06_Workbench_Modal"
& "$v\scdm\SpaceClaim.exe" /RunScript="$e\scripts\sc_housing_geometry.py" /Headless=True /Splash=False /Welcome=False /ExitAfterScript=True
& "$v\Framework\bin\Win64\RunWB2.exe" -I -R "$e\scripts\wb_exp06.wbjn"
& $py "$e\scripts\compare_mapdl.py"     # 실험 05 작업 폴더 결과와 비교
```
- 계산 뒤 Mechanical에 "unknown error"와 "Solve Required"가 남아도 결과는 정상입니다([03_troubleshooting.md](03_troubleshooting.md)).

### 실험 07: 열응력 (MAPDL + Workbench)
```powershell
cd Experiment_07_Thermal_Stress\scripts
& $py run_campaign.py        # MAPDL 5건: 구속 3종 + 핀 없는 원통(이론 검증) + 촘촘한 메시
& $py make_plots.py
& 'C:\Program Files\ANSYS Inc\ANSYS Student\v261\Framework\bin\Win64\RunWB2.exe' -I -R wb_exp07.wbjn
```
- `wb_exp07.wbjn`은 **실험 06의 Workbench 프로젝트를 복사**해서 Static Structural을 추가하고 Modal에 예응력으로 연결합니다. 실험 06을 먼저 실행해야 합니다.

### 실험 08: 민감도 (Fluent)
```powershell
# Fluent 세션 시작 (실험 03 참고)
.\Experiment_08_Sensitivity\scripts\run_campaign.ps1
& $py Experiment_08_Sensitivity\scripts\collect_results.py
```

---

## 4. GUI에서 결과 보기

| 보고 싶은 것 | 방법 |
|---|---|
| Fluent 계산 화면 | `fl_session.py start`로 켠 Fluent 창에서 계산 중 잔차, 온도 분포를 바로 볼 수 있음 |
| 끝난 Fluent 케이스 | Fluent에서 `ansys-work\exp03_run\cases\<설계>\<설계>.cas.h5` 열기 |
| Workbench 결과 | 실행 후 생기는 `Experiment_0X\wb_project\*.wbpj`를 Workbench로 열기 |
| MAPDL 진동 모양 | `view_modes.py <설계> --gui` |

---

## 5. 내 해석 조건으로 바꾸려면

| 바꿀 것 | 위치 |
|---|---|
| 핀 형상 (Fluent) | `make_housing_mesh.py H t N` 인자 |
| 발열량, 주위 온도 | `run_housing.py <tag> <W> <°C>`, `run_housing_rad.py <tag> <ε> <W> <°C>` |
| 공기 물성, 수렴 기준 | `run_housing.py` 위쪽 상수 (`AIR`, `TOL_T`, `TOL_BAL`) |
| 재료 (진동, 응력) | `Experiment_05_Modal\apdl\housing_modal.inp`, `Experiment_07_Thermal_Stress\apdl\thermal_stress.inp` |
| 설계 목록 | 각 `run_campaign.ps1`의 `$designs`, `$runs` 배열 |
| 하우징 치수 | `housing_mesh3d.py`, `housing_modal.inp`, SpaceClaim 스크립트의 `RIN`, `ROUT`, `L` |
