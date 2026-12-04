# D09 H25 t1.4 열해석·모달 결과

| 항목 | 값 |
|---|---|
| 작업ID | D09 |
| 경우 | H25 mm, t1.4 mm, 손계산 N18 → 돌린 N: 17, 18, 20 |
| 해석 종류 | 열해석 (N 찾기), 모달 (N18, 순환 대칭, 조화 지수 0~9, 조화 지수마다 24개) |
| 올린 사람 | nowphil0529 (재필) |
| 해석한 날짜·시각 | 2026-12-05 00:27 ~ 00:46 (걸린 시간 19 분) |
| 올린 날짜 | 2026-12-05 |
| 노트북 / ANSYS 버전 | LAPTOP-HOQ2L9QL (작업자 seongbina02-jpg) / ANSYS Student 2026 R1 |
| 돌린 방법 | queue (D09_H25_t1.4_N18_all), 원본 `results/D09_H25_t1.4_N18_all/`, 스크립트 main 600e27a |
| 판정 | 열 통과 최소 N18 (Tmax 97.26 °C), 모달 통과 (가장 낮은 핀 모드 1,814.9 Hz, 조화 지수 0) |
| 핀 무게 / 하우징 무게 (N18) | 102.9 g / 190.9 g |
| Tmax 위치 | 벽 안쪽 면, 뒤 끝(z = 60.5 mm, 단열인 뒤 끝면 쪽) (r 24.75 mm, z 60.5 mm) |
| 올린 파일 | summary.csv, modes.csv, mesh_quality.csv, images/, notes.md, result.json, run_meta.json |
| 바꾼 설정 | 메시: 기본 규칙(1.25 mm / 2 cells) 외에 계획 3.3 대체 규칙 사용 — 1.25 mm / 2 cells, 1.5625 mm / 2 cells. N별 내용은 notes.md |