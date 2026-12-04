# D17 H35 t3.9 열해석·모달 결과

| 항목 | 값 |
|---|---|
| 작업ID | D17 |
| 경우 | H35 mm, t3.9 mm, 손계산 N13 → 돌린 N: 11, 12, 13, 15 |
| 해석 종류 | 열해석 (N 찾기), 모달 (N12, 순환 대칭, 조화 지수 0~6, 조화 지수마다 24개) |
| 올린 사람 | nowphil0529 (재필) |
| 해석한 날짜·시각 | 2026-12-04 23:48 ~ 00:30 (걸린 시간 42 분) |
| 올린 날짜 | 2026-12-05 |
| 노트북 / ANSYS 버전 | LAPTOP-IOQEC19P (작업자 nowphil0529-2) / ANSYS Student 2026 R1 |
| 돌린 방법 | queue (D17_H35_t3.9_N13_all), 원본 `results/D17_H35_t3.9_N13_all/`, 스크립트 main 3993798 |
| 판정 | 열 통과 최소 N12 (Tmax 98.69 °C), 모달 통과 (가장 낮은 핀 모드 2,005.9 Hz, 조화 지수 6) |
| 핀 무게 / 하우징 무게 (N12) | 267.7 g / 355.8 g |
| Tmax 위치 | 벽 안쪽 면, 뒤 끝(z = 60.5 mm, 단열인 뒤 끝면 쪽) (r 24.75 mm, z 60.5 mm) |
| 올린 파일 | summary.csv, modes.csv, mesh_quality.csv, images/, notes.md, result.json, run_meta.json |
| 바꾼 설정 | 없음. 쓴 메시: 1.25 mm / 4 cells (기본 규칙) |