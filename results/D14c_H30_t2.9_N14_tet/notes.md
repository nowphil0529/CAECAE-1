# D14c_H30_t2.9_N14_tet 메모

- 경우: H 30 mm, t 2.9 mm, 손계산 N15, 메시 1.25 mm / 핀 두께 2 칸
- 돌린 N: 14, 통과 최소 N: 14

- D14 재실행: N14 고정 (열해석 N13 탈락 103.49 °C, N14 통과 99.01 °C: yuun 2025 R2 첫 시도와 nowphil0529 2026 R1 로컬 실행에서 같음). 모달 N14 메시가 순환대칭 면 맞춤에서 NotSolved(1.25 mm / 3칸)라 D14b(D10b와 같은 메시 후보)에서 두 번째 후보 MultiZone 1.25 mm / 2칸 메시 생성이 멈춰(응답·CPU 없음, 두 노트북에서 같음) 사면체 메시만으로 다시 돌림 (D10b 마지막 단계와 같은 방법).
- 모달 유효 질량: solver printed participation factors for HI [0, 2, 4, 6] only (no HI 1)
- N별 메시: 열 N14: 1.25 mm / 3칸 (29562 절점); 모달 N14: 1.25 mm / 3칸 (54622 절점)
- 메시: 기본 규칙(1.25 mm / 3 cells) 대신 1.25 mm / 3 cells, 1.25 mm / 3 cells (tetrahedra) 사용 (절점 한도 또는 메시 실패, 계획 3.3).
