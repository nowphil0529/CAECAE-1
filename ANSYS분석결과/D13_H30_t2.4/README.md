# D13 H30 t2.4 열해석·모달 결과

| 항목 | 값 |
|---|---|
| 작업ID | D13 |
| 경우 | H30 mm, t2.4 mm, 손계산 N15 → 돌린 N: 14, 15, 17 |
| 해석 종류 | 열해석 (N 찾기), 모달 (N15, 순환 대칭, 조화 지수 0~7, 조화 지수마다 24개) |
| 올린 사람 | nowphil0529 (재필) |
| 해석한 날짜·시각 | 2026-12-04 22:19 ~ 22:46 (걸린 시간 27 분) |
| 올린 날짜 | 2026-12-04 |
| 노트북 / ANSYS 버전 | LAPTOP-IOQEC19P (작업자 nowphil0529-2) / ANSYS Student 2026 R1 |
| 돌린 방법 | queue (D13_H30_t2.4_N15_all), 원본 `results/D13_H30_t2.4_N15_all/`, 스크립트 main ab297d1 |
| 판정 | 열 통과 최소 N15 (Tmax 96.04 °C), 모달 통과 (가장 낮은 핀 모드 1,988.4 Hz, 조화 지수 0) |
| 핀 무게 / 하우징 무게 (N15) | 176.5 g / 264.5 g |
| Tmax 위치 | 벽 안쪽 면, 뒤 끝(z = 60.5 mm, 단열인 뒤 끝면 쪽) (r 24.75 mm, z 60.5 mm) |
| 올린 파일 | summary.csv, modes.csv, mesh_quality.csv, images/, notes.md, result.json, run_meta.json |
| 바꾼 설정 | 없음. 쓴 메시: 1.25 mm / 2 cells (기본 규칙) |