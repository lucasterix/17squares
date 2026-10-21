<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_04ce973d-921). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — xaudit:c14-hole-placement

## Summary

# xaudit-c14-hole-placement: non-author adversary of c14-hole-placement (report)
(The harness refused REPORT.md, so this content is in REPORT.txt, as the task instructions allow. No TeX engine and no Lean.)

- Claim ID / approach family: I audit TEAM-A-R03-C14P-BGA, -PAT and -WIT (family A-14, hole placement).
- Producer and base: worker c14-hole-placement, run 20260923-01 wave 3. Its files are untracked working-tree files (worktree HEAD 911ada5; there is no producer commit). SHA-256 prefixes of the audited inputs: PLACEMENT.txt b974575c7b2bcf10, REPORT.txt 44f4bef5e261b116, bga_bins.txt e5e87f204d2f6bb3, home_bins.txt 6f35fc68d99bc112, line_bins.txt 7ea40622c76b9dd2, bga_kernel.py 589165318ab42d73, bga_cert.py 6669cfae9d69da92, bga_local_cert.py 7a5b90547563f8fd, holes_classify.py d3258119ac44041c, pattern_consequences.py 2fda601eb3a526d4, witness_check.py 612dbc879e5b257e, claim_c14p_{bga,pat,wit}.json 2310ffa3.., 64794476.., eefa605f..
- Status: audit complete. Verdicts: 8 SOUND, 2 GAP. Both GAPs come with exact repairs, and both repaired statements are true as claimed. Nothing is REFUTED. Nothing here proves G or changes 73/16.
- Domain conventions checked: closed unit squares with disjoint interiors in [0,L]^2, L <= V = 11689/2500. Boundary contact is allowed. Open cores, open bands and open chords. Generic phases exclude the core-endpoint phases. Unsigned tilt lies in [0,45] deg.
- Dependencies named: the core lemma (TKPG / FOURTEEN Lemma 1.2; I re-derived the part used here). TEAM-A-R02-C14-TOK (a)-(e),(g) is a candidate that xaudit-fourteen-core audited SOUND, with a hand proof of (c). HP-CLASS and the LINE parts of PAT depend on it. The HOME part of PAT needs only TOK (e),(g), which I re-derived. RP3/RP4 (Team-A-audited SOUND, not master-accepted), MP6/MP7 (unaudited), and the STRUCT and RP4O1 candidates are not used by any audited statement.
- Disclosure: I read all producer files and imported none of them. My checkers are my own code (xa_*.py). For information only, I ran the producer's quick scripts on a scratchpad copy: holes_classify, bga_consequences, pattern_consequences, witness_summary and bga_identity_test all printed PASS. I also ran bga_controls.py in place with `python3 -B`. It only reads files and writes none, and it printed BGA_CONTROLS PASS. None of these runs is used as evidence.

## Verdicts
| statement | claimed | verdict | basis |
|---|---|---|---|
| BGA | PROVED | SOUND | re-derived (Sec. A); exact E1 control at V |
| BGA-CURVE | COMPUTED_RIGOROUS | SOUND | independent kernel: 94/94 bins PASS, 565,602 exact leaves; negative controls FAIL |
| BGA-C14 | PROVED | SOUND | recomputed from my own certificate |
| BGA-COUNT | PROVED | SOUND | tau_n recomputed exactly (identical list); it rests on the COMPUTED_RIGOROUS curve |
| HP-CLASS | CONDITIONAL | GAP (exact repair) | missing: "a hole moves one column per breakpoint"; repair in Sec. D; counts reproduced |
| HOME-LINE lemmas | COMPUTED_RIGOROUS | SOUND | independent kernel: HOME 7/7, LINE 46/46 PASS; monotonicity and symmetry proved |
| PAT | CONDITIONAL | GAP (exact repair) | the LINE-near proof misses T squares whose box set is a diagonal pair (17 of 35 orbits); repair via Lemma HOME |
| LP | PROVED | SOUND | re-derived, including the limit to non-generic lines |
| TIP-45 | PROVED | SOUND | re-derived (exact 45 deg only, as stated) |
| WITNESSES | COMPUTED_RIGOROUS | SOUND | own exact checker: 17 of 21 orbits at level A+L; each witness fails R14 and LP on an exact rational line |

## A. Theorem BGA (re-derivation)
The claim: if N squares have tilt <= 1/64 rad at L <= V, the other squares satisfy sum area(T_i cap G) <= (16-N)h^2.

1. Core. A square of unsigned tilt t contains the concentric closed axis-parallel square of side 1/(cos t+sin t). At its corner, the two edge functionals are (1/2)(cos t+sin t)/w = 1/2 and (1/2)|cos t-sin t|/w <= 1/2. For t <= 1/64 we have cos t+sin t <= 1+1/64 < 4000/3937 = 1/s. So the open core (p,p+s)x(q,q+s) lies in the interior of the square. My exact enclosure gives 1/(cos+sin)(1/64) >= 0.98473 > s (xa_kernel_selftest.py). The core lies in the square, hence in [0,L]^2, hence in [0,V]^2.
2. Band grid. Let P = union over k in Z of (ks+d,(k+1)s). P is s-periodic with one open interval of length h per period, so every interval of length s meets P in exactly h. The extra bands (-h,0) and (V,5s) lie outside [0,V], so inside [0,V] the set P is exactly C_0 u ... u C_3. Hence area(core cap G) = h*h.
3. Counting. The cores lie in the interiors of distinct squares, so they are pairwise disjoint and cover exactly N h^2 of G, where area(G) = 16h^2. The interior of each T_i misses every core, and the T_i interiors are pairwise disjoint. So sum area(T_i cap G) <= 16h^2 - N h^2. QED. No hypothesis on tilts, patterns or phases is used. This is the phase-averaged form of FOURTEEN's hole-certificate lemma.
4. Controls (xa_controls.py):
   - Team B's exact rational E1 at L=V: container and disjointness are exact, N=10, and every core meets G in exactly h^2. The sum is 0.301378 <= 6h^2 = 0.362064.
   - E1 at U (60-digit decimals, numerical control): the same N=10 and the sum is 0.301375. The 7 tilted squares have tilts 36.6-39.8 deg, so no statement excludes E1.
   - PAIR-WITNESS: both squares are at 43.6 deg with G-area 0, so BGA gives no information there and does not exclude it.
   - The exact invariance of area(T cap G_per) under z+s, rho(z) = (d-y,x) and the mirror (x -> d-x, t -> -t) holds on 60 random rational cells.

## B. BGA-CURVE and the HOME/LINE certificates (independent kernel)
B1. Producer's soundness (V2), checked by reading the code:
- lambda-square containment: u_t = cos D e1 + sin D e2, so |y.u_t| <= (lam/2)(|cos D|+|sin D|) <= (lam/2)(1+TD) = 1/2.
- TD is the exact maximum of the monotone function tan(t-phi) over the cell.
- Erosion uses the support r(|n_x|+|n_y|).
- Fundamental domain: rho is rotation by 90 deg about o. The quadrant o+[0,s/2]^2 is a fundamental domain of <rho, sZ^2>, and the initial 8x8 boxes cover it exactly.
- The mirror x -> d-x maps band k to band -(k+1) and tilt t to -t.
- tan bounds: Machin pi, alternating Taylor partial sums, floor/ceil to 1e-12. The directions are correct.
- Float pre-screen: a cell is accepted only if the exact Fraction test passes, in both bga_cert and bga_local_cert. So the pre-screen can cause splits but never an unsound acceptance.
- HOME/LINE: K is contained in T, so S(K) is a subset of S(T). Both hypotheses are closed under taking subsets, so "S(K) violates the hypothesis" implies "S(T) violates it". The empty set satisfies both hypotheses, so a cell whose K meets no box is never accepted vacuously.
- Symmetry: rho maps box (k,l) to (-(l+1),k), so rows become columns and diagonals become anti-diagonals. The mirror swaps diagonals and anti-diagonals. Both hypotheses contain both kinds of pair.

B2. My kernel (xa_kernel.py, xa_cert.py) uses a different inner body, the octagon O = {y : |l1|+TD|l2| <= R/2 and TD|l1|+|l2| <= R/2}, where l1 = y.(1,T), l2 = y.(-T,1), T is rational in the cell, TD >= max |tan(t - atan T)| (rounded up to a dyadic), and R <= sqrt(1+T^2) (rounded down by isqrt).
Proof: with e1,e2 the unit vectors of (1,T),(-T,1) and D = t - atan T, |y.u_t| <= |y.e1| + |sin D||y.e2| <= (|l1|+TD|l2|)/sqrt(1+T^2) <= 1/2, and similarly for v_t. Each of the 8 half-planes is eroded by the centre box.
My other independent choices: pi from Euler's formula (atan 1/2 + atan 1/3), sin/cos from Lagrange remainders, dyadic 2^-44 outward rounding, and my own splitting rule.
Results:
- all (bga_bins.txt): 94 of 94 PASS, 565,602 leaves.
- home: 7 of 7 PASS, 6,660 leaves.
- line: 46 of 46 PASS, 34,514 leaves.
- Negative controls all FAIL as they must: all [10,10.1] 0.046, all [0,1] 0.061, all [20,21] 0.004, home [30,31] 603/10000, home [0,5] 0.060344 > h^2, line [20,21] 0.009.
- Self-test: 19,200 exact tests that vertices of K lie in sampled squares of their cells found 0 violations.
- Consistency: all 74 exact squares available (the witnesses and E1 at V) have area >= M(t); the margin is >= 1.06e-4 where M > 0.
- Float discovery (flt_xa_scan.py; information only): every threshold lies about 2e-5 below the float minimum.
Scope note: my tan endpoints are dyadic and bracket [tan a, tan b]. They differ from the producer's 1e-12-rounded rationals by less than 2e-12. The degree-bin statements, which are the only ones the consequences use, are fully verified. The producer's exact rational end slivers were not replayed separately. No consequence depends on them.

## C. BGA-C14 and BGA-COUNT (xa_consequences.py; exact, from my certificate files)
- Three tilts <= 221/20 deg: 3*402293/10^7 - 2h^2 = 5.5e-8 > 0, so the configuration is impossible. (The margin is tiny but exact.)
- t_mid <= 5 deg forces t_max > 25.75 deg. This matches the claim.
- tau_n (the largest 0.05-deg grid value with n*minM > (n-1)h^2) for n = 2..17: 12.75, 11.05, 9.75, 9.0, 8.5, 8.25, 7.75, 7.5, 7.25, 7.25, 7.0, 6.75, 6.75, 6.5, 6.5, 6.5. This is identical to the claim.
- n = 0 is impossible because 17 h^2 > 16 h^2.
- n = 1 forces t > 27.25 deg, because M > 0 on [0,27.25]. M1 excludes n = 1 anyway.
- Hence "at most seven tilts > 1/64 rad implies a tilt > 8.25 deg" holds.
- Direct attack on BGA-COUNT:
  - The proof has only two steps, BGA and the curve, and both are re-verified.
  - The only known actual packings (E1 at U, and Team B's exact rational E1 at V) have n = 7 tilts of 36.6-39.8 deg.
  - The statement is consistent with FC1 (7.45 deg, which is stronger for n = 17), with SC1 (18.19 deg for n = 2) and with M1+.
  - I found no packing, no relaxation witness and no arithmetic step that contradicts it.
- Labelling note: BGA-C14 and BGA-COUNT should read "PROVED from Theorem BGA and the COMPUTED_RIGOROUS Lemma BGA-CURVE".

## D. HP-CLASS: GAP with exact repair
Re-derivation from C14-TOK:
- (C): TOK(g) gives the sum identity sum_i k_i(a) = 24 - kappa_1 - kappa_2. With a constant sum and nonincreasing summands, every token is constant, and by TOK(e) every token is fixed.
- (X): the rows are constant.
  - If l1 != l2, the missing column of each 3-token row is 6 minus the sum of its token columns, so it is nondecreasing.
  - If l1 = l2, mu_j(a) = (4-j) - #{tokens of the row with column >= j} is nondecreasing.
- (XY): I checked TOK(d) and the pairing argument; both hold.

The missing step. The proof says each slide moves "one token one column left ... i.e. one hole one column right". That is not justified when two tokens of the same row slide at the same phase. With an occupied target cell, the hole would jump two columns. The enumeration's contiguous supports [a,b] and its XY exclusion "not (k* in [a1,b1] and l* in [a2,b2])" both rely on the missing step. Without it, XY patterns whose row-hole jumps over column k* would be missing from the list.

Repair (proof). Let tokens i and j have their cores in one row at a common generic b, so |dc_y| < s.
- Suppose |dc_x| = s. Some edge normal n of one square separates the two squares, and |n.dc| >= 1/2 + 1/2 = 1.
- For either normal family, |n.dc| <= s + s sin(1/64) < 0.99963 < 1. This is a contradiction.
- So two same-row tokens never have breakpoints p_i - k s = p_j - (k-1)s.
- Hence, when token i slides from k+1 to k at phase a0, cell (k,l) was empty just before a0. Otherwise its occupant j (whose row is fixed at that b) would have had to slide at a0 too, which forces p_i - p_j = s.
- So every hole moves exactly one column per breakpoint. The supports are contiguous, and in the XY case kappa attains k* whenever k* lies in [a1,b1], which justifies the exclusion.

My independent enumeration (xa_classify.py) then reproduces the counts exactly:
- C: 21 = 13 HOME-far + 4 HOME-near + 4 LINE-near.
- X/Y: 154 = 55 GLOBAL + 74 LINE-far + 25 LINE-near.
- XY: 42 = 24 GLOBAL + 12 LINE-far + 6 LINE-near.

Two further notes:
- The enumeration lists patterns allowed by necessary conditions; it does not claim they are realisable.
- The statement stays CONDITIONAL on C14-TOK (c)/(d), which is a candidate audited SOUND and not master-accepted.

## E. PAT: GAP with exact repair
Checked and sound:
- For a constant pattern all tokens are fixed, so each occupied box lies inside a core. G minus the cores = U1 u U2 at generic phases, each core containing exactly one probe point. area(U_j) = h^2, since the map (a,b) -> probe point is a measure-preserving bijection onto U_j.
- The separation s+d = 1.72285 > sqrt2, so a T square only meets pairwise king-adjacent boxes.
- HOME (17 of 21 constant orbits):
  - each T with tilt <= 28 deg covers more than h^2/2 of its own hole box; distinct T squares get distinct boxes; so t_max > 28 deg;
  - the residual 2h^2 - 2*603/10^4 = 8.78e-5 is correct;
  - this part needs only TOK(e),(g).
- LINE-far:
  - a single support is one row, one column or one cell, so S(T) is a line;
  - with ML > 0 up to 27.5 deg, the pigeonhole argument is correct;
  - all tilts <= 15 deg is impossible, and t_mid <= 5 deg forces t_max > 26.5 deg, both recomputed.

The gap. PAT (LINE-near) says "Lemma LINE applies to S(T)". But 17 of the 35 LINE-near orbits (11 of type X/Y and all 6 of type XY) admit a king-clique that is a diagonal pair. Example: supports {(0,0),(1,0)} and {(2,1),(3,1)}, where the clique {(1,0),(2,1)} is diagonal. holes_classify.py puts these orbits in LINE by skipping diagonal cliques. For such a T square, Lemma LINE's hypothesis fails.

Repair.
- Lemma HOME gives max_B area(T cap B) >= 603/10000 for tilts <= 28 deg.
- 603/10000 >= max ML = 60237569/10^9, and ML(t) = 0 beyond 27.5 deg.
- So area(T cap G) >= ML(t) holds for every T in a LINE pattern.
- Checked exactly in xa_consequences.py.

After the repair all PAT conclusions are unchanged:
- LINE-near: all tilts <= 12.5 deg is impossible, and t_mid <= 5 deg forces t_max > 26 deg.
- LINE-far: all tilts <= 15 deg is impossible, and t_mid <= 5 deg forces t_max > 26.5 deg.
- HOME: t_max > 28 deg.

## F. LP, TIP-45 and the witnesses
LP (SOUND).
- On a generic probe line the n cores give n pairwise disjoint A chords of length >= 1 that avoid the open T chords.
- k such chords in a complementary gap of length g need k <= g. So sum floor(g) >= n.
- Non-generic lines of an open band: the unit segments converge along a subsequence. An open segment meeting the limit open T chord would meet the nearby chords, which is impossible. So the condition passes to the limit.
- LP implies the R14 windows and sums (j chords to the left and n-j to the right of a T chord).

TIP-45 (SOUND, exact 45 deg only).
- The half-chords are a = sqrt2/2 - e1 and b = sqrt2/2 - e2, with e1 + e2 = d, so a + b = sqrt2 - d = gamma + eps.
- a > gamma/2 because the footprint meets C_k (e1 < f/2 = (sqrt2-gamma)/2). b > 0 because the square reaches the full band.
- Both window cases (j0 >= j1 and j0 <= j1-1) give a + b <= gamma, a contradiction.
- The windows hold on both band-end lines by the closedness argument.

WITNESSES (SOUND). Own exact checker xa_witness.py, with my own D4 canonical form. Every one of the 19 files passes:
- cos^2+sin^2 = 1, container, pairwise separation;
- each tilt > 1/64 rad, t_mid > 3.1 deg, t_max > 28 deg;
- R3 (zero area in all 14 occupied boxes);
- LAB (chord <= gamma at every breakpoint of every full band, which is the sup over the band).

Coverage and failures:
- 17 of 21 orbits are covered. The 4 missing orbits are exactly the producer's same-column ones: (3,2)(3,3), (3,1)(3,3), (3,0)(3,3) and (2,0)(2,3).
- Each witness fails the R14 windows or sums on an exact rational line inside an open band, and fails LP on an exact line. Example: W-HOME-FAR fails in band 0 at x = 4719487/4800000, which lies in [35/37, s] as the producer states.
- These are relaxation witnesses (three squares), not packings. The claim does not say otherwise.

## Reproduction (from this directory; /opt/homebrew/bin/python3; standard library; exact Fractions)
| command | expected last line | time |
|---|---|---|
| python3 xa_cert.py all ../c14-hole-placement/bga_bins.txt OUT.json 6 | XA_CERT all 94 of 94 PASS leaves 565602 | ~33 CPU-min, ~15 min wall on 6 procs |
| python3 xa_cert.py home ../c14-hole-placement/home_bins.txt OUT.json 2 | XA_CERT home 7 of 7 PASS leaves 6660 | <1 min |
| python3 xa_cert.py line ../c14-hole-placement/line_bins.txt OUT.json 3 | XA_CERT line 46 of 46 PASS leaves 34514 | ~3 min |
| python3 xa_cert.py all xa_neg_all.txt N.json 3 (and home/line with xa_neg_*.txt) | 0 of 3 / 0 of 2 / 0 of 1 PASS (must FAIL) | seconds |
| python3 xa_consequences.py | XA_CONSEQUENCES PASS (reads xa_curve/xa_home/xa_line.json) | 3 s |
| python3 xa_controls.py | XA_CONTROLS PASS | 1 s |
| python3 xa_classify.py | XA_CLASSIFY C 21 X/Y 154 XY 42 (and 17 flagged LINE-near orbits) | 1 s |
| python3 xa_witness.py ../c14-hole-placement/witness_*_*.json | XA_WITNESS 17 of 21 | 2 s |
| python3 xa_kernel_selftest.py | XA_KERNEL_SELFTEST PASS | 20 s |

Note: xa_cert.py skips bins already marked PASS in OUT.json; for a fresh replay use a new file name. flt_xa_scan.py is float discovery only (HEURISTIC).

## Remaining gap and recommendations
- PAT: the producer should add the diagonal-clique sentence (Sec. E) to the LINE-near proof.
- HP-CLASS: the producer should add the same-row separation lemma (Sec. D) to the proof.
- Relabel BGA-C14 and BGA-COUNT as "PROVED from BGA + COMPUTED_RIGOROUS BGA-CURVE".
- Still open, as the producer states:
  - HOME patterns with t_max > 28 deg;
  - the 4 same-column orbits;
  - LINE and GLOBAL triples inside their budgets;
  - every triple with t_max >= 28.22 deg, where the band-grid area is void.
- BGA-COUNT is a new, unconditional, restricted-domain result. At most seven tilts > 1/64 rad forces a tilt > 8.25 deg. It needs master review; it does not close any regime.

### BGA — SOUND

I re-derived it. A square of tilt at most 1/64 rad contains an axis core of side 1/(cos+sin) > s. Every length-s interval inside [0,V] meets the s-periodic bands in exactly h, so each core meets G in exactly h^2. The cores are disjoint and the T interiors avoid them, so the sum of area(T_i cap G) is at most (16-N)h^2. Exact controls: Team B's E1 at V has N=10 and sum 0.301378 <= 6h^2. E1 at U (numerical) gives the same. PAIR-WITNESS has G-area 0, so BGA does not exclude it.

Evidence: teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/REPORT.txt, teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_controls.py

### BGA-CURVE — SOUND

Independent kernel with a different inner body (an eroded octagon instead of the lambda-square), Euler pi, Lagrange-remainder trig and dyadic outward rounding. All 94 bins PASS with 565,602 exact leaves. All 6 negative controls FAIL as required. The kernel self-test found 0 containment violations in 19,200 exact tests. All 74 available exact squares satisfy area >= M(t). Reading the producer's code, its containment, erosion, p4 domain, mirror and rounding are correct, and floats never cause an acceptance. The degree-bin statements are fully verified. The producer's 1e-12 rational end slivers were not replayed; no consequence uses them.

Evidence: teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_kernel.py, teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_cert.py, teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_curve.json, teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_neg.log, teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_kernel_selftest.py

### BGA-C14 — SOUND

Recomputed exactly from my own certificate files. 3*402293/10^7 - 2h^2 = 5.5e-8 > 0, so all three tilts at most 11.05 deg is impossible. t_mid <= 5 deg forces t_max > 25.75 deg, which matches the claim. The label should read PROVED from BGA plus the COMPUTED_RIGOROUS curve.

Evidence: teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_consequences.py

### BGA-COUNT — SOUND

The tau_n list for n = 2..17 is recomputed and identical (12.75, 11.05, 9.75, 9.0, 8.5, 8.25, ..., 6.5). n=0 is impossible (17h^2 > 16h^2), and n=1 forces a tilt above 27.25 deg. Direct attack: the only step besides BGA is the curve, and I re-certified it independently. It is consistent with E1 (7 tilts of 36.6-39.8 deg), FC1, SC1 and M1+. I found no contradicting packing, relaxation witness or arithmetic step. It is a new unconditional restricted-domain result that needs master review.

Evidence: teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_consequences.py, teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_curve.json

### HP-CLASS — GAP

The written proof asserts that each slide moves a hole exactly one column, but does not handle two same-row tokens sliding at the same phase. The contiguous supports and the XY exclusion rule depend on this. With the repair below, my independent enumeration reproduces 21, 154 and 42 orbits and every class count. The statement remains CONDITIONAL on C14-TOK (c)/(d), which is a candidate audited SOUND.

Repair / gap: Same-row separation lemma. Two tokens whose cores lie in one row at a generic b have |dc_y| < s. If |dc_x| were s, a separating edge normal n would need |n.dc| >= 1, yet |n.dc| <= s(1+sin(1/64)) < 0.99963. So no two same-row tokens slide at the same phase from adjacent columns. Hence a token slides only into an empty cell, each hole moves exactly one column per breakpoint, supports are contiguous, and in the XY case kappa reaches k* whenever k* lies in [a1,b1].

Evidence: teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_classify.py, teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/REPORT.txt

### HOME-LINE lemmas — SOUND

Independent kernel: HOME passes all 7 bins (6,660 leaves) and LINE passes all 46 bins (34,514 leaves). Controls home [30,31], home [0,5] with 0.060344 and line [20,21] with 0.009 all FAIL, as they must. Monotonicity holds because both hypotheses are closed under subsets. The empty box set is never accepted vacuously. The rho and mirror symmetries map rows to columns and diagonals to anti-diagonals, and both kinds of pair are included in the hypotheses.

Evidence: teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_home.json, teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_line.json

### PAT — GAP

Checked and sound: the HOME part (only TOK (e),(g) are used), LINE-far, the area h^2 of each U_j, and the separation s+d > sqrt2. The gap: the LINE-near proof applies Lemma LINE to every T square. In 17 of the 35 LINE-near orbits (11 X/Y, 6 XY) a T square may meet a diagonal box pair, for example supports {(0,0),(1,0)} and {(2,1),(3,1)}, and Lemma LINE's hypothesis does not cover that case. All numerical conclusions were recomputed and hold after the repair.

Repair / gap: For a diagonal-pair T square, Lemma HOME gives some box with area >= 603/10000 at tilts up to 28 deg. Since 603/10000 >= max ML = 60237569/10^9, and ML = 0 above 27.5 deg, area(T cap G) >= ML(t) still holds. So sum ML <= 2h^2 is valid for every LINE pattern.

Evidence: teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_classify.py, teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_consequences.py

### LP — SOUND

Re-derived. The n core chords are disjoint, each of length at least 1, and avoid the open T chords. A gap of length g holds at most floor(g) of them, so the floors sum to at least n. The limit argument for non-generic lines holds because open intersections are stable. LP implies the R14 windows and sums.

Evidence: teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/REPORT.txt

### TIP-45 — SOUND

Re-derived. The two half-chords satisfy a+b = sqrt2 - d = gamma + eps. a > 0 because the footprint meets C_k, and b > 0 because the square reaches the full band. Both window cases force a+b <= gamma, a contradiction. The windows hold on the band-end lines by closedness. The lemma covers exactly 45 deg only, as stated.

Evidence: teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/REPORT.txt

### WITNESSES — SOUND

My own exact checker and D4 canonical form confirm all 19 files at level A+L. That covers unit (cos, sin), container, disjointness, each tilt > 1/64 rad, t_mid > 3.1 deg, t_max > 28 deg, R3 and LAB. The files cover 17 of 21 orbits; the 4 missing orbits are the same-column ones the producer names. Each witness fails the R14 windows or sums and fails LP on an exact rational line inside an open band. These are relaxation witnesses, not packings.

Evidence: teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_witness.py

## Files written

- teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/REPORT.txt
- teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/RESULT.json
- teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_kernel.py
- teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_cert.py
- teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_curve.json
- teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_curve.log
- teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_home.json
- teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_home.log
- teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_line.json
- teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_line.log
- teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_neg_all.txt
- teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_neg_home.txt
- teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_neg_line.txt
- teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_neg_all.json
- teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_neg_home.json
- teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_neg_line.json
- teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_neg.log
- teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_consequences.py
- teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_controls.py
- teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_classify.py
- teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_witness.py
- teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_kernel_selftest.py
- teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/flt_xa_scan.py
- teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/flt_scan_all.txt
- teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/flt_scan_home.txt
- teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/flt_scan_line.txt
