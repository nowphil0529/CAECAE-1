# D01~D23 대기열 작업 파일

**지금 파일은 임시 메시 규칙(1.25 mm, 핀 두께 2칸)으로 만든 것이다. 대기열에 넣어도 돌지 않고 바로 멈춘다(`provisional: true`).**

M00이 끝나 기본 메시 규칙이 정해지면 다시 만든 뒤 넣는다. 방법과 설명은 [scripts/D_design/README.md](../../scripts/D_design/README.md)에 있다.

```powershell
powershell -ExecutionPolicy Bypass -File C:\cfdwork\CAECAE-1\scripts\D_design\make_d_jobs.ps1 -SizeMm <M00 값> -FinTDiv <M00 값> -MeshNote "M00 기본 메시 규칙"
```
