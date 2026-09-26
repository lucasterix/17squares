# RESULT p2-s3-repairs (plan item S3.2)

label: p2-s3-repairs
dir: /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-repairs
cpu_hours_used: 0.18

## gate_report
checker v2: trees re-verified = 7/7 (full leaf-by-leaf replay, all exit 0, 0 failed leaves), leaves = 3,175,940
(nodes 6,351,873; 6,297 leaves verified only after checker-side subdivision); neg controls = 81/81 as required
(+5 informational records): tamper T3 rejected by all 6 variants (v1 accepts it); perturbed struts -0.01 fail
(B3 25,164, NT_B 152,252 failed leaves, exit 1); W1-only: 4,274 / 11,968 / 1,293 NT_A / NT_B / NT_C W leaves that
pass only with the chain-tight formula are rejected; 10/10 synthetic non-tight W leaves rejected; 60 boxes around
float-feasible poses never certified. tex v2 compiled = 3/3 (tectonic exit 0). repairs done = 23/23 requested,
plus 2 new defects found and fixed (NEW-1, NEW-2).

## summary
All requested repairs from the two Phase-1 reviews are implemented as new versions in this directory; Phase 1 is
untouched.

(1) `b3/check_tree_v2.py` is a new, independent checker for the pocket-theorem trees:
- its W test is mode-correct: W1 is computed with the mode's L, X_r and Y_q, i.e. L = U with chain-slack intervals
  (NONTIGHT), the clamped X_r^cl = max(X_r, x(V1) - 1) (EXT) and the general Y_q (YQGEN);
- the chain-tight closed forms are used only where they are identities (sympy re-derivation inside the checker);
- the theta-domain, the phi/centre domain, R_loc, the mode flags, the admissible certificate types and each file's
  SHA-256 are hard-coded, and the JSON header is only compared with them;
- sin and cos are enclosed rigorously at float endpoints with mpmath.iv (no libm trust);
- it also re-checks the validity side conditions.

It re-verified all seven trees A, B3, C, D, NT_A, NT_B, NT_C leaf by leaf (exit 0 each, 3,175,940 leaves) in about
14 CPU-s, so no sampling was needed. Negative controls:
- the reviewer's tamper tree T3 is rejected by the hash, by the header, and by the leaf test alone (v1 accepts it);
- with strut bounds -0.01, B3 fails with 25,164 leaves (the reviewer's arb code gives 25,223) and NT_B with 152,252;
- with W2 disabled, every W leaf of NT_A/B/C that passes only with the chain-tight W1 is rejected; this also holds
  for 10 synthetic non-tight leaves with chain-tight W1 < 0 < true W1;
- boxes around 60 float-feasible poses (E1 itself, the NC poses, 48 random poses in 4 modes) are never certified.

For trees C and D the mode-blindness turns out to be harmless: the correct clamped W1 certifies every W leaf
directly. The reviewer's 635/702 came from the looser direct formula.

(2)-(4) Three documents were rebuilt by scripts that assert each replacement and compiled with tectonic (exit 0).
- `pocket_theorem_v2.tex`:
  - (B) is now an explicit, load-bearing hypothesis: every strut square has the block angle;
  - the reviewer's square-5 scan is cited ((1-c)(1-s) = 0.0834, relaxed pocket feasible down to about 48.1 deg,
    NLP ends at Burns);
  - the (C) and angle-range bullets are fixed;
  - the checker section describes v2, with the reviewer's code as the third implementation.
- `chain_lemma_v2.tex`:
  - Thm 4.5 (the review's "5.4") now requires positive coefficients, with the psi = 0 counterexample as Remark 4.6;
  - the LP remark is corrected;
  - Cor 3.4 is restricted to |beta| <= 30 deg;
  - the reading of the classical proofs is relabelled EXTERN/VERMUTUNG;
  - Thm 6.4 gets a scope remark.
- `forcing_v2.tex`:
  - Conj 4.2 is no longer refuted; the table gives Cantrell 0.000677 and L3 0.001975, both below their margins
    (FLOAT, from the review);
  - the "dead" verdict and the usefulness-lemma application are withdrawn;
  - F_L3 is now a two-angle bound with domain minimum 4.5709;
  - the thresholds are marked post hoc and the evidence KKT-only;
  - "level infinity always tight" is FLOAT at most;
  - Cor 3.8 is reworded as an identity of the parametrisation;
  - a back-pointer cycle caveat is added;
  - the B1 cross-references are renumbered.

Two new defects were found and fixed:
- NEW-1: b3's NC1-NC3 unclosable boxes are NOT float-feasible. The maximum slack inside them is -1.2e-3, -1.7e-3 and
  -3.6e-4, and b3's own relax_float agrees to 1e-15. The feasible poses quoted in b3's text lie outside these boxes.
- NEW-2: the perturbed-strut control of b3's v1 checker (and of my first v2 draft) used g2 and g3 under the
  perturbation, where they are no longer identities. A feasible-pose control caught this in my draft, and it is now
  fixed. Theorem-mode runs are unaffected.

## milestones
| milestone | reached | detail |
|---|---|---|
| check_tree_v2 written (mode-correct W, pinned theorem data) | yes | b3/check_tree_v2.py, final sha256 9b9aebea...da18 |
| 7 trees re-verified (full replay) | yes | exit 0 each; per-type counts in b3/runs/per_tree_table.md and v2_*.log/json |
| negative controls | yes | tamper, perturbed struts, W1-only, synthetic W, feasible boxes: all as required (b3/runs/neg_controls_v2_*.json) |
| pocket_theorem_v2.tex | yes | 20 asserted replacements; compiled, 10 pages |
| chain_lemma_v2.tex | yes | 17 replacements; compiled, 17 pages |
| forcing_v2.tex | yes | 26 replacements; compiled, 14 pages |
| tectonic compile | yes | 3/3 exit 0, no undefined references (a few overfull hboxes) |
| REPAIRS.md | yes | 23 rows plus notes |

## per-tree table (check_tree_v2, final code)
see b3/runs/per_tree_table.md (copied here)

| tree | exit | leaves | nodes | direct | after subdivision | failed |
|---|---|---|---|---|---|---|
| A | 0 | 306098 | 612195 | 306088 | 10 | 0 |
| B3 | 0 | 290197 | 580393 | 289971 | 226 | 0 |
| C | 0 | 187691 | 375381 | 187572 | 119 | 0 |
| D | 0 | 180254 | 360507 | 180233 | 21 | 0 |
| NT_A | 0 | 600649 | 1201297 | 599095 | 1554 | 0 |
| NT_B | 0 | 929369 | 1858737 | 925509 | 3860 | 0 |
| NT_C | 0 | 681682 | 1363363 | 681175 | 507 | 0 |

## claims
1. [VERIFIZIERT-EXAKT] All 7 certificate trees of pocket_theorem (A, B3, C, D, NT_A, NT_B, NT_C) are valid:
   check_tree_v2 re-verifies every leaf with the mode-correct W test, pinned theorem data and rigorous
   trigonometry. Exit 0 each; 3,175,940 leaves, 0 failed. This is a third implementation, after b3's arb generator
   and rev-b3's arb code; its controls are listed in claim 5.
2. [VERIFIZIERT-EXAKT] The JSON headers of all 7 trees agree with the theorem data (domain, R_loc, mode flags,
   perturbation fields 0, fail null), and the file SHA-256s agree with b3's MANIFEST. Absent flags in trees A and B3
   equal the generator's defaults.
3. [VERIFIZIERT-EXAKT] The validity side conditions (VQ), (VR), (VR') hold on every tree's theta-range. For the NT
   trees this is checked for all L in [f, U] and all chain shifts. This is a third code path after validity_lemma.py
   (arb, mpmath.iv).
4. [VERIFIZIERT-EXAKT] v1's mode-blind W1 matters only in the non-tight trees. With W2 disabled, the W leaves that
   pass only with the chain-tight formula number 4,274 (NT_A), 11,968 (NT_B) and 1,293 (NT_C); in B3, C and D there
   are 0. With W2 and subdivision, all W leaves verify, so no leaf is invalid.
5. [VERIFIZIERT-EXAKT for the checker behaviour; FLOAT for pose feasibility] The negative controls behave as
   required: T3 is rejected in all variants; struts -0.01 give exit 1; synthetic non-tight W leaves are rejected
   10/10; 60 boxes around float-feasible poses are never certified by an infeasibility certificate.
6. [FLOAT; the v1 statement is WIDERLEGT at FLOAT level] b3's NC1-NC3 fail boxes contain no feasible pose (maximum
   slack -1.218e-3, -1.646e-3, -3.473e-4). The feasible poses with slack +7.6e-4, +1.2e-3 and +6.9e-3 are at the same
   theta but outside the boxes.
7. [BEWIESEN] Under a strut shift pz: L-1-Y_q = g2 - pz/c and X_r - 1 = g3 - pz/s. The closed forms are therefore
   not valid in perturbed controls; v1's -0.01 control was weaker than intended.
8. [BEWIESEN for the identity; FLOAT for the scan] With S5 axis-parallel, the strut bound drops by exactly
   (c+s-1)^2/2 = (1-c)(1-s), which is 0.0834 at E1. That angle 0 is the worst angle, and that the relaxed pocket then
   stays feasible down to about 48.1 deg, are the reviewer's FLOAT results. Hence (B) is load-bearing for S5.
9. [BEWIESEN] The literal equality characterisation (chain_lemma Thm 4.5) fails at psi = 0: with L = 2 and squares
   [0,1]x[1/2,3/2] and [1,2]x[1/2,3/2], p_2 + p'_2 = 2 while the y-wall rule, which has coefficient s = 0, is not
   tight. The version with positive coefficients holds for all psi in [0, pi/2].
10. [VERMUTUNG/OFFEN; FLOAT evidence cited from the review, not recomputed] Conjecture 4.2 of b4 is not refuted by
    Cantrell or L3: with one extra non-face-normal direction the level-0 slack is 0.000677 against a margin of
    0.004595, and 0.001975 against 0.003045.
11. [unchanged] The pocket Theorem main is BEWIESEN modulo VERIFIZIERT-EXAKT computations within its class, which
    now states explicitly that every strut square has the block angle. The window (0.45, 0.65) rad of Theorem
    nontight remains OFFEN.

## key_numbers
- 3,175,940 leaves / 6,351,873 nodes re-verified, 0 failed, 6,297 leaves verified after subdivision (VERIFIZIERT-EXAKT)
- mode-blind-only W leaves (W2 off): NT_A 4,274, NT_B 11,968, NT_C 1,293; B3, C, D 0
- struts -0.01: B3 25,164 (reviewer 25,223), NT_B 152,252 failed leaves
- U in [4.67553009360455, 4.675530093604551] (own isolation of t0, Sturm count 1)
- NC boxes: maximum slack -1.218e-3, -1.646e-3, -3.473e-4 (FLOAT)
- (1-c)(1-s) = 0.0834 at E1
- CPU 0.18 h; wall about 47 min

## corrections_to_prior_work
- b3 check_tree.py (v1): mode-blind W1 and trust in the JSON header (rev-b3). Replaced by check_tree_v2.
- b3 pocket_theorem.tex: the Scope remark that (B) can be dropped by a width argument is false for S5 (rev-b3);
  the (C) and angle bullets were stale. Fixed in v2.
- NEW: b3 pocket_theorem.tex says the NC1-NC3 unclosable boxes contain float-feasible poses. They do not (FLOAT):
  the poses lie outside the boxes, and the runs stopped at their node budgets.
- NEW: the perturbed-strut negative control of b3's v1 checker used closed forms that are invalid under the
  perturbation, so it was a weaker control than reported.
- Nuance on rev-b3: the "only with the wrong formula" counts for C (635) and D (702) compare against the looser
  direct formula. With the correct clamped W1 = max(g3, x(V1) - 2), none of the C or D W leaves depend on the blind
  formula.
- b1 chain_lemma.tex, per rev-b1-b4: Thm 4.5 (literal form), Remark 4.7 (LP), Cor 3.4 (numeric sentence), the
  BEWIESEN label on the classical proofs, and the scope of Thm 6.4. All fixed in chain_lemma_v2.tex.
- b4 forcing.tex, per rev-b1-b4: the WIDERLEGT label on Conj 4.2, the "dead" verdict, "one angle" for L3, the
  thresholds, "level infinity always tight", the wording of Cor 3.8, and the back-pointer caveat. All fixed in
  forcing_v2.tex.

## open_issues
- The window (0.45, 0.65) rad of Theorem nontight is still OFFEN (S1.5).
- Dropping (B) for S5 needs S4 in the relaxation (OFFEN); future type definitions must fix the angle class of every
  strut square.
- The Cantrell and L3 general-direction level-0 numbers are FLOAT and cited from rev-b1-b4, not recomputed here. No
  interval re-evaluation and no fine general-direction census exist yet.
- check_tree_v2 does not re-check the local lemma behind the R leaves. That lemma rests on b3's local_lemma.py
  (arb and mpmath.iv) and rev-b3's rev_local.py.
- v2's NONTIGHT W enclosures are looser than arb: 1,350 and 3,817 W leaves need subdivision. This is not a defect.
- New remarks in chain_lemma_v2 shift its numbering (Remark 4.7 -> 4.8, Prop 4.9 -> 4.10, Remark 6.6 -> 6.7);
  forcing_v2 is updated. Other documents that cite chain_lemma numbers (the S3.1 manuscript) must use the v2 numbers.
- Phase-1 result files, e.g. the "evidence against (5)" in b1-chain-lemma.md, still carry the old statements
  because they are read-only.

## next_steps
- S3.1 (p2-s3-tex) and the Phase-2 report should cite pocket_theorem_v2, chain_lemma_v2 and forcing_v2, and
  check_tree_v2 as the checker.
- S3.4 (wave 2): adversarial review of the three v2 texts.
- S1.2/S1.3: fix the strut angle classes in the type, and include S4 if (B) for S5 is relaxed.
- Interval re-evaluation of the new level-0 certificates for Cantrell and L3, and a general-direction level-0
  census.

## files
- b3/check_tree_v2.py, b3/neg_controls_v2.py, b3/trig_sanity.py, b3/run_all_v2.sh, b3/run_final_controls.sh
- b3/runs/v2_tree*.{log,json}, b3/runs/per_tree_table.md, b3/runs/final_*.log, b3/runs/final_status.txt,
  b3/runs/neg_controls_v2_*.json, b3/runs/nc_*; drafts are in b3/runs/drafts/ (superseded)
- tex/pocket_theorem_v2.{tex,pdf}, tex/chain_lemma_v2.{tex,pdf}, tex/forcing_v2.{tex,pdf}, tex/make_*_v2.py,
  tex/*_v1_to_v2.diff
- REPAIRS.md, STATE.md, MANIFEST.json (SHA-256 of every file)
