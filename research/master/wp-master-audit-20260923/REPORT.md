# Master acceptance of WP147; separate checkpoint objection WP-2

Review date: 23 September 2026. Decision: **WP147 accepted, computationally
certified: s_17 >= 147/32 = 4.59375**, with arbitrary rotations and boundary
contacts. This is a lower bound, not a proof of the exact optimum.

## Evidence and provenance

The initially frozen inputs came from WIP commit ac828b6, as recorded in
PROVENANCE.json. Before acceptance the actual verifier, certificate and
independent checker were compared byte for byte with the released producer
commit `65d74dafcc395030203337bbc73db5837b8ab348` and Team B delivery
`f46032f36dea33642a9026a2b8c89e94507466d8`. Every comparison passes; see
RELEASE_COMPARISON.json. Acceptance therefore does not rest on a WIP label.
The final wording-only article is frozen in the adjacent state-review package
as `inputs/b/WP147_PROOF_v2.tex`. Its diff leaves the mathematical proofs intact.

The master read the complete analytic proof and both replay implementations,
then ran both from scratch without cached task results:

| Replay | Complete top tasks | Nodes | Result |
|---|---:|---:|---|
| Repaired producer wp_verify_v2 | 2048/2048 | 749512 | VERIFIED, exit 0 |
| Non-author wp_adv_check, different initial grid | 864/864 | 738338 | VERIFIED, exit 0; resumed=0 |

The logs are master_producer_replay.json and master_independent_replay.json.
The certificate has 1848 points, W0=1000000000, and total weight
16973646912 < 17 W0. The producer verifier hash is
67d20201549a0e4d6aa48c2908c87d029b149b91eef8fc05caa2e73aba18f068;
the certificate hash is
b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f.

Team A's independent analytic audit, independently derived slope kernel and
non-author audit of that kernel are also delivered at ef27daf. The latter
reports a further independent 3200/3200 traversal. These reports are frozen in
state-review-20260923/inputs/a/. The master did not rerun that third kernel.
Acceptance uses the arguments and complete fresh computations, not reviewer
votes or the number of sampled tests.

## Load-bearing mathematical checks

1. **Boundary contacts.** If a packing exists at L<147/32, dilate it to the
   comparison container and retain concentric unit squares. Each new closed
   square lies in the interior of its dilated parent. The new closed squares
   are pairwise disjoint. Their point weights therefore sum without counting
   any point twice, contradicting total weight <17 W0. No exclusion at exact
   equality is asserted or needed for the lower bound.
2. **Symmetry.** The D4 reduction is applied to each possible individual
   square and the invariant weighted point set. It does not assume a
   symmetric packing. The reduced centre/angle domain covers all placements.
3. **Continuum membership.** The integer quadratic inequalities bound every
   angle and centre in each closed box, including interior extrema in the
   angle parameter. Closed boundaries count as inside. Conservative wall
   clipping rounds outward with respect to required placements. Slight
   parameter over-coverage is harmless; the actual domain is retained.
4. **Traversal.** Children cover the parent. Points already counted on an
   ancestor are removed from the remaining list and inherited exactly once.
   Every required placement survives clipping and descends to a completed
   leaf whose guaranteed weight is at least W0. All top tasks are completed.
   Tree and volume counts are diagnostics supporting this code argument;
   they are not independent proofs of the individual leaf inequalities.
5. **Acceptance path.** Positive options and complete-task accounting repair
   WP-1. Fresh root controls confirm rejection of the original four malformed
   options and rejection of a genuinely false empty certificate. Team A's
   broader repair audit is consistent. The optional v2_1 liveness update is
   not required by, or substituted for, the pinned successful v2 replay.

## WP-2: unsupported resume records are not proof certificates

This separate exact objection concerns `wp_adv_check.py --resume`, whose bytes
are unchanged in the latest delivered commit. It does not concern the producer
v2 acceptance path or either fresh master run.

The certificate text `1 10 1 0` specifies L=5, W0=1 and no weighted points.
The closed square [0,1]^2 is contained in the container and has weight 0, so
the claimed unavoidable-weight statement is false. The fresh checker rejects.

`check_master_controls.py` supplies a single fabricated DONE summary in the
documented progress-file format, with the correct checker and certificate
hashes, task ID, parameters, node/tree counts and volume balance. No leaf
inequalities are supplied. With `--grid 1 --tgrid 1 --maxdepth 3 --resume`, the
unchanged checker runs zero tasks, prints VERIFIED and exits 0. The complete
input record and observed outputs are in master_controls.json. This proves
that unconditional acceptance from external progress summaries is unsound.

Repair requirement: either recompute all cached tasks before mathematical
acceptance, validate genuine independently checkable leaf certificates, or
disable unconditional VERIFIED for resumed runs. Hashes bind bytes to an
identifier; they do not prove the claimed computation occurred. Operational
resume may remain as a clearly conditional mode. Negative controls must
include the forged empty-set example. A non-author must audit the repair.

## Reproduction

Run from the repository root, Python 3 without -O:

```
python3 research/master/wp-master-audit-20260923/inputs/producer/wp_verify_v2.py research/master/wp-master-audit-20260923/inputs/producer/WP_L1176_256.txt --procs 2 --log /tmp/wp147-producer.json
python3 research/master/wp-master-audit-20260923/inputs/adversary/wp_adv_check.py research/master/wp-master-audit-20260923/inputs/producer/WP_L1176_256.txt --procs 2 --json /tmp/wp147-independent.json
python3 research/master/wp-master-audit-20260923/check_master_controls.py
```

The last command reproduces an objection; its success does not accept the false
certificate. Fast repository CI checks frozen evidence integrity and these
controls, not the expensive full traversals. No method ceiling, improved upper
bound, exact optimum or Lean formalization follows from this acceptance.
