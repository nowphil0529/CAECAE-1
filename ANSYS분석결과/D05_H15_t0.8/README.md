# D05 H15 t0.8 열해석·모달 결과

| 항목 | 값 |
|---|---|
| 작업ID | D05 |
| 경우 | H15 mm, t0.8 mm, 손계산 N28 → 돌린 N: 27, 28, 30 |
| 해석 종류 | 열해석 (N 찾기), 모달 (N28, 순환 대칭, 조화 지수 0~14, 조화 지수마다 24개) |
| 올린 사람 | nowphil0529 (재필) |
| 해석한 날짜·시각 | 2026-12-04 23:27 ~ 23:45 (걸린 시간 17 분) |
| 올린 날짜 | 2026-12-04 |
| 노트북 / ANSYS 버전 | JAEPHIL (작업자 nowphil0529) / ANSYS Student 2026 R1 |
| 돌린 방법 | queue (D05_H15_t0.8_N28_all), 원본 `results/D05_H15_t0.8_N28_all/`, 스크립트 main b6298e1 |
| 판정 | 열 통과 최소 N28 (Tmax 99.58 °C), 모달 통과 (가장 낮은 핀 모드 2,925.1 Hz, 조화 지수 0) |
| 핀 무게 / 하우징 무게 (N28) | 54.9 g / 142.9 g |
| Tmax 위치 | 벽 안쪽 면, 뒤 끝(z = 60.5 mm, 단열인 뒤 끝면 쪽) (r 24.75 mm, z 60.5 mm) |
| 올린 파일 | summary.csv, modes.csv, mesh_quality.csv, images/, notes.md, result.json, run_meta.json |
| 바꾼 설정 | 메시: 기본 규칙(1.25 mm / 2 cells) 외에 계획 3.3 대체 규칙 사용 — 1.25 mm / 2 cells, 2.5 mm / 2 cells (body sizing only). N별 내용은 notes.md |