# D18 H40 t3.4 열해석·모달 결과

| 항목 | 값 |
|---|---|
| 작업ID | D18 |
| 경우 | H40 mm, t3.4 mm, 손계산 N11 → 돌린 N: 10, 11, 13 |
| 해석 종류 | 열해석 (N 찾기), 모달 (N11, 순환 대칭, 조화 지수 0~5, 조화 지수마다 24개) |
| 올린 사람 | nowphil0529 (재필) |
| 해석한 날짜·시각 | 2026-12-04 21:13 ~ 21:33 (걸린 시간 20 분) |
| 올린 날짜 | 2026-12-04 |
| 노트북 / ANSYS 버전 | JAEPHIL (작업자 nowphil0529) / ANSYS Student 2026 R1 |
| 돌린 방법 | queue (D18_H40_t3.4_N11_all), 원본 `results/D18_H40_t3.4_N11_all/`, 스크립트 main 40e6ee7 |
| 판정 | 열 통과 최소 N11 (Tmax 98.26 °C), **모달 탈락** (가장 낮은 핀 모드 1,456.6 Hz < 1,662 Hz, 조화 지수 5) |
| 핀 무게 / 하우징 무게 (N11) | 244.5 g / 332.5 g |
| Tmax 위치 | 벽 안쪽 면, 뒤 끝(z = 60.5 mm, 단열인 뒤 끝면 쪽) (r 24.75 mm, z 60.5 mm) |
| 올린 파일 | summary.csv, modes.csv, mesh_quality.csv, images/, notes.md, result.json, run_meta.json |
| 바꾼 설정 | 없음. 쓴 메시: 1.25 mm / 3 cells |