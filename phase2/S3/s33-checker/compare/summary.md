# Comparison: foreign Rust checker (p2-s33) vs a2 and A3

Max beta = final max_j beta_j (one-sided) or max_j max(B+_j, B-_j) (two-sided); success iff < 1.

| row | certificate | own classes | own worst (class, var) | A3 classes | A3 worst (class) | a2 producer worst (class) | a2 checker worst | max abs own-A3 per class | own <= producer (classes) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | fixed side, eps 0, delta 1/100 | 32/32 | 9.09e-13 (0, 16:t) | 32/32 | 2.93e-10 (13) | 9.09e-13 (0) | 5.68e-14 | 0.00e+00 | 32/32 |
| 2 | fixed side, eps 0, delta 1/125 | 32/32 | 9.09e-13 (0, 16:t) | 32/32 | 9.18e-10 (7) | 9.09e-13 (0) | 5.68e-14 | 0.00e+00 | 32/32 |
| 3 | growth 0.006741, delta 1/200 | 32/32 | 0.629572 (13, 7:t) | 32/32 | 0.629572 (13) | 0.630086 (13) | 0.630085 | 2.28e-12 | 32/32 |
| 4 | growth 0.006741, delta 7/1000 | 32/32 | 0.805564 (13, 7:t) | 32/32 | 0.805564 (29) | 0.810350 (13) | 0.810340 | 7.79e-12 | 32/32 |
| 5 | growth 0.006, delta 1/125 (near-critical) | 32/32 | 0.745283 (13, 7:t) | 32/32 | 0.745283 (13) | 0.752458 (13) | 0.752441 | 1.08e-11 | 32/32 |
| 6 | growth 0.00337, delta 1/100 (near-critical) | 32/32 | 0.315262 (13, 7:t) | 32/32 | 0.315262 (13) | 0.315790 (13) | 0.315788 | 2.35e-12 | 32/32 |
| 7 | robust 0.0055, delta 1/125, Hessian x1.01 | 32/32 | 0.606500 (13, 7:t) | 32/32 | 0.606500 (13) | 0.608821 (13) | 0.608816 | 4.59e-12 | 32/32 |
| 8 | robust 0.003, delta 1/100, Hessian x1.01 | 32/32 | 0.271061 (13, 7:t) | 32/32 | 0.271061 (13) | 0.271415 (13) | 0.271414 | 1.95e-12 | 32/32 |
| 9 | two-sided growth 0.006741, delta 1/125 | 32/32 | 0.674852 (13, 7:t) | 32/32 | 0.674852 (13) | 0.676306 (13) | 0.676304 | 3.67e-12 | 32/32 |
| 10 | two-sided growth 0.006, delta 1/100 | 32/32 | 0.649527 (13, 7:t) | 32/32 | 0.649527 (13) | 0.652427 (13) | 0.652421 | 4.85e-12 | 32/32 |

## Negative controls (must be rejected)

| control | own classes certified | own check failures | A3 classes certified |
|---|---|---|---|
| row 1, Hessian bounds x3 | 0/32 | 0 | 0/32 |
| row 1, S4 dropped | 0/32 | 0 | 0/32 |
| row 1, S13 dropped | 0/32 | 0 | 0/32 |
| row 1, midpoint shelf row dropped | 0/32 | 0 | 0/32 |
| row 1, shelf row replaced by the refuted vertex row | 0/32 | 0 | - |
| row 1, certificate row list edited (class 0) | 0/0 | 33 | - |
| row 1, one multiplier negated | 32/32 | 1 | - |
| row 1 at delta = r = 17/1000 | 0/32 | 0 | 0/32 |
| row 1 with false eps = 0.0136 > c | 0/32 | 0 | - |
| row 4 at delta = r = 1/100 | 0/32 | 0 | 0/32 |
| row 9, S4 dropped | 0/32 | 0 | 0/32 |
| row 9 with false eps = 0.0137 > c | 0/32 | 0 | 0/32 |
| row 9 with eps = 1.01 x 0.013572 (refuted by config G2, |z| = 3e-5) | 0/32 | 0 | - |
| row 10, midpoint shelf row dropped | 0/32 | 0 | - |
| row 1 replayed on a tampered E1 file (one numerator of x_7 changed) | 32/32 | 2 | - |
| row 1 certificate with class 13 removed | 31/31 | 1 | - |
| row 1 at delta = r = 1/50 (beyond SAT radius 17/1000) | 0/32 | 1 | - |

## Robustness / information (not claims)

| run | own | own worst | A3 | A3 worst |
|---|---|---|---|---|
| row 9, signed enclosures widened 1% | 32/32 | 0.678771 (class 13) | 32/32 | 0.678771 |
| row 10, signed enclosures widened 1% | 32/32 | 0.655751 (class 13) | 32/32 | 0.655751 |
| row 1, Hessian x1.1 | 32/32 | 9.09e-13 (class 0) | 32/32 | 8.20e-10 |
| row 1, Hessian x1.2 | 30/32 | 1.000000 (class 13) | 30/32 | 1.000000 |
| row 7 with own bounds x1.02 | 32/32 | 0.613030 (class 13) | - | - |
| row 8 with own bounds x1.02 | 32/32 | 0.271843 (class 13) | - | - |
| row 5 with own bounds x1.01 | 30/32 | 1.000000 (class 13) | - | - |
| row 6 with own bounds x1.01 | 30/32 | 1.000000 (class 13) | - | - |
| row 1 at delta = r = 0.0101 | 32/32 | 9.09e-13 (class 0) | - | - |
| row 1 at delta = r = 0.0105 | 32/32 | 9.09e-13 (class 0) | - | - |
| row 1 at delta = r = 0.011 | 32/32 | 9.09e-13 (class 0) | - | - |
| row 1 at delta = r = 0.012 | 30/32 | 1.000000 (class 13) | - | - |
| row 9 at delta = r = 1/100 (c/2 to 1/100, VERMUTUNG) | 32/32 | 0.902779 (class 13) | 32/32 | 0.902779 |
| row 9 at 1/100, widened 1% | 30/32 | 1.000000 (class 13) | 30/32 | 1.000000 |

## Pipeline exit codes (logs/exit_codes.txt, verbatim)

```
build ok b741ccbb3c1d96cb
selftest exit 0 expected 0 OK (14s)
hess_1_100 exit 0 expected 0 OK (13s)
hess_1_125 exit 0 expected 0 OK (12s)
hess_1_200 exit 0 expected 0 OK (12s)
hess_7_1000 exit 0 expected 0 OK (12s)
hess_3_250 exit 0 expected 0 OK (13s)
hess_17_1000 exit 0 expected 0 OK (15s)
hessval_1_100 exit 0 expected 0 OK (12s)
NEG_hessval_tamper90 exit 1 expected 1 OK (13s)
NEG_hessval_tamper999 exit 1 expected 1 OK (12s)
configs exit 0 expected 0 OK (0s)
R01_fixed_d100 exit 0 expected 0 OK (18s)
R02_fixed_d125 exit 0 expected 0 OK (15s)
R03_c2_d200 exit 0 expected 0 OK (18s)
R04_c2_d7 exit 0 expected 0 OK (22s)
R05_006_d125 exit 0 expected 0 OK (43s)
R06_00337_d100 exit 0 expected 0 OK (39s)
R07_0055_d125_h101 exit 0 expected 0 OK (37s)
R08_003_d100_h101 exit 0 expected 0 OK (35s)
R09_2s_c2_d125 exit 0 expected 0 OK (29s)
R10_2s_006_d100 exit 0 expected 0 OK (35s)
NEG_R01_hess_x3 exit 1 expected 1 OK (21s)
NEG_R01_drop_S4 exit 1 expected 1 OK (27s)
NEG_R01_drop_S13 exit 1 expected 1 OK (20s)
NEG_R01_drop_shelf exit 1 expected 1 OK (21s)
NEG_R01_vertexshelf exit 1 expected 1 OK (23s)
NEG_R01_rowlist exit 1 expected 1 OK (1s)
NEG_R01_neglam exit 1 expected 1 OK (19s)
NEG_R01_delta17 exit 1 expected 1 OK (32s)
NEG_R01_eps0136 exit 1 expected 1 OK (23s)
NEG_R04_delta100 exit 1 expected 1 OK (23s)
NEG_R09_drop_S4 exit 1 expected 1 OK (26s)
NEG_R09_eps0137 exit 1 expected 1 OK (27s)
NEG_R09_eps_G2 exit 1 expected 1 OK (28s)
NEG_R10_drop_shelf exit 1 expected 1 OK (27s)
NEG_selftest_rows_tamper exit 1 expected 1 OK (14s)
NEG_selftest_e1_tamper exit 1 expected 1 OK (14s)
NEG_R01_e1_tamper exit 1 expected 1 OK (19s)
INFO_R09_widen1pct exit 0 expected x INFO (31s)
INFO_R10_widen1pct exit 0 expected x INFO (35s)
INFO_R01_hess_x11 exit 0 expected x INFO (22s)
INFO_R01_hess_x12 exit 1 expected x INFO (22s)
INFO_R07_hinf102 exit 0 expected x INFO (39s)
INFO_R08_hinf102 exit 0 expected x INFO (37s)
INFO_R05_hinf101 exit 1 expected x INFO (41s)
INFO_R06_hinf101 exit 1 expected x INFO (38s)
INFO_R01_delta_101_10000 exit 0 expected x INFO (21s)
INFO_R01_delta_105_10000 exit 0 expected x INFO (20s)
INFO_R01_delta_11_1000 exit 0 expected x INFO (21s)
INFO_R01_delta_12_1000 exit 1 expected x INFO (23s)
INFO_R09_at_d100 exit 0 expected x INFO (48s)
INFO_R09_at_d100_widen exit 1 expected x INFO (45s)
ALL_AS_EXPECTED=yes
# extra run (run_extra.sh, same binary):
binary b741ccbb3c1d96cb
NEG_R01_missing_class13 exit 1 expected 1 OK (24s)
NEG_R01_delta_1_50 exit 1 expected 1 OK (32s)
ALL_AS_EXPECTED=yes
```
