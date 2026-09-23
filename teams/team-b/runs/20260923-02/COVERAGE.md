# Team B coverage ledger — run 20260923-02 (queue revisions 4-5)

Supersedes `../20260923-01/CONDITIONAL_COVERAGE.md` for the status of CM9 and
F15, which the master ACCEPTED at revision 4 (no longer conditional). Sorted
unsigned tilts tau1 >= tau2 >= ... >= tau17; statements combine through sorted
tilts only (separately chosen witnesses need not be different squares).

## Accepted (master, revision 4)

| Result | Excluded at L <= V | Necessary condition for any packing with L <= V |
|---|---|---|
| WP147 | s_17 >= 147/32 = 4.59375 (unrestricted) | — |
| CM9 | every packing with all tilts <= 9 deg (width <= 2289/2000), no count restriction | tau1 > 9 deg |
| F15 (route I-X) | every packing with >= 15 tilts <= 1/64 rad | tau3 > 1/64 rad |
| FC1, FF1 | (older, inside CM9) | — |
| H16-R3 / Corollary M (Team B; accepted at queue revision 5) | every packing with at most one square of width > 5479/5000 | tau2 > 5.79 deg |
| C14 pair-rank corollary (master, sent to Team A) | inside C14 (tau3 > 1/64 >= tau4): every pair among the three exceptional squares contains a width > 5479/5000, i.e. at least TWO of them are large (not necessarily all three) | — |

## Team B candidates (not master-accepted)

| Result | Status | Excluded at L <= V | Necessary condition |
|---|---|---|---|
| FRAME / HALFVOID | both teams SOUND | frame-square conditions (some square meeting the width-49/80 frame has tilt < 37.8 deg) | — |
| VOIDBUDGET, VOID2 | SOUND / SOUND-WITH-REPAIR | k all-tilted walls and m clean features above thresholds | — |
| DTLCOMMON | both teams SOUND | near-common tilt <= 7.85 deg (inside CM9) | — |
| CM9X | internal SOUND except F1 (withdrawn) | conditional on CM9's lemmas (now accepted): m = 1 wall-hugging constraint | — |

Coverage difference of H16-R3 against the accepted results (Team A): Corollary M
implies M1, M1+ and all T16 rows; it is incomparable with F15, FC1, CM9 and
RD-EXT (CM9 gives tau1 > 9 deg; M gives tau2 > 5.79 deg).

## What remains (master review)

Packings with L <= V and four or more substantial tilts, especially mixed tilts
around 37-40 degrees (E1 has seven tilts near 36.6-39.8 deg and ten axis
squares): no proved global reduction to E1's contact graph, its neighbourhood or
a finite contact catalogue. OPT and G unresolved; no construction below U.

## Obstructions (exclude nothing)

LPSUPPORT; DTL no-go (<= 4.0822); DTLC (R_perp at 93/20); DTLOFF (R_off at
93417/20000, anchored 46731/10000); DTLWALL (container-aware rules defeat R_off);
CM9X R4D witnesses (four-direction line capacities cannot exclude m >= 1); the
inscribed-disk witnesses for >= 3 wide squares (467/100, 23/5; being re-verified
exactly by h16w); RTI WIP first-order rays at levels H0-H4.
