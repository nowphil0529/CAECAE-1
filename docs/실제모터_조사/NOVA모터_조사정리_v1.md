# 실제 드론 모터의 방열핀 모양 조사 정리 (v1)

- 만든 날: 2026-12-04
- 쓰임: CAE 기말 프로젝트 주제(모터 방열핀)의 기준 제품을 정하기 위한 조사
- 표시: [직접 확인] = 공식 페이지·사진·자료표를 직접 연 것 / [검색 요약] = 검색 결과 요약만 본 것 / [제 판단] = Claude의 해석

## 핵심 한 줄

**방열핀이 몸체 밖으로 솟은 실제 무인기용 모터는 독일 Plettenberg의 NOVA 4와 NOVA 15이고, 공식 자료표(사양·치수 도면)와 시험 보고서(전류별 출력·토크·효율)가 공개되어 있다.**

---

## 1. 실제 제품의 방열 모양 3가지

| 모양 | 제품 예 | 방열핀 위치 | 확인 수준 |
|---|---|---|---|
| 바깥이 도는 모터, 핀이 안쪽 | T-Motor MN805-S, Hobbywing M8108 | 코일 고리 안쪽의 안 도는 바닥 | 사진 [직접 확인], "핀 모양 바닥 15% 향상" 문장은 [검색 요약] |
| 도는 뚜껑의 바람개비(원심 팬) | T-Motor MN805-S, Hobbywing M8108 | 도는 뚜껑. 제조사 설명은 "팬" | Hobbywing 문장 [직접 확인], T-Motor 문장 [검색 요약] |
| 안쪽이 도는 모터, 핀이 바깥 | Plettenberg NOVA 4, NOVA 15 | 안 도는 몸체 바깥 전체 | 사진·자료표 [직접 확인] |

- Hobbywing 공식 페이지 문장: "The rotor bracket is equipped with a high-efficiency centrifugal air-cooling system, and the stator base has built-in large-area heat sinks" [직접 확인]
- 바깥이 도는 모터에서 핀이 안쪽에 있는 이유 [제 판단]: 코일 바깥 면은 도는 뚜껑의 자석과 얇은 공기층만 두고 마주 보고 있어서 핀을 세울 자리가 없다.

사진:
- T-Motor MN805-S 바닥: `자료\tm805_3.jpg`
- T-Motor MN805-S 도면(지름 89 mm, 높이 44.4 mm): `자료\tm805_draw.jpg`
- Hobbywing M8108: `자료\hw_hp_img4_s.jpg`

---

## 2. Plettenberg NOVA (방열핀이 바깥으로 나온 제품)

### 2-1. 모양 [직접 확인: 공식 사진]

- 원통 옆면 전체에 얇은 핀이 바깥으로 솟아 있고, 핀이 축 방향으로 여러 토막으로 끊겨 있다.
- 자료표 제목: "Inrunner BLDC motor with closed housing" (안쪽이 도는 모터, 닫힌 몸체). 겉은 안 돌고 가운데 축만 돈다.
- 공식 제품 페이지: NOVA 4 지름 "from 73 mm (with short cooling fins)". 제조사가 이 부분을 cooling fins(방열핀)라고 부른다.

사진:
- NOVA 4: `자료\nova4_front_s.jpg`
- NOVA 15: `자료\nova15_front_s.jpg`
- NOVA 4 + 프로펠러 연결 부품: `자료\nova4_pc_s.jpg`

### 2-2. 사양 [직접 확인: 공식 자료표 1쪽]

| 항목 | NOVA 4-30-B8 P20 LW | NOVA 15-50-B4 P30 LW |
|---|---|---|
| 최대 출력 | 2.4 kW | 15 kW |
| 최대 토크 (5초까지) | 4 Nm | 40 Nm |
| 최대 회전수 | 11,000 rpm | 8,000 rpm |
| 전압 | 15~36 V | 15~80 V |
| 속도 상수 (kV) | 279 rpm/V | 99 rpm/V |
| 지름 | 79 mm | 138 mm |
| 길이 | 61 mm | 90 mm |
| 무게 | 700 g | 2,860 g |
| 식히는 방법 | 공기 | 공기 |
| 주변 온도 범위 | -20 ~ +60 ℃ | -20 ~ +60 ℃ |
| 고정자(코일 쪽) 최고 온도 | +100 ℃ (센서 측정값) | +100 ℃ (센서 측정값) |
| 온도 센서 | NTC 47 k | NTC 47 k |
| 극 수 | 20 | 30 |
| 보호 등급 | IP54 | IP54 |
| 최대 추력 | 12.5 kg (22x7.4인치 프로펠러) | 자료표에서 안 읽음 |

- 자료표의 열 성능 그림 조건: 주변 25 ℃, 바람 10 m/s.
- 자료표 파일: `자료\nova4_ds.pdf`, `자료\nova15_ds.pdf`

### 2-3. 치수 도면 [직접 확인: NOVA 4 자료표 2쪽]

| 도면 숫자 (mm) | 뜻 |
|---|---|
| Ø79 | 바깥 지름 (핀 끝까지) |
| Ø55, Ø44 | 뒤쪽 면의 원 두 개의 지름 |
| Ø54 | 볼트 구멍들이 놓인 원의 지름 |
| 6x M3 ↧5, max. torque 1 Nm | 지름 3 mm 나사 구멍 6개, 깊이 5 mm, 조임 한계 1 Nm |
| Ø10 h7 | 도는 축의 지름 |
| Ø27 h8 | 축 둘레 턱의 지름 |
| 60.5 | 핀이 달린 몸체의 길이 |
| 72 | 뒤쪽 꼭지까지 포함한 길이 |

- 뒤쪽 꼭지 4개 = 모터를 돌리는 전기 선 3가닥(Motor phase A·B·C) + 센서 선 1묶음(위치 센서 3개, 온도 센서, 5V 전원, 접지).
- 도면에 없는 것: 핀 한 장의 두께, 높이, 개수.

### 2-4. 시험 보고서 [직접 확인: 1~2쪽, 전압 15 V, 스로틀 100%]

파일: `자료\nova4_test.pdf` (NOVA 4-30-B8 P20, 시험 날짜 2024-04-08, 총 15쪽)

| 전류 | 회전수 | 들어간 전력 | 나온 출력 | 토크 | 효율 | 열로 버려진 양 [제 계산] |
|---|---|---|---|---|---|---|
| 10 A | 3,999 rpm | 150.0 W | 107.6 W | 25.5 Ncm | 71.75% | 42.4 W |
| 30 A | 3,690 rpm | 447.0 W | 399.8 W | 102.6 Ncm | 89.43% | 47.2 W |
| 60 A | (표에 빈칸) | 888.0 W | 744.7 W | 218.4 Ncm | 83.87% | 143.3 W |
| 100 A | 2,606 rpm | 1,470.0 W | 1,029.2 W | 380.4 Ncm | 70.02% | 440.8 W |

계산식: `열로 버려진 양 = 들어간 전력 − 나온 출력`
- `들어간 전력` → 배터리에서 모터로 들어간 전기
- `나온 출력` → 축을 돌리는 데 쓰인 양
- 차이 → 모터 안에서 열로 바뀐 양 (예: 447.0 − 399.8 = 47.2 W)

### 2-5. 무인기용이 맞는지 → 예 [직접 확인]

| 근거 | 위치 |
|---|---|
| "Peak thrust 12.5 kg with 22x7.4" prop" | NOVA 4 자료표 1쪽 |
| "Optimized shaft for Plettenberg propeller coupling" | NOVA 4 자료표 1쪽 |
| ① "Multicopter & VTOL BLDC-Motors: ORBIT MC & VTOL series and NOVA series" / ⑤ "Fixed-Wing BLDC-Motors: ORBIT FW series, NOVA series, ADVANCE series" | 공식 그림 `자료\eco_s.jpg` |

---

## 3. 바깥이 도는 모터와 안쪽이 도는 모터 비교

| 구분 | 바깥이 도는 모터 (T-Motor, Hobbywing, A2807) | 안쪽이 도는 모터 (NOVA) |
|---|---|---|
| 코일(열 나는 곳) | 가운데, 안 돎 | 바깥 몸체 안쪽 벽, 안 돎 (일반 구조, NOVA 속 사진은 안 엶) |
| 도는 것 | 바깥 뚜껑 + 축 | 가운데 축만 |
| 겉면 | 돈다 | 안 돈다 |
| 방열핀 자리 | 코일 고리 안쪽 | 몸체 바깥 전체 |

---

## 4. 우리 주제에 주는 뜻 [제 판단]

- 이전 정리에서 "고정된 원통 몸체에 핀"(C안)을 버린 이유는 두 가지였다: 이 크기 모터의 실측 데이터가 없음, 드론 모터는 대부분 바깥이 도는 방식이라 현실과 안 맞음.
- NOVA 4는 고정된 원통 몸체에 핀이 달린 무인기용 모터이고 제조사 시험 보고서가 있다. NOVA 4를 기준으로 삼으면 두 이유가 모두 풀린다.
- 열해석에 그대로 쓸 수 있는 값: 발열량(시험 보고서에서 계산), 코일 쪽 최고 온도 100 ℃, 주변 25 ℃, 바람 10 m/s.

## 5. 확인 못 한 것

- NOVA의 방열핀 두께·높이·개수 (도면에 숫자 없음)
- NOVA 몸체의 재료
- NOVA가 프로펠러를 달고 도는 영상, NOVA를 실제로 단 기체 이름 (유튜브 검색 4번·웹 검색 2번에서 못 찾음)
- 시험 보고서 3~15쪽 (다른 전압의 표와 그래프)
- 추력 12.5 kg일 때의 전류와 회전수
- T-Motor "핀 모양 바닥" 문장의 공식 출처 (판매점 검색 요약에서만 봄)

## 6. 출처

- Plettenberg NOVA 4 공식 페이지: https://plettenbergmotors.com/product/nova-4-en/
- NOVA 4-30-B8 P20 LW 자료표: https://plettenbergmotors.com/wp-content/uploads/2026/06/Datasheet_NOVA-4-30-B8-P20-LW_Version-1.4.pdf
- NOVA 4-30-B8 P20 시험 보고서: https://plettenbergmotors.com/wp-content/uploads/2024/04/NOVA-4-30-B8-P20-15-36V.pdf
- Plettenberg NOVA 15 LW 공식 페이지: https://plettenbergmotors.com/product/nova-15-lw/
- NOVA 15-50-B4 P30 LW 자료표: https://plettenbergmotors.com/wp-content/uploads/2026/06/Datasheet_NOVA-15-50-B4-P30-LW_Version-1.4.pdf
- Plettenberg 프로펠러 연결 부품: https://plettenbergmotors.com/product/propeller-coupling/
- Plettenberg 무인 시스템 페이지: https://plettenbergmotors.com/applications/uncrewedsystems/
- Plettenberg 회사 소개 영상 (내용 미확인): https://www.youtube.com/watch?v=FahffYlP0X4
- T-Motor 공식 상점 MN805-S KV120: https://store.tmotor.com/product/mn805-s-kv120-motor-navigator-type.html
- T-Motor MN805-S (판매점 RobotShop): https://ca.robotshop.com/products/tmotor-uav-brushless-motor-mn805-s-kv120
- Hobbywing 공식 M8108: https://www.hobbywing.com/en/products/m8108
- UST 잡지 34호 12쪽 (NOVA 15, 검색 요약): https://www.ust-media.com/ust-magazine/UST034/12/
