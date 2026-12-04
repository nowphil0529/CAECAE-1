# D16 H35 t3.2 열해석·모달 결과

| 항목 | 값 |
|---|---|
| 작업ID | D16 |
| 경우 | H35 mm, t3.2 mm, 손계산 N13 → 돌린 N: 11, 12, 13, 15 |
| 해석 종류 | 열해석 (N 찾기), 모달 (N12, 순환 대칭, 조화 지수 0~6, 조화 지수마다 24개) |
| 올린 사람 | nowphil0529 (재필) |
| 해석한 날짜·시각 | 2026-12-04 22:32 ~ 22:57 (걸린 시간 25 분) |
| 올린 날짜 | 2026-12-04 |
| 노트북 / ANSYS 버전 | LAPTOP-HOQ2L9QL (작업자 seongbina02-jpg) / ANSYS Student 2026 R1 |
| 돌린 방법 | queue (D16_H35_t3.2_N13_all), 원본 `results/D16_H35_t3.2_N13_all/`, 스크립트 main c549ab9 |
| 판정 | 열 통과 최소 N12 (Tmax 99.91 °C), 모달 통과 (가장 낮은 핀 모드 1,797.7 Hz, 조화 지수 6) |
| 핀 무게 / 하우징 무게 (N12) | 219.6 g / 307.7 g |
| Tmax 위치 | 벽 안쪽 면, 뒤 끝(z = 60.5 mm, 단열인 뒤 끝면 쪽) (r 24.75 mm, z 60.5 mm) |
| 올린 파일 | summary.csv, modes.csv, mesh_quality.csv, images/, notes.md, result.json, run_meta.json |
| 바꾼 설정 | 없음. 쓴 메시: 1.25 mm / 3 cells (기본 규칙) |