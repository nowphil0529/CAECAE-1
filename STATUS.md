# Queue status

Updated 2026-12-06 01:42 by seongbina02-jpg (times are local).

| queue | running | review | done | failed |
|---|---|---|---|---|
| 0 | 2 | 1 | 30 | 7 |

## Running

| job | worker | ANSYS | started | last heartbeat |
|---|---|---|---|---|
| F06a_D01_capture | nowphil0529 | 2026 R1 | 12-06 01:41 | 12-06 01:41 |
| F06b_D01_fillet_capture | seongbina02-jpg | 2026 R1 | 12-06 01:42 | 12-06 01:42 |

## Workers

| worker | ANSYS | state | job | last seen |
|---|---|---|---|---|
| nowphil0529-2 | 2026 R1 | idle |  | 12-06 01:32 |
| nowphil0529 | 2026 R1 | running | F06a_D01_capture | 12-06 01:41 |
| seongbina02-jpg | 2026 R1 | running | F06b_D01_fillet_capture | 12-06 01:42 |
| yuun28848-hub | 2025 R2 | idle (no signal) |  | 12-05 22:06 |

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
