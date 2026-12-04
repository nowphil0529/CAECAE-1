# D22_H50_t6.6_N9_all 메모

- 경우: H 50 mm, t 6.6 mm, 손계산 N9, 메시 1.25 mm / 핀 두께 2 칸
- 돌린 N: 8, 9, 11, 통과 최소 N: 9

- 모달 유효 질량: solver printed participation factors for HI [0, 4] only (no HI 1)
- 메시: 기본 규칙(1.25 mm / 6 cells) 대신 1.25 mm / 2 cells, 1.5625 mm / 2 cells 사용 (절점 한도 또는 메시 실패, 계획 3.3).

## 정리할 때 추가 (organize_d_result.ps1)

- Tmax 위치(N9): 벽 안쪽 면, 뒤 끝(z = 60.5 mm, 단열인 뒤 끝면 쪽) (r 24.75 mm, z 60.5 mm)
- 쓴 메시: 1.25 mm / 2 cells, 1.5625 mm / 2 cells (기본 규칙: 1.25 mm, 핀 두께 max(2, ⌈t/1.25⌉)칸, 모든 모서리 Hard)
- 가장 낮은 핀 모드: 조화 지수 4, 핀 끝/벽 변위 비 12.7. 조화 지수별 가장 낮은 핀 모드 범위 1,360~1,593 Hz. 판 식 f = 798.8e3·t/H² = 2,109 Hz 대비 -35.5 %.
- 모드 모양: 1차 굽힘. 이웃 핀이 원주 방향으로 휘고, 진폭이 둘레를 따라 4번 오르내림(조화 지수 4). 벽도 같이 움직임
- 메시 재확인(계획 3.2, 체크리스트 D-4): 하지 않음. 1.25 mm 메시는 진동수를 약 0.4 % 높게 준다(M00). 더 촘촘한 메시는 더 낮은 값을 주므로 탈락 판정은 바뀌지 않는다.
- Workbench 프로젝트(올리지 않음): LAPTOP-HOQ2L9QL 노트북 C:\cfdwork\cae-worker\work\D22_H50_t6.6_N9_all\<thermal|modal>_N<N>\wb_project\d_step.wbpj. S01·리포트 그림이 끝날 때까지 지우지 않는다(체크리스트 0-3).
- 온도 그림 색 범위 고정(25~100 °C, 체크리스트 D-1): 아직 없음. 최경량안 후보와 가장 무거운 통과안은 S01 때 다시 찍는다.
- N별 메시: 이 작업의 결과에는 N별 메시 기록이 없다(2026-12-04 이후 작업부터 자동 기록). 성빈 노트북(LAPTOP-HOQ2L9QL) C:\cfdwork\cae-worker\work\D22_H50_t6.6_N9_all\<단계>\mech_result.json의 mesh_size_used, fin_t_div_used에 있다. 대체 규칙(더 거친 메시)은 진동수를 더 높게 줄 수 있지만, 1,360 Hz는 기준보다 18 % 낮아 탈락 판정은 바뀌지 않는다.
