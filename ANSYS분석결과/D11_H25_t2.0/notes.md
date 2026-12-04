# D11_H25_t2.0_N17_all 메모

- 경우: H 25 mm, t 2 mm, 손계산 N17, 메시 1.25 mm / 핀 두께 2 칸
- 돌린 N: 16, 17, 19, 통과 최소 N: 17

- 모달 유효 질량: solver printed participation factors for HI [0, 4, 8] only (no HI 1)
- N별 메시: 열 N16: 1.25 mm / 2칸 (21385 절점); 열 N17: 1.25 mm / 2칸 (21295 절점); 열 N19: 1.25 mm / 2칸 (18873 절점); 모달 N17: 1.5625 mm / 2칸 (11910 절점)
- 메시: 기본 규칙(1.25 mm / 2 cells) 대신 1.25 mm / 2 cells, 1.5625 mm / 2 cells 사용 (절점 한도 또는 메시 실패, 계획 3.3).

## 정리할 때 추가 (organize_d_result.ps1)

- Tmax 위치(N17): 벽 안쪽 면, 뒤 끝(z = 60.5 mm, 단열인 뒤 끝면 쪽) (r 24.75 mm, z 60.5 mm)
- 쓴 메시: 1.25 mm / 2 cells, 1.5625 mm / 2 cells (기본 규칙: 1.25 mm, 핀 두께 max(2, ⌈t/1.25⌉)칸, 모든 모서리 Hard)
- 가장 낮은 핀 모드: 조화 지수 0, 핀 끝/벽 변위 비 15.5. 조화 지수별 가장 낮은 핀 모드 범위 2,411~2,547 Hz. 판 식 f = 798.8e3·t/H² = 2,556 Hz 대비 -5.7 %.
- Workbench 프로젝트(올리지 않음): LAPTOP-HOQ2L9QL 노트북 C:\cfdwork\cae-worker\work\D11_H25_t2.0_N17_all\<thermal|modal>_N<N>\wb_project\d_step.wbpj. S01·리포트 그림이 끝날 때까지 지우지 않는다(체크리스트 0-3).
- 온도 그림 색 범위 고정(25~100 °C, 체크리스트 D-1): 아직 없음. 최경량안 후보와 가장 무거운 통과안은 S01 때 다시 찍는다.
