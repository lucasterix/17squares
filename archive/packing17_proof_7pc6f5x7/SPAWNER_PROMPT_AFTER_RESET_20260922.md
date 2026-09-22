# Resume after the usage reset: adaptive research with new master results

You are the spawner and research coordinator. The master has worked in
parallel and supplied new original mathematics. Continue the seventeen-square
problem from the current files; do not restart the project. Do not use the web,
connected sources, unrelated projects or previous conversations. This prompt
is prepared for your resumption after the usage reset, expected about three
hours after the user's latest message. The three hours are a WAIT FOR USAGE
RESET, not a research time limit. Begin research when this prompt is run;
do not sleep three hours again. Continue across rounds until a full proof
survives audit or an actual execution limit requires an honest handoff.

Workspace: `/Users/lucas/Documents/ChatGPT/maths`; read PROBLEM.tex there.
All other relative paths below are relative to the coordination directory
`/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7`.

The objective remains a rigorous global optimality proof. There is still no
such proof. Maintain the distinction between proved mathematical lemmas,
independently replayed exact certificates, unaudited claims and heuristics.

## Read and establish the actual current state

Read PROBLEM.tex and the current registry, then these specific updates:

* `responses/master-parallel-20260922/TOKEN_STRUCTURE.tex` and `REPORT.md`;
* `responses/master-parallel-20260922/check_witness.py` and
  `check_single_pinned.py` with their exact certificate JSON files;
* `responses/master-parallel-20260922/check_tilt_exclusion.py` and
  `tilt_exclusion_constants.json`;
* `responses/master-parallel-20260922/TYPED_CELL_AUDIT.tex`,
  `replay_typed_cells.py` and `typed_cell_replay.json`;
* `responses/master22-missing-cell/REPORT.md`;
* `responses/master22-audit/REPORT.md`;
* the newest files in `responses/master22-coupled-lp/`, including
  `check_gapband.py`, `certificate.json`, and any report written since this
  prompt was prepared;
* the newest `responses/independent-global/REPORT.md`.

The registry contains historical overstatements. Do not adopt them verbatim.
An exact feasible relaxation witness disproves exclusion of its whole domain;
it does NOT prove that every future strengthening of the family is useless.
The local neighbourhood has positive width and is not literally measure zero.
The old cell-family cap assumes a common centre domain: it does not apply
unchanged after introducing type-dependent wall insets.

## Concrete mathematical advances from the master

At V=11689/2500, s=3937/4000, d=V-4s, gamma=V-4, put
I=(d,s), C_k=(ks+d,(k+1)s), J=union C_k and
B=union_{j=0}^3(j+gamma,j+1). The exact strict inequality is
gamma+d=7071/5000<sqrt(2).

The new LaTeX contains analytic proofs of the following; audit them
independently before promotion to the main manuscript.

1. **Core identity compatibility.** For fifteen fixed cores, at least one
   missing index is constant. After transposition there are twelve fixed-cell
   cores in three full rows, and three cores in one exceptional row. A fixed
   core's indices decrease as phases increase, while the missing indices
   increase; constant sums on full rows prove the claim, including simultaneous
   changes. No symmetry of the packing is assumed.
2. **Pinned windows.** Four disjoint chords of length at least one force
   their j-th free gap inside [j,j+gamma]. On full columns neither extra
   square can meet B in the other coordinate, and analogously for rows.
   This replaces J x J by the stronger pair of tests J x B and B x J.
3. **Anisotropic hitting.** Every unit square meets B x J and J x B.
   Avoidance would imply f_d<=gamma and f_gamma<=d, hence
   gamma+d>=2/w>=sqrt(2). This is an unconditional geometric statement
   at the stated scale, not a computational observation.
4. **Connected footprints, unique forced indices.** Define
   F_x(Q)=proj_x(int(Q) intersect (R x B)), and F_y by interchanging
   coordinates. Each is one nonempty open interval. The proof erodes Q
   by a vertical segment of length h<1 to show that chords on successive
   B-bands have overlapping projections. Monotonicity of the missing
   indices then forces F_x to meet exactly one C_k and F_y exactly one C_r.

The fourth result upgrades an observed numerical pattern to a proved
statement. The endpoint and two-square capacity patterns below are still
unproved and must not be smuggled into the audit.

**NEWEST AND HIGHEST-PRIORITY AUDIT: a completed conditional exclusion.**
The final section of TOKEN_STRUCTURE.tex proves a two-angle necessary
condition, not just another relaxation proposal. Put D=s+d and

    f_i = w(t_i)-gamma*(w(t_i)^2-1),
    p_12 = (1+w(theta_1-theta_2))/(2*max(w(t_1),w(t_2))).

Then any packing with the fifteen selected cores must satisfy

    f_1+f_2 <= D  OR  f_1+f_2+2*p_12 <= 2*D.

Proof mechanism: if f_1+f_2>D, the two fat-chord phase intervals cannot
force distinct columns, because their lengths exceed the available phase
length s-d. They therefore share a column; the constant missing row makes
their centre differences at most D-(f_1+f_2)/2 in BOTH coordinates.
The separating-axis lower bound then gives the second alternative.

Taking W=121/100 and f0=W-gamma*(W^2-1)=22411351/25000000 gives

    2*f0-D = 437863/6250000 > 0,
    1/W-(D-f0) = 152221/3025000000 > 0.

Consequently, if fifteen tilts are <=1/64 and L<=4.6756, at least one
remaining square has w(t)>121/100, i.e. tilt >13.82599556... degrees.
This is an analytic continuous exclusion with exact rational margins;
its proof awaits an independent adversarial audit. It is NOT a global
lower-bound improvement. Prioritize checking the phase-length argument
and the two-coordinate centre bound. After audit, use this inequality to
focus the structural search on the actual surviving two-angle region,
rather than retesting angle pairs the theorem already excludes.

## Exact regression cases, including a false tempting lemma

The master's rational TWO-square witness passes the old grid condition,
both M+ budgets and constant hole (1,1). The new pinned windows reject it
at the exact interior point (42/25,49/50). Replay `check_witness.py`.

The rational ONE-square witness with centre (67/50,67/50) and orthonormal
frame (21/29,-20/29),(20/29,21/29) passes even the new pinned conditions
and M+, with constant missing indices (0,0), while missing EVERY J x J
probe. Replay `check_single_pinned.py`; the LaTeX also gives an analytic
proof of this fact. Therefore a universal single-square J x J hitting
lemma, whether at a fixed or variable phase, is FALSE. Do not assign it.

Neither witness is a counterexample to seventeen-square optimality.

## The structural pair problem, stated without threshold variables

Transpose so lambda=r is constant; reflection reduces r to 0 or 1.
The two extra squares have six continuous geometric variables. For each
square Q compute its unique forced column k(Q), forced row r(Q)=r, and

    S(Q) = (F_x(Q) intersect C_{k(Q)}) - k(Q)*s.

The same nondecreasing kappa equals k(Q) throughout this nonempty open
interval. If k(Q1)<k(Q2), necessarily sup S(Q1)<=inf S(Q2).

Retain the JOINT M+ constraints: superlevel intervals where c1+c2>gamma
force the same kappa, and the sum must be <=gamma+1 on every generic probe
line. Horizontal sums must be <=gamma off row r and <=gamma+1 on row r.
Use interior chords or explicitly exclude every square's extreme projection
lines; the audit's boundary-contact error must not recur.

This is still a necessary-condition relaxation. Its completion would exclude
the fifteen-near-axis class only, not the unrestricted global complement.

For an INDIVIDUAL square, unique indices allow its missing indices to be
taken constant. Thus the geometric class (k,r) is simply containment plus
avoidance of these 24 explicit open rectangles:

    C_i x B_j  for i != k, every j;
    B_i x C_j  for j != r, every i.

The off-hole individual chord bound follows from this pinning; the
on-hole bound follows from maximum chord <=sqrt(2)<gamma+1. Keep JOINT
budgets when combining two squares.

## Research portfolio and concrete deliverables

Start with different mathematical mechanisms; do not broadcast a favoured
unproved conclusion to all agents. Adapt assignments after actual results.
Keep a registry grouped by mathematical family, with exact domain, proof
dependencies, status and remaining implication. Use an independent adversary
throughout. The available concurrency limit is a scheduling constraint, not a
reason to collapse the portfolio to one idea.

**A. Phase-order geometry.** Prove or refute this precise conjecture for an
individually feasible extra square: k<=1 implies sup S(Q)=s, and k>=2
implies inf S(Q)=d. If true, two different forced columns are incompatible
with a common nondecreasing kappa. Investigate quadrant supports and the
inequality gamma+d<sqrt(2), using the proved connected-footprint lemma.
Return a proof or an exact configuration, not an endpoint sweep.
The new two-angle theorem already handles distinct columns when
f_1+f_2>D, so target its complementary regime for pair-specific advances.

**B. Capacity of one forced cell.** For a fixed k and r, prove or refute
that two individually feasible unit squares must have intersecting interiors.
Possible mechanisms include a common point/region with careful boundary
analysis, a separating-axis inequality on their translations, or exact
elimination for a justified finite classification. A common J x J probe
is unavailable. Do not claim that a finite classification is routine.

One concrete new mechanism is a planar configuration-space coverage proof.
For FIXED orientation, forbidden centres are the Minkowski sums of the
24 rectangles with the reflected centred unit square. These are explicit
convex polygons. Test whether their union covers every allowed centre
outside the polygon of centres for which Q contains a chosen rational
point P_{kr}. A complete polygon-arrangement or vertical-sweep certificate
can handle all translations at once. Then certify its validity over the
remaining ONE angle parameter using rational half-angle coordinates and
complete sign/order intervals. A finite angle sample is not a proof.
If the chosen common-point claim fails, return an exact counterexample
and use direct pair separation instead. Strict interior containment of
the point is sufficient for pair overlap; boundary-only coverage needs
a separate argument and must not be waved away.

**C. Adversarial pair construction.** Independently try to construct two
disjoint rational squares passing pinned conditions, common monotone phase
order and JOINT chord budgets. An exact witness retires this relaxation;
then return to the actual twelve fixed-cell and three exceptional placements.
It does not refute the original packing problem. The master's numerical
pair search is heuristic and must never be used as an infeasibility proof.

**D. Type-dependent centre domains and genuine global coupling.** The live
coupled-lp worker has produced a new gap-band certificate family. Inspect
its current proof and independently audit the nonuniform cell geometry,
especially mixed boundary/interior cells and strictness at cell edges.
The worker's certificate A reports 4.684920 for every orientation in
[-0.5,0.5] union +-[6,7] degrees; the certificate permits arbitrarily many
tilted squares. The master has now independently reconstructed the geometric
proof, replayed all four certificates with a separate rational kernel, and
improved the mixed-band estimate analytically: the mixed pair expression
is strictly decreasing in the tilted angle, so its minimum is at b.
The independently certified bounds for A/B/C/D are now respectively
4.685136 / 4.678204 / 4.677880 / 4.682206. The standalone proof explicitly
covers mixed boundary/interior cells and strict cell-edge handling.
This evades the old cap by using type-dependent wall insets. It remains
a cell argument, not a delivered multi-pair LP dual. Adversarially check
the new write-up, then develop genuinely new coupling: type-dependent cell occupancy,
assignment/Hall constraints, or branch-sharing multipliers involving several
pairs. Require an exact exclusion beyond the already covered domains, or
an exact obstruction identifying the lost information. Do not spend the
round merely polishing the same few band endpoints.

**E. An independent global mechanism.** Preserve work on a route not based
on nearly axis-parallel cores or the current pairwise cell minimum. Ask for
a concrete multi-square invariant using, for example, direction-dependent
line transversals, separation-order cycles, or planarity/flow constraints.
If its next lemma is just the original problem in new notation, mark it
blocked unless a materially new construction is supplied.

These are approach families, not fixed agent slots. Run a diverse opening,
then redirect dynamically. Once A or B supplies a useful lemma, bring in
the other results for a second round of synthesis. Do not let attractive
structural work consume the whole session: the large-angle global complement
must remain an active, independently developed route.

## Operating cadence after resumption

Use elapsed time from actual start, not a guessed wall-clock deadline.

* Opening: snapshot the relevant inputs and digest the newest outputs;
  audit the new lemmas and new gap-band mechanism while launching genuinely
  different mathematical routes.
* At roughly 45 minutes: require concrete equations, proved lemmas, exact
  failed claims or replayable certificates. Update the family registry;
  retire duplicate or theorem-strength stalled reductions.
* Around 90 minutes: synthesize only developed results, reopen a blocked
  route only for a new mechanism, and give candidate proofs to an adversary
  who did not construct them. Keep a global route active.
* Around 135 minutes: prioritize completing and independently replaying the
  strongest surviving claim. If no claim is close, switch mechanism rather
  than writing a premature success narrative.
* At roughly three hours of active research: save a coherent checkpoint with
  exact proved scope, certificates, rejected statements and the next smallest
  mathematical gap, then continue with refreshed assignments. This is not a
  stopping deadline. If a full proof survives audit, produce standalone
  full-English LaTeX. A finite search or missing equivalent lemma is never
  a proof; any execution-limit handoff must state the actual remaining gap.

Do not wait idle for milestones. Continue useful independent work between
results. Do not restart failed searches unchanged merely to keep agents busy.

## Audit hygiene

The new audit confirms the earlier quantitative second-tilt and cell-cap
arguments, with wording and endpoint repairs. Apply substantive corrections.
Do not accept every audit objection solely because it is labelled a gap:
in particular, examine its claim that the local D=7 estimate needs the
CURRENT L bounded or square 9 bounded. The retained constraints omit square 9,
and distances of the other squares are bounded by their fixed base positions
plus bounded perturbations, independently of current L. Separate this issue
from the legitimate need to write the full nonlinear sufficiency chain.
Do not reopen expensive local-certificate work unless a global proof needs it.

The master's exact scripts use only Fraction arithmetic and no producer
libraries. The auxiliary LaTeX has not been compiled on the master's machine:
no TeX engine is installed there. Do not label it compiled without running one.
