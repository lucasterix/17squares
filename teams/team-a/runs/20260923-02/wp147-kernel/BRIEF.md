# Brief — wp147-kernel (queue A-20260923-005 item 6: independent exact continuum checker)

Build a NON-AUTHOR exact checker for weighted-point certificates, and validate
it. The six shard workers then replay the frozen 147/32 certificate with your
checker byte-identically.

Inputs at `04b96a7`: `research/master/wp-review-20260923/inputs/WP_L1176_256.txt`
(the certificate: header integers and 1,848 weighted points; sha256 in
PROVENANCE.json), and `WP_THEOREM.tex` plus `REPORT.md` for the mathematical
statement. You may READ `inputs/wp_verify.py` to learn the certificate format
and the claimed statement, but you must NOT import or copy its membership,
interval or traversal routines. Derive your own:
1. Statement to check: every closed unit square (any centre, any rotation)
   contained in [0, L']^2, with L' = 147/32, contains points of total weight
   >= W0 (the certificate's threshold), while the total weight is < 17 W0.
   Derive this yourself from the weight argument.
2. Your own parametrisation of placements (centre box times rotation
   interval, with your own symmetry reduction PROVED in your report) and your
   own exact membership test for a point in a closed rotated square, uniform
   over a parameter box (exact rational interval or polynomial bounds with a
   proved direction). Sure weight inside, undecided points, and subdivision.
3. Complete task accounting: a fixed list of top tasks that must ALL finish;
   explicit failure and give-up states; rejection of nonpositive or invalid
   parameters. It must never accept an empty or incomplete traversal (this
   guards against the WP-1 failure modes in your own code).
4. A CLI that processes a contiguous range of top tasks and writes a JSON
   result per range (tasks completed, nodes, failures, min slack), so that the
   replay can be sharded: `--tasks A B`, `--out FILE`, `--procs P` (P <= 2).
5. Validation: tiny certificates with known answers (positive and negative),
   negative controls that must FAIL for mathematical reasons (a removed point,
   L' too large, a threshold too high) and for coverage reasons (a skipped
   task, a truncated range), and cross-checks against brute-force exact point
   containment on random rational placements.
6. Measure the speed on a sample of top tasks of the real certificate and
   report the total number of top tasks, plus a proposed split into SIX
   ranges of about equal cost.
Deliverables: `wp_indep.py` (plus modules), tests, a validation log, `KERNEL.md`
(or `.txt`), and the sha256 of every kernel file (the shards verify them).
