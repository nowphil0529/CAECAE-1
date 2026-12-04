# D10 H25 t1.7 열해석·모달 결과

| 항목 | 값 |
|---|---|
| 작업ID | D10 |
| 경우 | H25 mm, t1.7 mm, 손계산 N18 → 돌린 N: 17 |
| 해석 종류 | 열해석 (N 찾기), 모달 (N17, 순환 대칭, 조화 지수 0~8, 조화 지수마다 24개) |
| 올린 사람 | nowphil0529 (재필) |
| 해석한 날짜·시각 | 2026-12-05 02:02 ~ 02:14 (걸린 시간 12 분) |
| 올린 날짜 | 2026-12-05 |
| 노트북 / ANSYS 버전 | LAPTOP-HOQ2L9QL (작업자 seongbina02-jpg) / ANSYS Student 2026 R1 |
| 돌린 방법 | queue (D10b_H25_t1.7_N17_modalfix), 원본 `results/D10b_H25_t1.7_N17_modalfix/`, 스크립트 main 4f4a2c4 |
| 판정 | 열 통과 최소 N17 (Tmax 99.53 °C), 모달 통과 (가장 낮은 핀 모드 2,120.5 Hz, 조화 지수 0) |
| 핀 무게 / 하우징 무게 (N17) | 118.0 g / 206.1 g |
| Tmax 위치 | 벽 안쪽 면, 뒤 끝(z = 60.5 mm, 단열인 뒤 끝면 쪽) (r 24.75 mm, z 60.5 mm) |
| 올린 파일 | summary.csv, modes.csv, mesh_quality.csv, images/, notes.md, result.json, run_meta.json |
| 이전 실행에서 가져온 값 | 열 N16 (103.18 °C 탈락), N18 (96.21 °C), N20 (90.37 °C): 같은 메시·스크립트의 앞선 D10 실행 (`results/D10_H25_t1.7_N18_all/failed_attempt_1/`, nowphil0529-2, 2026 R1; 이 노트북 재실행도 같은 값). 그 실행은 모달 메시(순환 대칭 면 맞춤) 실패로 끝나 D10b에서 N17 고정 + 모달 메시 대체 확장으로 다시 돌림. summary.csv 아래 세 줄과 images/thermal_N16·N18·N20_*.png |
| 바꾼 설정 | 메시: 기본 규칙(1.25 mm / 2 cells) 외에 계획 3.3 대체 규칙 사용 — 1.25 mm / 2 cells, 1.25 mm / 3 cells. N별 내용은 notes.md |