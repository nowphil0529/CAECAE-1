# 수식 정리 01: 드론 무게와 rpm, 모터 발열

배달 드론에서 탑재 무게가 늘어날 때 모터 rpm, 가진 주파수, 하강풍 속도, 발열이 어떻게 바뀌는지 정리한다.

- 각 식에 **성격**(정의식, 기본식, 유도식, 상관식)과 **레퍼런스**를 붙였다.
- 가정이 들어간 식은 그 가정을 적었다.

## 0. 기호

| 기호 | 뜻 | 단위 |
|---|---|---|
| $W$ | 드론 총무게(중량) | N |
| $k$ | 모터(프로펠러) 수 | - |
| $T$ | 모터 1개의 추력 | N |
| $n$ | 프로펠러 회전수 | rev/s (rpm = 60 n) |
| $D$ | 프로펠러 지름 | m |
| $A$ | 로터 면적, $\pi D^2/4$ | m² |
| $\rho$ | 공기 밀도 (해수면 약 1.225) | kg/m³ |
| $C_T,\ C_P$ | 추력계수, 동력계수 | - |
| $Q$ | 모터 토크 | N·m |
| $I$ | 모터 전류 | A |
| $K_t,\ K_e$ | 토크 상수, 역기전력 상수 | N·m/A, V·s/rad |
| $R$ | 권선 저항 | Ω |
| $p$ | 극쌍 수 | - |
| $h$ | 대류 열전달계수 | W/(m²·K) |

## 1. 추력과 rpm

**(1) 호버링 조건** (힘의 평형)

$$T = \frac{W}{k}$$

**(2) 추력계수 정의** (정의식) [R1], [R2]

$$T = C_T\,\rho\,n^2 D^4$$

**(3) 동력계수 정의** (정의식) [R1], [R2]

$$P = C_P\,\rho\,n^3 D^5$$

**(4) 무게와 rpm의 관계** (유도식, (1)과 (2)에서 유도)

- **가정:** 같은 프로펠러( $D$ 고정), 같은 공기( $\rho$ 고정), $C_T$ 일정, 정지 호버링.
- $C_T$가 rpm에 따라 얼마나 바뀌는지는 [R2]의 실측 데이터로 확인한다.

$$W \propto n^2 \quad\Longrightarrow\quad \boxed{\frac{n_2}{n_1} = \sqrt{\frac{W_2}{W_1}}}$$

**무게가 $a$배가 되면 rpm은 $\sqrt{a}$배가 된다.** 무게 증가가 작으면 rpm 증가율은 무게 증가율의 약 절반이다.

> [R2]의 측정에서는 rpm이 오르면 레이놀즈수가 커져 $C_T$도 조금 커졌다. 그 문장은 아래와 같다.
>
> "higher thrust coefficients are obtained with increasing propeller speed" (p. 9)
>
> 따라서 실제로 필요한 rpm 증가는 $\sqrt{a}$보다 **약간 작다.** 이 식은 rpm을 약간 크게 잡는 쪽(보수적)이다.

$$\frac{\Delta n}{n} \approx \frac{1}{2}\frac{\Delta W}{W}$$

| 무게 증가 | rpm 증가 |
|---|---|
| +10 % | +4.9 % |
| +20 % | +9.5 % |
| +30 % | +14.0 % |
| +50 % | +22.5 % |
| +100 % | +41.4 % |

**예: 1 kg 추가** (원래 호버링 6000 rpm으로 가정)

| 총질량 | rpm | 증가 |
|---|---|---|
| 2 → 3 kg | 7,348 | +22.5 % |
| 3 → 4 kg | 6,928 | +15.5 % |
| 5 → 6 kg | 6,573 | +9.5 % |
| 10 → 11 kg | 6,293 | +4.9 % |

## 2. 운동량 이론 (호버링 동력, 하강풍)

모두 이상 유동 이론이다. [R1] 2.2절, 2.8절

**(5) 유도속도** (로터 면을 지나는 공기 속도)

$$v_i = \sqrt{\frac{T}{2\rho A}}$$

**(6) 이상 호버링 동력**

$$P_{ideal} = \frac{T^{3/2}}{\sqrt{2\rho A}}$$

**(7) Figure of Merit** (정의식). 1보다 작다. 소형 프로펠러의 실제 값은 [R2] 같은 측정 데이터로 정한다.

$$FM = \frac{P_{ideal}}{P_{actual}}$$

**(8) 하강풍 속도** (로터 아래쪽 멀리, 이상 유동)

$$v_{wake} = 2\,v_i$$

- 모터 하우징의 강제대류 유속으로 쓸 수 있는 값이다.
- 모터가 로터 바로 아래에 있으면 실제 유속은 $v_i$와 $2v_i$ 사이다.

## 3. 모터

**(9) 토크와 전류** (기본식) [R6], [R3] 4.10절

$$Q = K_t\,I$$

**(10) 역기전력** (기본식) [R6], [R3] 4.10절. SI 단위에서는 $K_t = K_e$이다.

$$E = K_e\,\omega, \qquad \omega = 2\pi n$$

**(11) 구리 손실** (기본식) [R3]

$$P_{cu} = I^2 R$$

**(12) 구리 저항의 온도 의존** (재료 표준값, 20 °C 기준) [R4], [R7]

$$R(T) = R_{20}\,[\,1 + 0.00393\,(T - 20)\,]$$

**(13) 전기 주파수와 가진 주파수** (기본식) [R3]. $2f_e$ 가진은 기존 보고서 참고문헌 [5] (Gieras)를 따른다. **이번에 원문 확인 못 함.**

$$f_e = \frac{p \cdot \text{rpm}}{60}, \qquad f_{exc} = 2 f_e$$

## 4. 무게가 $a$배일 때 같이 바뀌는 것

(4)에 위 식들을 대입한 결과다. 가정은 (4)와 같다.

| 항목 | 비율 | 근거 |
|---|---|---|
| rpm | $\sqrt{a}$ | (4) |
| 가진 주파수 $2f_e$ | $\sqrt{a}$ | (13) |
| 유도속도·하강풍 | $\sqrt{a}$ | (5), (8) |
| 필요 동력 | $a^{3/2}$ | (6) |
| 토크 $Q = P/\omega$ | $a$ | (6), (4) |
| 전류 | $a$ | (9) |
| 구리 손실 | $a^2$ | (11). **철손, ESC 손실, 저항 온도 변화(12)는 빠짐. 근사** |

## 5. 하우징 강제대류

**(14) 대류 열전달** (정의식) [R5]

$$q = h\,A_s\,(T_s - T_\infty)$$

**(15) 평판 강제대류 상관식** (등온 평판, 평균값) [R5] 7장, [R8]

$$\overline{Nu}_L = 0.664\,Re_L^{1/2}\,Pr^{1/3} \quad (\text{층류},\ Re_L < 5\times10^5,\ Pr \ge 0.6)$$

$$\overline{Nu}_L = 0.037\,Re_L^{4/5}\,Pr^{1/3} \quad (\text{전 구간 난류},\ 0.6 < Pr < 100)$$

$$\overline{Nu}_L = (0.037\,Re_L^{4/5} - 871)\,Pr^{1/3} \quad (\text{층류→난류 혼합},\ Re_L > 5\times10^5)$$

$$Re_L = \frac{v\,L}{\nu}, \qquad h = \frac{\overline{Nu}_L\,k_{air}}{L}$$

## 6. 한계

1. (4)는 $C_T$를 일정하다고 가정했다. 소형 프로펠러는 레이놀즈수에 따라 $C_T$가 몇 % 바뀌므로 결과는 수 % 수준의 근사다. 정확한 값은 [R2] 데이터나 모터·프로펠러 제조사 시험표로 확인한다.
2. 구리 손실 $\propto a^2$은 손실을 구리 손실로만 본 근사다. 발열을 결과값으로 쓰면 안 된다.
3. 짐과 기체에 하강풍이 부딪혀 생기는 하향력(보통 몇 %)은 (1)에 포함되지 않았다.

## 7. 식별 출처 확인 결과 (2026-12-04)

확인 등급은 세 가지다.

- **A:** 원문 PDF에서 식이나 값을 직접 읽었다.
- **B:** 원문에서 해당 절이나 서지까지만 확인했다. 식은 교과서 표준식이고, 원문 쪽수는 대조가 필요하다.
- **C:** 이번에 확인하지 못했다.

| 식 | 출처 | 등급 | 확인한 내용 |
|---|---|---|---|
| (1) T = W/k | 힘의 평형 | - | 인용 불필요 |
| (2) $C_T$ 정의 | [R2] 식 (5), p. 7 | **A** | "$C_T = T/(\rho n^2 D^4)$" |
| (3) $C_P$ 정의 | [R2] 식 (6), p. 7 | **A** | "$C_P = P/(\rho n^3 D^5)$" |
| (4) n ∝ √W | (1)과 (2)에서 유도 | **A** (재료 식) | $C_T$가 rpm에 따라 커진다는 문장: [R2] p. 9 |
| (5) 유도속도, (6) 이상 동력 | [R1] 2.2절 "Momentum Theory Analysis in Hovering Flight" (p. 58), 2.2.3절 (p. 61) | **B** | 목차에서 절과 쪽 확인 |
| (7) Figure of Merit | [R1] 2.8절 "Figure of Merit" (p. 70) | **B** | 목차에서 절과 쪽 확인 |
| (8) 하강풍 = 2 $v_i$ | [R1] 2.2절, [R9] | **B** | [R9]: "Induced velocity far downstream in the rotor wake, called downwash, is twice that at the rotor disk" |
| (9) Q = $K_t$ I, (10) E = $K_e$ω, $K_t$ = $K_e$ | [R6] p. 5~6 | **A** | "τ = Kt i", "e = Ke ω". mks 단위에서 "the constants are in fact identical" |
| (11) $I^2R$ | 기본식 | - | 인용 불필요 |
| (12) 0.00393 /°C | [R7] p. 8~9, [R4] | **A** | "The International Electrotechnical Commission specified the temperature coefficient of standard copper to be 0.00393 at 20° C" |
| (13) $f_e$ = p·rpm/60, $2f_e$ 가진 | [R3], 보고서 [5] Gieras | **C** | 원문을 못 봤다. 기존 보고서 인용을 그대로 쓴다 |
| (14) q = hAΔT | [R5] | - | 정의식 |
| (15) 평판 상관식 | [R8] p. 13~14, [R5] 7장 | **A** ([R8]) | 0.664 (Pr ≥ 0.6), 0.037 (0.6 < Pr < 100, Re > 500,000), (0.037 Re^0.8 − 871) |

## 레퍼런스

| | 서지 | 등급 |
|---|---|---|
| [R1] | J. G. Leishman, *Principles of Helicopter Aerodynamics*, 2nd ed., Cambridge University Press, 2006. ISBN 978-0-521-85860-1 (hardback). 2.2절 p. 58, 2.8절 p. 70. 목차: https://assets.cambridge.org/97811070/13353/index/9781107013353_index.pdf | B. 판, 연도, ISBN, 목차는 출판사 PDF로 확인 |
| [R2] | J. B. Brandt, M. S. Selig, "Propeller Performance Data at Low Reynolds Numbers," AIAA Paper 2011-1255, 49th AIAA Aerospace Sciences Meeting, Orlando, FL, 4–7 Jan. 2011. https://m-selig.web.engr.illinois.edu/pubs/BrandtSelig-2011-AIAA-2011-1255-LRN-Propellers.pdf . 데이터베이스: https://m-selig.ae.illinois.edu/props/propDB.html | A. 79개 프로펠러, 주로 지름 9~11 in, 1,500~7,500 RPM |
| [R3] | D. C. Hanselman, *Brushless Permanent Magnet Motor Design*, 2nd ed., Magna Physics Publishing, 2006. ISBN 1-881855-15-5. 4.10절 "Torque Constant, Back EMF Constant, and Motor Constant" | B. 서지와 절 제목은 검색 결과로만 확인. 판권 페이지 대조 필요 |
| [R4] | IEC 60028:1925, *International standard of resistance for copper*, Ed. 2.0. https://webstore.iec.ch/publication/98 | B. 서지는 IEC 웹스토어에서 확인. 본문은 유료라 [R7]로 값을 확인 |
| [R5] | T. L. Bergman, A. S. Lavine, F. P. Incropera, D. P. DeWitt, *Fundamentals of Heat and Mass Transfer*, 7th ed., Wiley, 2011. 7장 External Flow | B. 기존 보고서 참고문헌 [3]. 식 번호는 책에서 대조 |
| [R6] | N. Hogan, "Magnetic electro-mechanical machines," MIT OCW 2.141 Modeling and Simulation of Dynamic Systems, Fall 2006. https://ocw.mit.edu/courses/2-141-modeling-and-simulation-of-dynamic-systems-fall-2006/307d7151ccf4eba25289e17da2a3fe56_dcpmm_basics.pdf | A |
| [R7] | National Bureau of Standards, *Copper Wire Tables*, NBS Circular 31, 4th ed., 1956. https://nvlpubs.nist.gov/nistpubs/Legacy/circ/nbscircular31e4.pdf | A |
| [R8] | University of Waterloo, ECE 309 강의자료 Chapter 6, "Flow Over Plates". https://www.mhtlab.uwaterloo.ca/courses/ece309_mechatronics/lectures/pdffiles/chapter6.pdf | A. 보고서에는 [R5]를 인용하고, 이 자료는 확인용으로 쓴다 |
| [R9] | L. N. Sankar, AE6070 강의자료 "Blade Element Theory for Rotor in Hover and Climb," Georgia Tech. https://sankar.gatech.edu/AE6070/Blade.Element.Theory.doc | A (하강풍 2배 문장만). 보고서에는 [R1]을 인용 |

**보고서에 인용할 것:** [R1], [R2], [R3], [R5], [R7] (또는 [R4]).
**확인용으로만 쓸 것:** [R6], [R8], [R9]. 강의자료라서 정식 참고문헌보다는 확인용으로 쓴다.
