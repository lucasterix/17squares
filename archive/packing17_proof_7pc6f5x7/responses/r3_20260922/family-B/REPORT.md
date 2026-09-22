# Family B (r3, 2026-09-22) — Capacity of one forced cell: the same-cell regime of TA1 is EMPTY

Directory: `responses/r3_20260922/family-B/`. Worker: family-B. All decisions in `fractions.Fraction`; floats only "for the eye".
Scope: fifteen-core class only (hypotheses of cor:packing at L_0=11689/2500, s=3937/4000, delta=1/64). No unrestricted bound
changes. Obligation G (s_17 >= U) stays OPEN; the certified global bound stays 4.5625.

## 1. Result (headline)

**THEOREM (same-cell exclusion) — PROVED (CONDITIONAL on the audited chain HOLE/thm:tokens/lem:chord/cor:pin/TA1-proof).**
In the fifteen-core class at scale L_0, the two remaining squares satisfy  **f_1 + f_2 <= D**  (f_j = w_j - gamma(w_j^2-1),
D = s+d = 34457/20000). Equivalently: the regime f_1+f_2 > D of thm:twoparameter — where TA1 forces k_1=k_2 and gives the
centre box ||z_1-z_2||_inf <= D-(f_1+f_2)/2 — contains NO pair of interior-disjoint squares. The second alternative of TA1
(f_1+f_2+2p_12 <= 2D) is never needed. Proof: SAME_CELL.tex (Lemmas 1-2 analytic, Theorem 3 via the exact certificate).

**COROLLARY — PROVED (same conditions).** (a) both remaining widths w_j > 1041/1000, i.e. both tilts > 2.40 deg
(exact: f(1041/1000) + q2 - gamma - D = 571691/2500000000 > 0, q2 = 141421356/10^8 < sqrt2);
(b) at least one remaining width > 6311/5000, i.e. tilt > 18.19 deg (exact: 2 f(6311/5000) - D = 2727731/31250000000 > 0).
This sharpens cor:thirteen (121/100, 13.826 deg) to 6311/5000 (18.19 deg) and adds a lower bound on the SMALLER tilt.
(Exact thresholds, eye only: w* = 1.04156 (2.434 deg), w** = 1.26226 (18.196 deg); the rational bounds are within 3e-5 / 6e-5.)

Mechanism (as asked in the brief, mechanism (i)+(ii)+(iii)): configuration-space regions at fixed orientations (individual
conditions -> closed centre region = box minus 24 open octagons), direct pair separation over translations (separating-axis
theorem, 8 branches, support functions), certified over the orientation parameter by complete coverage with rational
half-angle boxes (NOT a sample). JOINT chord budgets turned out to be unnecessary: individual pinned conditions + SAT suffice.

## 2. What is used (all previously PROVED and audited) and what is new

Used: thm:hole/cor:packing (cores, kappa/lambda, generic phases), thm:tokens (lambda constant after transposition), lem:chord
(fat intervals A_j of length f_j), cor:pin (rows: int Q_j avoids B x C_l, l != r), and the audited steps of TA1's proof:
in the regime F>D, A_1,A_2 meet the same band C_k, A_j subset [ks,(k+1)s+d], A_j' subset [rs,(r+1)s+d].

New, PROVED analytically (SAME_CELL.tex):
* **Lemma 1 (individual pinned columns).** In the regime F>D, int Q_j avoids C_k' x B for ALL k' != k (not only on the
  phases where kappa = k is known): where kappa might differ from k, the probe columns are beyond both squares' reach
  (reach beyond a fat interval is <= gamma/2 < s).
* **Lemma 2 (no double poke, interior cells).** For k,r in {1,2} a remaining square never protrudes into two adjacent pinned
  bands at a corner. Reduces to w(V-2-2s) < 1, i.e. 2*7071^2 < 10^8 (margin at 45 deg = sqrt2-(gamma+d) = 1.36e-5). This
  lemma is NECESSARY for the certificate: the corresponding centre-space feature is 1e-5 thin and no angle-interval method can
  resolve it; a float grid at exact angles (margin 0.33 in interior cells) would have hidden it (R5 near-miss, see Sec. 6).

## 3. The exact certificate — COMPUTED_RIGOROUS (exact rationals, complete coverage)

Parametrisation u = tan(theta/2) in [-U,U], U = 41422/10^5 (covers all orientations). For every cell (k,r) in {0..3}^2 the
square [-U,U]^2 is tiled by dyadic boxes (clipped at +-U); each leaf is certified by `exact_core.robust_test`:
Pythagorean centre frame; eps_j >= |theta_j - theta_j^c| via atan x <= x; w_min/f_min (concavity of w, monotone f);
outer region R_out = closed box(w_min,f_min) minus open octagons R (+) int(rho Q_{theta_c}) with rho = 1/(1+eps)
(inner sets: rho*w(eps) <= 1); for k,r in {1,2} minus the four Lemma-2 quadrants (written with w_min); support values as
exact maxima over uncovered arrangement vertices; branch test
max_{R1out} sigma n_c.z1 - min_{R2out} sigma n_c.z2 + eps_n*Dg + (3/4)(eps1+eps2) < 1/2 + W(Delta_c)/2 for all 8 branches.
Boxes with f_max1+f_max2 <= D are outside the regime (recorded as 'F<=D').

Run (`driver_all.log`): 16 cells, **16120 leaves, 0 unresolved**, 228 s (10 procs). Per cell: k or r in {0,3} with the other
in {1,2}: 1484 leaves; corner cells (0,0),(0,3),(3,0),(3,3): 866; interior cells: 196 (all at the coarsest width 1/16).
Smallest exact margins (eye): 1.33e-5 (cell (0,1) at th1 in [-42.1,-41.6] deg, th2 in [0.9,1.34] deg) — positive and exact;
the driver stops bisecting as soon as the exact margin is positive. Smallest leaf width in u: 1/512 (~0.22 deg).

Controls (`controls.py`, R5): with the 24 rectangles DISABLED the test FAILS at (18,18) deg in cell (1,1) (TA1 slack 0.069)
and at (0,45) deg in cell (0,0) (margin -9.8e-6: TA1's razor-thin axis case), i.e. the test is not vacuous; enabled: 0.338 / 0.0111.

**Independent replay** (`replay.sh` -> `checker.py`, imports nothing from exact_core; different vertex enumeration — octagon
vertices, segment-segment intersections, quadrant lines — and an exact tiling check: area identity + pairwise interior
disjointness): see Section 7 for the verdict line (filled in when the replay finishes; the replay logs are `replay_*.log`).

## 4. Statements and labels

| id | statement | status |
|---|---|---|
| S1 | Lemma 1: in the regime F>D each remaining square avoids C_k' x B for all k' != k | PROVED |
| S2 | Lemma 2: no double poke in interior cells (k,r in {1,2}) | PROVED (2*7071^2 < 10^8) |
| S3 | Theorem: fifteen-core class at L_0 => f_1+f_2 <= D (same-cell regime empty) | PROVED, CONDITIONAL on HOLE/tokens/chord/pin/TA1-proof (all audited); certificate COMPUTED_RIGOROUS |
| S4 | Corollary: both remaining tilts > 2.40 deg (w > 1041/1000); one remaining tilt > 18.19 deg (w > 6311/5000) | PROVED (same conditions) |
| S5 | Joint chord budgets are NOT needed for S3 | COMPUTED_RIGOROUS (certificate uses none) |
| S6 | TA1-surviving same-cell region is nonempty as an angle set (e.g. both tilts ~18 deg, slack 0.069) but empty for placements | COMPUTED (eye) / S3 |
| S7 | Global bound 4.5625 unchanged; G open | — |

## 5. Files
`SAME_CELL.tex` (statements + proofs + certificate description); `exact_core.py` (exact test); `driver.py` (adaptive tiling);
`cert_k{k}r{r}.jsonl` (16 files, one leaf per line: exact box, status, float margin for the eye); `checker.py` + `replay.sh`
(independent replay, prints done/total); `controls.py`; `corollary_constants.py`; `explore_region.py`, `fsearch.py`,
`fregion.py`, `dbg*.py` (float discovery only); `driver_all.log`; `SHA256SUMS.txt`; `REPORT_log.md` (checkpoint log).

## 6. Near-miss recorded (for the catalogue; not a new numbered error, nobody claimed it)
A float grid at exact angles (1.125 deg) showed margin 0.33 in the interior cells, but the ROBUST (interval) margin there was
~1e-5: the 45-deg "double poke" corner sliver is excluded only by sqrt2-(gamma+d). Any conclusion drawn from a finite angle mesh
would have missed it (R5). Resolved by an analytic lemma, not by refinement.

## 7. Replay verdict — PASSED (independent checker, exact)
Eight processes (`replay_[0-9]*_[0-9]*.log`), each exiting 0: every one of the 16 certificate files re-verified
**N/N leaves, failures 0** (866/866 x4, 1484/1484 x8, 196/196 x4 = 16120/16120), tiling OK for all 16 (area identity +
pairwise interior-disjointness), plus a third tiling check by elementary strips (all 16 OK). Exact aggregation without
substring tricks: `aggregate_replay.py` -> "cells verified: 16/16 ; REPLAY AGGREGATE: PASSED". Wall time ~45 min.
Spot check (128 random leaves, all cells) 0 mismatches.
SELF-CAUGHT NEAR-MISS (mirror of catalogue #2, safe direction): the first version of `replay.sh` printed
"REPLAY OVERALL: FAILED" although every process had passed, because its glob `replay_*.log` also matched the script's own
stdout file `replay_master.log`, whose last line is not "exit 0". Fixed (glob `replay_[0-9]*_[0-9]*.log`, anchored match);
the per-process logs were never affected. Recorded so nobody reads the stale master-log line as a failure or as a success.
