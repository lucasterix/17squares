# REPORT — TEAM-B-R01-DTLOFF

Provenance: transcribed verbatim by the Team B spawner from the worker's final
reply (report `.md` writes blocked for subagents). Spawner replay: all eight
commands below reproduce the stated verdicts. Proof `OFFSET.tex` (8 pages,
compiles).

- Family: B-DTLC reopened. Sign-aware two-line rules (offset — lines not
  crossing at the point — and concurrent) plus three-line rules. Worker
  `dtl-offset` (launched mid-run, interrupted by the usage limit, resumed from
  `checkpoint.json`). Inputs at commit 3979743, unchanged at 1bd5e87.
- Status: candidate. Internal adversary `dtl-offset-adv`: witnesses and theorems
  SOUND; scope OVERSTATED — the blocking holds only for container-FREE rules;
  container-aware two-line rules defeat all four witnesses (exact counterexample
  `../dtl-offset-adv/adv_wall_rule.py`). Corrected scope in `claim.json`
  (`scope_as_repaired`). Removes no configurations; changes no bound.
- Conventions: interior chords (vanish on supporting lines, STATUS correction
  9); hypotheses of the form chord >= h; certified points are interior points;
  boundary contact allowed.

## Statements

1. Two-line rules (proved; Lemma 2, Theorems 3 and 6, Proposition 7, Corollary
   8, Remark 4). For Q' = c' + R_theta Q with C = |cos theta|, S = |sin theta|:
   - one vertical plus one horizontal probe line (any positions and
     thresholds, offset or concurrent) certify exactly int Z, where
     Z = Q' ∩ (c' + [-rho, rho]^2), rho = (C+S)/2 - |C-S| C S;
   - one line of each diagonal family certifies exactly int D,
     D = Q' ∩ {|u+v| <= r_d, |u-v| <= r_d}, r_d = Cm - Sm (Cm^2 - Sm^2),
     Cm = max(C,S), Sm = min(C,S);
   - for 0 < fold < pi/4 an axis+diagonal pair or a parallel pair certifies
     nothing;
   - strict thresholds (chord > h) add nothing;
   - Z misses four tips of area p^2 sin 2a each, p = (cos a - sin a)/2.
2. Three concurrent lines certify everything (proved, Theorem 10; all tilts).
   In the frame theta = a, a point m is certified by the concurrent rule on the
   x, y and sigma = x+y lines if |m_x| >= |m_y|, otherwise on x, y and
   delta = x-y. Windows: X = max(|m_x|, (c-s)/2), Y likewise, S or
   D = max(|m_x ± m_y|, s). Proof: weak duality gives f1 <= (c-s)X + sS and
   f2 <= sX + cY; a case split shows both stay below 1/2. Improves COUPLED's
   Theorem 12 from four lines to three; supersedes Theorem 12 of OFFSET.tex
   (offset rules, needs tan a > 1/2). Consequence: point-uniqueness over
   three-line rules is exactly the packing condition.
3. R_off is feasible below U (exact, Theorem 16a/b). R_off = containment +
   interior-chord sum <= section on every line with normal (1,0), (0,1),
   (1,1), (1,-1) + pieces O, Z, D of different squares pairwise
   interior-disjoint.
   - L = 93417/20000 = 4.67085 for tilt vector theta#: tilt 0 on ten squares,
     2 atan(38167/81487) on six, 2 atan(31041/93794) on one; theta# is within
     1.916e-10 rad of E1's signed tilts (exact bound stored in the file).
   - L = 186837/40000 = 4.670925 for theta* from dtl-coupled.
   - Neither witness is a packing: squares (3,6), (5,16), (7,8) overlap, and
     every one of the 128 sign choices has an overlapping pair.
   - Neither satisfies anchoring R4' (slack ~ -0.0627 on vertical lines
     x -> 50001/50000: the tip of square 3 sits inside axis square 6).
4. R_off with anchoring is also feasible below U (exact, Theorem 16c). R4': on
   every line of the four directions, the chords of squares whose pieces meet
   the line can be laid out disjointly inside the section, each covering its
   piece chords. Witness at L = 46731/10000 = 4.6731 < U for theta#; placement
   slack 1/50000; not a packing for any sign choice. An earlier weaker anchored
   witness at 4.675163 is superseded but kept.

## Proof and construction

`OFFSET.tex`. Key step of Theorem 3: the Minkowski identity
closure(T) + [-p, p]^2 = Z, T = {t : |<t, n_k>| < sin^2 a}; the edge identity
reduces to s(s^2 + c^2 - 1) = 0. Witnesses: float discovery (`discovery/`,
labelled discovery only), rounded by `make_witness.py`/`make_witness2.py`,
certified only by `check_roff.py` in exact rational arithmetic.

## Reproduction and controls (run in this directory; never -O)

    python check_roff.py witness_roff_tight_L467085.json --anchor --signs   # R1-R5 True, R4' False; VERDICT: R_off WITNESS VALID (not a packing)
    python check_roff.py witness_roff_L4671.json --anchor                   # same; R4' slack -29745797603/474695200000
    python check_roff.py witness_roffA_L46731.json --anchor --signs         # R4' True (slack 1/50000); WITNESS VALID
    python check_roff.py ../lp-branch/e1_rational_at_V.json --expect-packing --anchor  # CONTROL: PACKING SATISFIES R_off; R4' True
    python check_roff.py ../struct-extremal/e1v_certificate.json --expect-packing      # CONTROL: PACKING SATISFIES R_off
    python check_roff.py ../dtl-coupled/witness_E1class_L465.json           # NOT AN R_off CONFIGURATION
    python rules_check.py                                                   # RULES: ALL CHECKS PASSED
    python conc3_check.py --grid 8                                          # CONC3: ALL CELLS VERIFIED

`check_roff.py`: containment by vertex test; R2 and R4' over every real line
offset via exact one-sided limits at all breakpoints (constraints affine on
each interval); piece disjointness by exact separating axis; overlaps shown by
an exact point strictly inside both squares. `rules_check.py`: symbolic
identities in t = tan(a/2); exact rule constructions at the E1-class tilts in
all signs and representations; independent probe-line chord simulation;
negative control (a box that is not a valid rule is rejected).
`conc3_check.py`: 48 cells per tilt, exact at 4 tilts and 26 grid folds, plus
an exact tiling-area check; negative control (a single triple fails). E1
controls: the exact packings at V satisfy R_off (the first also R4'); the
R_perp witness from dtl-coupled violates R5, as it should.

## Adversarial checks (attack first)

1. That Theorem 3 is exact (certified set not larger than Z); rests on Lemma 2
   and COUPLED's window lemma (W) (audited SOUND).
2. The proof of Theorem 10.
3. The reduction of R2 and R4' over all real line offsets to one-sided limits
   at breakpoints.

## Coverage and remaining gap

- Nothing is excluded. The witnesses block every certificate built only from
  per-line chord capacities in the four directions plus point-uniqueness for
  two-line (sign-aware) or sign-blind rules, on any tilt domain containing
  theta#: no bound L_* >= 4.67085 without anchoring, >= 4.6731 with anchoring.
- Structural conclusion: only one level sits between R_perp and the packing
  problem. Any B-DTLC certificate reaching U near E1 must use three-line rules
  on a finite probe system, which is exact point incidence (weighted points
  plus integer line capacities).
- Task 3 (domain certificate) not attempted: its trigger (R_off infeasible near
  E1) is false, and with three-line rules the relaxation is the packing problem.
- Best values found (float; lower ends unknown): R_off ~ 4.6708 (exact witness
  4.67085); R_off + R4' ~ 4.673 (exact 4.6731); R_perp (dtl-coupled) ~ 4.647.
  Starts from the R_perp optimum only became R_off-feasible at >= 4.678;
  big-jitter starts reached 4.673 at best.
- Not covered: probe directions outside the four; pairwise SAT; area and void
  arguments.

Coverage-ledger row: TEAM-B-R01-DTLOFF | candidate (obstruction + structure) |
nothing | unchanged; blocks point-uniqueness certificates from two-line
sign-aware (offset or concurrent) or sign-blind rules plus 4-direction chord
budgets on tilt domains containing theta# (<= 2e-10 rad from E1) at
L >= 4.67085 (>= 4.6731 with anchoring); three concurrent lines certify every
interior point for every tilt | `dtl-offset/OFFSET.tex`, `check_roff.py`,
`rules_check.py`, `conc3_check.py`, `witness_*.json`.
