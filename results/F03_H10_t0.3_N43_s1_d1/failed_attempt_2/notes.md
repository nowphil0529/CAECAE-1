# F03 Fluent h 확인 메모

- 경우: 최경량안 H 10 mm, t 0.3 mm, N43. 메시 배율 1, 영역 배율 1 (1 = 계획 2.5절: 입구 L 앞, 출구 3L 뒤, 바깥 반지름 핀 끝 2배)
- 흐름: 층류 (계획 2.5절)
- 앞면: 평평한 앞 덮개 (계획 2.5절)
- 모델: 핀 1개 조각 + 공기, 구조 육면체 격자(scripts/F03/f03_mesh.py), 정상 해석, 고체–공기 연성. 조각 양옆은 대칭(이 조각은 거울 대칭이라 정상해에서 주기 경계와 같음)
- 조건: 입구 10 m/s 25 °C, 출구 0 Pa, 안쪽 열유속 24,163 W/m², 뒤 끝면·프레임(뒤쪽 r < 27.5 mm 원기둥) 단열. 공기 물성 50 °C 상수, Al k 167
- h = Q / (A × (T면평균 − 25 °C)), 고체 쪽 면 기준
- 수렴: Tmax 변화 0.01 K·열 수지 0.1 % 이내면 정상해(steady). 흐름이 진동해 그렇게 안 되면 반복 1500회 이후 마지막 1000회(50회마다 20개) 평균값을 쓴다(averaged: 앞뒤 절반 평균 Tmax 차이 0.5 K, 평균 열 수지 0.5 % 이내). 진동 폭은 Tmax_min/max, h_all_min/max
- 실패: Fluent run failed: RuntimeError('Stream removed (WSAGetOverlappedResult: Connection reset (An existing connection was forcibly closed by the remote host.\r\n -- 10054))')
