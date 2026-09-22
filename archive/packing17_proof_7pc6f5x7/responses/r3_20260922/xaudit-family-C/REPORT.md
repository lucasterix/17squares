# xaudit-family-C — adversarial audit of worker family-C (round r3_20260922)

Status: COMPLETE 2026-09-22. Directory: responses/r3_20260922/xaudit-family-C/.
Target: ../family-C/REPORT.md and its ten certificates. No family-C code imported; every
number below re-derived with my own fractions.Fraction code (myR.py, replay_all.py; log replay_all.log).
Nothing here changes the certified bound 4.5625; G stays open.

## VERDICT: GAP (two exact repairs). Nothing refuted. All exact witnesses replay identically (60/60 checks).

* C-ALT (witness for R at s'=12303/12500): PROVED, replayed exactly (25 atoms, identical values, strict margin -189/90200000).
* C-N1 (near-miss): COMPUTED_RIGOROUS, replayed exactly (same 4 atoms, same total 310885575257/2353338951000000).
* C-R (relaxation + regression): SOUND; every atom is derivable from TOKEN_STRUCTURE (section 1 below);
  master's reflected pair reproduces exactly (one violated atom, 5157563/8400000; 511433/400000 at y=59/20).
* C-2D (two-diamond lemma): TRUE, re-derived; certificate INCOMPLETE — the written proof uses lambda_R <= 2
  (margin 6.78e-6, the tightest inequality of the whole lemma) which is NOT among the verified facts N1-N7. GAP #1.
* C-KILL: conclusion holds for both configurations; kill_by_cores.json records the ALT intervals under "N1"
  (variable overwrite). GAP #2 (certificate data), conclusion unaffected.
* C-T (type reduction): PROVED, one imprecision ("at most two values" is by domination, not by T1); the domination
  argument in fact upgrades family-C's section-6 CONJECTURED extension to PROVED (section 3, F3).
* C-BLOCK CONJECTURED, C-S HEURISTIC, C-ERR COMPUTED: labels correct. No tenth catalogue error found.

## 1. Is R a valid relaxation of the fifteen-core class? (PROVED — re-derived from TOKEN_STRUCTURE.tex)

Cores are CENTRED open axis boxes of side s <= ell(t) = w - sin 2t (cor:packing); every axis line through a core
meets its square in an open chord of length >= 1 (chord profile: plateau 1/cos t of width cos t - sin t, tails of
slope 1/(sin t cos t); the superlevel set {chord >= 1} has length exactly ell(t)). With lambda == r:
(i) full row l != r: the four cores of row l contain the cells C_k x C_l, so every horizontal line y in C_l carries
    four disjoint open chords of length >= 1; lem:gaps => each remaining open chord lies in ONE CLOSED H_m=[m,m+gamma]
    (gap atom) and the two remaining chords have total length <= L0-4 = gamma (sum atom).
(ii) full column phase a (kappa(a) != k): the same with the three fixed cores of rows != r plus the row-r core
    containing the probe (a+ks, b+rs) (cor:pin). Missing column/row: exactly three cores are crossed (a fourth would
    contain the uncovered probe for all generic b), hence sum <= gamma+1. Family-C's R keeps only the sum there
    (weaker than derivable; a relaxation may drop constraints).
(iii) all constraints hold at EVERY probe in the open pieces, not only at master-generic phases: the pinned
    condition is an open-set statement (any violation has a neighbourhood containing generic phase lines); the sum
    budgets extend by continuity of open-chord lengths. Family-C's "generic = not a knot" plus one-sided affine
    limits on knot-free open sub-intervals therefore evaluates sup/inf exactly (R4 respected; a knot is never probed;
    an axis-parallel projection endpoint contributes 0 from outside, 1 from inside, and is never an interior chord).
(iv) kappa-model completeness: a nondecreasing kappa: I -> {0,1,2,3} defined off finitely many phases is a step
    function with breakpoints d <= a1 <= a2 <= a3 <= s; family-C's model is exhaustive. Transposition (lambda vs
    kappa constant) is WLOG since R is searched over all r and both squares transpose with the packing.
Closed/half-open (R6): bands C_k open, H_m closed, kappa pieces open — exactly lem:gaps' conventions. Disjointness
by exhibiting one separating edge normal (R3 compliant; SAT over edge normals is an iff for convex polygons).

## 2. Replay (replay_all.py, 60/60 PASS; DONE 60/60 printed)

ALT: d'=9233/12500; 4s'<L<5s'; Taylor bound 1548095/1572864 reproduced and s' <= it (ell(1/64) ~ 0.98425738 for the
eye); (gamma+d')^2-2 = 2921/39062500 > 0; d'-f2 = 10887973/411988512500 > 0; A2 strictly inside [3s',3s'+d'];
A1 in [s',2s'+d']; separating axis (-4060/5741,4059/5741), gap 33354181233/60854600000; all 25 atoms <= 0, max
non-kappa atom -189/90200000; every gap and sum atom STRICTLY satisfied (no reliance on closed-boundary contact).
Sanity: the same pair at the official s violates 3 atoms (max 1839259/34332375000 = 5.36e-5), as it must.
N1: w2=1393/985, f2=447888541/606390625, f2-d=67403/4851125000; z2 as stated; exactly the four stated atoms with the
stated values; total and 4(f2-d) as stated; one-sided variant total 343583579393/2353338951000000 as stated.
Regression: master pair (u=(21/29,20/29), z=(4556719/3364000,112277907/33640000), reflection in x=L0/2), r=3, switch
(s+d)/2: exactly one violated atom, row C2 full sum, 5157563/8400000; chord sum at y=59/20 is 511433/400000.
Kill: see F2. Two-diamond facts N1-N7: all hold with the reported margins (0.4300, 0.0922, 0.0922, 0.0922, 0.1079,
0.015757, 0.1213, 0.015764, 0.7969) under my enclosure 1.41421356237 < sqrt2 < 1.41421356238.
Type facts: h=s-d < d; sqrt2-gamma > d; gamma/2 < d; 2s+d-gamma/2 > 2s; 2s+gamma/2 < 3s+d; 1-gamma(sqrt2+1)/2 > 0;
3+gamma <= 3s+d; 1 > s.

## 3. Findings

F1 — GAP (C-2D certificate; lemma TRUE). The proof of Case II says "m=2 gives x1+y1 >= 2+lambda_L, so y1 > 2 and
square 1 pokes up"; an up poke means y1 > lambda_R = 2s+d-sqrt2/2, so this step needs lambda_R <= 2. The same fact
is needed in the mirror step for square 2 ("m'=2 needs x2 > 2" with only x2 <= lambda_R available). lambda_R =
1.99999322..., i.e. 2 - lambda_R = 6.78e-6: the tightest inequality in the lemma, and it is absent from the verified
list N1-N7 (two_diamond_lemma.py). EXACT REPAIR: add N8: 2s+d - R_LO/2 <= 2 with R_LO = 1.41421356 (valid for every
sqrt2 in the enclosure); my replay verifies it (margin 6.781e-6). Also unlisted but trivial and verified: alpha >
gamma and beta < 3 (m in {1,2}), sqrt2 > gamma+d (f > d, margin 1.356e-5), D > f, mu > 0. With N8 the lemma's
case analysis is complete (my re-derivation: appendix A). HEURISTIC corroboration (diamond_probe.py, 31754 samples +
descent, frame (697/985,696/985)): infimum of total excess 0.031505 ~ 2*eta = 0.031514; no counterexample.

F2 — GAP (C-KILL certificate data; conclusion unaffected). kill_by_cores.py reuses the name `fits`: the "N1" entry of
kill_by_cores.json is written AFTER the ALT computation, so both entries carry the ALT intervals (0,228583/187500),
(298341/140000,11913903/4000000), (135259877/36900000,L0); the REPORT's "same numbers" for N1 and s' are this bug
(they coincide only to 4 decimals). EXACT N1 intervals on y0 = 74027/20000 (my code): (0, 274301/225000) length
1.219116 -> 1 core; (238671/112000, 40226420820151/13505532000000) length 0.847523 -> 0; (49577389351007/
13524936500000, 11689/2500) length 1.009972 -> 1; total 2 < 3. ALT (y0=46267/12500): the JSON intervals, total 2.
The kill is valid: every row-3 core has bottom in [3s,3s+d] and side s, so it contains the line y0 in (3s+d,4s) and
has there an open chord of length s disjoint from int Q1, int Q2 and from the other cores; open cores of side s
fitting in a closed free interval of length l number floor(l/s). For the eye: all 999 grid lines in (3s+d,4s) give 2.

F3 — imprecision in C-T, and a free upgrade. "Hence kappa takes at most two values" does not follow from T1 alone;
what T1+T2 give is: each square's column k has a_k = d or a_{k+1} = s. The correct statement is by DOMINATION, and
it is stronger than family-C's T3: if both squares have the same forced column k, then R(r,kappa) feasible =>
R(r,kappa==k) feasible for the same squares. Proof: column k's full atoms imply its missing atoms; columns j<k
(case a_k=d) have empty missing pieces; column k+1's missing piece starts at (k+1)s+a_{k+1} while the squares reach at
most ks+a_{k+1}+gamma/2 (w-f = gamma(w^2-1) <= gamma) and gamma/2 < s; case a_{k+1}=s symmetric (columns j>k have
empty missing pieces, left reach >= ks+a_k-gamma/2 > (k-1)s+a_k). Consequences: (a) every same-column type is
dominated by the constant type, so the type list is correct and the same-column switch types are redundant;
(b) family-C's section-6 remark "switch types with both squares in one interior column: NOT written out —
CONJECTURED" is PROVED: two exact-45-degree squares with a common interior column k in {1,2} and any nondecreasing
kappa, missing row r in {1,2}, are impossible (two-diamond lemma for kappa==k plus domination and the reflections).

F4 — wording of C-ALT's consequence. "An exclusion via R must use s > s* (gamma+d < sqrt2)" is a meta-remark, not a
theorem: what is PROVED is that R at the admissible core side s' = 12303/12500 is feasible (strict margin), so no
argument valid uniformly on [s',s] can prove R(s) infeasible. Not proved: feasibility for every s < s*, or
infeasibility for every s > s*. The headline should read "must distinguish s from s'; gamma+d < sqrt2 is the
natural such inequality (it is the one that makes f > d)".

F5 — cosmetic (HEURISTIC remark). "The heuristic optimum 3.135e-2 equals 2*eta up to the rational tilt" — 0.0313478 vs
2*eta = 0.0315136 differ by 1.66e-4; the tilt cannot explain it (f is stationary at 45 degrees). My probe with the
tilt pinned near 45 degrees gives 0.031505. Heuristic, no proof value either way.

F6 — error hunting (catalogue #1-#9): none. #1/#6/#9: sups are one-sided limits on knot-free open sub-intervals, never
endpoint values; #2: PASS decided by all(v<=0), no substring; #7: every printed decimal in family-C's report checked
against the exact value (eps 1.3562e-5, 4eps 5.425e-5, eta 0.015757, s* 0.9842466, f2-d 1.389e-5, total 1.32e-4,
h 0.24565) — none dropped; R3: disjointness only ever ASSERTED via one separating axis, and for diamonds
|dx|+|dy| >= sqrt2 is an iff; R6 conventions stated and match lem:gaps.

## 4. Attempts to break (all failed to refute)
(a) ALT pair at the official scale: fails (expected). (b) ALT with all gap/sum atoms required strictly: still passes,
so the witness does not live on a closed-boundary contact. (c) Two-diamond counterexample search: none (F1).
(d) Kill robustness over the whole open range of lines: 2 < 3 everywhere sampled. (e) Extra R constraints derivable
but omitted by family-C (missing-column chords must lie in one [j,j+1+gamma]): the ALT/N1 squares satisfy them too.

## 5. Statement labels (mine)
C-R SOUND (COMPUTED_RIGOROUS + PROVED derivability) | C-T PROVED (with F3 rewording) | C-S HEURISTIC (label correct) |
C-N1 COMPUTED_RIGOROUS (exact) | C-ALT PROVED (witness), consequence = remark (F4) | C-2D PROVED after adding N8 (F1) |
C-BLOCK CONJECTURED (correct label) | C-KILL COMPUTED_RIGOROUS with corrected JSON (F2) | C-ERR: agreed, nothing found.

## 6. Files
myR.py (independent evaluator), replay_all.py + replay_all.log (60/60), diamond_probe.py (HEURISTIC), REPORT.md.

## Appendix A — two-diamond lemma, re-derived (facts used in brackets)
Q_j = {|x-x_j|+|y-y_j| <= sqrt2/2}. (a) chord <= gamma on every full column/row => fat interval (length f=sqrt2-gamma
> d [N11]) lies in the unique long component [s,2s+d] (length D > f [N12]) => x_j, y_j in [alpha,beta].
(b) x_j < lambda_L => vertical chords at xi -> s^- (in C_0, full) tend to (y_j-p_j, y_j+p_j), p_j = lambda_L-x_j > 0;
gap atom => some m with m+p_j <= y_j <= m+gamma-p_j; m=0 impossible [alpha > gamma], m>=3 impossible [beta < 3].
Same for right pokes (x_j > lambda_R, chords at (2s+d)^+ in C_2) and for rows (r=1: rows 0,2 full).
(c) disjoint interiors <=> |dx|+|dy| >= sqrt2; with |dx|,|dy| <= D-f [N1] both >= mu > 0 [N13]; WLOG x_1 < x_2,
x_1 <= beta-mu < lambda_R [N2a], <= 2 [N2b]; x_2 >= alpha+mu > lambda_L [N3a], > 1+gamma [N3b].
Case I (y_1 < y_2): left poke of 1 => m=1 (m=2 needs y_1 > 2 [N2b]) => y_1 <= x_1 - eta [N4] => bottom poke => m'=1
=> x_1 <= y_1 - eta => contradiction; so x_1, y_1 >= lambda_L; dx+dy <= 2(beta-lambda_L) < sqrt2 [N5].
Case II (y_1 > y_2): left poke of 1 => m=2 [N3b] => y_1 >= 2+lambda_L-x_1 > 2 >= lambda_R [N8] => up poke => m'=1
[x_1 <= 2, N2b] => x_1+y_1 <= 1+gamma+lambda_R => D+gamma >= 1+sqrt2, false [N6]; so x_1 >= lambda_L; up poke of 1
impossible (m'=2 needs x_1 > 2 [N2b], m'=1 needs x_1 < 1+gamma < lambda_L [N4]) => y_1 <= lambda_R. Mirror for 2:
right poke => m=1 [N2b] => y_2 < 1+gamma < lambda_L => bottom poke => m'=2 [N3b] => x_2+y_2 >= 2+lambda_L, with
x_2+y_2 <= 1+gamma+lambda_R => [N6] false; so x_2 <= lambda_R; bottom poke of 2 impossible (m'=1 needs x_2 < 1+gamma
[N3b]; m'=2 needs x_2 > 2 but x_2 <= lambda_R <= 2 [N8]) => y_2 >= lambda_L. All four coordinates in
[lambda_L,lambda_R] => |dx|+|dy| <= 2(lambda_R-lambda_L) < sqrt2 [N7]. QED.

## Log
- [start] REPORT.md created; read family-C REPORT + all ten certificates; read TOKEN_STRUCTURE.tex, master's
  check_phase_witness.py and boundary-column lemma, R3 plan, search objectives.
- [derive] R's atoms derived from cor:packing/lem:gaps/cor:pin; kappa model complete; generic rule justified.
- [replay] myR.py + replay_all.py: 60/60 (ALT, N1, regression, kill, N1-N7 + N8-N13, type facts).
- [find] F1 lambda_R <= 2 unlisted (6.78e-6); F2 kill JSON N1 entry = ALT data; F3 domination upgrade; F4/F5 wording.
- [probe] diamond_probe.py: 31754 samples, infimum 0.031505 ~ 2 eta (HEURISTIC).
