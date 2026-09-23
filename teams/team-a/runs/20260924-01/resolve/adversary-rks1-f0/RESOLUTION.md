<!-- Materialized by the Team A spawner from the worker's structured final output (wf_f09faa69-86c). -->

# Objection resolution — resolve/adversary-rks1-f0

- resolution: **repair**
- severity_if_defect: proof-gap

## Derivation

Resolver adversary-rks1-f0 -- objection item 3b/3c of adversary-rks1: "not closable even on the wide-wide box; Rule 2 cannot use it". The harness refused REPORT.md, so the report is REPORT.txt; the full text follows.

I authored neither the object (c14-rev5-lemmas, TEAM-A-R02-C14RKS1, commit 00eafc0) nor the objection (adversary-rks1).

RESOLUTION: REPAIR. Severity: proof-gap. The statement is true, but the object proved it only for the same-sign sign pairs. The auditor's repair (pack16) is verified as sufficient. There is also an independent repair that uses only the object's committed data. Claim: TEAM-A-R02-RKS1F0 (candidate).

Conventions:
- Closed unit squares with disjoint interiors; boundary contact allowed. Container [0,V]^2 with V = 11689/2500 (L <= V reduces to L = V).
- C14: exactly three unsigned tilts > 1/64. H = {(1,1),(2,2)} (si 20).
- m = tan(t/2) in [1/128, M], M = 41422/100000, r = 54310919/2^30. Tilt boxes are closed.
- Cell key "kl" = column k, row l. Cell 0101 = typing component 0 with label 1 in both axes; 0202 = label 2.

1. THE DISPUTED STEP

Object REPORT s.4, INTEGRATION s.5 and claim (5) state: "(0101,0202) stays unclosable by pair certificates after the rank cut, and even on the wide-wide box. Rule 2 cannot use it. The si-20 triples containing it need the same-cell pairs (Rule 1) or genuine triple jobs."

Its only evidence in [r,M]^2 is m = (1/8,1/8) with signs (+,+). Its other points have m2 in {1/128, 1/64}, both < r.

2. RE-DERIVATION

Definitions (C14X s.4 and object s.1.3):
- The job (c,c';s,s') is complete on a set S if every point of S that lies in F(c,s) x F(c',s') lies in a certified leaf.
- A multiset is closed sign-wise only if every sign assignment is handled.
- Rule 2 works one sign vector at a time. It needs all three sub-pair jobs, with the corresponding signs, to be complete on [r,M]^2.

(a) "Unclosable, even on the wide-wide box" (sign-wise closure). One sign pair with a point of [r,M]^2 in F x F' that no certified leaf contains is enough. The (+,+) point at (1/8,1/8) supplies it (Lemma L below). VALID AS WRITTEN.

(b) "Rule 2 cannot use it" and "the triples containing it need Rule 1 or triple jobs". A triple must be excluded for every sign vector. In any triple containing 0101 and 0202, the cross sub-pair carries (s(0101), s(0202)), which takes all four values. So (b) holds iff the cross job is not complete on [r,M]^2 for EACH sign pair.
- The symmetries of the square that fix H are id, transpose, rot180 and anti-transpose.
- Reflections reverse orientation. rot180 maps C_k to C_{3-k}, so it swaps 0101 and 0202.
- On sign pairs they act as (a,b), (-a,-b), (b,a), (-b,-a). The orbits are {(+,+),(-,-)} and {(+,-),(-,+)}.
- The object reaches only the first orbit, and (-,-) only through a transpose argument it never states.
- Its only opposite-sign point, (r + 2^-20, 1/64), has m2 < r, so it is outside [r,M]^2.

So the step, as written, has a GAP for sign vectors whose cross sub-pair has opposite signs. It is not a counterexample: the statement is true (section 3).

3. REPAIR

Lemma L (PROVED). Let P = (m1,m2) with signs s. Suppose some point satisfies every R14X+ row at the degenerate box {P}: B1-B3, the wl boxes, all ch rows, and at least one option of every pk, tt and tc disjunction, of aa for all 91 core pairs and of ta for all 28 (T,core) pairs. Then:
(i) No certified leaf of the pair job contains P.
    Proof: walk the certificate tree. A branch lists all options of its disjunction, so take one the point satisfies. At a spatial split, take the side containing the point. At the leaf, the point lies in Z, and the chosen rows hold with coefficients inside the leaf's interval coefficients. The Farkas combination then contradicts the certified margin. This is the kernels' own soundness argument (C14X s.3). Its only premise is the enclosure direction, which every certificate already assumes.
(ii) No certified single leaf contains m_i, so P is in F(0101,s1) x F(0202,s2).
    Proof: the single-job rows involve one T square and the cores, so the restricted point satisfies them. Decoupled tc follows from coupled tc, because the actual core centre lies in its W14 box. Apply (i). Certified and open leaves partition the domain, so m_i lies in an open leaf.
(iii) Hence the job is not complete on any set containing P, and no single job is complete.
The rank cut plays no role, because m1 > r. The reduced S1 is equivalent to the eight aa options (item 1 was judged SOUND).

Points (COMPUTED_RIGOROUS; own res_wide_check.py, Fraction only, nothing imported). All four sign pairs sit at the single tilt point (1/8,1/8). They are built without search from the object's committed exact_pp_8_8.json (sha256 d1dcd0b0..., identical at 00eafc0):
- own_pp_8_8: the object's configuration, with the A squares axis-parallel at the core centres.
- own_pm_8_8: the same centres, with the T square in 0202 rotated the other way.
- own_mm_8_8 and own_mp_8_8: exact transposes of those two.
Each file is checked directly; no symmetry is used as evidence.

(A) ACTUAL 16-square packing in the pair class:
- exact unit frames;
- all vertices in [0,V]^2;
- every pair separated by an edge normal;
- A tilts 0;
- T tilts: r <= m <= M and 1/64 < m <= sqrt2 - 1;
- Fix holds for all 14 cores.
Minimum gap 0.015184; gaps involving a T square are >= 0.018849.

(B) Exact R14X+ point:
- The W14 and W+ core boxes (own DAG sweeps) contain the cores.
- J_x = J_y = [7937/8000, 147339/40000] under both bounds, and J contains C_1 and C_2.
- B1 and B2 hold. B3 holds with label 1 for 0101 and label 2 for 0202.
- pk holds at every non-wall end, in all four combinations of ends and covering boxes. Option np holds everywhere except T0's bottom or left end. There window m1 holds with the rows p, lo, hi, lc and hc, slack 0.0267244. This equals the object's reported value, which checks my conventions.
- tt holds; coupled tc holds for all 28 pairs; aa holds for all 91 pairs; ta holds for all 28 pairs.
- 72 ch rows hold, and the robust W2 form holds for every core pair.
Worst slack 0.015184.

Auditor's pack16 files (untracked; my checker): mm_8_8_transpose, pm_wide_a (6661931/47055997, 10876115/86955139), pm_wide_b (1/8, 7151956/57215625) and mp_wide_a_rot180 all pass (A) and (B). Minimum gaps are 0.002035 and 0.002000. So the auditor's repair is sufficient.

Controls:
- 12 mutations per file, all rejected. They cover T moved onto a core or onto the other T, m outside [r,M], a core outside Fix, an A square through the wall, cells swapped, an A tilt > 1/64, and relaxation-only mutations breaking B3, B2 or S1/tc.
- Two controls from my first design were not rejected, and both were valid configurations: core 21 moved up by 0.3, and one T sign flipped. The second observation produced own_pm.
- E1: L < V and 7 tilts > 1/64, so E1 is not in C14. This resolution excludes nothing.

4. REPAIRED STATEMENT

For every (s1,s2), the si-20 cross pair (0101,0202) at m = (1/8,1/8), in the open box (r,M)^2, has an actual 16-square configuration of its class and an exact R14X+ point. Therefore:
- the job is not complete on [r,M]^2 for any sign pair, with either kernel, with or without the rank cut and the reduced S1;
- Rule 2 fails for every sign vector of every si-20 triple containing 0101 and 0202;
- no sound pair-level argument excludes (1/8,1/8).
Excluding those triples needs the third exceptional square (triple jobs with E'_3, or room arguments), or Rule 1 through another sub-pair or a complete single job.

Scope note: "need the same-cell pairs" assumes the third cell is 0101 or 0202. For a third cell c3 outside that set, Rule 1 may also use (0101,c3) or (0202,c3).

5. DEPENDENCIES AND REMAINING GAP
- (A) uses only definitions: Fix as the class hypothesis, plus W14/X4 typing computed exactly.
- (B) uses the written row definitions (C14X s.3, ORBIT20 s.3) and is not conditional on C14X's direction proposition.
- The consequence for certificates depends on the kernels' enclosure premise.
- H16-R3 (accepted) is used only for the meaning of Rule 2.
- The auditor's 17-square float attempt (HEURISTIC) is not used. Whether a C14 packing realises these tilts is open.
- No orbit is closed. G is unresolved; 147/32 <= s_17 <= U.

REPLAY (from the worktree root; P = /opt/homebrew/bin/python3; D = teams/team-a/runs/20260924-01/resolve/adversary-rks1-f0):
- $P $D/build_own_points.py teams/team-a/runs/20260924-01/c14-rev5-lemmas/obstruction/exact_pp_8_8.json $D/points
- $P $D/res_wide_check.py $D/points/own_*.json [plus the pack16 files] -> RES WIDE CHECK PASS
- $P $D/res_wide_check.py --controls $D/points/own_pm_8_8.json -> RES CONTROLS PASS
- $P $D/e1_control.py archive/legacy_workspace/candidate_data.json -> E1 CONTROL PASS
The log is out/replay.log; hashes are in MANIFEST_SHA256.txt.

Disclosures:
- For information only, I read the o20_verify rows and kc_strong's ta constant.
- For information only, I ran copies of the adversary's adv_row_eval.py and adv_pack16_exact.py on my points (PASS; info_copy/). They are not evidence.
- Nothing was written outside this directory.
