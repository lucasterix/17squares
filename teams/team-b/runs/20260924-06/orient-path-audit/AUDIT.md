# AUDIT — ORIENTATION-PATH (RR-20260924-035), non-author audit

Auditor: Team B `orient-path-audit` (B-20260924-010 rev 2, queue revision 18; brief
`research/master/research-checkpoint-20260924-07/TEAM_B_NEXT.md` item 2). Not an author.
Object: `research/master/orientation-path-20260924/` at master `c73df17`, byte-identical at
`origin/main` `10e8a54`. No git mutation. Conventions: closed unit squares, disjoint interiors
(contact allowed), closed container `[0,L]^2`.

## Inputs (copied to `inputs/`; sha256 of committed bytes)

| file | source | sha256 |
|---|---|---|
| ORIENTATION_PATH.tex | c73df17 | f8dfe54a980ffa4aaafe5791342955fcc1a0e1523b65c739d003f7b959611f67 |
| check.py | c73df17 | 00287ea1802e707fefdcaab090b0b3b818a1faf4c40b4b608301c212b2e4c1e2 |
| CHECKS.json | c73df17 | c0a23257c153b3221b4ffc6eb3719902d524ad2fe78bea641104a73e8a87a1b6 |
| REPORT.md | c73df17 | e042e8f990f6bbf5ec87a2b2225eadd54fe7d9fef05d3a052c0b0ee82796500f |
| MANIFEST.json | c73df17 | 97fadc00524ac08702c3a22f16a57510d836365baed99ba1dcf332c3340ac015 |
| orientation_lens.json | c73df17 free-square-q4 controls | 9ac37d75cc9426ab38970fd0fce1be608565e5b2f87aaf2fb45b004179792ad8 |
| e1_rational_at_V.json | Team B 8788a6b lp-branch (= master e1v.json) | 80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70 |
| e1v_certificate.json | Team B 8788a6b struct-extremal (half-angle tangents) | e6198777246fc43de9e1fbb1d89cb5536de7e23279a77eb88545ec89e81ee6bb |

The MANIFEST hashes match the committed bytes. The tex compiles with MiKTeX: 4 pages, no warnings,
built in `%TEMP%`.

## Performed checks

- **Analytic reading.** I read the whole proof myself.
- **Own exact checker `audit_check.py`.** Stdlib only, Fractions throughout, explicit raises. It
  does not import `check.py`, and its kernels are deliberately different:
  - interior disjointness is decided by exact convex clipping (intersection area), not by the
    separating-axis rule under audit;
  - angle bounds come from `w(t)^2 = 1 + sin 2t`, with a 7th-order alternating lower bound for
    sine and dyadic bisection;
  - shortest paths are computed by exact Dijkstra.
  - Replay: `python teams/team-b/runs/20260924-06/orient-path-audit/audit_check.py`. The run
    takes about 1 s and ends with `ORIENT-PATH AUDIT CHECKS PASS`. Output is written to
    `audit_check_output.json`.
- **Separate replay of the master `check.py`.** I ran it in the scratchpad; this is not
  independent. Its `CHECKS.json` equals the committed file after CRLF normalisation. The master
  `check.py` uses `write_text` without `newline='\n'`, so on Windows the raw bytes differ.
  Infrastructure note only.

## Verdicts

**1. SAT inequality `r >= (1+w(delta))/2`, `w = cos + sin`, `delta = d_T` in `[0, pi/4]` — SOUND.**
- *Why the step holds.* Interiors meet iff `q-p` lies in `int(A (+) B)`. Every edge normal of a
  planar Minkowski sum is an edge normal of one of the summands. Outside the open sum, some facet
  normal `n` satisfies `n.(q-p) >= h_A(n) + h_B(n) = 1/2 + (|cos|+|sin|)(alpha-beta)/2`.
  `|cos x|+|sin x|` has period `pi/2` and is even, so it equals `w(d_T)`.
- *Direction.* The inequality gives `w(delta) <= 2r-1`. `w` is strictly increasing on the closed
  interval `[0, pi/4]`: `w' > 0` except at `pi/4`. Hence `delta <= B(2r-1)`. An independent form of
  the same bound: `w^2 = 1 + sin 2t`, so `B(z) = (1/2) arcsin(z^2-1)`, which equals the tex's
  `pi/4 - arccos(z/sqrt2)`.
- *Tightness.* The bound is attained for every `delta`, with vertex-to-edge contact.
  - Checked exactly for 8 rational rotations, including `delta = 0`, `cos delta = 4/5` and
    `tau = 41/100` (near `pi/4`).
  - Moving the square inward by `1e-9` produces overlap.
- *Stress test.* 1500 random or face-contact exact trials; 898 of them are disjoint. There are 0
  violations, and the minimum slack is exactly 0.
- *Editorial.* "strictly before the right endpoint" should read "strictly increasing on
  `[0, pi/4]`". This does not affect the proof.

**2. Quarter-turn metric — SOUND.**
- The distance is well defined modulo `pi/2` (shifting by `pi/2` re-indexes `k`), and the minimum
  is attained.
- The triangle inequality holds: add the realising `k`s.
- Exact test: 3000 random triples in units of `pi`, checking the range, symmetry, periodicity, a
  brute-force minimum and the triangle inequality.

**3. Walls — SOUND.**
- Both axis projections have length `w(t)`, so containment is equivalent to `w(t) <= 2h`, with
  `h = min(x, y, L-x, L-y)`. Equality means a vertex (or, when `t = 0`, an edge) lies on the wall.
- The added vertex has orientation 0, so `d_T(alpha_i, 0) = t_i`.
- Exact check: containment by vertices is equivalent to `w <= 2h` in 1500 trials, including 500
  with a vertex on the wall.

**4. Theorem path — SOUND.**
- Every edge carries an upper bound on `d_T`. A path sum bounds `t_i` through the triangle
  inequality, and the minimum over paths, the cap at `pi/4` and monotonicity give `w_i <= w(D_i)`.
- Enlarging edges or omitting edges keeps these as upper bounds. Wall edges may be omitted too:
  the cap then applies.
- Nothing is used as a lower bound.
- `check.py` directions are also correct: `sqrt_up` rounds up, `+3rho` and `+rho` enlarge, `wlow`
  is a lower bound, `t <= 0.785 < pi/4`, and any value is itself a path sum.

**5. Uniform centre boxes — SOUND.**
- The quantities are sups over the closed rectangles. Since `L <= V`,
  `min(x, y, L-x, L-y) <= min(x, y, V-x, V-y)`, and `B` is nondecreasing.
- Infeasibility requires the strict inequalities `H < 1/2` or `R < 1`. Distance exactly 1 means
  contact, which is allowed.
- The sup of a closed box is attained; open or half-open cells would only make the bound looser.
- *Editorial.* Write `H_i >= sup_{p in P_i} min(p_x, p_y, V-p_x, V-p_y)` explicitly, parallel to
  the wording for `R_ij`, and state that the frame is `[0,L]^2` with its fixed lower-left corner.

**6. Mixed rank theorem — SOUND.**
- The inner axis square of side `1/w` touches the unit square: its support is exactly `1/2`.
- The greedy colouring of open intervals uses at most `omega` colours. A clique gives disjoint
  open vertical intervals. The pigeonhole count `N > (k-1)^2` gives a colour class of size `k`.
- Chain gaps are `(b+b')/2`, and the wall insets are `w/2`. With `w + 1/w >= 2`, the middle `k-2`
  reciprocals are bounded below by the `k-2` globally smallest reciprocals. These belong to the
  largest widths, which are the ones sorted.
- Ties are harmless.
- The sorted-bound lemma holds: `w_i <= W_i` for all `i` implies `w_(j) <= W_(j)`.
- *Executed on both E1V versions.*
  - `omega_x = 4` gives a colour class of 5, so the chain value is 4.4793.
  - `omega_y = 5` gives a clique, so the chain runs in x, with value 4.1893.
  - Both are `<= V` and `>= 2 + sum_{j<=3} 1/w_(j) = 4.1301`.
- *Sharpness.* The 16-square grid at `L = 4` violates the `k = 5` bound, which gives 5. So
  `N > (k-1)^2` cannot be dropped.
- *Equality case.* 17 axis squares at `L = 5` give exactly 5, with contacts.
- *Overlap.* For N = 17 and k = 5 this is exactly the accepted FC1-RANK, including its
  sorted-bounds clause. Only the general-`k` form is new. `k = 4` already applies for `N >= 10`;
  the tex says N = 11, which is true but not sharp.

**7. Two-obstacle lens — SOUND.**
- The triangle inequality forces `max(d_T) >= Delta/2`. Then the edge lemma gives `R(Delta)`,
  using monotonicity on `Delta/2 <= pi/8`.
- *Q4 `orientation_lens` control.*
  - The relative rotation of the obstacles is `(-3/5, -4/5)`. Its quarter-turn representative is
    `(4/5, -3/5)`, so `cos Delta = 4/5`, and `4/5 > 1/sqrt2`.
  - Half angles: `cos^2 = 9/10` and `sin^2 = 1/10`, so `R = (1 + 4/sqrt10)/2`, about 1.13246.
  - `R > 9/8` is equivalent to `256 > 250`.
  - Both obstacle centres are at exactly `1001/1000` from `(2,2)`.
  - The exact sup of the distance over the box, taken at the corners, is 1.05219 and 1.07105.
    Both are `< 1076/1000 < 9/8 < R`, so the whole box is forbidden at every angle.
  - The obstacles are contained and disjoint.
  - *Scope.* The radius-1/2 disk fits at the box centre with a strict gap (distance 0.501). It
    does not fit throughout the box: at `(41/20, 2)` the squared distance is `0.2034 < 1/4`. The
    REPORT's wording ("its centre admits") is accurate; do not read it as a disk-feasible box.

**8. Rational 17-centre control — SOUND.**
- *Recomputed exactly.*
  - The minimum wall distance over the boxes is `1251/2500 > 1/2`.
  - Exact pairwise box minima exceed 1.
  - The row-class minima equal `h^2`, `h^2/4 + 49/64` and `>= 49/16`, as the tex states.
  - Every hand inequality of the tex holds, and the tex's sup-distance bounds are true sups.
  - The tree bound gives `t < 33/1000` for every square, and then `5066/1033 > V`.
- *Own screen.* It certifies every tilt `<= 0.02190` and gives `L_lower = 4.94036 > V`. For
  comparison, the tex gets 4.90416 and `check.py` gets 4.93257.
- *Display only.* The screen still excludes at `rho = 1e-3` (4.9016) but not at `1e-2` (4.577).
- *Legal E1V is retained*, in both rationalisations. I verified admissibility exactly by clipping
  all 136 pairs.
  - The screen does not exclude it: `L_lower = 2 + 3/sqrt2` to display precision, about 4.1213.
  - Every true width is `<= W_i`.
  - All 136 SAT-inequality instances and all 17 wall instances hold at the actual packing. The
    minimum pair slack is `1.2e-4`, for the two axis squares `(2,6)` at the left wall.
- *Alternative consumers.* The same bounds also violate the accepted CM9, H16-R3 and H16W105. The
  rank theorem is not needed for this control.
- *Editorial.* State "for `L <= V`" in the control, or better "for `L <= 5066/1033`". The argument
  uses only the left wall and the rank chain.

**Claims check.** Neither the tex, the REPORT nor claims.json claims a global centre cover, residual
gain, scalar bound or cost estimate. The last paragraph of the tex says this explicitly.

**Overall.** SOUND. There is no mathematical repair, only three editorial clarifications. I found no
counterexample.

## Result review (control/RESULT_REVIEW.md)

- **Validity stage.** Independently audited candidate. Master admission remains.
- **Contribution.** proof_ingredient: Fortschritt in Aufgabe O4–O6, a reusable necessary mechanism.
  It is not a partial theorem on any residual class.
- **Exact new information.**
  - Upper bounds on every orientation, proved from centre boxes alone with all orientations free.
  - The general-`k` chain.
  - An all-angle lens.
  - One tiny disk-feasible 34-dimensional box excluded.
- **Overlap.** The rank step equals FC1-RANK for 17 squares. The final contradiction in the
  control is equally given by CM9 or H16W105.
- **Bounds and domains.** Unchanged: `461300/99853 < s17 <= U`.
- **Gap.**
  - No residual domain is covered.
  - Path bounds only bite for squares linked to a wall by near-unit distances. In E1-type
    configurations the 7 core squares stay capped near `pi/4`: 15 of the 17 get certified bounds,
    the largest about 0.7829.
- **Decision.** Admit as a necessary lemma after master reading. Run no scan. At most one named
  consumer pilot (below), and only on master approval.

## Named-consumer relevance decision (PROPOSAL only, not run)

**Choice: the H16W(107/100) wall-failure cells.** The documented obstructions to extending H16W
beyond 21/20 are at the wall. H16W is a pure free-disk model, and the wall lemma supplies exactly
the information that disks lack.

Rejected alternatives:
- The cons-frame census is a construction search that excludes nothing, so it has no coverage input.
- E1-neighbourhood boxes contain E1V at `L <= V`, and their core squares keep the `pi/4` cap. The
  only possible gain there is a hypothesis reduction for SAC17, which is already excluded.

**Target.** `H16W*(W)` with `W = 107/100`: at `L <= V`, the following cannot coexist interior-disjoint
in `[0,L]^2`:
- fifteen unit squares of width `<= W`;
- one square `Z` of width `> 5479/5000`;
- an open radius-1/2 disk centred at `p` with `min(p_x, p_y, L-p_x, L-p_y) > 5479/10000`.

**Why it implies M3(107/100).** Take a packing with at most two widths `> W`. Since
`W < 5479/5000`, H16-R3 (accepted) leaves exactly two such squares, A and B, both of width
`> 5479/5000`.
- Set `Z = B` and let `D` be the inscribed disk of A.
- The wall lemma gives `h(p_A) >= w_A/2 > 5479/10000`.
- So H16W* implies M3(107/100): every packing at `L <= V` has at least three widths `> 107/100`,
  that is, a third tilt `> 4.166°`.

**Actual prior coverage.**
- H16W105 (accepted) covers the whole parameter space at 21/20.
- Team B's 1150 s probes at 107/100 covered 3.9% of the volume, at both `N_S = 16` and 32, and
  then timed out. The minimum-width failures are at `p ~ (0.5, 1.27–1.30)` with Z at -45°.
- No survivor is known. The mechanism is vacuous for `W >= w_T ~ 1.0958768`.
- The union of H16W105, H16-R3, CM9 and F15 does not imply M3(107/100).

**New inequalities.**
- (OW) `p_x > 5479/10000`. On the root domain `p_x <= p_y <= L/2`, so `p_x` is the wall distance.
- (ZW) The tilt of Z is `> t(5479/5000)`, about 5.79°, which restricts the `h`-range.
- Recorded but not used in the pilot: the edge lemma gives clearance
  `|p - c_j| >= (1 + w(0.02837))/2 ~ 1.0140` from every narrow centre.

**Pinned inputs.** `teams/team-b/runs/20260923-01/h16w/cert/probe_1070.json.gz` (cfe8ee49, sha256
909155b4…19ef), `probe_1070_ns32.json.gz` (cfe8ee49, 0de8e84b…6b9) and `H16W_limits.tex` (c49fc633).
The first recorded fail cell is `p_x in [1/2, 0.5004487]`.

**Controls.**
- Positive:
  - (P1) Both E1V files: every square of width `> 5479/5000` must satisfy (OW). The filter run on
    E1V's actual (disk, Z) choices must reject nothing.
  - (P2) One exact rational H16W* configuration at `L = 26/5`, outside `L <= V`, verified by exact
    clipping, must pass.
- Negative:
  - (N1) The first recorded fail cell must be closed by (OW).
  - (N2) A synthetic cell whose `p_x` range straddles `5479/10000` must NOT be closed.

**Work limit.** One process makes one read-only pass over the `fails` arrays of the two files,
using exact Fraction comparisons, with a 5-minute cap. There is no subdivision, generator run or
new cover.

**Stop gate.**
- If any positive control is rejected, the rule has a bug: stop.
- If fewer than 100% of the recorded failures close, record the unclosed `p/c/h` ranges and stop.
- If all of them close, propose one resumed 1150 s subtree run at 107/100 with (OW) and (ZW), for
  the master to decide. There is no automatic escalation to 43/40 or 5479/5000.

**Success.** An exact closed/unclosed census of the recorded failures, which is a precise mechanism
result. Even full closure is only pilot evidence, not a certificate.

**Reopening.** If interior (non-wall) failure cells remain, a new rule is needed, for example the
1.014 narrow clearance built into the grid lemmas.
