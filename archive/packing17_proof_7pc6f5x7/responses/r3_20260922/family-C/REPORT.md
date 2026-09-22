# Family C — adversarial pair construction with JOINT budgets (round r3_20260922)

Status: COMPLETE 2026-09-22. Directory: responses/r3_20260922/family-C/.
Rules: R1–R10 observed. All decisions in fractions.Fraction; floats only in the HEURISTIC search.
Scale (official): L0 = 11689/2500, s = 3937/4000, d = 3693/5000, gamma = 1689/2500, D = s+d.
NOTHING here changes the certified bound 4.5625; G stays open.

## Headline

NO exact witness for the relaxation R at the official scale. Every near-feasible configuration
found (2400 structured restarts) is the SAME mechanism: a 45-degree square hides its fat interval
(chord > gamma, length f = sqrt2 - gamma) inside a gap of the band structure (length d), and is
short by exactly eps := sqrt2 - gamma - d = sqrt2 - 7071/5000 = 1.3562e-5 (the anisotropic
inequality gamma+d < sqrt2). The heuristic infimum of the total violation is 4*eps = 5.425e-5.
With the fat intervals forced inside missing bands ("proper" configurations) the infimum is
3.135e-2 (two 45-degree squares in one interior cell), and that family is PROVED impossible
(two-diamond lemma, section 6). Two exact results sharpen the picture for the exclusion side:
(i) PROVED: at the core side s' = 12303/12500 = 0.98424 (valid: s' <= 1548095/1572864 <= ell(1/64)),
only 1e-5 below the official s, the relaxation HAS an exact rational witness (all 25 atoms with
strict margin); so any exclusion of the fifteen-core class through R must use s > s* = (2L-4-sqrt2)/4
= 0.9842466..., i.e. gamma + d < sqrt2 (margin 1.36e-5 at s = 3937/4000);
(ii) COMPUTED_RIGOROUS: the near-miss/witness geometry is killed by the lost information: on the line
y = 3s+d+1/100 the three exceptional-row cores need three free intervals of length s, only two exist.

## 1. The relaxation R(r, kappa) as implemented (pairgeom.py)

Constraint atoms (each returns an exact excess; witness iff all excesses <= 0):
(R0) vertices of Q_1, Q_2 in [0,L0]^2; int Q_1 ∩ int Q_2 = ∅ certified by a separating edge normal (SAT over
     the four normals; R3: exhibiting one axis proves disjointness).
(R1) rows l≠r, y in C_l: each open horizontal chord lies in one closed gap H_m=[m,m+gamma] (i.e. avoids B),
     and |chord_1|+|chord_2| <= gamma.
(R2) row r: |chord_1|+|chord_2| <= gamma+1 on C_r.
(R3) columns: kappa nondecreasing step function on I=(d,s) with breakpoints d=a0<=a1<=a2<=a3<=a4=s
     (kappa=k on (a_k,a_{k+1})). For x in C_k with x-ks outside [a_k,a_{k+1}] (full column): vertical chords in
     one H_m, sum <= gamma. (R4) x-ks in (a_k,a_{k+1}) (missing column): sum <= gamma+1.
Generic-phase rule (standing rule R4): chords are piecewise affine in the probe coordinate with knots at the
vertex coordinates; every band piece is split at all knots and kappa breakpoints and every sup is the max of the
two one-sided affine limits on each open sub-interval. An axis-parallel projection endpoint is therefore a closed
edge (limit from outside = 0, from inside = 1) and never an interior chord; a knot itself is non-generic.
Regression: the master's reflected pair (check_phase_witness.py) passes all 24+24 individual atoms here and fails
exactly one atom, row C2 full sum, excess 5157563/8400000 at the band top y->3s (the master reported 241193/400000
at y=59/20; same violation, different probe row).

## 2. PROVED: admissible discrete types (simple, exact)

Let A_j = (x_j - f_j/2, x_j + f_j/2) be the fat interval of Q_j (f_j = w_j - gamma(w_j^2-1) >= sqrt2-gamma > d,
which is eps > 0). By (R3)/(R4), A_j avoids every full column, so it lies in one component of the complement of
the full set; the components are the gaps [ks,ks+d] (length d < f_j) and the "missing components"
[ks+a_k', ks+a_{k+1}'] (a_k' = 0 if a_k=d else a_k; a_{k+1}' = s+d if a_{k+1}=s else a_{k+1}).
(T1) A missing component of length >= f_j > d = s - h exists only if a_k = d or a_{k+1} = s
     (otherwise its length is a_{k+1}-a_k <= h = s-d = 0.24565 < d). Hence kappa takes at most two values and
     a square of forced column k has kappa ≡ k on (d, a) or on (a, s).
(T2) Column 0 forces kappa ≡ 0 and column 3 forces kappa ≡ 3 (master's boundary-column lemma: sup S = s, inf S = d).
(T3) Non-consecutive two-valued kappa (e.g. 0 then 2, 1 then 3) is dominated: the phases where the far column is
     missing are never reached by the squares (a column-2 square has x_j - w_j/2 >= 2s+d-gamma/2 > 2s;
     a column-1 square has x_j + w_j/2 <= 2s + gamma/2 < 3s+d), so replacing kappa there by the near column only
     weakens R.
Complete type list searched: kappa ≡ k (k=0..3, both squares in column k); switch (0,1) with both in column 1;
switch (1,2) with columns (1,1), (1,2), (2,2); switch (2,3) with both in column 2; r in {0,1,2,3}.

## 3. HEURISTIC search (search.py / search2.py / search3.py, runs/, search_summary.json)

Objective: sum of squared atom excesses (plus, in search3, 100*(max(0, 0.01 - overlap of A_j with its missing
band part))^2 in both axes). Nelder–Mead from structured starts (centres inside the forced boxes, tilts random
with extra mass at 0 and 45 deg, kappa switch random), 4 refinement stages, 10 processes.
- 1200 unrestricted restarts: infimum 5.425e-5 = 4*eps (reached in 69 restarts; r=3 and r=0 variants).
  All configurations below 1e-3 are gap-hiding: one square at tilt 45 deg with fat interval in a gap
  [ks, ks+d] and the other coordinate at the gap centre m+gamma/2 (so its full-column chords fit in H_m).
- 1200 proper restarts: infimum 3.135e-2 (two 45 deg squares in an interior cell, diagonal arrangement;
  all twelve interior-cell types tie); (1,2) proper best 4.72e-2; edge/corner cells >= 8.5e-2.
Per-type tables: search_summary.json. HEURISTIC only; no proof value.

## 4. The near-miss family N1 (nearmiss_cert.py, nearmiss_N1.json): COMPUTED_RIGOROUS atoms

r = 3, kappa ≡ 1 (breaks (d,s,s)). Q_2: frame (697/985, 696/985), w2 = 1393/985, f2 = 447888541/606390625,
f2 - d = 67403/4851125000 = 1.389e-5 > 0; centre (3s+f2/2, 3+gamma/2) = fat interval (3s, 3s+f2) covering the
gap [3s,3s+d] plus the excess. Q_1: frame (45/53,28/53), centre (1634/1000, 3981/1000), forced column 1
(T_1 = (d, s)), row 3, no chord in rows C_2. Exactly 4 of 25 atoms violated, all on Q_2 and all of order 1e-5:
col C2 gap Q2 109723/4851125000; col C3 full sum 67403/2425560000; col C3 gap Q2 123389419/3381234125000;
row C2 gap Q2 611393793/13524936500000. Total 310885575257/2353338951000000 = 1.32e-4 (rational tilt; the
limiting 45 deg value is 4*eps = 5.425e-5). One-sided shift (excess entirely into C_2's top) recorded too.
Mechanism (PROVED as a statement about R): a fat interval cannot lie in a gap because f(t) >= sqrt2-gamma > d.

## 5. PROVED: exact witness for R at the core side s' = 12303/12500 (altscale_witness.py, altscale_witness.json)

Same L0 and gamma; d' = L0-4s' = 9233/12500; gamma+d' = 8839/6250 with (gamma+d')^2 - 2 = 2921/39062500 > 0.
s' <= 1548095/1572864 (the master's Taylor lower bound for ell(1/64)), so cores of side s' are legitimate for
tilts <= 1/64. Configuration: r = 3, kappa ≡ 1, breaks (d',s',s');
Q_2: frame (4059/5741, 4060/5741) [(m,n)=(70,29), tilt 45 deg - 1.23e-4 rad], centre (332203/100000, 667561/200000);
     fat interval (2.95272.., 3.69134..) inside the gap [3s',3s'+d'] (meets NO band), d'-f2 = 10887973/411988512500;
Q_1: frame (45/53, 28/53), centre (1634/1000, 3981/1000); A_1 = (1.2484.., 2.0196..) ⊆ [s', 2s'+d'], meets only C_1;
     T_1 = (d', s'); A_1', A_2' ⊆ [3s', L0] (row 3 only).
Separating axis (-4060/5741, 4059/5741), gap 33354181233/60854600000. All 25 atoms have excess <= 0; the maximum
over the non-kappa atoms is -189/90200000 (strict margin). Scope: witness for the RELAXATION at s' only — not a
packing, not the official scale. Consequence (PROVED): the relaxation R is not infeasible for all admissible core
sides; an exclusion proof of the fifteen-core class through R must use s > s* = (2L0-4-sqrt2)/4 (0.9842466..),
equivalently gamma + d < sqrt2, which at s = 3937/4000 holds by eps = 1.356e-5 only.

## 6. PROVED: two-diamond lemma (two_diamond_lemma.py)

Lemma. Two unit squares of tilt exactly 45 deg cannot satisfy R(r=1, kappa ≡ 1) (cell (1,1)); by the exact
reflection symmetries x -> L0-x, y -> L0-y (C_k <-> C_{3-k}, H_m <-> H_{4-m}, B <-> B, kappa ≡ k <-> 3-k) the
same holds for cells (1,2), (2,1), (2,2) with constant kappa.
Proof. Q_j = {|x-x_j|+|y-y_j| <= sqrt2/2}; its vertical chord at xi is (y_j-c, y_j+c), c = sqrt2/2 - |xi-x_j|.
(a) Full-column budgets => the fat interval (length f = sqrt2-gamma > d) lies in the only long component
    [s, 2s+d], so x_j in [alpha,beta], alpha = s+f/2, beta = 2s+d-f/2; rows likewise y_j in [alpha,beta].
(b) Left poke p_j = s+sqrt2/2-x_j > 0 (x_j < lambda_L := s+sqrt2/2): the chords at xi -> s^- are nested, centred at
    y_j, with limit (y_j-p_j, y_j+p_j); the gap atom forces m in {1,2} with m+p_j <= y_j <= m+gamma-p_j.
    Right poke q_j = x_j+sqrt2/2-(2s+d) > 0 (x_j > lambda_R := 2s+d-sqrt2/2): same with q_j. Rows: p'_j, q'_j.
(c) Disjointness of two diamonds: |Δx|+|Δy| >= sqrt2. With (a): |Δx|,|Δy| <= beta-alpha = D-f, hence both
    >= mu := sqrt2-(D-f). WLOG x_1 < x_2: x_1 <= beta-mu < lambda_R (no right poke), x_2 >= alpha+mu > lambda_L.
Case I (y_1 < y_2): y_1 <= beta-mu <= 2, y_2 >= alpha+mu. If p_1 > 0: m=2 needs y_1 >= 2+p_1 > 2, impossible; m=1
    gives y_1 <= x_1 - eta, eta := lambda_L-1-gamma > 0, so y_1 < lambda_L and square 1 pokes down; rows: m'=2
    impossible (x_1 <= beta-mu <= 2), m'=1 gives x_1 <= y_1 - eta; together 0 <= -2eta. So x_1 >= lambda_L, and
    symmetrically y_1 >= lambda_L. Then (x_2-x_1)+(y_2-y_1) <= 2(beta-lambda_L) < sqrt2, contradicting (c).
Case II (y_1 > y_2): y_1 >= alpha+mu > lambda_L, y_2 <= beta-mu < lambda_R. If p_1 > 0: m=1 needs
    y_1 <= 1+gamma < alpha+mu, impossible; m=2 gives x_1+y_1 >= 2+lambda_L, so y_1 > 2 and square 1 pokes up; rows:
    m'=2 impossible, m'=1 gives x_1+y_1 <= 1+gamma+lambda_R; together D+gamma >= 1+sqrt2, false (N6). So
    x_1 >= lambda_L; an up poke of square 1 is impossible (m'=2 needs x_1 > 2, m'=1 needs x_1 < 1+gamma < lambda_L),
    so y_1 <= lambda_R. Same argument for square 2 (mirror roles): x_2 <= lambda_R, y_2 >= lambda_L. Then
    |Δx|+|Δy| <= 2(lambda_R-lambda_L) = 2(s+d-sqrt2) < sqrt2 (N7), contradiction. QED.
Numerical facts (N1)-(N7) verified exactly with the rational enclosure 1.41421356 < sqrt2 < 1.41421357, each with
its worst-case margin: N1 0.4300, N2a 0.0922, N2b 0.0922, N3a 0.0922, N3b 0.1079, N4 (eta>0) 0.015757,
N5 0.1213, N6 0.015764, N7 0.7969. The heuristic optimum 3.135e-2 for this family equals 2*eta up to the rational
tilt, i.e. the lemma's binding margin. Switch types with both squares in one interior column: same argument with
the component [s, s+a] (lambda_R replaced by s+a-sqrt2/2 <= lambda_R); NOT written out — CONJECTURED (heuristic 3.135e-2).

## 7. CONJECTURED blocking inequality (the answer to "if you cannot construct one")

CONJECTURED C1: for every configuration of R(r, kappa) at the official scale, the total atom excess is >= 4*eps
= 4(sqrt2 - gamma - d) = 4(sqrt2 - 7071/5000) > 0, with equality only in the limit of the gap-hiding family of
section 4; hence R is infeasible, and the single inequality gamma + d < sqrt2 is what blocks it (PROVED that this
inequality is NECESSARY for infeasibility, by section 5).
CONJECTURED C2: every configuration whose fat intervals meet missing bands has excess >= 2*eta = 2(s+sqrt2/2-1-gamma)
= 0.031513..., attained by two 45-degree squares in an interior cell (PROVED for constant kappa, section 6).
Both are heuristic outside the proved sub-families.

## 8. Lost information that kills the near-miss geometry (kill_by_cores.py, kill_by_cores.json): COMPUTED_RIGOROUS

With lambda ≡ 3 the three exceptional-row cores have bottoms in [3s,3s+d], so each contains the line
y0 = 3s+d+1/100 = 74027/20000 and has there a chord of length s disjoint from int Q_1, int Q_2. For N1 the two
squares' chords at y0 are (1.2191.., 2.1310..) and (2.9785.., 3.6656..); the free intervals have lengths
1.2191, 0.8475, 1.0100 and admit 1+0+1 = 2 < 3 cores. Same count for the s'-witness (1.2191, 0.8475, 1.0100).
So the twelve fixed cores are not even needed: the three movable cores of the missing row already kill both
configurations. (Not a general theorem; exact for these two configurations.)

## 9. Error hunting

No tenth catalogue instance found. Checked: (i) my evaluator treats endpoints by one-sided limits, never by point
values (#1, #6, #9); (ii) success is decided by "all excesses <= 0" over the full atom list, never by a substring
(#2); (iii) the master's pair reproduces (24+24 rectangles pass, one joint atom fails) — consistent with the
coordinator's replay; (iv) the boundary-column reduction and TA1's l_inf bound were re-derived and the corner
cell (3,3) l_inf slack came out as 1.5(gamma+d-sqrt2) < 0 at (45 deg, 0 deg) (COMPUTED, float, for the eye);
the search gives the corner cell 3.9e-2, so the l_inf bound is far from the binding constraint there.

## 10. Files (all in this directory)

pairgeom.py (exact/float atoms), certify.py (exact certifier for a JSON candidate), search.py, search2.py,
search3.py (HEURISTIC), runs/ (logs + per-run JSON), search_summary.json, nearmiss_cert.py + nearmiss_N1.json,
altscale_witness.py + altscale_witness.json (PROVED witness at s'), two_diamond_lemma.py (exact constants),
kill_by_cores.py + kill_by_cores.json.

## Log
- [start] directory created; read TOKEN_STRUCTURE.tex, master audit notes, check_phase_witness.py, R3 plan.
- [eval] pairgeom.evaluate reproduces the master's pair (one atom fails: row C2 full sum, 5157563/8400000).
- [search] 1200 random-start restarts stalled (bad basins); replaced by structured starts + squared penalty.
- [search] 1200 structured restarts: infimum 5.425e-5 = 4 eps, all gap-hiding.
- [search] 1200 proper restarts: infimum 3.135e-2 (two diamonds, interior cell).
- [exact] N1 near-miss atoms; alternative-scale witness at s'=12303/12500 PASS with strict margin;
  two-diamond lemma constants N1–N7 verified; exceptional-row core count 2 < 3 for N1 and the s'-witness.
