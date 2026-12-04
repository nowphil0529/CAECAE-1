# D01~D23 대기열 작업 파일

M00 기본 메시 규칙(계획 3.2, 2026-12-04 확정)으로 만든 정식 파일이다.
- 단면 요소 크기 1.25 mm
- 핀 두께 max(2, ⌈t/1.25⌉)칸
- 모든 모서리에 같은 크기를 Hard로 준다
- 한도를 넘으면 3.3절대로 처리한다

설명은 [scripts/D_design/README.md](../../scripts/D_design/README.md)에 있다.

넣기 전에 계획 6.1 표에서 그 행을 `[해석중] 이름 날짜 (queue: <작업 id>)`로 바꿔 push한다(계획 0.3). 그다음 넣는다.

```powershell
powershell -ExecutionPolicy Bypass -File C:\cfdwork\CAECAE-1\system\add_jobs.ps1 -Path C:\cfdwork\CAECAE-1\jobs_src\D\
```
