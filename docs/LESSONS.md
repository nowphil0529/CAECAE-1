# 교훈 모음 (무인 병렬 실행용)

기본은 `docs/caecae/03_troubleshooting.md`(CAECAE 실험 01~09에서 겪은 문제)다. 여기에는 그 뒤(실험 02b, 10)에 새로 겪은 것과, 무인 시스템을 만들 때 꼭 반영할 것을 적는다.

## 1. 무인 실행에서 결과가 틀리게 나오는 경우 (자동 검사에 반드시 넣을 것)

| 사례 | 무슨 일이 있었나 | 검사 |
|---|---|---|
| 메시 실패인데 해석이 돎 | Mechanical이 메시를 못 만들었는데 풀이가 진행됐고, 작업 폴더에 남아 있던 **이전 단계의 결과 CSV**를 읽어 같은 값이 보고됨(실험 10) | 풀기 전에 결과 파일 삭제 → 이번 실행에서 새로 생겼는지 확인 |
| 메시 실패를 성공으로 읽음 | Mechanical은 같은 메시지를 다시 띄우지 않아서, 새 메시지만 보면 두 번째 실패부터 "오류 없음"으로 보임 | 메시지가 아니라 `mesh.ObjectState == "Solved"`로 판정 |
| 해석 상태 | — | `Solution.Status == "Done"`이고 `solve.out`에 RUN COMPLETED |
| 값이 0으로 나옴 | 다른 노트북의 Mechanical 기본 단위가 m·Pa라서 mm 좌표로 고른 범위가 비어 값 0(실험 10 A) | 솔버 단위를 N·mm로 명시. 핵심 값이 0이면 실패 처리 |
| 위치 선택이 비어 값 0 | 메시에 따라 z = 50 절점 평면이 49.998 mm에 생김(Bias 메시) | 허용 오차를 메시 크기에 맞춤. 0이면 실패 처리 |
| `*GET`이 0을 돌려줌 | 경고 "*GET is listing an unprocessed ..." | 0인 값은 결과로 쓰지 않음 |
| 절점 한도 초과로 멈춤 | 순환 대칭은 조각 6.4만 절점을 넘으면 오류 창 없이 "Solving"에서 계속 기다림 | 메시 뒤 절점 수 검사, 작업 시간 제한(timeout) |
| Fluent 반복이 조용히 실패 | `iterate`가 오류를 내도 예외가 안 남 | 반복 전후 값이 같으면 실패 |

## 2. 노트북 환경 (설치 점검 스크립트에 넣을 것)

| 항목 | 내용 |
|---|---|
| 한글 사용자 이름 | TEMP/TMP를 영어 경로(`C:\cfdwork\tmp`)로. 안 하면 SpaceClaim 라이선스 오류 |
| Fluent | 한글 사용자 이름이면 `USERPROFILE`도 영어 경로로 바꿔 실행 |
| Mechanical 언어 | `%APPDATA%\Ansys\v261\languagesettings.txt`가 `lang=ko`면 Mechanical이 켜지자마자 꺼짐 → `lang=en-us` (버전 폴더 v252도 확인) |
| SpaceClaim | 단독 실행 대신 Workbench에서 열어야 라이선스가 잡힌 노트북이 있음 |
| 라이선스 | 학생판은 해석 세션 하나만. 남은 `ANSYS261.exe`, `AnsysWBU.exe`, `SpaceClaim.exe`, `fl*.exe`를 작업마다 정리 |
| 남은 프로세스 | 강제 종료 뒤에는 프로젝트 폴더 `.lock` 삭제 |
| GitHub push | 이 노트북에서는 Claude Code 안에서 push하면 로그인 창이 안 떠서 실패. 별도 PowerShell 창에서 `GCM_INTERACTIVE=auto`로 push. 작업자 스크립트는 처음부터 별도 창(또는 저장된 토큰)으로 |

## 3. Mechanical / SpaceClaim 스크립트 (실험 10에서 추가)

- MultiZone의 `SurfaceMeshMethod`, `SourceTargetSelection`은 이 API에서 enum이 아니라 정수(0 Program Controlled, 1 Uniform, 2 Pave).
- MultiZone + 영향 구(Sphere of Influence)
  - 끝면(스윕 시작 면)의 단면만 세분화되고 길이 방향은 그대로다. 끝면 근처를 세분화하려면 축 방향 Bias가 필요하다(실험 10 A).
  - Pave는 세분화를 조금만 해도 실패했다. Program Controlled는 R/4까지 됐다. 같은 세션에서 여러 단계를 이어서 메시하면 순서에 따라 결과가 달라져서 **단계마다 새 세션**으로 돌렸다.
- Mechanical의 `GeoFace.Area`, 부피는 화면용 삼각형 분할 기준의 근사값이다(원호를 현으로 자름). 형상 확인은 SpaceClaim의 정확한 값으로 한다.
- 이름 붙인 선택(Named Selection)은 솔버에 APDL 컴포넌트로 넘어간다(`CMSEL,S,이름`).
- 사이클릭 정적 해석에서도 솔버 절점은 메시 절점의 2배다.
- 매번 나오지만 결과에 영향 없던 메시지: `Invalid "Geometry"`, 강체 운동 경고. 이론값과 맞는지로 확인했다.

## 4. 운영

- PowerShell `Set-Content -Encoding UTF8`은 BOM을 붙인다(README가 깨짐). `[IO.File]::WriteAllText(경로, 내용, (New-Object Text.UTF8Encoding $false))`를 쓴다.
- git이 LF를 CRLF로 바꾼다. 문자열 치환으로 스크립트를 고치는 자동화는 줄바꿈 차이로 조용히 실패할 수 있다(치환 뒤 바뀌었는지 확인).
- Fluent를 반복 도중에 멈추면 세션이 멈출 수 있다. 정리(프로세스 종료) 후 새로 띄운다.
- 실험 10의 두 노트북 분담: 서로 다른 파일 접두사(`A_`, `B_`)로 써서 충돌이 없었다. 새 시스템의 "작업 id별 폴더"와 같은 생각이다.
