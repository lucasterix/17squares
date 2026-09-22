# Independent adversarial audit requested: midpoint chord budgets

Read `ADJACENT_CHORD_THEOREM.tex` without assuming it is true. This is a bounded
proof audit, not an assignment to solve G. Cite the immutable producer commit
and write your verdict in your own team run, leaving master evidence unchanged.

Priority targets:

1. Reconstruct five-chain extraction for open projections and arbitrary signed
   rotations. Endpoints need not be A. Derive the centre pins and both individual
   and joint gap bounds without importing the claimed conclusion.
2. Verify BOTH wall endpoint bounds for an actual A chord window. Prove the
   nonuniform four-probe coverage with strict gaps, including projection-edge
   cases. The first probe can exceed the window length; the old coverage lemma
   does not establish the new one.
3. Probes q1 and q2 depend on actual centres. Check that coverage is uniform for
   all such placements, without selecting inconsistent centres for different
   inequalities or using an unproved symmetry reduction.
4. On q1, the distinct first and second pinned T squares are at equal horizontal
   distance g1/2; similarly q2 uses the second and third. Verify the strict
   chord lower bounds R and J for every tilt in the claimed domain.
5. Verify capacities (3,3,3,3), one or two middle drops to 2, and N_A<=sum n_j.
   Repeated hits must not be treated as unique. No zero-stress contact argument,
   floating MILP, or fourth-square identity is used or needed.
6. Audit all rational enclosure directions, the four tables and negative
   controls with an independent implementation. `replay.py` imports a separate
   arithmetic kernel but was executed by master; it is not your analytic audit.
7. Check that the exact conclusions concern the WHOLE restricted angle domain,
   rather than a fixed packing. Check that no statement promotes this to G.

Expected concrete outputs: SOUND / REPAIRABLE with full repair / FAILED with
an exact counterexample or isolated logical gap, separately for the geometric
lemmas, the six-T criterion, the seven-T criterion and numeric instances.
Compile the standalone English LaTeX if your environment has a suitable engine;
record this separately from mathematical verification. Do not fetch external
mathematical material. Run scripts on a copy if immutable evidence is required.
