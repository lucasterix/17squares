# BUDGET c1-blind-search (auto-refreshed by workers)

HARD TOTAL BUDGET: 200 CPU-hours including calibration, tests and interactive work.
Mechanism: every worker adds its process CPU time (time.process_time) to C/budget/<worker>.json after every chain;
before starting a chain each worker sums all C/budget/*.json and stops itself when the sum >= budget (also on C/STOP or ALERT).
CPU of a chain interrupted by kill is not booked; budget/interactive_w0.json carries a generous allowance for that and for tests.

snapshot 2026-09-26 18:21:26: total 123.979 CPU-h used, 76.021 CPU-h left

| account | CPU h | chains | state |
|---|---|---|---|
| alerttest2_w0 | 0.007 | 3 | stopped: ALERT |
| alerttest3_w0 | 0.003 | 1 | stopped: ALERT |
| alerttest_w0 | 0.011 | 3 | stopped: maxchains |
| budgettest_w0 | 0.000 | 0 | stopped: budget exhausted |
| cal11_w0 | 0.111 | 91 | killed after calibration (sufficient statistics) |
| cal11v2_w0 | 0.091 | 35 | killed after calibration (sufficient statistics) |
| cal17_w0 | 0.188 | 42 | killed after calibration (sufficient statistics) |
| cal18_w0 | 0.136 | 35 | killed after calibration (sufficient statistics) |
| cal18v2_w0 | 0.131 | 20 | killed after calibration (sufficient statistics) |
| cal19_w0 | 0.031 | 20 | killed after calibration (sufficient statistics) |
| cal19v2_w0 | 0.175 | 22 | killed after calibration (sufficient statistics) |
| camp17_w0 | 0.296 | 67 | phase a ended 23:25 (switched to camp17b, engine mix3) |
| camp17_w1 | 0.283 | 70 | phase a ended 23:25 (switched to camp17b, engine mix3) |
| camp17_w2 | 0.241 | 48 | phase a ended 23:25 (switched to camp17b, engine mix3) |
| camp17_w3 | 0.156 | 37 | phase a ended 23:25 (switched to camp17b, engine mix3) |
| camp17b_w0 | 15.549 | 3437 | stopped: STOP file |
| camp17b_w1 | 15.550 | 3461 | stopped: STOP file |
| camp17b_w2 | 15.555 | 3471 | stopped: STOP file |
| camp17b_w3 | 15.302 | 3412 | stopped: STOP file |
| camp17c_w0 | 11.888 | 2614 | stopped: STOP file |
| camp17c_w1 | 11.889 | 2637 | stopped: STOP file |
| camp17c_w2 | 11.888 | 2699 | stopped: STOP file |
| camp17c_w3 | 11.890 | 2614 | stopped: STOP file |
| camp17c_w4 | 11.887 | 2617 | stopped: STOP file |
| fixtest_w0 | 0.010 | 1 | stopped: maxchains |
| interactive_w0 | 0.453 | 0 | interactive tests + killed-chain remainders (generous), updated 23:45 |
| pathpolish_w0 | 0.243 | 169 | batch done 23:43:28 |
| test11_w0 | 0.003 | 4 | stopped: maxchains |
| test17_w0 | 0.008 | 1 | stopped: maxchains |
