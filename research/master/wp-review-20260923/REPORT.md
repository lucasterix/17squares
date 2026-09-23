# Master review of the proposed unrestricted bound 147/32

Date: 23 September 2026. Source: Team B WIP commit
`58f2fd1b8b5d8e044d74ae3ad415a4964d6f5e4c`, worker `wpoint`.
Inputs are preserved byte-for-byte under `inputs/`; `PROVENANCE.json` records
their hashes and original paths. A WIP snapshot is not mathematical acceptance.

## Reproduced result and exact scope

The proposed certificate has 1,848 weighted points, side 147/32 = 4.59375,
threshold 1,000,000,000 and total weight 16,973,646,912 < 17,000,000,000.
Master independently checked the input sums, distinctness, containment and
symmetries, then executed the unchanged producer verifier with `--procs 4` and
all geometric options at their defaults. It completed 2,048 top boxes and
749,512 nodes, with 374,871 closed boxes, 909 empty boxes and zero failures.
See `default_replay.json`. This is a reproducibility check, not an independent
implementation or a final analytic audit. The canonical lower bound remains
73/16 pending acceptance.

## Mathematical review so far

The written weight implication correctly handles boundary contact: a packing
at L < L' can be dilated to L', then each enlarged square can be replaced by
the concentric closed unit square strictly inside it. Those closed squares
are disjoint, so no weighted point is counted twice. The conclusion is
s_17 >= L', not nonexistence at L'.

The D4 reduction acts on the weighted point set and on each individual square;
it does not assume symmetry of a seventeen-square packing. Reflection puts a
centre in the lower-left quarter; swapping coordinates fixes the orientation
sign without leaving that quarter. Quarter-turn invariance of the unit square
then reduces the required parameter to 0 <= t <= sqrt(2)-1.

The four membership inequalities become quadratic polynomials in the rational
half-angle parameter. Each has a fixed maximizing centre-box corner for
0 <= t < 1. Endpoint tests plus the vertex test for a concave quadratic decide
their maxima exactly. Inherited sure weight is sound only if points counted
at a parent are removed from the undecided list; the inspected code does this.
Every child must cover its parent's required admissible placements, and every
top box must finish. The latter requirement is the subject of objection WP-1.

The cutoff TM slightly exceeds sqrt(2)-1. The paper's explicit remark correctly
explains why the monotone wall clip is needed only on the required interval.
However, the verifier-correctness proof should itself restrict its tracked
placement to that interval; its current wording briefly claims the larger
interval. This is a presentation repair, not a refutation of the required
coverage argument.

## WP-1: unconditional CLI soundness is false; repair required

`check_cli_objection.py` reproduces four exact false acceptances in the frozen
producer: `--grid 0`, `--grid -1`, `--tgrid 0` and `--maxfail 0`.
The test certificate is `1 10 1 0`: L'=5, W0=1, with no weighted points.
The contained closed square [0,1]^2 has weight zero, so the printed assertion
that every contained square has weight at least one is false.

With a nonpositive grid count, no top boxes are created. With maxfail=0, the
loop's `len(fails) >= maxfail` condition stops after the first result, even if
it was merely an empty box. In both cases the empty failure list is mistaken
for complete success. The producer theorem, phrased as "if the verifier prints
VERIFIED", therefore needs guards or explicit hypotheses.

Required repair: reject nonpositive grid, tgrid, maxfail and process counts;
validate the certificate's defining integers; count completed top tasks and
require every task to finish before accepting. Add negative controls that
reject these calls. An incomplete or interrupted traversal must never pass.
Re-run the positive certificate after the patch and pin the repaired commit.
This defect does not refute the recorded default run, which used positive
options and completed all 2,048 top boxes. Do not call the 4.59375 claim false
on the strength of this CLI objection; do not promote it before audit either.

## Remaining deliverables

The draft `WP_THEOREM.tex` includes three result files absent from the frozen
snapshot. It is not yet the final standalone article. Team B must complete the
147/32 statement, its certificate identity and all proof dependencies, without
asserting an unverified ceiling of the weight method. The separate analytic
and independent-code audits must cover the continuum, not a finite angle grid.

Reproduction of WP-1 (writes only its own JSON):

    python3 research/master/wp-review-20260923/check_cli_objection.py

Reproduction of the positive run (longer, not part of fast CI):

    python3 research/master/wp-review-20260923/inputs/wp_verify.py research/master/wp-review-20260923/inputs/WP_L1176_256.txt --procs 4

G and the complete Lean objective remain unresolved.
