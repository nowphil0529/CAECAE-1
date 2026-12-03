# CAECAE에서 가져온 참고 스크립트

출처: nowphil0529/CAECAE, main 커밋 `4da5b5d`(2026-12-04). 핀 하우징 CAE 프로젝트(실험 01~10).

- **원본 그대로 복사했다.** 고치지 않는다. 새 작업 스크립트는 여기서 복사해 `templates/`나 각 실험 폴더에서 고친다.
- 경로가 `C:\cfdwork\fin-housing-cae`, `Experiment_xx` 기준으로 적혀 있으므로 그대로는 돌지 않는다.
- 결과값, 그림, 보고서는 가져오지 않았다(연구 내용이 다름). 필요하면 원래 저장소에서 본다.

## 무엇을 어디에 쓰나

| 폴더 / 파일 | 무엇 | 새 시스템에서 쓸 곳 |
|---|---|---|
| **Workbench 정적·모달 (가장 다듬어진 묶음)** | | |
| `Experiment_09_Workbench_Cyclic/scripts/wb_geometry_exp09.wbjn` + `sc_sector_geometry.py` | Workbench에서 SpaceClaim을 열어 형상 생성, STEP 저장. 매개변수는 파일로 넘김 | 형상 작업 |
| `Experiment_09_.../wb_exp09.wbjn` + `mech_exp09.py` | 순환 대칭 모달. 재료, 메시, 조화 지수, APDL 조각으로 진동수 목록 출력 | 모달 작업 |
| `Experiment_09_.../wb_static_exp09.wbjn` + `mech_static_exp09.py` | 열응력 정적 해석, APDL 조각으로 위치별 값 추출 | 정적 작업 |
| `Experiment_09_.../run_p7.ps1`, `run_p8.ps1`, `make_all27.py` | 여러 설계를 차례로 돌리고 표로 모으는 캠페인 | 작업자의 "ANSYS 실행" 부분, 결과 합치기 작업 |
| `Experiment_10_.../B_*` | 실험 09 정적 파이프라인의 최신판. **메시 실패 판정(`ObjectState`), 이전 결과 CSV 삭제 후 풀기, 해석 상태 `Done` 확인**이 들어 있다 | 무인 실행 스크립트의 기준 (자동 검사 방식) |
| `Experiment_10_.../A_mech_static.py` | 솔버 단위를 N·mm로 명시하는 코드, 축 방향 Bias | 다른 노트북 기본 단위 문제 |
| **Fluent (PyFluent)** | | |
| `Experiment_02_Kim2013/scripts/fl_session.py` | Fluent 세션 켜기·접속·끄기 (`server_info.txt`는 비밀번호 파일, 올리지 않음) | Fluent 작업 |
| `Experiment_02_.../make_meshes3d.py`, `finned_cylinder_mesh3d.py` | 메시 생성 | Fluent 메시 작업 |
| `Experiment_02_.../run_case.py`, `run_campaign.ps1` | 케이스 하나 계산, 여러 케이스 차례로 | Fluent 해석 작업 |
| `Experiment_02b_Radiation/scripts/run_rad_case.py`, `run_campaign.ps1`, `make_meshes.py` | 복사 모델을 켠 Fluent 케이스 | Fluent 해석 작업 |
| `Experiment_02b_.../auto_commit.ps1`, `update_progress.py` | 진행 상황을 README 표로 만들고 주기적으로 자동 커밋 | 현황판, 자동 커밋 |
| **MAPDL** | | |
| `Experiment_05_Modal/scripts/run_fin_modal.py`, `run_modal_campaign.py`, `apdl/fin_modal.inp` | MAPDL 배치 모달과 캠페인 | 버전 비교용 기준 문제 후보 |
| **그림** | | |
| `Report_Figures/clean_wb_images.py` | Workbench 그림 정리 | 결과 그림 |

문서(`docs/caecae/`): `02_how_to_run.md`(설치·실행), `03_troubleshooting.md`(실제로 겪은 문제), `04_symmetry_mesh.md`(대칭 모델과 절점 한도). 이후에 새로 겪은 문제는 `docs/LESSONS.md`.
