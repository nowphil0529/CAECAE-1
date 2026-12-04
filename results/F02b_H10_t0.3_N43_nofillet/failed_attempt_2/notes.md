# F02b_H10_t0.3_N43_nofillet 메모

- 경우: D01 H 10 mm, t 0.3 mm, N43, 필렛 없음. 메시 단계 1.25:2,0.8:3,0.625:4, 조화 지수마다 모드 6 개
- 해석: 열해석 → 열응력(온도 가져오기, 뒤 벽 끝면 고정) → 예응력 모달 + 같은 메시의 예응력 없는 모달
- 응력 경로 4개(길이 중앙 벽 표면, 핀 옆면, 벽 두께, 핀 뿌리 선): levels\L*_path_*.csv
- L1.25 실패: Exception: Modal solve not done (logs\L1.25_*.txt)
- L0.8 실패: Exception: Modal solve not done (logs\L0.8_*.txt)
- L0.625 실패: Exception: Modal solve not done (logs\L0.625_*.txt)
