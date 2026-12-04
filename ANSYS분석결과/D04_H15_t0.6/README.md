# D04 H15 t0.6 열해석·모달 결과

| 항목 | 값 |
|---|---|
| 작업ID | D04 |
| 경우 | H15 mm, t0.6 mm, 손계산 N29 → 돌린 N: 28, 29, 31 |
| 해석 종류 | 열해석 (N 찾기), 모달 (N29, 순환 대칭, 조화 지수 0~14, 조화 지수마다 24개) |
| 올린 사람 | nowphil0529 (재필) |
| 해석한 날짜·시각 | 2026-12-04 23:21 ~ 23:42 (걸린 시간 21 분) |
| 올린 날짜 | 2026-12-04 |
| 노트북 / ANSYS 버전 | LAPTOP-HOQ2L9QL (작업자 seongbina02-jpg) / ANSYS Student 2026 R1 |
| 돌린 방법 | queue (D04_H15_t0.6_N29_all), 원본 `results/D04_H15_t0.6_N29_all/`, 스크립트 main 5773b44 |
| 판정 | 열 통과 최소 N29 (Tmax 98.74 °C), 모달 통과 (가장 낮은 핀 모드 2,228.9 Hz, 조화 지수 0) |
| 핀 무게 / 하우징 무게 (N29) | 42.6 g / 130.7 g |
| Tmax 위치 | 벽 안쪽 면, 뒤 끝(z = 60.5 mm, 단열인 뒤 끝면 쪽) (r 24.75 mm, z 60.5 mm) |
| 올린 파일 | summary.csv, modes.csv, mesh_quality.csv, images/, notes.md, result.json, run_meta.json |
| 바꾼 설정 | 없음. 쓴 메시: 1.25 mm / 2 cells (기본 규칙) |