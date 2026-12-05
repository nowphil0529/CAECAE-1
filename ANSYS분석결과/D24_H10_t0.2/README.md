# D24 H10 t0.2 열해석·모달 결과

| 항목 | 값 |
|---|---|
| 작업ID | D24 |
| 경우 | H10 mm, t0.2 mm, 손계산 N44 → 돌린 N: 43, 44, 46 |
| 해석 종류 | 열해석 (N 찾기), 모달 (N44, 순환 대칭, 조화 지수 0~22, 조화 지수마다 24개) |
| 올린 사람 | nowphil0529 (재필) |
| 해석한 날짜·시각 | 2026-12-05 21:07 ~ 21:28 (걸린 시간 21 분) |
| 올린 날짜 | 2026-12-05 |
| 노트북 / ANSYS 버전 | JAEPHIL (작업자 nowphil0529) / ANSYS Student 2026 R1 |
| 돌린 방법 | queue (D24_H10_t0.2_N44_all), 원본 `results/D24_H10_t0.2_N44_all/`, 스크립트 main 6d5d824 |
| 판정 | 열 통과 최소 N44 (Tmax 99.63 °C), 모달 통과 (가장 낮은 핀 모드 1,712.6 Hz, 조화 지수 0) |
| 핀 무게 / 하우징 무게 (N44) | 14.4 g / 102.4 g |
| Tmax 위치 | 벽 안쪽 면, 뒤 끝(z = 60.5 mm, 단열인 뒤 끝면 쪽) (r 24.75 mm, z 60.5 mm) |
| 올린 파일 | summary.csv, modes.csv, mesh_quality.csv, images/, notes.md, result.json, run_meta.json |
| 바꾼 설정 | 없음. 쓴 메시: 1.25 mm / 2 cells (기본 규칙) |