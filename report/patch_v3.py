"""Make build_deck_v3.py from build_deck_v2.py: flow fixes from the 12/4 first-listener review."""
p_in, p_out = 'build_deck_v2.py', 'build_deck_v3.py'
s = open(p_in, encoding='utf-8').read()


def rep(a, b):
    global s
    assert s.count(a) == 1, (a[:70], s.count(a))
    s = s.replace(a, b)


def cut(a, b):
    global s
    i, j = s.index(a), s.index(b)
    s = s[:i] + s[j:]


rep('"""Build NOVA 4 CAE deck v2 (v1 + 15 s problem video slide after contents)',
    '"""Build NOVA 4 CAE deck v3 (v2 + flow fixes from the 12/4 first-listener review)')
# contents: 6 items
rep('''         ("5", "결론", "강도 확인 · 판정표 · 한계")]''', '''         ("5", "결론", "강도 확인 · 판정표 · 한계"),
         ("6", "기존과 다른 점", "열만 본 핀 설계 vs 열 + 진동 + 무게")]''')
rep('("1", "문제 정의", "짐이 무거우면 모터가 뜨거워진다 · 핀을 키우면 떤다")',
    '("1", "문제 정의", "실제 모터 NOVA 4 · 25 kgf 극한상황 · 핀을 키우면 떤다")')
rep('    y = 1.65 + i * 0.98', '    y = 1.5 + i * 0.86')

# merged load-chain + extreme slide
rep('''sl = new("1. 문제 정의 – 짐이 무거워질수록 모터가 버리는 열은 빠르게 커진다",
         "[발표 ?] 드론은 공기를 아래로 밀어 뜹니다. 무게가 늘면 회전수와 토크가 늘고, 전류가 늘면 열은 전류의 제곱으로 늘어납니다. "
         "우리 설계점은 이륙중량 25 kgf, 모터 4개입니다.")''',
    '''SL_CHAIN = sl = new("1. 극한상황 – 25 kgf면 모터 한 대가 217 W를 버린다: 제조사 시험의 4.6배",
         "[발표 ?] 총 25 kgf를 모터 4개가 들면 한 대가 6.25 kgf, 제조사 최대 추력 12.5 kg의 절반을 호버링 내내 냅니다. "
         "무게가 늘면 회전수와 토크가 늘고, 열은 전류의 제곱으로 늘어 217 W가 됩니다. 제조사 30 A 시험 손실 47.2 W의 4.6배입니다. "
         "짧은 핀으로 이 열을 빼려면 높이 10 mm 핀이 43장 필요하고, 핀 사이가 3.7 mm로 한계 3.3 mm에 거의 붙습니다. 그래서 핀을 키워야 합니다.")''')
rep('''eqs = [("추력", "T = C_T ρ n² D⁴  →  무게가 a배면 rpm은 √a배"),
       ("발열", "Q ≈ I²R + 무부하 손실  →  전류의 제곱으로 증가")]
for i, (a, b) in enumerate(eqs):
    y = 4.6 + i * 0.75
    text(sl, 0.6, y, 1.4, 0.6, a, size=16, bold=True, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
    box(sl, 2.0, y, 10.7, 0.6, fill=None, line=NAVY)
    text(sl, 2.1, y, 10.5, 0.6, b, size=16, anchor=MSO_ANCHOR.MIDDLE)
source(sl, "출처: docs/해석계획/ANSYS_해석계획.md 1.1절 · docs/formulas/01_drone_weight_rpm.md · M. Drela, First-Order DC Electric Motor Model, MIT, 2007")''',
    '''eqs = [("하중", "6.25 kgf = 최대 추력 12.5 kg의 50 %를 호버 내내"),
       ("추력", "T = C_T ρ n² D⁴  →  무게가 a배면 rpm은 √a배"),
       ("발열", "Q ≈ I²R + 무부하 손실  →  전류의 제곱으로 증가")]
for i, (a, b) in enumerate(eqs):
    y = 4.4 + i * 0.62
    text(sl, 0.6, y, 1.1, 0.52, a, size=14, bold=True, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
    box(sl, 1.7, y, 5.6, 0.52, fill=None, line=NAVY)
    text(sl, 1.8, y, 5.45, 0.52, b, size=13, anchor=MSO_ANCHOR.MIDDLE)
box(sl, 0.6, 6.3, 6.7, 0.5, fill=WHITE, line=RED)
text(sl, 0.7, 6.3, 6.55, 0.5, "한계: 짧은 핀(H 10 mm)은 43장 필요 → 간격 3.7 mm (하한 3.3 mm)",
     size=12, bold=True, color=RED, anchor=MSO_ANCHOR.MIDDLE)
cd = CategoryChartData(); cd.categories = ["제조사 시험 30 A", "25 kgf 호버 (우리 조건)"]
cd.add_series("모터 1개 발열 [W]", (47.2, 217))
gf = sl.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(7.6), Inches(4.25), Inches(5.1), Inches(2.6), cd)
ch = gf.chart; ch.has_legend = False; ch.has_title = True
ch.chart_title.text_frame.text = "모터 1개 발열 [W]  ×4.6"
ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(13)
ch.chart_title.text_frame.paragraphs[0].runs[0].font.name = FONT
pl = ch.plots[0]; pl.gap_width = 80; pl.has_data_labels = True
pl.data_labels.font.size = Pt(14); pl.data_labels.font.bold = True; pl.data_labels.number_format = '0.0'
pl.data_labels.number_format_is_linked = False; pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
ser = pl.series[0]
for idx, col in ((0, MIST), (1, RED)):
    pt = ser.points[idx]; pt.format.fill.solid(); pt.format.fill.fore_color.rgb = col
ch.value_axis.has_major_gridlines = False; ch.value_axis.visible = False; ch.value_axis.maximum_scale = 260
ch.category_axis.tick_labels.font.size = Pt(12); ch.category_axis.tick_labels.font.name = FONT
source(sl, "출처: 해석계획 1.1절 · Drela 모터 모델(MIT, 2007) · NOVA 4 자료표 1쪽(최대 추력), 시험 보고서 2024-04-08(30 A: 447.0 − 399.8 W) · 손계산 D01(t 0.3 mm, N 43)")''')
rep('''    box(sl, x, 2.0, 2.0, 0.5, fill=RED if last else NAVY)
    text(sl, x, 2.0, 2.0, 0.5, a,''', '''    box(sl, x, 1.65, 2.0, 0.5, fill=RED if last else NAVY)
    text(sl, x, 1.65, 2.0, 0.5, a,''')
rep('''    box(sl, x, 2.5, 2.0, 1.6, fill=TINT)
    text(sl, x, 2.6, 2.0, 0.8,''', '''    box(sl, x, 2.15, 2.0, 1.95, fill=TINT)
    text(sl, x, 2.35, 2.0, 0.9,''')
rep('''    text(sl, x, 3.4, 2.0, 0.6, c, size=12''', '''    text(sl, x, 3.35, 2.0, 0.6, c, size=12''')
rep('''    if not last: arrow(sl, x + 2.03, 3.1, 0.42, 0.36)''', '''    if not last: arrow(sl, x + 2.03, 2.9, 0.42, 0.36)''')
# drop the separate extreme slide (merged above)
cut('# ---------------------------------------------------------------- 4 extreme condition',
    '# ---------------------------------------------------------------- 5 NOVA 4')
# NOVA slide: limitation
rep('''sl = new("1. 실제 제품 – 무인기 모터 NOVA 4는 몸체 바깥의 짧은 핀으로 열을 뺀다",''',
    '''SL_NOVA = sl = new("1. 실제 제품과 한계 – NOVA 4의 짧은 핀은 30 A · 47.2 W 시험까지만 공개됐다",''')
rep('''"제조사 핀은 높이 약 12 mm로 짧고, 시험 조건은 바람 10 m/s입니다.")''',
    '''"제조사 핀은 높이 약 12 mm로 짧고, 공개된 열 시험은 30 A, 손실 47.2 W까지입니다. 짐이 무거워지면 이 핀으로 충분한지 알 수 없습니다.")''')
rep('''text(sl, 0.6, 4.2, 7.3, 0.4, "안쪽 축만 돌고(인러너) 겉몸체는 안 돈다 → 몸체 바깥 전체에 핀", size=14, bold=True, color=NAVY)''',
    '''text(sl, 0.6, 4.2, 7.3, 0.4, "안쪽 축만 돌고(인러너) 겉몸체는 안 돈다 → 몸체 바깥 전체에 핀", size=14, bold=True, color=NAVY)
box(sl, 0.6, 5.0, 7.3, 1.0, fill=WHITE, line=RED)
text(sl, 0.7, 5.0, 7.1, 1.0, [[("한계  ", {"bold": True, "color": RED}), ("공개 열 시험 = 30 A, 손실 47.2 W까지", {"bold": True})],
                             "무거운 배달 짐에서 이 짧은 핀으로 충분한지는 근거가 없다"],
     size=14, anchor=MSO_ANCHOR.MIDDLE)''')
# trade-off slide: basis of 1,662 Hz in the body
rep('''         ("N ↑", "핀 개수", "면적 ↑ → 온도 ↓", "간격 ≥ 3.3 mm 한계")]''',
    '''         ("N ↑", "핀 개수", "면적 ↑ → 온도 ↓", "간격 ≥ 3.3 mm\\n(경계층 2개 두께)")]''')
rep('''box(sl, 0.6, 5.65, 5.95, 0.75, fill=None, line=NAVY)
text(sl, 0.7, 5.65, 5.8, 0.75, [[("핀 1장 = 외팔 판   ", {"bold": True, "color": NAVY}), ("f = c · t / H²,  c = 798.8 m/s", {})]],
     size=15, anchor=MSO_ANCHOR.MIDDLE)''',
    '''box(sl, 0.6, 5.5, 5.95, 1.15, fill=None, line=NAVY)
text(sl, 0.7, 5.5, 5.8, 1.15, [[("핀 1장 = 외팔 판  ", {"bold": True, "color": NAVY}), ("f = c·t/H²  (c 798.8 m/s, 이전 FEM 보정)", {"size": 13})],
                              [("기준  ", {"bold": True, "color": RED}), ("모터 가진 2f_e 1,278 Hz × 여유 1.3 = ", {"size": 13}),
                               ("1,662 Hz", {"bold": True, "color": RED})]],
     size=14, anchor=MSO_ANCHOR.MIDDLE)''')
# prior-work slide becomes the difference slide after the conclusion
rep('''sl = new("1. 선행 연구 – [검색 후 채움] 열만 본 핀 설계와 우리 설계의 차이",''',
    '''SL_DIFF = sl = new("6. 기존과 다른 점 – 열만 본 핀 설계에 진동 · 무게 기준을 더했다 (선행 연구 검색 후 확정)",''')
# objective: 4 criteria, 23 explained, 100 °C note
rep('''crit = [("하우징 최고 온도", "≤ 100 °C"), ("가장 낮은 핀 진동수", "≥ 1,662 Hz"), ("핀 무게", "최소")]
for i, (a, b) in enumerate(crit):
    y = 2.1 + i * 1.05
    box(sl, 9.3, y, 3.4, 0.9, fill=WHITE, line=NAVY)
    text(sl, 9.4, y, 1.8, 0.9, a,''', '''crit = [("하우징 최고 온도", "≤ 100 °C"), ("가장 낮은 핀 진동수", "≥ 1,662 Hz"), ("핀 무게", "최소"),
        ("열응력 (최경량안)", "안전율 ≥ 1")]
for i, (a, b) in enumerate(crit):
    y = 2.1 + i * 0.8
    box(sl, 9.3, y, 3.4, 0.7, fill=WHITE, line=NAVY)
    text(sl, 9.4, y, 1.8, 0.7, a,''')
rep('''    text(sl, 11.1, y, 1.55, 0.9, b, size=18,''', '''    text(sl, 11.1, y, 1.55, 0.7, b, size=16,''')
rep('''"23개 (H, t) × 최소 N 탐색  →  두 기준 통과안 중 가장 가벼운 핀",''',
    '''"23개 (H, t) = 높이 8 × 두께 3 − 겹침 1  →  최소 N  →  가장 가벼운 안",''')
rep('''source(sl, "출처: 해석계획 1.1~1.3절 · t_min(H) = 1,662''',
    '''source(sl, "출처: 해석계획 1.1~1.3절 · 온도 기준은 제조사 고정자 한계 100 °C를 하우징에 적용(여유 없음) · t_min(H) = 1,662''')
# analysis flow: no internal job codes
rep('''[[("D01~D23  ", {"bold": True, "color": NAVY}), ("설계 23개 × ①열 + ③모달", {})],
                              [("S01 → F02  ", {"bold": True, "color": NAVY}), ("가장 가벼운 안에 ② + 예응력 ③", {})]]''',
    '''[[("설계 23개  ", {"bold": True, "color": NAVY}), ("① 열 + ③ 모달", {})],
                              [("가장 가벼운 안  ", {"bold": True, "color": NAVY}), ("② 열응력 + ③ 예응력 모달", {})]]''')
rep('''[[("팀 노트북 6대 대기열", {"bold": True, "color": RED})],
                              "작업 하나 = 설계 하나, 자동 검사 후 결과 커밋"]''',
    '''[[("23개 설계를 팀 노트북 6대가 나눠 계산", {"bold": True, "color": RED})],
                              "자동 대기열: 작업 하나 = 설계 하나, 에너지 수지 자동 검사"]''')
rep('''"Cyclic Region\\n조화 지수 0 ~ N/2")]''', '''"Cyclic Region, 조화 지수 0 ~ N/2\\n예응력: 열응력이 진동수를 바꾸나")]''')
# BC slide
rep('''"불리한 가정에서 통과하면 실제로도 통과한다 → h는 Fluent(F03), 뒤 끝면은 F04로 따로 확인"''',
    '''"불리한 가정에서 통과하면 실제로도 통과한다 → h는 Fluent 유동해석으로, 뒤 끝면은 h 49로 바꿔 따로 확인"''')
# verification titles / table
rep('''"3. 해석 검증 ① – 메시를 줄여도 답이 안 바뀌는 크기를 먼저 정한다 [M00]"''',
    '''"3. 해석 검증 ① – 메시를 줄여도 답이 안 바뀌는 크기를 먼저 정한다"''')
rep('''sl = new("3. 해석 검증 ② – 합격 기준을 먼저 적고 여섯 가지로 확인한다",''',
    '''sl = new("3. 해석 검증 ② – 열 수지 · 손계산 · Fluent h · 끝면 가정으로 모델을 확인한다",''')
rep('''rws = [["에너지 수지", "대류로 나간 열 vs 넣은 217 / N W", "오차 ≤ 1 %", "[M00 · D]"],
       ["메시 수렴", "칸 크기 7단계", "변화 ≤ 2 %, 감소", "[M00]"],
       ["손계산 (열)", "바깥 벽 평균 온도 손계산 vs ANSYS 최고", "[팀 결정]", "[D]"],
       ["판 식 (진동)", "f = c·t/H² vs 가장 낮은 핀 모드", "[팀 결정]", "[D]"],
       ["대류계수 h", "Fluent 면 평균 h vs 49", "h ≥ 49면 유지, 작으면 재계산", "[F03]"],
       ["뒤 끝면 가정", "단열 vs h 49", "[팀 결정] (손계산 약 1 K)", "[F04]"]]''',
    '''rws = [["에너지 수지", "대류로 나간 열 vs 넣은 217 / N W", "오차 ≤ 1 %", "[대기]"],
       ["손계산 (열)", "바깥 벽 평균 온도 손계산 vs ANSYS 최고", "[팀 결정]", "[대기]"],
       ["판 식 (진동)", "f = c·t/H² vs 가장 낮은 핀 모드", "[팀 결정]", "[대기]"],
       ["대류계수 h", "Fluent 면 평균 h vs 49", "h ≥ 49면 유지, 작으면 재계산", "[대기]"],
       ["뒤 끝면 가정", "단열 vs h 49", "[팀 결정] (손계산 약 1 K)", "[대기]"]]''')
# result titles without job codes
rep('''"4. 설계 결과 ① – (H, t)마다 핀이 최소 [N_min]장이면 100 °C 아래다 [D01~D23]"''',
    '''"4. 설계 결과 ① – (H, t)마다 핀이 최소 [N_min]장이면 100 °C 아래다"''')
rep('''"4. 설계 결과 ② – [통과 수]/23개가 1,662 Hz 위에 있다 [D01~D23]"''',
    '''"4. 설계 결과 ② – 23개 중 [통과 수]개가 1,662 Hz 위에 있다"''')
rep('''"4. 설계 결과 ③ – 두 기준을 통과한 가장 가벼운 핀은 [H·t·N], [g]이다 [S01]"''',
    '''"4. 설계 결과 ③ – 두 기준을 통과한 가장 가벼운 핀은 [H·t·N], [g]이다"''')
rep('''("핀 무게 (모터 1개)", "[ ] g"), ("4개 합 → 배달물", "[ ] g → +[ ] g")]''',
    '''("핀 무게 (모터 1개)", "[ ] g"), ("가장 무거운 통과안 대비", "배달물 +[ ] g")]''')
rep('''sl = new("5. 결론 – 운전 온도에서도 강도가 충분하고, 결론은 가정에 [ ] K만 흔들린다 [F02 · F03 · F04]",''',
    '''SL_CONCL = sl = new("5. 결론 – 217 W에서 [H·t·N] 핀이 100 °C · 1,662 Hz를 지키고, 운전 온도 강도도 충분하다",''')
rep('''"민감도 막대: Fluent h, 뒤 끝면 가정이\\n최고 온도에 주는 차이 [K]"''',
    '''"민감도 막대: Fluent h, 뒤 끝면 가정이\\n최고 온도에 주는 차이 [K] (판정이 바뀌는가)"''')
# order: NOVA before the load chain, difference right after the conclusion
rep('''prs.save(OUT)''', '''ids = list(sldIdLst)
iN, iC = prs.slides.index(SL_NOVA), prs.slides.index(SL_CHAIN)
iD, iK = prs.slides.index(SL_DIFF), prs.slides.index(SL_CONCL)
order = list(range(len(ids)))
order.remove(iN); order.insert(order.index(iC), iN)
order.remove(iD); order.insert(order.index(iK) + 1, iD)
for el in ids: sldIdLst.remove(el)
for i in order: sldIdLst.append(ids[i])
prs.save(OUT)''')
open(p_out, 'w', encoding='utf-8').write(s)
print("patched")
