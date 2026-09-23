# Worker prompt: wp147-adv — independent non-author audit of WP147 (queue task B-20260923-003)

Launched by the Team B spawner on 2026-09-23 for run 20260923-01. To resume after
an interruption, relaunch with this text plus the RESUME NOTE.

---

You are Team B adversarial worker `wp147-adv`. You did NOT author the certificate or its verifier. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\wp147-adv\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md first and follow it (no web, no git mutations, stdlib Python only, multiprocessing allowed with at most 8 processes, exact arithmetic, line-ending rule, checkpoint.json after every concrete result). Write AUDIT.md if allowed; otherwise put the full audit text in your final reply.

## Object

Proposed unrestricted lower bound s_17 >= 147/32 = 4.59375 (WP147). Frozen inputs (use EXACTLY these bytes; verify sha256 against research/master/wp-review-20260923/PROVENANCE.json): research/master/wp-review-20260923/inputs/WP_L1176_256.txt (certificate: header "K Lint W0 n", then n lines "x y w"; L' = Lint/2^K; points (x,y)/2^K), inputs/WP_THEOREM.tex (producer's draft proof), inputs/wp_verify.py (producer's verifier, READ ONLY — do not import it). Master's review: research/master/wp-review-20260923/REPORT.md, AUDIT_PROMPT.md, cli_objection.json. Follow AUDIT_PROMPT.md items 1-7 exactly.

## Required work

1. Mathematical implication: prove from the original admissibility definition (PROBLEM.tex: closed squares, disjoint interiors, boundary contact allowed) that "every closed unit square of any rotation inside [0,L']^2 carries weight >= W0, and total weight < 17 W0" implies s_17 >= L' (dilation/shrinking to strictly smaller closed squares, the infimum, boundary contacts).
2. Continuum algorithm: independently derive the single-square symmetry reduction (the certificate's D4 invariance checked exactly in integers; no assumed packing symmetry; signs; the half-angle interval 0 <= t <= sqrt2 - 1), box containment clipping (including TM overshoot, dyadic floor direction, boxes straddling sqrt2 - 1, discarded boxes), the exact point-membership test over a box of placements (derive your own; e.g. quadratic polynomials in t with corner maximization, or an exact alternative you prove), traversal coverage and no duplicated sure weight.
3. Implementation audit of inputs/wp_verify.py: failure, give-up, empty-task, early-termination and malformed-option cases; resolve WP-1 explicitly (reproduce the four false acceptances with research/master/wp-review-20260923/check_cli_objection.py) and state whether any issue affects the recorded default run or only the broader verifier claim.
4. Independent exact checker: write your own branch-and-bound verifier (Fraction / exact integer arithmetic, or interval arithmetic with proved outward rounding) importing NO producer membership or interval routines, and replay the frozen 147/32 certificate over ALL placements (continuum). It must enforce complete traversal accounting (every task finished) and reject malformed options. Negative controls must fail for mathematical reasons (e.g. W0 raised, one weight lowered, one point moved, L' increased) and for coverage reasons (truncated traversal, empty grid).
5. Report four separate verdicts: mathematical implication; continuum algorithm; producer implementation; the actual 147/32 certificate. Pin all inputs with sha256 of committed bytes. Do not require any claimed method ceiling as a lemma. Do not divert into optimizing a larger L.
Final reply under ~800 words plus the full audit text, with exact replay commands and runtimes.

## RESUME NOTE (append when relaunching)

You are resuming an interrupted audit: read checkpoint.json and your existing files first, re-run your replay commands, continue from next_steps. Long verification runs must checkpoint completed top-level tasks to disk so they can resume.
