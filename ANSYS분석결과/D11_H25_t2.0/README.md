# D11 H25 t2.0 열해석·모달 결과

| 항목 | 값 |
|---|---|
| 작업ID | D11 |
| 경우 | H25 mm, t2.0 mm, 손계산 N17 → 돌린 N: 16, 17, 19 |
| 해석 종류 | 열해석 (N 찾기), 모달 (N17, 순환 대칭, 조화 지수 0~8, 조화 지수마다 24개) |
| 올린 사람 | nowphil0529 (재필) |
| 해석한 날짜·시각 | 2026-12-05 00:46 ~ 01:07 (걸린 시간 20 분) |
| 올린 날짜 | 2026-12-05 |
| 노트북 / ANSYS 버전 | LAPTOP-HOQ2L9QL (작업자 seongbina02-jpg) / ANSYS Student 2026 R1 |
| 돌린 방법 | queue (D11_H25_t2.0_N17_all), 원본 `results/D11_H25_t2.0_N17_all/`, 스크립트 main a278c01 |
| 판정 | 열 통과 최소 N17 (Tmax 98.70 °C), 모달 통과 (가장 낮은 핀 모드 2,411.3 Hz, 조화 지수 0) |
| 핀 무게 / 하우징 무게 (N17) | 138.9 g / 226.9 g |
| Tmax 위치 | 벽 안쪽 면, 뒤 끝(z = 60.5 mm, 단열인 뒤 끝면 쪽) (r 24.75 mm, z 60.5 mm) |
| 올린 파일 | summary.csv, modes.csv, mesh_quality.csv, images/, notes.md, result.json, run_meta.json |
| 바꾼 설정 | 메시: 기본 규칙(1.25 mm / 2 cells) 외에 계획 3.3 대체 규칙 사용 — 1.25 mm / 2 cells, 1.5625 mm / 2 cells. N별 내용은 notes.md |