<!-- Materialized by the Team A spawner from the worker's structured final output (wf_53dad7be-c5f). -->

# Result — xaudit-c13-residual-2 (non-author)

## Verdicts

- **T12-RC**: SOUND. All lemmas used (R2M-SOUND, P3, FREE, PIN, container, symmetry, FOLD-SUM, HM, SIDE) were re-derived from the definitions; the only dependency is the core lemma. My own independent Fraction certifier (xc_cert.py, which imports no producer code) closes all 8 roots of the symmetric box [9/10,12]^4. It uses different inner/free/side lemmas X1-X3 and my own trig enclosures and split rule. It closed on two sample grids, with 191,166 nodes (grid A) and 217,480 nodes (grid P) and 0 leaves; xc_ledger.py PASS. Self-tests (small nodes, large nodes, whole-node brute force) show 0 violations. The mutation control is not closed. E1 and Team B's exact packing at V have 7 tilts > 1/64 rad, so they lie outside the domain. The COMPUTED_RIGOROUS label is confirmed. Note: None needed. Robustness note O1: p3fold side_exact should return False unless m is in {0,1}; that case is unreachable in this certificate.
- **FOLD-SUM**: SOUND. P(a,b) is contained in H(a,b) by (R4). The column counts of H(a,b) equal mult_k(K(a)), which does not depend on b (R1/T3). So sup over b is at most mult_k, and the sum over k is at most 3. The transposed statement holds likewise. A counterexample would need K(a) to depend on b, which is impossible. Note: none
- **HM**: SOUND. By (R4), (c,l+1) is a hole at b1 and (c,l) is a hole at b2 > b1. If column c had a single hole for all b, (R3) at m = l+1 would give 1 <= 0. The transposed version (holes move right) also holds. The same-square hypothesis is unnecessary, so the lemma holds a fortiori. Exact HM witnesses of my certifier were checked against brute force: 339k with 0 violations. Note: none (its hypothesis can be weakened)
- **SIDE**: SOUND. Corner conditions X_UR/X_UL/X_LL/X_LR re-derived for sigma=+1, and for sigma=-1 by reflection. The hypothesis cos t - sin t > sqrt2 - 1/s holds up to 28.6 deg with exact margin 1.07e-3. The reference-angle bound and p in [-s/2,s/2]^2 were checked. Exact random tests, including boundary values u, v = ±r: 0 violations of FREE (both directions) and SIDE. Note: none
- **PIN'**: SOUND. Checked: the covering argument (Free closed, generic phases dense), one translate meeting cl(I^2), and the absence of two corners in one free square. Adjacent corners: d cos t + s sin t = 0.99409 < 1 at 17 deg; the inequality fails at 17.5 deg, so the 17.45 limit is right. Diagonal corners: h w >= h > 2r. Also checked: the bijection, sites in -1..3 filtered by the container (g(w17) < 0), and distinct sites (2(h+2R)^2 < 1). All exact (xc_facts.py). Note: none
- **CONST-REDUCTION**: SOUND. For a constant H, (R1)-(R3) are trivial. (R4) at all generic phases is equivalent to int T_j missing the open band boxes of occupied cells, because generic probes are dense in each open band box and int T_j is open. P3, FOLD-SUM and HM then follow from |H| = 3 and the column counts of H. Note: none
- **BOX-A**: SOUND. My independent P3-only certificate of the ranked box [6,12]^3 x [9/10,6] closes 48/48 roots with 669,504 nodes and 0 leaves (xc_ledger.py PASS). It uses only P3 plus the PIN validity it implies and the rank order; the container filter is never active in this box. The producer's JSON records no code hashes (objection O3); my replay supersedes it. BOX-A is not needed for T12-RC. Note: none

## Report

xaudit-c13-residual-2 -- non-author adversary of c13-residual-2 (T12-RC and its lemmas)
(The harness refused .md report writes for this worker, so REPORT.txt takes the place of REPORT.md. The detailed re-derivations are in AUDIT_NOTES.txt. Plain text; no TeX engine or Lean was available, so nothing was compiled.)

- Claim IDs / family: audit of TEAM-A-R04-C13R2-T12RC (candidate) and of the lemmas FOLD-SUM, HM, SIDE, PIN' and CONST-REDUCTION, plus the certificate BOX-A, from worker c13-residual-2 (family A-13, regime R-C).
- Producer and base: files under teams/team-a/runs/20260923-03/c13-residual-2/, read-only. I re-checked the frozen hashes of p3fold.py, pf_fast.py, p3cert2.py, c13r2_kernel.py, pf_run.py, pf_ledger.py and pf_cover.py. All match pf/FROZEN_SHA256_T12.txt.
- Auditor: Team A run 20260923-04, non-author. None of my checkers imports producer code.
  - For information only, I ran the producer's pf_ledger.py on a COPY in producer_copy/. It printed LEDGER PASS (488,914 nodes). This is not used as evidence.
- Verdicts: all seven statements are SOUND (T12-RC, FOLD-SUM, HM, SIDE, PIN', CONST-REDUCTION, BOX-A). I found no counterexample and no load-bearing gap.
- Domain of T12-RC: admissible packings of seventeen closed unit squares in [0,L]^2 with L <= V = 11689/2500 (interiors disjoint, boundary contact allowed), with exactly four unsigned tilts > 1/64 rad, all four <= 12 deg.
- Dependencies of T12-RC: the core lemma only (inherited-audited). Relative to CM9 it adds {R-C, 9 < t1 <= 12}.

PROOF AUDIT (re-derived from the definitions)
- A. Token facts T1-T8 and R2M-SOUND: checked line by line.
- B. FOLD-SUM: from (R4) P ⊂ H, and from (R1) the column counts of H(a,b) are mult_k(K(a)), which do not depend on b. SOUND.
- C. HM: (R3) at m = l+1 gives 1 <= 0. SOUND.
  - The "same square" hypothesis is not needed.
  - The transposed version (holes move right) was also checked.
- D. FREE/SIDE:
  - Corner coordinates re-derived for sigma = +1; sigma = -1 by the reflection.
  - Exact hypothesis margin at 28.6 deg: 1.07e-3.
  - The reference-angle bound is correct.
  - Exact random tests, including boundary values u, v = ±r, found 0 violations. SOUND.
- E. PIN / PIN':
  - Covering argument, one translate meeting cl(I^2), and at most one corner per free square (12 deg: 8r^2 < h^2; 17 deg: d cos t + s sin t = 0.99409).
  - Diagonal corner pairs, container (g(w12) = 3.3e-3 > 0), distinct sites, and the lower cut 0.9 deg all hold.
  - All facts re-checked with my own pi/atan/sin/cos enclosures (xc_facts.py). SOUND.
- F. CONST-REDUCTION: elementary. SOUND.
- G. Symmetry, sign normalisation, the 8 roots and 48 ranked roots, and the initial e-boxes: checked.
- H. Openness at non-generic sample phases: checked.
- I. Producer code review:
  - Every refutation is recomputed exactly.
  - Site tuples are inherited only by descendants.
  - tan bounds round outward.
  - The sharding and ledger recursion are consistent.

INDEPENDENT REPLAY (xc_cert.py; my own formulation)
- Formulation, deliberately different from the producer's:
  - X1: a certain-inside octagon (|A| + SD|B| < 1/2 - rA - SD rB and the symmetric condition), instead of the producer's inner rectangle K2.
  - X2: a free-set octagon exclusion.
  - X3: an exact CM/SD bound for SIDE.
  - Own sample grids, own adaptive split, own trig enclosures.
- Results (0 leaves everywhere):
  - T12 [9/10,12]^4 on grid A: 8/8 roots closed, 191,166 nodes.
  - T12 on grid P (the producer's sample values): 8/8 roots closed, 217,480 nodes.
  - BOX-A, P3 only: 48/48 roots closed, 669,504 nodes.
  - xc_ledger.py PASS for all three.
- Soundness self-tests of my code, 0 violations:
  - small nodes: ~240k inside checks;
  - large nodes: 769 configurations;
  - whole-node brute force: 175k count checks and 339k HM witnesses.
- Mutation control: raising the budget from 3 to 4 leaves [11.9,12]^4 root 6 open after 23,256 nodes (unmutated: 7,271). The budget is load-bearing.
- Negative controls: E1 and Team B's exact packing at V each have 7 tilts > 1/64 rad, so they are outside R-C and are not excluded.

WITNESSES
- 17-deg leaf boxes: all 16 are refuted at the root by P3 on my grid A; none is on grid P. They were a sample-resolution effect, as the producer says. Confirmed.
- HOME float witness: heuristic only. The logs match the text. Not replayed.

OBJECTIONS (all resolved, none load-bearing)
- O1: p3fold side_exact mis-handles m outside {0,1}. This case is unreachable in the certificate; I propose a guard for future reuse.
- O2: the heuristic remark "P3 alone fails near 12" is not confirmed.
  - My P3-only run closes [11.9,12]^4 root 6.
  - A P3-only run of the whole root 6 was stopped at 1.06M nodes with 0 leaves and not closed. With FOLD-HM the same root closes in 97k nodes.
- O3: the BOX-A json records no code hashes. Resolved by my independent replay.
- O4: HM's same-square hypothesis is stronger than needed. No repair required.

REMAINING GAP
Unchanged: R-C with t1 > 12, the HOME class with t1 > 28, other count regimes, G, and Lean.

REPLAY (from the xaudit-c13-residual-2 directory):
- xc_facts.py, xc_controls.py, xc_selftest.py, xc_selftest2.py and xc_postest.py each print PASS.
- xc_ledger.py prints PASS for the runs in runs/T12, runs/T12P and runs/BOXA.
- Full re-runs use xc_drive.py (commands in REPORT.txt).
