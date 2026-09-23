# AUDIT — TEAM-A-R01-STRUCT (Team B cross-audit `xaudit-a-struct`, 2026-09-23)

Provenance: written by Team B cross-audit worker `xaudit-a-struct` (not an
author of the claim); the worker's own write of this file was blocked by the
harness, so the Team B spawner saved its full audit text verbatim. Spawner
replay: `python teams/team-b/runs/20260922-01/xaudit-a-struct/xaudit_struct.py
C:/Users/Lucas/Documents/Programmieren/17squares-review-a-struct` ->
`ALL ASSERTIONS PASSED` (5 s); review worktree verified clean.

**Object:** Team A candidate TEAM-A-R01-STRUCT, producer commit
`70ac1e45082a32f0c9485edf8f0bd673492f723f`, read from the read-only detached
worktree `17squares-review-a-struct` (unmodified). Assertion as stated in Team
A's `HANDOFF.md` at `479b329`.

**Files audited (all at `70ac1e45`):**
`teams/team-a/runs/20260922-01/structural-alternative/{STRUCT.md, REPORT.md, claim.json, BRIEF.md, struct_lemma.py, struct_tests.json, e1_control.py, e1_control.json, explore_pair.py, explore_pair_grid.py, explore_pair_grid.json}`;
`archive/packing17_proof_7pc6f5x7/responses/master-parallel-20260922/{TOKEN_STRUCTURE.tex, witness_certificate.json, single_pinned_certificate.json, REPORT.md}`;
`archive/packing17_proof_7pc6f5x7/reviews/master_parallel_audit_r2_20260922/{check_phase_witness.py, phase_witness_certificate.json}`;
`archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-C/{nearmiss_N1.json, altscale_witness.json}`;
`archive/packing17_proof_7pc6f5x7/responses/r3_20260922/xaudit-family-C/REPORT.md`;
`teams/team-a/runs/20260922-01/core-row-geometry/{REPORT.md, cands/NCORE_r1.json, cands/PAIRW_p.json}`;
`teams/team-a/runs/20260922-01/joint-budget-relaxation/regressions.json`;
`control/STATUS.md`, `control/claims.json` (TKPG, TA1, SC1, PAIR-WITNESS);
`archive/legacy_workspace/candidate_data.json`. Also Team B
`teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json` (committed bytes
at Team B HEAD `fd6230e`).

**Independence and disclosure:** all lemmas re-derived by hand from the
definitions in TOKEN_STRUCTURE.tex. `xaudit_struct.py` is the auditor's own
code (stdlib, Fraction only, nothing imported from Team A or archive scripts).
Only witness data (rational centres, frames) are reused; implied facts (forced
kappa, lambda) are re-derived. A copy of Team A's `struct_lemma.py` was run in
`%TEMP%\xa_struct_replay` only to confirm it reproduces its output (identical in
content to committed `struct_tests.json`); no verdict rests on it.

## 1. Verdicts

| Item | Verdict |
|---|---|
| W1 (wall insets) | SOUND |
| W2 (separation sigma0 = 1 - d/64) | SOUND |
| W3 (full-row ranges, G_k) | SOUND |
| W4(i) (indices k_1<k_2<k_3 complementary to kappa; probe order = spatial order) | SOUND |
| W4(ii) (p <= m_i, p+s >= M_i) | SOUND (no closure argument needed) |
| W4(iii) + recursion L_i, U_i | SOUND |
| W5 (vertical chain, G'_l, broken at row r) | SOUND (conservative) |
| Corollary K (a) no skipped value, (b) consecutive jumps >= delta0 apart, (c) | SOUND |
| Theorem X (1)-(4) | SOUND |
| Theorem X (5) (X_4 contains classical full set; strictness) | SOUND-WITH-REPAIR (3.6) |
| Proposition G (case list, margin) | SOUND; case list exhaustive |
| "Every known relaxation witness violates Theorem X" | SOUND, holds for more cases than Team A tested (4) |
| E1 negative control | SOUND and consistent (E1 outside the class) |
| Scope / over-claim | no over-claim; wording notes in 6 |
| Team A REPORT.md / claim.json bookkeeping | INCOMPLETE as documentation only (6); the mathematics is in STRUCT.md |

## 2. Setting (as audited)

V = 11689/2500, gamma = V - 4, s = 3937/4000, d = V - 4s = 3693/5000;
iota = (1 - s)/2 = 63/8000, sigma0 = 1 - d/64 = 316307/320000,
delta0 = sigma0 - s = 1347/320000. Alternate scale s' = 12303/12500 with
iota' = 197/25000, delta0' = 27/6400. Both s, s' <= 1548095/1572864 <= l(1/64)
(inherited Taylor bound). Conventions: open cores, open bands C_k, closed
windows [m, m+gamma], interior (open) chords; generic phases exclude
probe = core endpoint. Inputs: `cor:packing`, `thm:tokens` (TKPG) with
lambda = r after transposition.

## 3. Re-derivations and attacks

3.1 W1. The square's projection [c_x - w/2, c_x + w/2] lies in [0, V], so
p = c_x - s/2 >= (w - s)/2 >= (1 - s)/2; the other bounds likewise. SOUND.

3.2 W2. Separating axis: S = c + K, S' = c' + K' have disjoint interiors iff
Delta not in int(K - K'); K - K' is a polygon whose edge normals are edge
normals of K or K', so some edge normal n has |n.Delta| >= h_K(n) + h_K'(n) >=
1/2 + (|cos phi| + |sin phi|)/2 >= 1. The owner's normals are
±(cos theta, sin theta), ±(-sin theta, cos theta) with |theta| = t <= 1/64;
invariance under rotation by pi/2 makes the representative legitimate.
Case (a): 1 <= |Delta_x| sin t + d, so |Delta_x| >= 64(1 - d) > 16 (t = 0 gives
an immediate contradiction); but both centres lie in [1/2, V - 1/2], so
|Delta_x| <= V - 1 < 16: contradiction. Case (b): |Delta_x| >= 1 - d sin t >=
1 - d/64. Exact stress test (sample): 6 rational frames with tilt <=
2 atan(1/128), Delta_y in {0, ±d/3, ±d/2, ±d}; exact minimal disjoint Delta_x =
10122449/10239375 > sigma0, slack 636307/5242560000 ~ 1.2e-4; matches the exact
bound (1 - d sin t)/cos t, decreasing in t (derivative (sin t - d)/cos^2 t < 0).
sigma0 nearly sharp. SOUND.

3.3 W3 and W5. `cor:packing` gives p_{k,l} in [ks, ks+d], q in [ls, ls+d];
d < s orders the cores and |Delta c_y| <= d lets W2 give gaps >= sigma0.
Chaining from the walls: P^-_k = ks + iota + k delta0,
P^+_k = ks + d - iota - (3-k) delta0 (chained and closed forms agree in code;
G_k strictly contains C_k on both sides). W5: same argument along columns
through consecutive full rows; break at row r is conservative. W5 extension
strict on at least one side, both when l is not adjacent to r; extra length of
Y_4 at r = 3 is exactly 7821/160000 = 3 iota + 6 delta0. Full-row range width
d - 2 iota - 3 delta0 = 227271/320000. SOUND.

3.4 W4. (iii): the three row-r cores have bottoms in [rs, rs+d] (every token's
row is constant when lambda = r), so W2 applies to every pair; with the walls
this gives (iii). (i): the cores are disjoint open boxes with overlapping
vertical ranges (|Delta q| <= d < s), so their horizontal ranges are disjoint
and ordered (gaps >= sigma0 > s); at generic a each core contains exactly one
probe of {a + ks}; by `thm:tokens` the cells (k_i(a), r) are distinct and the
missing one is kappa(a); a point in an interval further left is smaller, so
k_1 < k_2 < k_3 and k_i is the i-th smallest of {0..3} minus {kappa(a)}. Probe
order cannot differ from spatial order. (ii): p < k_i(a)s + a < p + s for all
generic a gives p <= inf and p + s >= sup without limits; genericity only
identifies inf/sup over a piece with its endpoints. Recursion by induction. SOUND.

3.5 Corollary K. At a jump k -> k' between consecutive nonempty pieces, each
core i with k < i <= k' changes index from i to i - 1; W4(ii) pins it:
p^(i) = (i-1)s + a*. (a) If k' >= k + 2, cores k+1, k+2 are both pinned, so
p^(k+2) - p^(k+1) = s < sigma0, contradicting W4(iii). (b)
p^(k+2) - p^(k+1) = s + a** - a* >= sigma0. (c) immediate. Grid: 18-point
breakpoint set incl. spacings delta0/2, delta0, 2 delta0 -> 1,140 triples, 789
feasible, at s and s'; prediction "feasible iff no skip and consecutive jumps
>= delta0 apart" matches the recursion with 0 mismatches. Team A's 9-point grid:
165 triples, 63 excluded = exactly those with a skip. SOUND.

3.6 Theorem X. (1): x in G_k ∩ (U_i, L_i + s); three full-row cores of column k
and row-r core i are four distinct squares whose open cores contain x in their
horizontal range; on a line through an open core of side s <= l(t) the chord is
>= 1; interior chords of Q_j are open intervals in [0,V] missing those four, so
`lem:gaps` (E in [0,L]) places each in a window [m, m+gamma]; six disjoint open
chords fit in length V, so the two Q-chords sum to <= gamma. (2)-(4): same;
(4) uses f = w - gamma sin 2t = w - gamma(w^2 - 1) for the trapezoidal chord
profile, checked exactly for every witness (chord > gamma just inside A, <=
gamma just outside, at ±1e-9). No genericity needed (quantifier over x in an
open set).
(5) REPAIR: the proof states m_i <= x <= M_i but X_4 uses the open set
(U_i, L_i + s). Repaired statement: X_4 ⊇ {a + ks : a generic, k != kappa(a)}.
Proof: by the pinning in 3.5 every jump point a* has p^(k+1) = ks + a*, a probe
equal to a core endpoint, so a* is non-generic; every generic a lies in the open
interior of a nonempty piece (lo, hi), hence m_i <= k_i s + lo < x < k_i s + hi
<= M_i. Equivalently state (5) with a in piece interiors. No circularity (the
pinning uses only W4(i), (ii)). Strictness of X_4 over the classical set
follows from Prop G (>= 3 iota of new length in the gaps, every kappa).
SOUND; (5) SOUND-WITH-REPAIR.

3.7 Proposition G. Full rows: G_{k-1} ⊇ (ks, ks + iota), G_k ⊇
(ks + d - iota, ks + d). Row r:

| Gap | Core | Pattern | Guaranteed interval | Covers |
|---|---|---|---|---|
| k = 1 | core 1 | k_1 = 0 | (d, s + iota) | left end |
| | | k_1 = 1 | (s + d - iota - 2 delta0, 2s) | right end |
| | | switch at a* | pinned: (a*, a* + s) ⊇ (s, s + d) | whole gap |
| k = 2 | core 2 | k_2 = 1 | (s + d, 2s + iota + delta0) | left end |
| | | k_2 = 2 | (2s + d - iota - delta0, 3s) | right end |
| | | switch | ⊇ (2s, 2s + d) | whole gap |
| k = 3 | core 3 | k_3 = 3 | (3s + d - iota, 4s) | right end |
| | | k_3 = 2 | (2s + d, 3s + iota + 2 delta0) | left end |
| | | switch | ⊇ (3s, 3s + d) | whole gap |

Exhaustive: each k_i takes two adjacent values and is nonincreasing (constant
low, constant high, or one switch). Grid: no failures at either scale; largest
X_4-free piece of a gap is exactly d - iota = 29229/40000 (18269/25000 at s').
Margin: f_j - (d - iota) >= eps + iota with f_j >= sqrt2 - gamma by concavity;
wall gaps excluded outright (sup A_j >= 1/2 + f_j/2 > d). Precisely:
|A_j ∩ C_k| >= min(s - d, iota + eps) for the band met, and A_j ∩ C_k lies in the
missing set. At s' the conclusion also holds (d' - iota' < sqrt2 - gamma,
exact), so the gap-hiding mechanism of the s' R-witness is excluded, confirming
independence from gamma + d < sqrt2. SOUND.

## 4. Witnesses (exact, own code; kappa forced where stated)

| Witness | (r, kappa) | Violation of Theorem X (exact) | Certificate |
|---|---|---|---|
| `thm:negative` square (TOKEN_STRUCTURE) | (0, kappa = 0), forced: A_x ∩ C_0 = phases (102024/105125, s) | A_x∩X_4 = 395871/134560000; A_y∩Y_4 same | x = 459664289/269120000, chord - gamma = 18851/6400000; column 1 + core 1; symmetric under transposition |
| PAIR-WITNESS (master r2) Q1/Q2 | r = 3; EVERY admissible kappa (1 <= kappa <= 2, one jump in [592633/800000, 785647/800000]) | 47563/6728000 each (cut (s+d)/2); A_y∩Y_4 = 122579/134560000 for both | x = 13302471/13456000 and x = 248062013/67280000, chord - gamma = 47563/6720000 each (k_1 = 0, k_3 = 3), valid for every such kappa; 17-point jump grid all violated |
| N1 near miss (family C) | (3, kappa = 1), forced | Q2: 306160099/38809000000 (Q1 passes) | x = 286210122649/77618000000, chord - gamma = 306160099/38808960000; column 3 + core 3 |
| R-witness at s' (family C, C-ALT PROVED by xaudit-family-C) | (3, kappa = 1) at s' | Q2: 5179048971/659181620000 | chord - gamma = 1726349657/219727200000; column 3 + core 3 |
| ADDED: master grid/M+ witness (`witness_certificate.json`, hole (1,1)) | (1, kappa = 1) | 63/8000 and 3867/320000 | chord - gamma = 21/2560 (column 0 + core 1); 1289/102400 (column 2 + core 2) |
| ADDED: NCORE_r1 (Team A core-row-geometry; R_core near-miss) | r = 1, EVERY kappa | diamond chord > gamma on both gap-2 end intervals; midpoint excess 10400003531/1318363200000 ~ 7.9e-3; Y certificate for every kappa 127524338291/10546905920000; with kappa = 3 (from its cores) 25519182071/2109381184000 | R_core misses it only by f - d = 2236627/164795405000 ~ 1.36e-5 |
| ADDED: PAIRW_p explicit row-3 cores p = (0, 7/4, 92/25) | — | p^(1) = 0 < iota breaks W1 | — |

Every certificate is a line with four guaranteed chords >= 1 plus a Q-chord
> gamma, total > V: an exact contradiction. Notes: N1 is a near-miss, not an
exact R-witness (claim.json's `coverage_gain` groups it under "exact witness";
wording should change). "R ∧ X strictly stronger than R at s'" relies on C-ALT
(inherited PROVED by xaudit-family-C, replayed in Team A's `regressions.json`;
not re-audited). `explore_pair*.py` fixes kappa at the (s+d)/2 cut: of 289
shifts, 2 pass the pinned conditions and 0 pass pinned + Theorem X (correctly
labelled a sample).

## 5. E1 negative control

E1 has exactly 10 squares with tilt <= 1/64 and 7 with tan(tilt) > 1/63, both
in the 60-digit data (indices 1, 2, 6, 9, 10, 11, 12, 14, 15, 16) and in the
exact rational packing at L = V: E1 is not in the fifteen-core class, not even
after rotation/reflection. Class-free W1, W2 hold on E1 at V (19 pairs, minimum
separation 20000299/20000000 >= sigma0). Nothing class-specific applies to E1.
Consistent.

## 6. Scope and wording (not mathematical errors)

No over-claim: every class statement is a necessary condition within the
class; W1, W2 general and true; Corollary K rules out kappa types, not packings
outside the class. Under-claim: "excludes no part of the class" slightly
understates Corollary K (harmless). X_4 does not depend on r (only Y_4 does).
claim.json: "strictly containing {a + ks : a in I, ...}" should read "a generic,
or a in piece interiors". Team A documentation: REPORT.md has unfilled "To be
filled" sections; claim.json has `producer_commit: null` (should be
`70ac1e45`); replay commands use `/opt/homebrew/bin/python3`. Not audited: STRUCT
section 5 remarks that other relaxations "allow" every kappa; the "4 eps"
heuristic infimum.

## 7. Replay

From the Team B checkout root:
`python teams/team-b/runs/20260922-01/xaudit-a-struct/xaudit_struct.py C:/Users/Lucas/Documents/Programmieren/17squares-review-a-struct`
writes `xaudit_struct.json`; expected output in `run_output.txt`; last line
`ALL ASSERTIONS PASSED`; ~2-5 s.

## 8. Remaining gap and next attack

Theorem X is a necessary condition only; F <= D and G remain open. A strict gain
of R ∧ X over R at the official scale is not demonstrated (NCORE_r1 is not
R_core-feasible). Next target: search for configurations satisfying
R_core + joint budgets + Theorem X at s, or prove none exist. Possible
strengthening: W5 could chain through the row-r square that sits in the
column's range.
