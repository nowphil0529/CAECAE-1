# 작업자 설치·사용 안내

팀원 노트북에서 해석을 자동으로 받아 돌리는 "작업자"를 설치하고 쓰는 방법이다. 시스템 설계는 [SYSTEM_DESIGN.md](SYSTEM_DESIGN.md)에 있다.

## 1. 설치 (노트북마다 한 번, 10분)

준비물:
- CAECAE-1 초대 수락
- Git for Windows
- ANSYS (Student 2026 R1 또는 2025 R2)

1. 일반 PowerShell 창을 연다(관리자 권한 필요 없음).
2. 저장소를 받는다. 처음이면 브라우저로 GitHub 로그인 창이 뜬다.
   ```powershell
   New-Item -ItemType Directory -Force C:\cfdwork | Out-Null
   git clone https://github.com/nowphil0529/CAECAE-1.git C:\cfdwork\CAECAE-1
   ```
3. 점검을 돌린다.
   ```powershell
   powershell -ExecutionPolicy Bypass -File C:\cfdwork\CAECAE-1\system\setup_check.ps1
   ```
   - `[FAIL]`이 있으면 화살표(->) 아래 안내대로 고치고 다시 돌린다.
   - `-Fix`를 붙이면 다음 세 가지를 자동으로 고친다. 그 밖의 설정은 바꾸지 않는다.
     - Mechanical 언어 설정 (lang=ko → en-us, 백업 남김)
     - 전원 연결 시 절전 "안 함"
     - `C:\cfdwork\tmp` 생성
   - FAIL이 없으면 작업자가 설치된다.
     - 위치: `C:\cfdwork\cae-worker`
     - 이름: GitHub 아이디. 같은 아이디의 두 번째 노트북이면 `아이디-2`
4. Claude Code에게 맡겨도 된다: "C:\cfdwork\CAECAE-1\docs\WORKER_GUIDE.md 읽고 1절대로 설치해줘".

## 2. 켜기, 끄기

| 하고 싶은 것 | 명령 |
|---|---|
| 작업자 켜기 (작은 창으로 뜸) | `powershell -ExecutionPolicy Bypass -File C:\cfdwork\cae-worker\repo\system\start_worker.ps1` |
| 지금 작업만 끝내고 끄기 | `...\system\stop_worker.ps1` |
| 바로 끄기 (작업은 대기열로 돌아가 다른 노트북이 함) | `...\system\stop_worker.ps1 -Now` |
| 현황 보기 | GitHub의 `queue` 브랜치 `STATUS.md`, 또는 `...\system\status.ps1` (누가 무엇을 몇 분째, 끝난 작업의 N_min·온도·진동수·핀 무게, 실패 이유) |

- 노트북을 들고 나가기 전에는 강제 종료하지 말고 `stop_worker.ps1 -Now`를 쓴다.
- 그냥 닫아도 30분 뒤 다른 노트북이 그 작업을 이어받는다. 다만 그동안 시간이 낭비된다.
- 직접 ANSYS를 열어 두면 작업자는 ANSYS 작업을 가져가지 않고 기다린다(학생판은 세션 하나만 허용).
- 작업자가 끄는 ANSYS 프로세스는 자기 작업이 띄운 것뿐이다.
- 로그: `C:\cfdwork\cae-worker\logs\`
- 해석 원본 파일: `C:\cfdwork\cae-worker\work\<작업 id>\`. 저장소에 올라가지 않으며, 공간이 부족하면 지워도 된다.

## 3. 작업 넣기, 검토 (작업 담당자)

```powershell
# 대기열에 넣기 (폴더 안의 *.json 전부). 스크립트는 먼저 main에 push되어 있어야 한다.
...\system\add_jobs.ps1 -Path C:\경로\jobs\
...\system\add_jobs.ps1 -Path C:\경로\jobs\ -WhatIf     # 검사만

# 검토
...\system\review.ps1                       # review / failed 목록
...\system\review.ps1 -Approve id1,id2      # review -> done
...\system\review.ps1 -ApproveAll
...\system\review.ps1 -Requeue id           # failed -> queue (실패 횟수 초기화)
...\system\review.ps1 -Unpause 그룹이름      # 2번 연속 실패로 멈춘 그룹 재개
...\system\review.ps1 -Cancel id            # queue / failed에서 삭제
```

## 4. 작업 파일 형식

```json
{
  "id": "exp11_N24_R4",
  "group": "exp11_mesh",
  "same_version_in_group": true,
  "depends_on": ["exp11_geom_N24"],
  "priority": 2,
  "script": "Experiment_11/scripts/run_static.ps1",
  "params": {"N": 24, "level": "R4"},
  "needs": {"ansys": true, "ansys_versions": ["2026 R1"], "ram_gb": 8, "est_minutes": 20, "timeout_minutes": 60},
  "outputs": ["result.json"],
  "checks": [
    {"key": "status", "equals": "Done"},
    {"key": "nodes", "max": 64000},
    {"key": "wall_mid_max", "target": 95.7, "rel_tol": 0.02},
    {"key": "tip_uy_mm", "nonzero": true}
  ],
  "max_retries": 2
}
```

필드별 설명:
- **필수 필드:** `id`(영문, 숫자, `_ . -`만), `script`(저장소 루트 기준 경로)
- **우선순위:** `priority`는 작을수록 먼저 한다(기본 5).
- **의존 관계:** `depends_on`에 적은 작업이 review나 done이 되어야 시작한다.
- **같은 버전 묶음:** `same_version_in_group`이면 그룹의 첫 작업을 돌린 ANSYS 버전만 나머지를 가져간다.
- **필요 조건:** `needs.ansys`가 true면 ANSYS가 있는 노트북만 가져간다. `ansys_versions`로 버전을, `ram_gb`로 메모리를 제한한다.
- **시간 제한:** `timeout_minutes`를 넘으면 작업을 종료하고 실패로 처리한다(기본 120분).
- **재시도:** 실패하면 `max_retries`번까지 다시 대기열로 돌아간다. 그다음은 failed로 간다.
- **묶음 자동 멈춤:** 같은 그룹에서 2번 연속 실패하면 그룹이 자동으로 멈춘다.

## 5. 작업 스크립트 규칙

작업자는 이렇게 실행한다.

```
powershell -File <script> -JobFile <work\id\job.json> -OutDir <work\id\out> -WorkDir <work\id>
```

**스크립트가 할 일**
- `params`는 `-JobFile`에서 읽는다.
- ANSYS 작업 폴더는 `-WorkDir` 아래에 둔다.
- 결과를 `-OutDir\result.json`에 쓴다. 키와 값만 있는 JSON이며, `checks`가 이 값을 검사한다.
- 저장소에 올릴 작은 파일(CSV, 그림, 로그)은 `-OutDir`에 둔다. 20 MB가 넘는 파일은 올리지 않는다.
- 끝나면 `exit 0`. 실패면 0이 아닌 값으로 끝낸다.

**작업자가 주는 환경 변수**

| 변수 | 내용 |
|---|---|
| `CAE_ANSYS_ROOT` | 예: `C:\Program Files\ANSYS Inc\ANSYS Student\v261` |
| `CAE_ANSYS_CODE` | 예: `261` |
| `CAE_ANSYS_NAME` | 예: `2026 R1` |
| `CAE_CORES` | 코어 수 |
| `CAE_WORKER` | 작업자 이름 |
| `TEMP` / `TMP` | 한글 사용자 이름이면 `C:\cfdwork\tmp` |

**작업자가 대신 하는 일**
- **결과 인정 조건:** 다음을 모두 통과해야 결과로 인정한다.
  - 종료 코드가 0
  - `result.json`이 이번 실행에서 새로 생겼음
  - `outputs`의 파일이 모두 있음
  - `checks` 통과
- **결과 저장:**
  - 통과한 결과는 `results/<id>/`에 커밋한다.
  - 실패한 시도는 `results/<id>/failed_attempt_<n>/`에 로그만 커밋한다.
- **실행 기록:** 각 결과 폴더에 `run_meta.json`을 남긴다. 작업자 이름, ANSYS 버전, 실행에 쓴 스크립트의 main 커밋, 걸린 시간, 검사 결과가 들어 있다.

예시: `templates/test/mapdl_cantilever.ps1`(MAPDL 외팔보, 이론해 비교), `templates/test/sleep_job.ps1`(ANSYS 없는 시험 작업).
