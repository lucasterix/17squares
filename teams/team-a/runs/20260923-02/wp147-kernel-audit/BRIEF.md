# Brief — wp147-kernel-audit (non-author audit of Team A's independent WP147 replay kernel)

Object (immutable, commit `31385c8`): `teams/team-a/runs/20260923-02/wp147-kernel/`
(`KERNEL.txt` or KERNEL report, `wp_indep.py` sha256 10a51d84..., modules, tests
and the validation log), the shard outputs `wp147-shards/*/`, and the merge
`wp147-merge/` (VERIFIED: 3200/3200 top tasks, 0 failures, min slack 166/1e9
of W0). You authored none of these. The replay counts as independent
verification of WP147 only after this audit.

Also read, for the statement only: `git show 04b96a7:research/master/wp-review-20260923/`
(AUDIT_PROMPT.md, REPORT.md, inputs/WP_THEOREM.tex, inputs/WP_L1176_256.txt),
and `wp147-analytic/RESULT.md` (the analytic audit of the mathematics).

Verdict per item (SOUND / REPAIRABLE with a proved repair / FAILED with an
exact counterexample):
1. Statement: does the kernel check exactly "every closed unit square in
   [0, 147/32]^2 contains weight >= W0, and total weight < 17 W0"? Does that
   imply s_17 >= 147/32 (via the weight argument audited in wp147-analytic)?
2. Parametrisation: slope m = tan(theta) in [0,1] covering [0, pi/4], and the
   D4 reduction checked against all 8 symmetries. Is every placement of a
   unit square covered, up to the symmetries the certificate actually has?
3. The exact integer "sure inside" test and its iff lemma (Lemma 3.2): prove
   or refute it; the direction of every bound over a parameter box; the
   closed square (boundary points count as inside).
4. Wall clip rounded downward, top grid, and the 345 top boxes outside the
   admissible placements: no admissible placement lost.
5. Traversal and accounting: subdivision covers the parent; sure weight is
   never double counted; failure, give-up, empty and invalid parameters are
   rejected; every task must finish. Read the decision path of the code line
   by line, not only the text.
6. Mutation tests of your own: remove a point, raise W0, enlarge L', perturb
   one point off its symmetric orbit, skip a task, and truncate a range. Each
   must make the kernel FAIL. Also build an independent brute-force checker
   of your own (exact point-in-closed-rotated-square at rational rotations)
   and cross-check the kernel's per-node sure weights on a random sample
   (labelled sampling).
7. Replay: re-run a few shards' task ranges yourself (including the
   minimum-slack task 1366) and confirm identical outputs.
Deliverables: report (`.txt` if a `.md` write is refused), your own checkers,
and small JSON summaries.
