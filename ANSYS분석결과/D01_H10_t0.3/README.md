# D01 H10 t0.3 열해석·모달 결과

| 항목 | 값 |
|---|---|
| 작업ID | D01 |
| 경우 | H10 mm, t0.3 mm, 손계산 N43 → 돌린 N: 42, 43, 45 |
| 해석 종류 | 열해석 (N 찾기), 모달 (N43, 순환 대칭, 조화 지수 0~21, 조화 지수마다 24개) |
| 올린 사람 | nowphil0529 (재필) |
| 해석한 날짜·시각 | 2026-12-04 22:49 ~ 23:08 (걸린 시간 20 분) |
| 올린 날짜 | 2026-12-04 |
| 노트북 / ANSYS 버전 | JAEPHIL (작업자 nowphil0529) / ANSYS Student 2026 R1 |
| 돌린 방법 | queue (D01_H10_t0.3_N43_all), 원본 `results/D01_H10_t0.3_N43_all/`, 스크립트 main 51ab6a2 |
| 판정 | 열 통과 최소 N43 (Tmax 99.12 °C), 모달 통과 (가장 낮은 핀 모드 2,547.4 Hz, 조화 지수 0) |
| 핀 무게 / 하우징 무게 (N43) | 21.1 g / 109.1 g |
| Tmax 위치 | 벽 안쪽 면, 뒤 끝(z = 60.5 mm, 단열인 뒤 끝면 쪽) (r 24.75 mm, z 60.5 mm) |
| 올린 파일 | summary.csv, modes.csv, mesh_quality.csv, images/, notes.md, result.json, run_meta.json |
| 바꾼 설정 | 없음. 쓴 메시: 1.25 mm / 2 cells (기본 규칙) |