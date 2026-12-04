# D02 H10 t0.4 열해석·모달 결과

| 항목 | 값 |
|---|---|
| 작업ID | D02 |
| 경우 | H10 mm, t0.4 mm, 손계산 N42 → 돌린 N: 41, 42, 44 |
| 해석 종류 | 열해석 (N 찾기), 모달 (N42, 순환 대칭, 조화 지수 0~21, 조화 지수마다 24개) |
| 올린 사람 | nowphil0529 (재필) |
| 해석한 날짜·시각 | 2026-12-04 22:57 ~ 23:20 (걸린 시간 23 분) |
| 올린 날짜 | 2026-12-04 |
| 노트북 / ANSYS 버전 | LAPTOP-HOQ2L9QL (작업자 seongbina02-jpg) / ANSYS Student 2026 R1 |
| 돌린 방법 | queue (D02_H10_t0.4_N42_all), 원본 `results/D02_H10_t0.4_N42_all/`, 스크립트 main 0364104 |
| 판정 | 열 통과 최소 N42 (Tmax 99.48 °C), 모달 통과 (가장 낮은 핀 모드 3,351.4 Hz, 조화 지수 0) |
| 핀 무게 / 하우징 무게 (N42) | 27.4 g / 115.5 g |
| Tmax 위치 | 벽 안쪽 면, 뒤 끝(z = 60.5 mm, 단열인 뒤 끝면 쪽) (r 24.75 mm, z 60.5 mm) |
| 올린 파일 | summary.csv, modes.csv, mesh_quality.csv, images/, notes.md, result.json, run_meta.json |
| 바꾼 설정 | 없음. 쓴 메시: 1.25 mm / 2 cells (기본 규칙) |