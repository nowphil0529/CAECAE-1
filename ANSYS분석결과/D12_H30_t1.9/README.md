# D12 H30 t1.9 열해석·모달 결과

| 항목 | 값 |
|---|---|
| 작업ID | D12 |
| 경우 | H30 mm, t1.9 mm, 손계산 N15 → 돌린 N: 14, 15, 17 |
| 해석 종류 | 열해석 (N 찾기), 모달 (N15, 순환 대칭, 조화 지수 0~7, 조화 지수마다 24개) |
| 올린 사람 | nowphil0529 (재필) |
| 해석한 날짜·시각 | 2026-12-04 22:11 ~ 22:32 (걸린 시간 20 분) |
| 올린 날짜 | 2026-12-04 |
| 노트북 / ANSYS 버전 | LAPTOP-HOQ2L9QL (작업자 seongbina02-jpg) / ANSYS Student 2026 R1 |
| 돌린 방법 | queue (D12_H30_t1.9_N15_all), 원본 `results/D12_H30_t1.9_N15_all/`, 스크립트 main ed008d6 |
| 판정 | 열 통과 최소 N15 (Tmax 97.41 °C), **모달 탈락** (가장 낮은 핀 모드 1,656.3 Hz < 1,662 Hz, 조화 지수 0) |
| 핀 무게 / 하우징 무게 (N15) | 139.7 g / 227.7 g |
| Tmax 위치 | 벽 안쪽 면, 뒤 끝(z = 60.5 mm, 단열인 뒤 끝면 쪽) (r 24.75 mm, z 60.5 mm) |
| 올린 파일 | summary.csv, modes.csv, mesh_quality.csv, images/, notes.md, result.json, run_meta.json |
| 바꾼 설정 | 없음. 쓴 메시: 1.25 mm / 2 cells (기본 규칙) |