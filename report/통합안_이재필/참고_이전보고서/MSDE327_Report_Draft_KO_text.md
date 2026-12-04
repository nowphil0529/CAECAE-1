# 이전 CAECAE 보고서 텍스트 추출본 (자동 추출, 표·수식 모양은 깨짐. 원본은 같은 폴더 .docx)


     
MSDE 327_ Computer Aided Engineering

Thermal and Modal Analysis of Heat-Sink Fin Designfor a Motor Housing

Team 7

22101945 Koo,Bongyu
22101962 An,Sungbeen
22101964 Yoon,Dongwook
22101971 Lee, Jaephil
21101992 Koo,Uirim

Supervisor
Prof. Lee, Seunghyun

Department of Manufacturing Systems and Design Engineering,Seoul National University of Science and Technology, Korea, in association withNorthumbria University at Newcastle Upon Tyne, United Kingdom.
3rd December 2026

Contents
TOC \o "1-2" \h \z \uContents	 PAGEREF _Toc247168017 \h 2
1. Summary	 PAGEREF _Toc247168018 \h 4
2. Introduction	 PAGEREF _Toc247168019 \h 5
2.1 Project background	 PAGEREF _Toc247168020 \h 5
2.2 Identifying problem	 PAGEREF _Toc247168021 \h 5
2.3 Project objectives	 PAGEREF _Toc247168022 \h 5
2.4 Methodology	 PAGEREF _Toc247168023 \h 6
3. Theory	 PAGEREF _Toc247168024 \h 6
4. Finite Element Model	 PAGEREF _Toc247168025 \h 7
4.1 3D model (CAD)	 PAGEREF _Toc247168026 \h 7
4.2 Loads, boundary conditions and symmetry	 PAGEREF _Toc247168027 \h 8
4.3 Mesh design and sensitivity	 PAGEREF _Toc247168028 \h 9
4.4 FE model validation	 PAGEREF _Toc247168029 \h 10
5. Analysis Results	 PAGEREF _Toc247168030 \h 11
5.1 Thermal analysis	 PAGEREF _Toc247168031 \h 11
5.2 Modal analysis	 PAGEREF _Toc247168032 \h 12
5.3 Design selection	 PAGEREF _Toc247168033 \h 13
5.4 Static structural analysis (thermal stress)	 PAGEREF _Toc247168034 \h 14
5.5 Discussion	 PAGEREF _Toc247168035 \h 14
6. Conclusion	 PAGEREF _Toc247168036 \h 15
References	 PAGEREF _Toc247168037 \h 16
Appendix	 PAGEREF _Toc247168038 \h 16
Appendix A. Basis of the conditions and changes from the proposal	 PAGEREF _Toc247168039 \h 16
Appendix B. Reproduction of Kim et al. (2013)	 PAGEREF _Toc247168040 \h 17
Appendix C. All design results	 PAGEREF _Toc247168041 \h 17
Appendix D. Campbell diagram	 PAGEREF _Toc247168042 \h 18
Appendix E. Symmetry and mesh design details	 PAGEREF _Toc247168043 \h 18
Appendix F. Material properties	 PAGEREF _Toc247168044 \h 22

1. Summary
모터 하우징의 방열핀은 냉각 성능, 진동 특성, 질량이 서로 맞물린 설계 대상이다. 핀을 높이거나 개수를 늘리면 냉각에 유리하지만 고유진동수 저하나 효과 감소가 따르고, 두껍게 하면 고유진동수는 높아지지만 질량이 증가한다. 이처럼 설계변수 사이에 상충(trade-off) 관계가 있어, 본 연구는 목표 온도와 진동 기준을 동시에 만족하는 가장 가벼운 핀 형상을 찾는 것을 목표로 하였다.
이를 위해 모터·액추에이터용 알루미늄(Al6061-T6) 하우징의 축방향 방열핀에 대해 핀 높이 H, 두께 t, 개수 N이 하우징 온도, 핀 고유진동수, 질량에 미치는 영향을 분석하고, 하우징 최고 온도 80 °C 이하와 핀 1차 고유진동수 1040 Hz 이상을 동시에 만족하는 가장 가벼운 설계를 선정하였다. 설계변수는 각각 세 수준(H 10·20·30 mm, t 1·2·3 mm, N 8·16·24)으로 총 27개 조합이다. 열해석은 이 중 13개 설계에 대해, 대류 열전달계수를 가정하지 않고 주위 공기의 자연대류까지 함께 계산하는 공액 열전달 해석(ANSYS Fluent, 1/4 대칭 모델)으로 수행하였다. 선정 설계는 그 운전 온도로 정적 구조해석(열응력)을 수행하였으며, 순환 대칭 모달 해석(ANSYS Workbench Mechanical)은 27개 설계 전부에 수행하였다. 해석 방법은 세 가지로 검증하였다. 단일 핀의 열전달량은 1차원 핀 이론과 0.004 % 이내로 일치하였다. 핀 달린 수평 원통의 자연대류 실험(Kim 등, 2013)을 재현한 해석은 실험의 최적 핀 개수(N = 36)를 똑같이 예측하였으나, 열량은 9~33 % 작게 나타났다. 또한 계산에 사용한 순환 대칭 모델의 고유진동수는 360° 전체 모델과 0.05 % 차이였다.
기준 설계 H20·t2·N16의 최고 온도는 99.6 °C로 기준을 넘었고, 온도에 대한 영향은 핀 높이 &gt; 핀 개수 ≫ 핀 두께 순이었으며, 80 °C를 만족한 것은 H30·N24의 세 설계 뿐이었다. 27개 설계의 모달 해석에서 핀 고유진동수는 t/H²에 비례하고 핀 개수의 영향은 거의 없었다. 냉각을 위해 핀을 30 mm로 높이면 진동수가 낮아지므로 두께로 이를 확보해야 하며, H30·t1(약 935 Hz)은 1040 Hz에 미달하였다. 따라서 두 기준을 만족하는 가장 가벼운 설계로 H30·t2·N24(74.9 °C, 1776 Hz, 647 g; 온도는 방사율 0.1 적용)를 선정하였다. 이 설계를 운전 온도로 가열하고 벽 양끝을 고정한 조건에서 벽 중앙의 열응력은 약 95 MPa(항복강도 대비 안전율 약 2.9)였다. 또한 기준 설계에서 해석으로 얻은 평균 대류 열전달계수는 6.0 W/(m²·K)로, 계획 단계의 가정값 15 W/(m²·K)가 2.5배 낙관적이었음을 확인하였다.

2. Introduction
2.1 Project background
모터 하우징은 고정자를 감싸 지지하고, 모터에서 발생한 열을 외부로 내기 위해  장착되는 부품이다. 운전 중 모터 손실은 열로 바뀌어 하우징 온도를 높이고, 동시에 회전자와 고정자 사이의 전자기력은 같은 간격으로 반복해서 흔든다. 하우징 외면의 방열핀은 표면적을 늘려 냉각을 돕지만, 핀을 높고 얇게 만들수록 고유진동수가 낮아져 공진 위험이 커지고 질량도 증가한다. 따라서 방열핀은 열 성능과 진동 특성을 함께 고려하여 설계해야 한다.
2.2 Identifying problem
프로젝트 계획 단계에서는 대류 열전달계수를 h = 15 W/(m²·K)로 일정하게 가정한 손계산으로 하우징 온도를 예측하였고, 이 경우 기준 설계 H20·t2·N16은 약 55 °C로 기준을 여유 있게 만족하는 것으로 보였다. 그러나 정지 공기의 자연대류에서 h는 일정하지 않다. 핀 간격이 좁아질수록 데워진 공기가 핀 사이에 머물러 실제 h는 감소한다. 따라서 h를 입력값으로 가정하지 않고 공기의 흐름과 열전달을 함께 계산하는 해석으로 온도를 구해야 설계를 신뢰성 있게 판단할 수 있다.
2.3 Project objectives
본 연구의 목표는 27개 설계 조합 가운데 두 기준(최고 온도 ≤ 80 °C, 핀 1차 고유진동수 ≥ 1040 Hz)을 동시에 만족하는 가장 가벼운 설계를 찾고, 선정된 설계가 운전 온도의 열응력에 견디는지 확인하는 것이다. 설계 조건과 판정 기준은 Table 1과 같다. 
모터가 0~6000 rpm으로 운전되면 주 가진 주파수가 0~800 Hz를 지나가므로, 핀 고유진동수는 800 Hz보다 충분히 높아야 한다. 본 연구는 설계 여유를 30 %로 가정하여 기준을 1040 Hz로 정하였다. 소형 모터의 방열핀에 직접 적용되는 기준은 확인하지 못하였으며, 대형 전동기의 구조 공진에 대해서는 15 % [6]에서 20 % 이상 [8]의 분리 여유가 제시되어 있어, 해석 오차와 제작 오차를 고려해 이보다 크게 잡았다. 감쇠를 무시할 때 진동수 비 1.3에서 동적 증폭은 약 2.4배이다.
&lt;Table 1. Design conditions and acceptance criteria&gt;
Category
Item
Value
Derivation / note
Geometry
Housing
Al6061-T6, OD 80 mm, ID 72 mm, L 100 mm, horizontal
Wall 4 mm
Design variables
H / t / N
10, 20, 30 mm / 1, 2, 3 mm / 8, 16, 24
27 combinations
Thermal
Heat loss
40 W
1768 W/m² on inner surface (assumed)
Ambient
25 °C still air
Natural convection (assumed)
Emissivity
0.1
Kim validation: 0.09–0.18
Vibration
Excitation
800 Hz
6000 rpm, 4 pole pairs: 2f_e = 2 × 400 Hz (assumed)
Criteria
Max. temperature
≤ 80 °C
Design requirement (assumed)
Lowest fin frequency
≥ 1040 Hz
1.3 × 800 Hz
Mass
Minimum
among designs passing both
2.4 Methodology
해석은 Fig. 1의 순서로 수행하였다. 먼저 해석 모델을 세 단계(해석 도구, 물리 모델, 대칭 단순화)로 검증한 뒤, 같은 설정으로 열해석, 정적 구조해석, 예응력 모달 해석을 단방향으로 연결하였다. 열해석에는 ANSYS Fluent를, 정적 구조해석과 모달 해석에는 ANSYS Workbench Mechanical을 사용하였다.

&lt;Figure 1. Analysis flow: validation steps and the design analysis chain&gt;
3. Theory
고체 내부의 열전도는 식 (1)로, 주위 공기는 질량·운동량·에너지 보존식으로 계산하며, 공기의 밀도 변화는 부력 항에만 반영하는 Boussinesq 근사(식 (2))를 사용하였다. 고체와 공기의 경계에서 온도와 열유속이 연속이 되도록 함께 풀기 때문에 대류 열전달계수는 입력이 아니라 해석 결과로 얻어진다.
∇⋅k∇T=0
(k = 열전도율, T = 온도)
(1)
ρ≈ρ01-βT-T0
(ρ = 공기 밀도, β = 공기 체적 열팽창계수, ρ0, T0 = 기준 밀도·온도)
(2)
하우징 지름과 온도차에 대한 Rayleigh 수(식 (3))는 약 4×10⁶~2×10⁷로 층류 한계(약 10⁹)보다 작으므로 층류로 계산하였다. 표면 복사는 식 (4)로 고려하였다.
Ra=gβΔTD3να
(g = 중력가속도, ΔT = 표면–주위 온도차, D = 하우징 지름, ν = 공기 동점성계수, α = 공기 열확산율)
(3)
qrad=εσTs4-T∞4
(qrad = 복사 열유속, ε = 방사율, σ = Stefan–Boltzmann 상수, Ts, T∞ = 표면·주위 절대온도)
(4)
정적 구조해석은 열하중에 대한 평형 방정식 식 (5)를 풀며, 열팽창이 완전히 구속되면 응력은 식 (6)과 같다.
Ku=Fth
(K = 강성 행렬, u = 절점 변위, Fth = 열하중(thermal load))
(5)
σ=-EαΔT
(σ = 구속 방향 열응력, E = 탄성계수, α = 알루미늄 선팽창계수, ΔT = 기준 온도 대비 온도 변화)
(6)
모달 해석은 식 (7)의 고유치 문제를 풀며, Kσ는 열응력에 의한 응력 강성(예응력) 행렬이다. 순환 대칭 해석에서는 조각 하나만 모델링하고, 이웃 조각 사이의 위상차를 나타내는 조화 지수 k = 0, 1, …, N/2에 대해 고유치 문제를 풀어 전체 구조의 모든 진동 모드를 얻는다.
K+Kσ-ω2Mϕ=0
(K = 강성 행렬, Kσ = 응력 강성 행렬, M = 질량 행렬, ω = 고유 각진동수, ϕ = 모드 형상)
(7)
핀 하나를 뿌리가 고정된 외팔보 판으로 보면 1차 고유진동수는 식 (8)과 같다. 진동수는 두께에 비례하고 높이의 제곱에 반비례하며, 이 관계는 5장의 결과를 해석하는 데 사용한다.
f1=1.87522πtH2E12ρ
(f1 = 1차 고유진동수, t = 핀 두께, H = 핀 높이, E = 탄성계수, ρ = 알루미늄 밀도)
(8)
4. Finite Element Model
4.1 3D model (CAD)
하우징은 외경 80 mm, 내경 72 mm, 길이 100 mm인 알루미늄 원통이며, 축방향 판형 핀 N개가 원주 방향으로 같은 간격으로 배열되어 있다(Fig. 2). 단면이 길이 방향으로 일정하므로 설계 형상은 H, t, N 세 값으로 정의된다. 첫 번째 핀은 맨 위에 두었으며, 엔드캡, 베어링, 볼트는 모델링하지 않고 경계조건으로 대신하였다. 해석 모델은 핀 뿌리를 원통 곡면까지 합친 형상이며, H30·t2·N24의 질량은 646.7 g(밀도 2.7 g/cm³, 이 중 원통 몸통 257.9 g)이다. 재료는 Al6061-T6이며, 해석에 사용한 알루미늄과 공기의 물성은 Appendix F에 정리하였다.


&lt;Figure 2. (a) Workbench CAD model of H30·t2·N24, (b) cross-section and design variables&gt;
4.2 Loads, boundary conditions and symmetry
열해석에서는 모터 손실 40 W를 하우징 안쪽 면(면적 0.0226 m²)에 열유속 1768 W/m²로 균일하게 부여하였다. 알루미늄 하우징은 온도가 거의 균일하므로 발열 분포의 영향은 작다. 하우징 양끝은 보수적으로 단열, 계산 영역의 바깥 경계(r = 0.45 m)는 25 °C 압력 출구로 두었으며, 방사율은 0.1을 적용하였다(4.4절). 정적·모달 해석에서는 하우징 벽 끝면만 고정하고 핀 끝면은 자유로 두었으며, 정적 해석에는 선정 설계의 최고 온도 74.86 °C를 기준 온도 25 °C에 대해 균일하게 부여하였다.
대칭면은 형상, 하중, 중력이 모두 대칭인 경우에만 사용하였다(Fig. 3). 열해석은 세로 중심면(x = 0)과 길이 중앙면(z = 0)을 대칭면으로 하는 1/4 모델이며, 데워진 공기가 위로 올라가므로 위아래(y = 0) 대칭과 핀 단위 대칭은 쓰지 않았다. 정적·모달 해석은 핀 하나를 포함한 1/24 조각을 순환 대칭으로 계산하여, 핀들이 서로 다른 위상으로 떠는 모드까지 모두 얻었다(상세 근거는 Appendix E).

&lt;Figure 3. Symmetry used in each analysis (modelled part in blue)&gt;
4.3 Mesh design and sensitivity
메시는 4.2절의 대칭 모델(1/4, 1/24)에 생성하고, 줄어든 계산량을 핀 주위에 집중하였다. 열해석은 모두 육면체 셀로 채우고, 핀 표면의 온도 경계층(약 8~9 mm)에 셀이 10개 이상 들어가도록 핀 사이 셀 크기를 0.6 mm 이하로 하였다(설계당 66만~75만 셀, Fig. 5(a)). 구조·모달 해석은 얇은 핀에서 굽힘 강성이 과대평가되는 전단 잠김을 피하기 위해 20절점 2차 육면체 요소(SOLID186)를 핀 두께 방향으로 2개 배치하였다(H30·t2·N24 조각 16,005 절점, Fig. 5(b)). 모든 설계에 같은 메시 규칙을 적용하였으며, 최대 skewness는 Fluent 0.057, Workbench 0.16으로 ANSYS 권장 최상 구간(0.25 이하)에 들었다(Appendix E).
셀·절점 수를 늘렸을 때 온도 상승은 1.1 %(약 1 K), 최저 진동수는 약 0.5 %, 벽 중앙 응력은 0.3 % 이내로 변하여(Table 2), 판정 여유(온도 5.1 K, 진동수 약 70 %)보다 충분히 작았다.


&lt;Figure 5. Meshes on the symmetry-reduced models: (a) Fluent quarter model (H20·t2·N16) with the symmetry plane x = 0, (b) Workbench 1/24 cyclic sector, (c) 360° full model at the node limit&gt;
&lt;Table 2. Analysis models, mesh quality and mesh convergence&gt;
Analysis
Model
Element / size / quality
Boundary conditions
Mesh convergence
Thermal (Fluent)
1/4 (x = 0, z = 0)
Linear hex, 0.66–0.75 M cells; skewness max 0.057, orthogonal quality min 0.98
1768 W/m²; adiabatic ends; outlet r 0.45 m; ε 0.1
0.32 M → 0.71 M cells: ΔT_rise 1.1 % (≈ 1 K)
Modal (Workbench)
1/24 cyclic, HI 0–12
SOLID186, 1.25 mm, 16,005 nodes; skewness max 0.16, Jacobian ratio max 1.62
Wall ends fixed, fin ends free
4,497 / 16,005 / 53,201 nodes: 1785.4 / 1776.4 / 1766.4 Hz
Static (Workbench)
1/24 cyclic
Quadratic hex (20-node), 1.25 mm, 16,005 nodes
74.86 °C uniform, ref. 25 °C; wall ends fixed
4,497 / 16,005 / 53,201 nodes: mid-wall 95.97 / 95.74 / 95.61 MPa (−0.24 %, −0.14 %)
4.4 FE model validation
해석 모델은 세 단계로 검증하였으며, 결과는 Table 3과 같다. 단일 핀 열전도는 1차원 핀 이론과, 순환 대칭 조각 모델은 360° 전체 모델과 0.05 % 이내로 일치하였다. 자연대류 모델은 Kim 등 [1]의 핀 달린 수평 원통 실험을 재현하여 최적 핀 개수 N = 36을 맞혔으나 열량은 9~33 % 작았으며, 이를 표면 복사의 누락으로 보고 하우징 해석에 방사율 0.1을 적용하였다(Appendix B).
&lt;Table 3. FE model validation (curve and all 15 cases in Appendix B)&gt;
Step
Checked
Reference
Result
(1) Solver
Single fin conduction (20 × 2 × 100 mm)
1D fin theory
Heat rate 2.217192 vs 2.217277 W (−0.004 %)
(2) Physics
Natural-convection CFD
Kim et al. (2013), 15 cases
Optimum N = 36 reproduced; heat rate 9–33 % low; ε = 0.1 from back-calculation (App. B)
(3) Symmetry
Cyclic sector, H30·t2·N24
Workbench 360° model
1776.4 vs 1777.3 Hz (−0.05 %)
(Static)
Thermal-stress set-up, unfinned tube
σ_z = −EαΔT, u_r = (1+ν)αΔT·r
−81.074 MPa and 56.340 μm: 0.000 %
5. Analysis Results
5.1 Thermal analysis
기준 설계 H20·t2·N16의 하우징 최고 온도는 99.6 °C로 기준 80 °C를 넘었다. 이때 열저항은 1.86 K/W이고 해석에서 얻은 평균 대류 열전달계수는 6.0 W/(m²·K)였다. 알루미늄의 열전도율이 높아 하우징 내부 온도 차이는 약 2 K로 거의 균일하였고, 온도 강하의 대부분은 공기 쪽에서 발생하였다(Fig. 6). 길이 중앙 단면의 공기 온도를 보면, 위쪽 핀 사이는 위로 열려 있어 데워진 공기가 열기둥을 이루며 빠져나가는 반면, 옆과 아래쪽 핀 사이에서는 데워진 공기가 핀과 벽에 막혀 머문다.
Fig. 6은 설계변수를 하나씩 바꾸었을 때의 최고 온도이다. 핀 높이를 10 mm에서 30 mm로 늘리면 52.9 K, 핀 개수를 8개에서 24개로 늘리면 27.3 K 낮아졌으나, 두께를 1 mm에서 3 mm로 바꾸었을 때는 1.0 K만 변하였다. 높이와 개수 모두 증가할수록 효과가 줄어들었는데, 핀 간격이 좁아져 이웃 핀의 열경계층이 겹치기 때문이며 Kim 등 [1]의 실험에서 핀이 36개를 넘으면 열저항이 다시 커지는 것과 같은 원리이다. 13개 설계 중 80 °C를 만족한 것은 H30·N24의 세 설계(t1 74.88 °C, t2 74.86 °C, t3 75.45 °C)뿐이었다(Appendix C).




&lt;Figure 6. Temperature (ε = 0.1): housing surface 70–100 °C (top) and mid-length air plane 25–100 °C (bottom); left baseline H20·t2·N16, right selected H30·t2·N24&gt;

&lt;Figure 7. Effect of H, N and t on the maximum housing temperature&gt;
5.2 Modal analysis
27개 설계의 핀 고유진동수는 Appendix C에 정리하였다. 가장 낮은 모드는 하우징 벽이 거의 움직이지 않고 핀 끝이 원주 방향으로 휘는 모드이며, 24개 핀 설계에서는 조화 지수 5의 위상 형태로 나타났다(Fig. 8). 진동수는 두께에 비례하고 높이의 제곱에 반비례하였으며, 핀 개수의 영향은 거의 없었다. 1040 Hz 기준을 만족하지 못한 설계는 가장 얇고 높은 H30·t1 세 설계(934~935 Hz)뿐이었다. 핀이 가장 짧은 H10 설계에서는 핀 모드보다 하우징 몸통이 찌그러지는 모드(약 7030~7210 Hz)가 먼저 나타났으나, 이 역시 800 Hz와 충분히 떨어져 있었다. 운전 온도의 열응력을 반영한 예응력 모달 해석에서 진동수 변화는 +0.07 %로 무시할 수 있었다. 선정 설계에서는 조화 지수 0~12에 대해 총 78개 모드를 구하였으며, 가장 낮은 20개 모드는 1776~1797 Hz의 좁은 범위에 모여 있었다. 이는 같은 형상의 핀들이 벽을 통해 약하게 연성되어 위상만 다르게 진동하기 때문으로 판단된다. 모달 해석에서는 알루미늄 구조의 감쇠가 작아 고유진동수에 미치는 영향이 무시할 수준이므로 감쇠를 고려하지 않았다.

&lt;Figure 7. Lowest fin mode of H30·t2·N24, 1776.4 Hz (harmonic index 5), sector expanded to 360°&gt;
5.3 Design selection
설계 선정은 네 단계로 이루어졌다. 첫째, 80 °C를 만족하려면 H30·N24가 필요하다(H30·N16은 82.9 °C). 둘째, 남은 변수인 두께는 온도를 0.6 K 범위에서만 바꾼다. 셋째, t1은 934.5 Hz로 진동 기준을 만족하지 못한다. 넷째, t2와 t3는 모두 두 기준을 만족하지만 t2가 194 g 가볍다(Table 4, Fig. 9). 따라서 H30·t2·N24를 최종 설계로 선정하였다. 기준 설계와 비교하면 최고 온도는 24.7 K 낮아지고 질량은 216 g(50 %) 증가한다. 또한 운전 속도 0~6000 rpm 전 구간에서 가진의 2차 성분(4f_e, 최대 1600 Hz)과도 교차하지 않는다(Appendix D).
&lt;Table 4. Candidate designs (H = 30 mm, N = 24); frequencies from the Workbench cyclic sector&gt;
Design
Max. temperature [°C]
Lowest fin frequency [Hz]
Mass [g]
Result
H30·t1·N24
74.88
934.5
452
Fails frequency
H30·t2·N24
74.86
1776.4
647
Selected
H30·t3·N24
75.45
2474.8
841
Passes, 194 g heavier

&lt;Figure 8. Mass vs maximum temperature of the 13 CFD designs, by result&gt;
5.4 Static structural analysis (thermal stress)
선정한 설계를 운전 온도 74.86 °C로 균일하게 가열하고 하우징 벽 양끝을 고정하여, 열팽창이 완전히 막히는 가장 불리한 조건에서 정적 구조해석을 수행하였다(Fig. 109). 벽 길이 중앙의 von Mises 응력은 95.7 MPa로, Al6061-T6의 항복강도 276 MPa(Appendix F)에 대해 안전율은 약 2.9이다. 핀 길이 중앙의 응력은 77.4 MPa이다. 하우징 안쪽 면은 길이 중앙에서 반지름 방향으로 65.6 μm 늘어나, 양끝이 고정된 술통 모양으로 변형되었다.
최대 응력은 고정된 벽 끝면과 자유로운 핀 끝면이 만나는 모서리에서 나타났다. 메시를 2.5 → 1.25 → 0.625 mm로 세분화하면 모서리 값은 243.6 → 301.5 → 344.1 MPa로 계속 증가하였다(Fig. 109(b)). 이는 고정 경계와 자유 경계가 날카로운 모서리에서 만나 이론적으로 응력이 무한대가 되는 응력 특이점이므로 판정에 사용하지 않고, 메시에 대해 수렴하는 벽 중앙 값(4.3절)을 대표 응력으로 사용하였다. 실제 부품에서는 이 모서리에 필렛을 주어 응력 집중을 줄일 수 있다.


&lt;Figure 9. Static structural analysis of H30·t2·N24 at 74.86 °C: (a) von Mises stress, sector expanded to 360°, (b) mesh study — mid-wall stress converges, edge-corner peak keeps growing (stress singularity)&gt;
5.5 Discussion
(1) 계획 단계 손계산과 해석의 비교 (Fig. 11). 대류 열전달계수를 15로 고정한 손계산은 온도 상승을 해석의 1/2~1/3로 작게 예측하였다(예: H30·N24 손계산 40.8 °C, 해석 74.9 °C). 정지 공기 자연대류의 실제 h는 약 6 W/(m²·K)이며 핀이 촘촘할수록 더 작아지는데, 손계산은 이를 반영하지 못한다. 반면 핀 진동수는 얇고 높은 핀에서 외팔보 공식과 3 % 이내로 일치하였으나, 두껍고 짧은 핀일수록 공식이 해석보다 크게 나왔다. 짧고 두꺼운 핀에서는 핀 뿌리와 하우징 벽의 변형, 전단 변형의 영향이 커져 완전 고정 외팔보 가정에서 벗어나기 때문으로 판단된다. 즉 진동은 손계산으로 미리 걸러 낼 수 있지만, 자연대류 온도는 해석 없이 판단하면 위험하다.
(2) 두께가 온도에 영향을 주지 않는 이유. 알루미늄 핀의 효율은 약 0.99로 핀 내부 열저항이 이미 매우 작아, 두께를 늘려도 방열이 거의 개선되지 않는다. 오히려 3 mm에서는 핀 사이 공기 통로가 좁아져 온도가 약간 높아졌다. 따라서 두께는 온도가 아니라 진동과 질량으로 정하는 변수이며, 본 설계는 이 성질을 이용해 열과 진동의 충돌을 해결하였다.
(3) 판정 여유와 한계. 온도 여유 5.1 K는 메시 오차(약 1 K)보다 크고, 진동수 여유는 약 70 %이다. 다만 실물 시험 대신 논문 실험으로 모델을 검증하였고, 엔드캡 단열과 완전 고정을 가정하였다. 온도 여유는 방사율 0.1 가정에 의존한다(복사가 없으면 80.16 °C). 방사율 0.1은 논문 실험 1건에서 열량 차이 −2.2 %로 확인하였으나, H20 데이터에서 역산한 값이다. 또한 가진의 2차 성분(1600 Hz)과 추천 설계 진동수의 차이는 11 %로 실제 가진 스펙트럼의 확인이 필요하다.

&lt;Figure 10. Planning hand calculation vs analysis: (a) temperature, (b) fin natural frequency&gt;
6. Conclusion
&lt;Table 5. Final assessment&gt;
Criterion
Baseline H20·t2·N16
Selected H30·t2·N24
Max. temperature ≤ 80 °C
99.6 °C ✗
74.9 °C ✓
Lowest fin frequency ≥ 1040 Hz
3852 Hz ✓
1776 Hz ✓
Mass
431 g
647 g (+216 g)
Thermal stress (static)
—
95.7 MPa, SF ≈ 2.9
본 연구에서는 모터 하우징 방열핀의 높이, 두께, 개수가 온도, 고유진동수, 질량에 미치는 영향을 검증된 해석 모델로 분석하여 다음 결론을 얻었다.
1. 해석 모델을 1차원 핀 이론, 논문 실험, 360° 전체 모델의 세 단계로 검증하였다.
2. 하우징 최고 온도는 핀 높이 &gt; 핀 개수 ≫ 핀 두께 순으로 영향을 받았다.
3. 핀 고유진동수는 t/H²에 비례하며 핀 개수의 영향은 거의 없었다.
4. 두 기준을 동시에 만족하는 가장 가벼운 설계는 H30·t2·N24(74.9 °C, 1776 Hz, 647 g)이며, 운전 온도의 열응력(약 95 MPa, 안전율 약 2.9)에도 충분히 견딘다.
5. 계획 단계의 가정 h = 15 W/(m²·K)는 실제보다 2.5배 낙관적이었으며, 자연대류로 냉각되는 하우징의 온도는 손계산만으로 판단해서는 안 된다.
향후 실물 시험(열 시험, 탭 테스트), 엔드캡을 통한 열 경로, 가진 고조파에 대한 검토가 필요하다.
References
[1] H. J. Kim, B. H. An, J. Park, D.-K. Kim, "Experimental study on natural convection heat transfer from horizontal cylinders with longitudinal plate fins," J. Mech. Sci. Technol., vol. 27, no. 2, pp. 593–599, 2013, doi: 10.1007/s12206-012-1236-3.
[2] M. Grabowski et al., "Numerical simulation and experimental verification of heat transfer from a finned housing of an electric motor," Energy Convers. Manag., vol. 125, pp. 91–96, 2016, doi: 10.1016/j.enconman.2016.05.038.
[3] T. L. Bergman, A. S. Lavine, F. P. Incropera, D. P. DeWitt, Fundamentals of Heat and Mass Transfer, 7th ed. Wiley, 2011. [check edition]
[4] ASM Aerospace Specification Metals, "Aluminum 6061-T6; 6061-T651," material data sheet (MatWeb).
[5] J. F. Gieras, C. Wang, J. C. Lai, Noise of Polyphase Electric Motors. CRC Press, 2006. [check the 2f_e statement]
[6] J. Keck, T. Feese, "Design and analysis of large induction motors from a mechanical standpoint," Turbomachinery Laboratory, Texas A&amp;M Engineering Experiment Station, 2023. (API 541 separation margin)
[7] Ansys Inc., Ansys 2026 R1 Help: Mechanical (cyclic symmetry, SOLID186), Fluent Theory Guide (Boussinesq model, discrete ordinates radiation).
[8] S. Al Dossary, W. Khalaf Allah, "Mitigating structural resonance in an electric motor support: A field case study," Hydrocarbon Processing, digital exclusive, Nov. 2025.
Appendix
Appendix note
Appendices are outside the 12-page body [check with the tutor]. Then the Copykiller report including the GPT check.
Appendix A. Basis of the conditions and changes from the proposal
Table 1의 조건 중 모터 손실 40 W, 주위 25 °C, 운전 속도와 극쌍 수, 온도 기준 80 °C는 대표 운전 조건으로 가정한 값이다. 계획 대비 다음을 변경하였다. 대류 열전달계수를 가정하는 대신 공액 열전달 해석을 사용하였고, 실물 시험 대신 공개된 논문 실험으로 모델을 검증하였다. 해석 설계는 열해석 13개와 모달 해석 27개로 확장하였으며, 하모닉 해석 대신 캠벨 선도로 운전 범위의 공진을 확인하였다. [결정 필요: 베어링 시트 66 °C 기준 제외 문장]
극쌍 수 4인 모터가 6000 rpm(100 rev/s)으로 회전하면 전기 주파수는 fe = 4 × 100 = 400 Hz이다. 고정자의 한 지점에서는 회전자의 N극과 S극이 번갈아 지나가며 자속밀도의 부호가 바뀌는데, 전자기력은 자속밀도의 제곱에 비례하여 극의 부호와 무관하게 작용한다. 따라서 가장 낮은 가진 성분은 2fe = 800 Hz이며 [5], 이를 주 가진 주파수로 두었다. 고차 성분은 5.5절에서 한계로 다룬다.
Appendix B. Reproduction of Kim et al. (2013)
계산 시간을 줄이려고 먼저 2차원 단면 모델(N = 18, ΔT = 32.4 K)을 시도하였다. 이 모델은 원통 양끝에서 핀 사이로 들어오는 축방향 흐름을 표현하지 못해 열량을 실험보다 75 % 작게 예측하였고, 같은 조건의 3차원 모델은 −14 %였다. 따라서 이후 모든 열해석은 3차원 모델로 수행하였다.
Kim 등 [1]은 본 연구와 같은 물리 현상을 다루고 형상과 측정 불확도가 모두 공개되어 있어 검증 대상으로 선정하였다. 3차원 모델의 열량은 15개 경우 모두 실험보다 9~33 % 작았다(Table 6). 이 차이는 측정 불확도(약 1~6 %)보다 크고 방향이 일정하므로, 해석에서 빠진 표면 복사 때문으로 판단하였다. 차이를 복사로 메우는 방사율을 역산하면 0.09~0.18이며, 같은 설정에 방사율 0.1만 추가하여 1건(N = 18, ΔT 32 K)을 다시 계산한 결과 열량 차이가 −14.5 %에서 −2.2 %로 줄어 계산 전에 정한 기준(|차이| ≤ 10 %) 안에 들었다. 다만 방사율은 같은 H20 데이터에서 역산한 값이므로 이는 일관성 확인이며, 보정에 쓰지 않은 H30 경우의 비교는 남은 과제이다.
&lt;Table 6. Kim et al. (2013) reproduction, all 15 cases (H = 20 mm, t = 1 mm, no radiation)&gt;
N
ΔT [K]
q exp. [W]
q CFD [W]
Diff.
R_th exp. [K/W]
R_th CFD [K/W]
9
12.4
1.66
1.34
−19.2 %
7.45 ± 0.4
9.25
9
32.6
5.37
4.82
−10.2 %
6.08 ± 0.1
6.76
9
49.6
9.35
8.42
−10.0 %
5.31 ± 0.09
5.89
12
12.9
1.92
1.55
−19.1 %
6.74 ± 0.3
8.30
12
32.0
6.33
5.34
−15.7 %
5.05 ± 0.1
5.99
12
49.3
10.9
9.51
−12.8 %
4.54 ± 0.06
5.19
18
12.7
2.34
1.82
−22.3 %
5.45 ± 0.4
6.98
18
32.4
7.49
6.41
−14.4 %
4.33 ± 0.07
5.06
18
48.8
12.9
11.2
−12.9 %
3.78 ± 0.05
4.34
36
12.9
2.92
2.19
−24.8 %
4.43 ± 0.3
5.88
36
32.0
9.32
8.29
−11.1 %
3.43 ± 0.08
3.86
36
47.4
16.0
14.5
−9.2 %
2.96 ± 0.06
3.26
72
12.5
2.35
1.56
−33.4 %
5.31 ± 0.3
7.99
72
31.8
7.54
5.98
−20.7 %
4.21 ± 0.09
5.32
72
47.6
13.0
10.9
−16.0 %
3.66 ± 0.06
4.36
Note. Radiation re-run, 1 case (N = 18, ΔT 32.0 K, same set-up with ε = 0.1 added): q exp. 7.37 W (7.49 W at 32.4 K scaled by ΔT^1.25), q CFD no radiation 6.30 W (−14.5 %), q CFD ε = 0.1 7.21 W (−2.2 %). ε = 0.1 was back-calculated from the same H20 data, so this is a calibration check; the H30 cases not used for calibration remain to be compared.

&lt;Figure 12. Thermal resistance vs number of fins: CFD and Kim et al. (2013) experiment&gt;
Appendix C. All design results
&lt;Table 7. Maximum housing temperature of the 13 CFD designs (ε = 0.1)&gt;
Design
Mass [g]
Max. temperature [°C]
Design
Mass [g]
Max. temperature [°C]
H10·t2·N8
301
152.3
H30·t2·N8
388
103.2
H10·t2·N16
344
135.8
H30·t2·N16
517
82.9
H10·t2·N24
388
129.3
H30·t2·N24
647
74.9
H20·t2·N8
344
120.2
H20·t1·N16
344
99.7
H20·t2·N16
431
99.6
H20·t3·N16
517
100.6
H20·t2·N24
517
92.9
H30·t1·N24
452
74.9
H30·t3·N24
841
75.5
&lt;Table 8. Lowest fin natural frequency [Hz] of all 27 designs (Workbench cyclic sector, no pre-stress); below 1040 Hz only for H = 30 mm, t = 1 mm&gt;
H [mm]
N
t = 1 mm
t = 2 mm
t = 3 mm
10
8
7973.0
12081.7
16555.0
10
16
7906.3
11240.4
15125.7
10
24
7809.6
11847.5
14279.8
20
8
2080.9
3819.1
4974.8
20
16
2082.6
3852.0
5118.7
20
24
2080.6
3836.2
5057.8
30
8
934.1
1765.7
2413.2
30
16
935.0
1778.3
2471.9
30
24
934.5
1776.4
2474.8
&lt;Table 9. Planning hand calculation vs analysis (temperature: T = 25 + 40/(15A); frequency: f = 816 t/H²)&gt;
Design (t = 2 mm)
Hand calc. [°C]
CFD [°C]
Fin (N = 24)
Hand calc. [Hz]
ANSYS [Hz]
H10·N8
89.8
152.3
H30·t1
907
934.5
H10·N16
71.7
135.8
H30·t2
1813
1776.4
H10·N24
61.5
129.3
H30·t3
2720
2474.8
H20·N8
71.7
120.2
H20·t1
2040
2080.6
H20·N16
54.9
99.6
H20·t2
4080
3836.2
H20·N24
47.0
92.9
H20·t3
6120
5057.8
H30·N8
61.5
103.2
H10·t2
16320
11847.5
H30·N16
47.0
82.9
H30·N24
40.8
74.9
Appendix D. Campbell diagram

&lt;Figure 13. Campbell diagram: excitation orders 2f_e and 4f_e vs fin modes of the H30·N24 candidates&gt;
Appendix E. Symmetry and mesh design details
4.2절과 4.3절에서 요약한 대칭 단순화와 메시 설계의 근거를 결정 순서대로 정리하였다.
(1) 모델 크기의 제약. ANSYS 학생판은 Fluent 셀 약 100만 개, Mechanical 절점 12.8만 개로 계산 크기가 제한된다. 하우징 전체(360°, 길이 100 mm)를 본 연구의 메시 밀도로 구성하면 열해석은 약 300만 셀, 구조·모달 해석은 약 39만 절점(추정)으로 한도의 약 3배가 되므로, 대칭을 이용한 단순화가 필요하였다.
(2) 열해석의 대칭. 먼저 계산 시간을 줄이기 위해 원통 단면만 계산하는 2차원 모델을 시도하였으나, 검증 실험 [1]보다 열량이 75 % 작게 나와 사용하지 않았다(4.4절). 3차원 모델에서는 형상, 하중, 중력 방향이 모두 대칭인 면만 대칭면으로 사용하였다. 세로 중심면(x = 0)은 중력이 면 안에 놓여 좌우의 공기 흐름이 같고, 길이 중앙면(z = 0)은 발열과 양끝 조건이 앞뒤로 같으므로 대칭면으로 사용하였다. 첫 번째 핀을 맨 위에 두었으므로 N = 8, 16, 24 모두 핀 배치가 x = 0 면에 대칭이며, 맨 위와 맨 아래의 핀은 대칭면에서 두께의 절반만 모델링된다(Fig. 5(a)). 가로면(y = 0)은 데워진 공기가 위로 올라가 위아래 흐름이 다르므로 사용할 수 없고, 같은 이유로 핀 위치마다 냉각 조건이 달라 핀 하나만 포함하는 순환 대칭도 사용할 수 없다. 메시는 x ≥ 0, z ≥ 0 영역에만 생성하고, 잘린 두 면에 Fluent의 symmetry 경계조건을 부여하였다. 선정 설계 H30·t2·N24의 메시는 Fig. 14와 같다.

&lt;Figure 14. Fluent mesh of the selected H30·t2·N24 on the mid-length plane&gt;
(3) 구조·모달 해석의 대칭. 구조·모달 해석에는 공기 흐름이 없어 중력에 의한 제약이 없고, 형상과 구속이 핀 간격마다 반복된다. 따라서 핀 하나를 포함한 360°/N 조각(N = 24에서 15°)만 모델링하였다. 조각의 두 절단면에 거울 대칭 조건을 주면 대칭 모드만 얻어지므로, 원통 좌표계에서 −7.5° 면을 Low, +7.5° 면을 High 경계로 하는 Cyclic Region을 지정하고 조화 지수 0~12에 대해 각각 6개 모드를 계산하였다. 순환 대칭 해석은 조각을 두 벌(cos, sin 성분)로 구성하여 풀기 때문에 조각의 절점 수는 한도의 절반인 6.4만 개 이하여야 하며, 메시 수렴 확인의 가장 촘촘한 단계(53,201 절점)는 이 범위에서 정하였다. 정적 구조해석의 하중은 균일 온도이므로 반복 대칭을 깨지 않아 같은 조각을 사용하였다.
(4) 대칭 단순화의 확인. 360° 전체 모델은 한도(12.8만 절점)에 맞추기 위해 단면 약 2 mm, 길이 방향 20분할로 메시를 성기게 구성하여 125,904 절점으로 계산하였다(Fig. 5(c)). 조각 모델의 최저 진동수 1776.4 Hz는 이 전체 모델의 1777.3 Hz와 −0.05 % 차이였다(4.4절). 조각 메시를 축방향에서 본 모습은 Fig. 15와 같다.

&lt;Figure 15. Workbench sector mesh of H30·t2·N24 seen along the axis, 2 elements through the fin thickness&gt;
(5) 메시 크기의 결정. 메시 크기는 물리적 길이에서 정하였으며, 설정과 근거는 Table 10과 같다. 열해석 메시는 Python으로 작성한 구조 격자 생성기로 만들어 모든 셀이 육면체이며, H, t, N만 바꾸어 모든 설계에 같은 규칙을 적용하였다. 핀이 많아지면 핀 사이 틈(H30·N24에서 약 12 mm)이 경계층 두 개의 두께보다 좁아져 경계층이 겹치는데, 이 현상이 핀 개수의 효과가 줄어드는 원인이므로 틈 전체를 0.6 mm 이하의 셀로 채웠다. 구조·모달 메시는 Workbench Mechanical의 MultiZone 방식으로 생성한 2차 육면체 요소이다. 검증에 사용한 Kim 등 [1]의 재현 해석에도 같은 방식의 격자를 사용하였다(Fig. 16).
&lt;Table 10. Mesh settings and their basis&gt;
Analysis
Location
Setting
Basis
Thermal (Fluent)
Gap between fins
Cell spacing ≤ 0.6 mm, refined towards the fin surface
Thermal boundary layer ≈ 8–9 mm (hand estimate): at least 10 cells across it

Fin height
24 divisions
Temperature and velocity change from root to tip

Air outside the fins
Growth ratio 1.12; outer boundary at r = 0.45 m
Small gradients far from the fins; boundary far enough not to disturb the plume

Housing wall / fin solid
4 / 2 divisions through the thickness
Conduction path of the heat flux; small temperature difference in aluminium

Axial direction
16 divisions over the half length (50 mm); 1 mm growing by 1.15 beyond the end
Flow changes sharply at the housing end
Modal / static (Workbench)
Fin thickness
2 quadratic hex elements (20-node)
Fin bending without shear locking

Cross-section / axial
1.25 mm / 40 divisions (2.5 mm)
Mesh change below 0.6 % (Table 2)



&lt;Figure 16. Mesh of the Kim et al. (2013) reproduction, N = 18, H = 20 mm: whole section (left) and close-up near the top fin (right)&gt;
(6) 메시 품질. 선정 설계 H30·t2·N24의 메시 품질을 확인하였다. Fluent 메시(750,528 셀)는 orthogonal quality 최소 0.98(1이 이상적), equiangle skewness 최대 0.057(0이 이상적)이고(Fig. 17), Workbench 조각 메시(16,005 절점)는 skewness 최대 0.16, Jacobian ratio 최대 1.62이다(Fig. 18(a)). 두 메시 모두 정렬된 육면체로 구성되어 skewness가 ANSYS 권장 기준의 가장 좋은 구간(0.25 이하)에 든다. Workbench의 평균 element quality(0.63)가 낮은 것은 요소가 길이 2.5 mm × 두께 1 mm로 길쭉하기 때문이며(Fig. 18(b)), 길이 방향 분할을 2배로 늘려도 최저 진동수 변화는 0.001 %로 결과에 영향이 없었다.

&lt;Figure 17. Fluent histograms of the selected-design mesh (750,528 cells; vertical axis: % of cells): (a) orthogonal quality (min 0.98), (b) equiangle skewness (max 0.057)&gt;

&lt;Figure 18. Workbench sector mesh of the selected design (16,005 nodes) coloured by (a) skewness (max 0.16) and (b) element quality (min 0.43, elements elongated along the length)&gt;
Appendix F. Material properties
재료 물성은 Table 11과 같다. 알루미늄 물성은 ASM 데이터시트 [4]의 값을, 공기 물성은 검증 대상 논문 [1]과 같은 값을 사용하였다.
&lt;Table 11. Material properties [ref. ASM data sheet; Kim et al.]&gt;
Material
Property
Value
Al6061-T6
E / ν / ρ
68.9 GPa / 0.33 / 2700 kg/m³
α / k
23.6 × 10⁻⁶ K⁻¹ / 167 W/(m·K)
Yield strength
≈ 276 MPa
Air
k / ν / α
0.026 W/(m·K) / 1.6 × 10⁻⁵ m²/s / 2.23 × 10⁻⁵ m²/s
β / ρ
0.0033 K⁻¹ / 1.165 kg/m³
(Al6061-T6: E = 탄성계수, ν = 푸아송비, ρ = 밀도, α = 선팽창계수, k = 열전도율)
(Air: k = 열전도율, ν = 동점성계수, α = 열확산율, β = 체적 열팽창계수, ρ = 밀도)
