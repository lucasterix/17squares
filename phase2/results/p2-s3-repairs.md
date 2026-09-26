# Result: p2-s3-repairs

## label
p2-s3-repairs

## dir
/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-repairs

## gate_report
checker v2: trees re-verified=7/7 (full leaf-by-leaf replay, all exit 0, 0 failed), leaves=3,175,940 (nodes 6,351,873; 6,297 verified only after checker-side subdivision), neg controls=81/81 required outcomes met (+5 informational): tamper T3 rejected in all 6 variants (v1 accepts it); struts -0.01 fail (B3 25,164 and NT_B 152,252 failed leaves, exit 1); with W2 off, 4,274/11,968/1,293 NT_A/NT_B/NT_C W leaves that pass only with the chain-tight W1 are rejected; 10/10 synthetic non-tight W leaves rejected; 60 boxes around float-feasible poses never certified; tex v2 compiled=3/3 (tectonic exit 0, no undefined refs); repairs done=23/23 requested (+2 new defects found and fixed)

## summary
All repairs asked for by the two Phase-1 reviews are done, as new versions in the S3 directory. Phase 1 was not touched. Wall time was about 47 of 180 minutes and CPU about 0.18 of 2 CPU-h. There was no ALERT.

(1) Checker v2. b3/check_tree_v2.py is new code written for this task:
- The W test now uses the correct formula for each tree's mode. L = U with chain-slack intervals (NONTIGHT), X_r is clamped (EXT), and the general Y_q is used (YQGEN). The chain-tight closed forms are used only where they are exact identities; the checker re-derives those identities in sympy.
- The theta-domain, the phi and centre domains, R_loc, the mode flags, the allowed certificate types and each file's SHA-256 are hard-coded. The JSON header is only compared against them.
- sin and cos are enclosed rigorously at the float endpoints with mpmath.iv, so nothing depends on the system math library's accuracy.
- The checker also re-checks the validity conditions (VQ), (VR), (VR').

It re-verified all seven trees A, B3, C, D, NT_A, NT_B, NT_C leaf by leaf: exit 0 each, 3,175,940 leaves, about 14 CPU-seconds. No sampling was needed.

Negative controls, all as required:
- The reviewer's tamper file T3 is rejected by the hash check, by the header check, and by the leaf test alone. The old v1 checker accepts it.
- Lowering the strut bounds by 0.01 makes B3 fail on 25,164 leaves (the reviewer's arb code: 25,223) and NT_B on 152,252.
- With W2 switched off, every W leaf of NT_A/B/C that passes only with the chain-tight W1 is rejected. So are 10 synthetic non-tight leaves where the chain-tight W1 is negative but the true W1 is positive.
- Boxes around 60 float-feasible poses (E1 itself, poses near b3's negative-control boxes, 48 random poses in 4 modes) are never certified infeasible.

For trees C and D the old checker's error does no harm: the correct clamped W1 certifies every W leaf directly. The reviewer's counts of 635 and 702 for these trees came from comparing against a looser formula.

(2)-(4) Documents. The three texts are rebuilt by scripts that check each replacement matches exactly once, and all compile with tectonic (exit 0).
- pocket_theorem_v2.tex:
  - "every strut square has the block angle" is now an explicit hypothesis, marked load-bearing;
  - it cites the reviewer's square-5 scan: the bound drops by (1-c)(1-s) = 0.0834, the relaxed pocket stays feasible down to about 48.1 deg, and the full optimisation ends at Burns;
  - the (C) and angle-range bullets are corrected;
  - it describes checker v2, with the reviewer's code as a third implementation.
- chain_lemma_v2.tex:
  - the equality theorem now requires positive coefficients, with the psi = 0 counterexample as a new remark;
  - the LP remark is corrected;
  - Corollary 3.4 is restricted to |beta| <= 30 deg;
  - the classical-proof reading is relabelled EXTERN/VERMUTUNG;
  - Theorem 6.4 gets a scope remark.
- forcing_v2.tex:
  - Conjecture 4.2 is no longer marked refuted: with one extra direction, Cantrell's slack is 0.000677 and L3's is 0.001975, both below their margins (FLOAT, taken from the review);
  - the "dead" verdict and the application of the usefulness lemma are withdrawn;
  - the L3 bound F_L3 depends on two angles and has minimum 4.5709 over its domain;
  - the conjecture's thresholds are marked post hoc and its evidence as KKT points only;
  - "level infinity is always tight" is downgraded to FLOAT at most;
  - Corollary 3.8 is reworded as an identity of the parametrisation, not equality along a family of packings;
  - a caveat on cycles in the DP's back-pointers is added;
  - references to the chain lemma are renumbered.

REPAIRS.md tabulates every change.

Two new defects were found and fixed:
- b3's three negative-control boxes (NC1-NC3) are not float-feasible. The best slack inside them is -1.2e-3, -1.7e-3 and -3.6e-4, and b3's own float code agrees to 1e-15. The feasible poses b3 quoted are at the same angle but outside the boxes.
- The perturbed-strut control of b3's v1 checker used closed forms that stop being exact once the struts are perturbed. My first v2 draft had the same flaw, and a feasible-pose control caught it. The theorem runs are unaffected.

## milestones
- {"name": "check_tree_v2 written", "reached": true, "detail": "b3/check_tree_v2.py (sha256 9b9aebea...da18): mode-correct W1, pinned domain/R_loc/modes/admissible types/sha256, JSON compared only, mpmath.iv endpoint trig, validity side conditions, own t0 isolation + Sturm count, sympy identities"}
- {"name": "7 trees re-verified (full replay)", "reached": true, "detail": "A, B3, C, D, NT_A, NT_B, NT_C exit 0 each; 3,175,940 leaves / 6,351,873 nodes; per-type counts b3/runs/per_tree_table.md, v2_*.log/json; final code rerun identical"}
- {"name": "negative controls", "reached": true, "detail": "81/81 required outcomes (tamper x6, W1-only x12, perturbed x2, synthetic W, 60 feasible boxes, E1 boxes); b3/runs/neg_controls_v2_feasible_wsyn.json, neg_controls_v2_tamper_w_perturbed.json, final_status.txt"}
- {"name": "pocket_theorem_v2.tex", "reached": true, "detail": "tex/make_pocket_v2.py (20 asserted replacements); Scope (B)/(C)/angle fixed, (B) explicit load-bearing hypothesis, checker v2 + third implementation, NC description corrected; 10 pages"}
- {"name": "chain_lemma_v2.tex", "reached": true, "detail": "17 replacements: Thm 4.5 positive coefficients + Remark 4.6 counterexample, Remark 4.8 LP, Cor 3.4 restricted, EXTERN/VERMUTUNG relabel, Remark 6.5 scope; 17 pages"}
- {"name": "forcing_v2.tex", "reached": true, "detail": "26 replacements: Conj 4.2 VERMUTUNG/OFFEN with slack table, verdict and usefulness application withdrawn, F_L3 two angles (min 4.5709), post hoc thresholds, level-infinity FLOAT, Cor 3.8 identity, back-pointer caveat, B1 refs renumbered; 14 pages"}
- {"name": "tectonic compile", "reached": true, "detail": "3/3 exit 0, no undefined references; PDFs in tex/"}
- {"name": "REPAIRS.md", "reached": true, "detail": "23 table rows + notes + reproduction commands; diffs tex/*_v1_to_v2.diff"}

## claims
- {"claim": "All 7 certificate trees of pocket_theorem (A, B3, C, D, NT_A, NT_B, NT_C) are valid: every leaf re-verified by check_tree_v2 (mode-correct W, pinned theorem data, rigorous trig), exit 0 each, 3,175,940 leaves, 0 failed, 6,297 leaves only after checker-side subdivision.", "status": "VERIFIZIERT-EXAKT", "evidence": "Third implementation (after b3's arb generator and rev-b3's arb code): numpy outward rounding + mpmath.iv endpoint trig; integer per-type counts; exit codes; negative controls T3, struts -0.01, W1-only, synthetic W, 60 feasible boxes all as required; trig sanity vs arb 40000 enclosures 0 failures.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-repairs/b3/check_tree_v2.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-repairs/b3/runs/per_tree_table.md", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-repairs/b3/runs/final_status.txt"]}
- {"claim": "The JSON headers of all 7 trees match the theorem data (domain, R_loc, mode flags, perturbation fields 0, fail null) and the file SHA-256 match b3's MANIFEST; the validity conditions (VQ),(VR),(VR') hold on every tree's theta-range (NT: for all L in [f,U] and chain shifts).", "status": "VERIFIZIERT-EXAKT", "evidence": "header_checks and validity_cover in check_tree_v2 (2000 pieces per tree, adaptive); third code path after validity_lemma.py (arb, mpmath.iv).", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-repairs/b3/runs/v2_tree_B3.log"]}
- {"claim": "v1's mode-blind W1 matters only in the non-tight trees: with W2 disabled, W leaves passing only with the chain-tight closed form: NT_A 4,274, NT_B 11,968, NT_C 1,293; B3, C, D: 0 (for C, D the correct clamped W1 = max(g3, x(V1)-2) certifies all W leaves directly). With W2 and subdivision all W leaves verify, no leaf is invalid.", "status": "VERIFIZIERT-EXAKT", "evidence": "nc_W_*_w1only_{correct,blind}.json (exit 1 each, as required); synthetic non-tight leaves with chain-tight W1<0<true W1 (margin >=1e-4, BV holds): v2 rejects 10/10, blind accepts 10/10.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-repairs/b3/runs/final_nc_tamper_w_perturbed.log", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-repairs/b3/runs/final_nc_feasible_wsyn.log"]}
- {"claim": "Reviewer's tamper tree T3 (one R leaf, rloc = domain) is rejected by v2 via pinned hash, pinned header and, with both switched off, by the leaf test alone; v1 accepts it (exit 0).", "status": "VERIFIZIERT-EXAKT", "evidence": "nc_T3_*.log exit 1 (6 variants incl. own B3-domain tamper and T3b); nc_T3_v1_for_comparison.log exit 0.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-repairs/b3/runs/nc_T3_skiphash_noheader.log"]}
- {"claim": "With all strut bounds lowered by 0.01 the trees fail: B3 25,164 failed leaves (reviewer arb: 25,223), NT_B 152,252, exit 1.", "status": "VERIFIZIERT-EXAKT", "evidence": "nc_P_B3.json, nc_P_NT_B.json (final code; closed forms disabled under perturbation).", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-repairs/b3/runs/nc_P_B3.json"]}
- {"claim": "b3's NC1-NC3 unclosable boxes contain no feasible pose (max slack -1.218e-3, -1.646e-3, -3.473e-4); the float-feasible poses quoted in pocket_theorem.tex (+7.6e-4, +1.2e-3, +6.9e-3) lie at the same theta outside the boxes; the v1 sentence is false.", "status": "FLOAT", "evidence": "Own float relaxation and b3's relax_float.slack agree to 1e-15 on 1500 sample points per box; 3000 samples + Nelder-Mead per box; the v1 statement is thereby WIDERLEGT at FLOAT level.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-repairs/b3/neg_controls_v2.py"]}
- {"claim": "Under a strut shift pz the closed forms fail: L-1-Y_q = g2 - pz/c and X_r - 1 = g3 - pz/s; hence b3's v1 perturbed-strut control (and my first v2 draft) evaluated W1 incorrectly and was a weaker control than reported.", "status": "BEWIESEN", "evidence": "Direct substitution in Y_q = 1+(P3+1/2+s)/c, X_r = (c(L-1)-P0-1/2)/s - 1; observed: draft certified a box around a feasible perturbed pose (slack +6.9e-3); fixed.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-repairs/b3/runs/drafts/draft1_neg_controls_all.log"]}
- {"claim": "Hypothesis (B) is load-bearing for S5: with S5 axis-parallel the strut bound drops by exactly (c+s-1)^2/2 = (1-c)(1-s) = 0.0834 at E1; the worst angle being 0 and the relaxed pocket feasible down to ~48.1 deg are the reviewer's FLOAT results.", "status": "BEWIESEN", "evidence": "Elementary algebra (identity BEWIESEN); scan and pocket feasibility FLOAT (rev-b3 s5_psi_scan.log, rev_s5axis.py, rev_full_nlp.py), cited in pocket_theorem_v2 Scope.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-repairs/tex/pocket_theorem_v2.tex"]}
- {"claim": "The literal equality characterisation of chain_lemma Thm 4.5 fails at psi=0 (L=2, squares [0,1]x[1/2,3/2], [1,2]x[1/2,3/2]); the version with positive coefficients holds for all psi in [0,pi/2].", "status": "BEWIESEN", "evidence": "Explicit counterexample (p_2=3/2, p'_2=1/2; y-wall rule with coefficient s=0 not tight) and proof via the weighted slack sum; chain_lemma_v2 Thm 4.5, Remark 4.6.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-repairs/tex/chain_lemma_v2.tex"]}
- {"claim": "b4's Conjecture 4.2 is not refuted by Cantrell/L3: level-0 slack with one extra non-face-normal direction 0.000677 (margin 0.004595) and 0.001975 (margin 0.003045).", "status": "VERMUTUNG", "evidence": "Numbers are FLOAT from rev-b1-b4 (two code paths agreeing to 1e-10), cited, not recomputed here; conjecture status VERMUTUNG/OFFEN in forcing_v2.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-repairs/tex/forcing_v2.tex"]}
- {"claim": "Pocket Theorem main stays proved modulo the certified computations within its class, now stating explicitly that every strut square has the block angle; the non-tight window (0.45,0.65) rad remains open.", "status": "OFFEN", "evidence": "Window unchanged (FLOAT margins -0.154..-0.054, b3 and rev-b3); Theorem main itself BEWIESEN modulo VERIFIZIERT-EXAKT computations, class-restricted.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-repairs/tex/pocket_theorem_v2.tex"]}

## open_issues
- Window (0.45, 0.65) rad of Theorem nontight still OFFEN (plan S1.5).
- Dropping (B) for S5 needs S4 in the relaxation (OFFEN); future type definitions must fix the angle class of every strut square.
- Cantrell/L3 general-direction level-0 slacks are FLOAT and cited from rev-b1-b4, not recomputed here; no interval re-evaluation, no general-direction census finer than 10 deg.
- check_tree_v2 does not re-check the local lemma behind R leaves (relies on b3 local_lemma.py and rev-b3 rev_local.py).
- v2's NONTIGHT W enclosures are looser than arb: 1,350 (NT_A) and 3,817 (NT_B) W leaves need subdivision; not a defect.
- chain_lemma_v2 numbering shifted (Remark 4.7->4.8, Prop 4.9->4.10, Remark 6.6->6.7); forcing_v2 updated, other documents citing chain_lemma numbers (S3.1 manuscript) must follow.
- Phase-1 result files (e.g. b1 route assessment 'evidence against (5)', b3 NC claims) are read-only and still carry the old statements.

## cpu_hours_used
```
0.18
```

## key_numbers
- 3,175,940 leaves / 6,351,873 nodes re-verified, 0 failed, 6,297 after subdivision (VERIFIZIERT-EXAKT)
- per tree leaves: A 306,098; B3 290,197; C 187,691; D 180,254; NT_A 600,649; NT_B 929,369; NT_C 681,682
- blind-only W leaves (W2 off): NT_A 4,274; NT_B 11,968; NT_C 1,293; B3/C/D 0
- struts -0.01: B3 25,164 (reviewer 25,223), NT_B 152,252 failed leaves
- U in [4.67553009360455, 4.675530093604551] (own exact isolation, Sturm count 1)
- NC1-NC3 box max slack -1.218e-3, -1.646e-3, -3.473e-4 (FLOAT)
- (1-c)(1-s) = 0.0834 at E1 (square-5 strut bound drop)
- CPU 0.18 h, wall ~47 min

## corrections_to_prior_work
- b3 check_tree.py (v1): mode-blind W1 and trust in JSON domain/R_loc/modes (rev-b3) -> replaced by check_tree_v2.
- b3 pocket_theorem.tex: Scope claim that (B) can be dropped by a width argument is false for S5; (C) and angle bullets stale (rev-b3) -> fixed in v2.
- NEW: b3 pocket_theorem.tex says the NC1-NC3 unclosable boxes contain float-feasible poses; they do not (FLOAT); the runs stopped at node budgets and the quoted poses lie outside the boxes.
- NEW: b3's v1 perturbed-strut negative control used closed forms g2, g3 that are not identities under perturbation, so it was weaker than reported.
- Nuance on rev-b3: the 'only with the wrong formula' counts for C (635) and D (702) compare with the looser direct formula; with the correct clamped W1 no C/D W leaf depends on the blind formula.
- b1 chain_lemma.tex: Thm 4.5 literal form, LP Remark 4.7, Cor 3.4 numeric sentence, BEWIESEN label on classical proofs, Thm 6.4 scope (rev-b1-b4) -> fixed in chain_lemma_v2.
- b4 forcing.tex: Conj 4.2 WIDERLEGT, verdict 'dead', usefulness application, 'one angle' for L3, thresholds, 'level infinity always tight', Cor 3.8 wording, back-pointer caveat (rev-b1-b4) -> fixed in forcing_v2.

## next_steps
- S3.1 (p2-s3-tex) and the Phase-2 report should cite pocket_theorem_v2 / chain_lemma_v2 / forcing_v2 and check_tree_v2 as the checker.
- S3.4 (wave 2): adversarial review of the three v2 texts.
- S1.2/S1.3: fix strut angle classes in the type; include S4 if (B) for S5 is relaxed.
- Interval re-evaluation of the Cantrell/L3 general-direction level-0 certificates and a general-direction level-0 census.
