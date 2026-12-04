# D14c_H30_t2.9_N14_tet 메모

- 경우: H 30 mm, t 2.9 mm, 손계산 N15, 메시 1.25 mm / 핀 두께 2 칸
- 돌린 N: 14, 통과 최소 N: 14

- D14 재실행: N14 고정 (열해석 N13 탈락 103.49 °C, N14 통과 99.01 °C: yuun 2025 R2 첫 시도와 nowphil0529 2026 R1 로컬 실행에서 같음). 모달 N14 메시가 순환대칭 면 맞춤에서 NotSolved(1.25 mm / 3칸)라 D14b(D10b와 같은 메시 후보)에서 두 번째 후보 MultiZone 1.25 mm / 2칸 메시 생성이 멈춰(응답·CPU 없음, 두 노트북에서 같음) 사면체 메시만으로 다시 돌림 (D10b 마지막 단계와 같은 방법).
- 모달 유효 질량: solver printed participation factors for HI [0, 2, 4, 6] only (no HI 1)
- N별 메시: 열 N14: 1.25 mm / 3칸 (29562 절점); 모달 N14: 1.25 mm / 3칸 (54622 절점)
- 메시: 기본 규칙(1.25 mm / 3 cells) 대신 1.25 mm / 3 cells, 1.25 mm / 3 cells (tetrahedra) 사용 (절점 한도 또는 메시 실패, 계획 3.3).

## 정리할 때 추가 (organize_d_result.ps1)

- Tmax 위치(N14): 벽 안쪽 면, 뒤 끝(z = 60.5 mm, 단열인 뒤 끝면 쪽) (r 24.75 mm, z 60.5 mm)
- 쓴 메시: 1.25 mm / 3 cells, 1.25 mm / 3 cells (tetrahedra) (기본 규칙: 1.25 mm, 핀 두께 max(2, ⌈t/1.25⌉)칸, 모든 모서리 Hard)
- 가장 낮은 핀 모드: 조화 지수 0, 핀 끝/벽 변위 비 11.5. 조화 지수별 가장 낮은 핀 모드 범위 2,257~2,439 Hz. 판 식 f = 798.8e3·t/H² = 2,574 Hz 대비 -12.3 %.
- Workbench 프로젝트(올리지 않음): JAEPHIL 노트북 C:\cfdwork\cae-worker\work\D14c_H30_t2.9_N14_tet\<thermal|modal>_N<N>\wb_project\d_step.wbpj. S01·리포트 그림이 끝날 때까지 지우지 않는다(체크리스트 0-3).
- 온도 그림 색 범위 고정(25~100 °C, 체크리스트 D-1): 아직 없음. 최경량안 후보와 가장 무거운 통과안은 S01 때 다시 찍는다.
