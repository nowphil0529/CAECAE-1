# Queue status

Updated 2026-12-05 19:16 by seongbina02-jpg (times are local).

| queue | running | review | done | failed |
|---|---|---|---|---|
| 0 | 3 | 2 | 26 | 7 |

## Running

| job | worker | ANSYS | started | last heartbeat |
|---|---|---|---|---|
| F03_H10_t0.3_N43_s0.8_d1_nose30 | seongbina02-jpg | 2026 R1 | 12-05 19:16 | 12-05 19:16 |
| F03_H10_t0.3_N43_s0.8_d1_sst | nowphil0529-2 | 2026 R1 | 12-05 19:11 | 12-05 19:11 |
| F03_H10_t0.3_N43_s1_d1 | nowphil0529 | 2026 R1 | 12-05 17:24 | 12-05 19:15 |

## Workers

| worker | ANSYS | state | job | last seen |
|---|---|---|---|---|
| nowphil0529-2 | 2026 R1 | running | F03_H10_t0.3_N43_s0.8_d1_sst | 12-05 19:11 |
| nowphil0529 | 2026 R1 | running | F03_H10_t0.3_N43_s1_d1 | 12-05 19:15 |
| seongbina02-jpg | 2026 R1 | running | F03_H10_t0.3_N43_s0.8_d1_nose30 | 12-05 19:16 |
| yuun28848-hub | 2025 R2 | idle |  | 12-05 19:07 |

## Failed (needs a person)

- D10_H25_t1.7_N18_all: script exit code 1
- D14_H30_t2.9_N15_all: script exit code 1
- F02b_H10_t0.3_N43_nofillet: script exit code 1
- F02f_H10_t0.3_N43_fillet: script exit code 1
- F02g_H10_t0.3_N43_fillet_F12: script exit code 1
- F02h_H10_t0.3_N43_fillet_R0.15_F10: script exit code 1
- F02_H10_t0.3_N43_nofillet: script exit code 1

## Paused groups (2 failures in a row)

- D10
- D14
- F02
- F02b
- F02f
- F02g
- F02h
