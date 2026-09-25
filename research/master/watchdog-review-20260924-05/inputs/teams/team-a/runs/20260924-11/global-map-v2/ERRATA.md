# GM-v2 errata (spawner, after global-map-v2-check; queue revision 17)

GLOBAL_MAP_V2.md, gm_v2.json and REPORT.txt are kept as delivered. Read them with this correction:

**F1 (not load-bearing).** The displayed supremum bracket of tau_(3) for R_k(L) at L = L0 is wrong. It should read
**(9.06, 9.07) deg**, not (9.09, 9.10). The author's formula sup w3 = 2/(c - 1/A1) exceeds the admissible A1 when
L < 3526/763 (about 4.621232). The correct value is sup w3 = min{2/(c - 1/A1), max(A1, 3/c)}, under the admissibility
guard W3 <= A1. The error affects only the displayed shape brackets. Statement 1 (nonemptiness of R_k(L)), the
L*_k values, the consumer and the U1/TP0/TP1 results are unaffected (confirmed exactly by the check).

The master has already completed the bounded FC1 comparison on all 339 cut3 U-level points and found no rejection
(watchdog-review-20260924-04). It is not repeated here.
