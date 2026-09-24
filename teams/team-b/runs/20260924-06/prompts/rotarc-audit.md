# Worker prompt: rotarc-audit — non-author audit of ROTATION_ARCS.tex (B-20260924-010)

Queue task B-20260924-010 revision 1 (master `5b7ff74`, queue revision 17; brief
`research/master/spatial-structure-20260924/TEAM_B_NEXT.md`). Launched by the
Team B spawner on 2026-09-24. To resume, relaunch with this text plus the RESUME
NOTE.

---

You are Team B auditor `rotarc-audit`. You did NOT author the object (the master did). Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-06\rotarc-audit\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md and teams/team-b/runs/20260924-02/WORKER_RULES_ADDENDUM_rev7.md. No git mutations (read master files with `git show origin/main:research/master/spatial-structure-20260924/<file>`; copy inputs into your directory if you need them locally); stdlib Python exact arithmetic (Fractions) with explicit raises, never -O; newline='\n'; checkpoint.json; <= 2 processes. Write AUDIT.md if allowed, otherwise the full audit text in your final reply.

Objects: ROTATION_ARCS.tex (complete proofs), exact_rotation.py, run_exact.py and replay_geometry.py (controls), check_quartic.py (598 symbolic cases — NOT a general solver), SIX_PROBES.json, EXACT_ROTATION_RESULTS.json, QUARTIC_CHECKS.json, REPORT.md and TEAM_B_NEXT.md in that directory. Read the complete proofs; author replay counts are not proof. Do not duplicate Team A's cross-audits (SAC, ATC).

Attack, in this order (the brief's eight points):
1. Circle connectedness with arbitrary unequal sides; empty/full/point sets; endpoint identification; moving-owned and fixed-owned separating axes.
2. The six-probe continuum inference; genuine unit-frame boxes; the 1-9 rho inner obstacle after translating the moving centre; unrestricted angles.
3. Exact quadratic root equality, endpoint/contact retention and nonempty witness extraction in exact_rotation.py (run_exact.py and replay_geometry.py are controls only).
4. Planarity under pairwise centre distances; the strict sqrt(2) boundary; hereditary sparsity; the independent-set equivalence; the prohibition on union graphs over boxes.
5. FREE-SQUARE-Q4 in full: support sign sectors; rational sector endpoints; a bounded branch chamber's extreme point even in dimension zero or one; independent support-line pairs; ALL obstacle disjunctions retained at each candidate; determinant-zero endpoints; contacts on supporting-line extensions.
6. The FF/RR/FR cancellation to quartic degree — verify the actual algebra in the proof (check_quartic.py's 598 cases are not a general solver).
7. The field-degree witness claim and polynomial count versus bit complexity.
8. Scope: no implication from one free square to a classification of all sixteen fixed obstacles; no bound, all-k closure or uniqueness claim.
For each item: SOUND / SOUND-WITH-REPAIR (exact repaired statement and proof) / FALSE (exact counterexample, exactly checked) / INCOMPLETE (the precise missing step). Every objection needs a proof, repair or exact counterexample — not a vote.

Then make ONE relevance/design decision and write it as a PROPOSAL only (do not run it): a bounded prototype of a complete free-square extension test on FIXED rational obstacles, with explicit inputs, positive and negative controls (including degeneracy controls: contacts, determinant zeros, sign changes), what information it adds beyond the existing axis-flush frame search (teams/team-b/runs/20260924-05/cons-frame/) and the fixed-centre SAC example, a deterministic work limit and a stop gate (templates/EXPERIMENT_GATE.md). No general 17-body cover, no large quartic event enumeration, no coverage-bridge proof.
Report per control/RESULT_REVIEW.md: validity stage, exact gain versus accepted scopes, remaining gap, proposed decision. Final reply under ~800 words plus the full audit text.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, continue from next_steps.
