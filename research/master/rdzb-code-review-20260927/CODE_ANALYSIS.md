# Source audit of the independent RDZB numerical method

Scope: code at 1822393ebf0bd9fa5365e570bb87e5dd5a0d91fb; original summary
logs at f9b8e19719a855a7e1ca627dd58aebbb8deb9841. This is source analysis,
not a replay of the numerical bin claims. The analytic ZB implication was
already admitted at RR127 and is not repeated here.

## Exact numerical mechanism

The full xa_kernel.py and xa_cert.py were read. The published jobs use
angles in [0,22] degrees, so their half-angle enclosures and all reference
angles are in the positive first-quadrant range required by the formulas.
A future execution must bind these inputs; the functions are not asserted
to validate arbitrary user-supplied domains.

1. Alternating atan sums bracket atan(x) for rational 0<=x<=1/2. The next
   term and outward floor/ceiling produce a rational enclosure. The identity
   atan(1/2)+atan(1/3)=pi/4 follows from the tangent addition formula and
   the quadrant. Floating tangent guesses in u_below/u_above are accepted
   only after the rational atan comparisons establish the correct side.
   Failure to find a guess raises, rather than certifying an inward bound.
2. The normalized weight has nonnegative rational entries, sum m^2, and
   explicitly checked D4 symmetry. It represents W=X/H^2 on the subcells.
   Frozen-byte use is required: load_weight reads contents and then reads
   the file again for its hash. A mutable path is not an atomic input pin.
3. For a fixed sub-row, let R be its period integral and Q the integral of
   its first antiderivative over one period. With x-D=iS+xi, 0<=xi<S,
   the code has C(x)=iR+p(xi) and

       E(x)=RS*i(i-1)/2+iQ+iR*xi+q(xi).

   These formulas are valid also for negative i, by the same period
   recurrence. The arrays pre and qq exactly integrate each constant
   subcell row. Gap intervals use constant C and linear E.
4. Each directed edge is split at every horizontal support/sub-row
   boundary it crosses. A nonvertical segment contributes
   Delta_y/Delta_x*(E(x1)-E(x0)); a vertical one contributes Delta_y*C(x0).
   Horizontal segments contribute zero. Reversing an edge reverses its
   sign. Summing is Green's formula for integral W. One can justify it
   strip by strip: horizontal subdivision edges contribute zero, so jumps
   of the chosen primitive between strips cause no extra boundary term.
   square_ccw supplies the required counterclockwise vertex order.
5. Reference u0 lies inside the current u interval. With reference frame
   (c0,s0), the exact TD bounds |tan(t-t0)| at both angle endpoints and
   hence throughout. lambda=1/(1+TD) ensures a square of side lambda in
   that frame fits in every unit square at an allowed angle. Translating
   the centre by at most r in each coordinate costs at most r(c0+s0)
   in each reference coordinate. Thus any a<=lambda/2-r(c0+s0) supplies
   a contained reference square. The code rounds a downward and asserts
   0<a<=amax before evaluating its exact nonnegative-weight integral.
6. Starting from a fresh root, the stack covers the unprocessed domain.
   Every removed node is either exactly accepted or replaced by children
   covering it (two closed angle halves or four closed position squares).
   Shared boundaries are harmless. A PASS after exhausting the stack
   therefore proves the bound on the whole root. Failure/node-limit exits
   record failures and cannot become PASS. The floating calculation only
   decides when to try exact acceptance or which subdivision to choose.
   It is never the final inequality test. Timing/node caps are not strict
   per-instruction execution limits; external bounds are still required.
7. The 8x8x8 chunks cover the reduced angle-position box. subchunks gives
   its exact Cartesian subdivision for positive subdivision counts. The
   periodic and D4 transformations cover all centres and both angle signs.
   These are the same inner-square/symmetry lemmas independently derived
   in the original AUDIT_ZB A5. No load-bearing algebraic defect was found
   in this fresh-run mechanism on the stated input range.

This argument requires that the accepted prefix belongs to the same
problem whenever an interrupted search is resumed. It is not a proof that
any external JSON record represents such an execution.

## RDZB-EXEC-01: execution identity remains an assumption

The complete xa_run.py, xa_profile.py and xa_final_checks.sh were read.

- xa_cert.py lines 172--177 restores a checkpoint's stack, counters, worst
  value and chained hash. The saved object (lines 181--184) has no input
  root, angle bin, weight digest, threshold, algorithm digest or subdivision
  identity. The function does not compare that identity with the new call.
- xa_run.py line 60 names checkpoints by output path and chunk/subchunk
  indices, not by those inputs. The root metadata attached after return is
  taken from the current call. Existing output rows are also skipped by
  labels even when their status is FAIL; this can make a completion line
  misleading, though the profile consumer separately requires PASS.
- xa_profile.py _geo_ok checks the reported status, count, worst value and
  root geometry. It does not replay the accepted leaves or authenticate
  their hash. The archives are execution summaries, not self-validating
  trees containing the full leaf inequalities. A chained hash alone does
  not reconstruct or validate the missing accepted prefix.
- xa_final_checks.sh has no fail-fast/pipe-status enforcement. Its checksum
  pipeline prints 'certificate files checked' regardless of checksum exit
  status. The profile/negative-control programs can print failure and exit
  normally. Thus aggregate exit zero or a completion line is not a proof
  acceptance condition. The actual frozen positive logs remain evidence
  of what was reported; no alteration or failure of their inputs is alleged.

Two metadata-only controls execute the unchanged checkpoint function body
with a deliberately synthetic empty pending stack, a claimed accepted leaf,
and no input identity. It returns PASS for two different current roots,
without calling either exact_leaf or float_leaf. _geo_ok also accepts the
resulting current-root record with its hash removed. A shell control confirms
that the driver's pipeline idiom masks a failing left command.

These controls prove the absence of validation at that boundary. The empty
checkpoint is NOT asserted to be a state produced by a normal interrupted
historical run. They do NOT refute a numerical bin or demonstrate historical
wrong-input reuse. The recorded admission gap is an unverified execution
chain, not a geometric counterexample or retraction of an accepted theorem.

## What would settle the execution obligation

Either supply a pinned original code/weight/job/root/checkpoint history
sufficient to establish the actual computations and complete coverage, or
perform a separately budgeted fresh run from empty, isolated output paths.
If resuming is used, a versioned wrapper must bind all inputs and the prefix
and reject mismatch; digest binding alone does not prove arbitrary prefix
contents. Audit completeness from explicit expected roots and successful
results, not 'ALL JOBS COMPLETE'. Hash and validate every frozen input before
execution, and make errors/failed acceptance checks stop the wrapper.

No wrapper change, old-worker restart or fresh bin computation is performed
or authorized by this source review. Full RDZB remains a candidate.
