# Claim or experiment

- Claim ID / approach family: TEAM-B-R01-DTLC, family B-DTL coupled incidence.
- Producer and immutable base commit: Team B worker `dtl-coupled`, base `c91f22d`.
  The worker's write of this file was blocked by the harness; the spawner
  transcribed it from the worker's final reply and replayed all checkers.
  Proofs: `COUPLED.tex` (compiles).
- Status: candidate (exact OBSTRUCTION; removes nothing). Internal adversary
  `dtl-coupled-adv`: witnesses and theorems SOUND; scope repaired (see below).
- Dependencies: none (no RP3/RP4/MP6/MP7; DTL facts re-proved, consistent with
  the `dtl-audit` repairs).

## Proved (`COUPLED.tex`)

- Coupled counting lemma (Thm 6): probe lines in several directions plus
  crossing-point probes, one shared centre and signed tilt per square; the
  identity coupling is the per-square joint minimum of the score.
- Decoupling (Thm 8): any constraint system built from horizontal and vertical
  chord lengths with shared identities is feasible iff its one-direction part
  is. H + V budgets gain nothing without genuinely 2-D information.
- Octagon principle (Thms 9-10, Lemma 11): for two perpendicular probe lines,
  any sign-blind rule in the four directions 0/45/90/135 deg, or any oblique
  axis/diagonal pair, the point certified by chord thresholds lies in int O(Q),
  O(Q) = Q ∩ (Q mirrored through its centre), an octagon. Oblique pairs certify
  nothing for tilts strictly between 0 and 45 deg. O contains FC1's box;
  octagon disjointness already rules out FC1's 20-box witness.
- Thm 12: four concurrent directions with sign-aware thresholds certify every
  interior point of the square.
- Prop 15: one-direction DTL with the best probe set (lattice or not) equals the
  one-direction continuum depth relaxation (total unimodularity).

## Certified obstruction (exact rationals, two independently coded kernels)

Relaxation R_perp: containment; chord sum <= section on every line in the four
directions 0/45/90/135 deg; disjoint octagon cores; optionally (R4) chords
anchored at their certified points.

- Feasible at L = 93/20 = 4.65 < U for tilts theta* = (0 deg x10,
  2 atan(37/79) ~ 50.19 deg x6, 2 atan(43/130) ~ 36.61 deg x1), within 0.02 deg
  of E1's signed tilts (`witness_E1class_L465.json`).
- A second witness also satisfies (R4) at L = 233/50 = 4.66
  (`witness_E1class_anchored.json`).
- Neither witness is a packing: for each of the 128 sign choices of the tilted
  squares the checker exhibits an exact point inside two squares.

Scope as originally paraphrased (direction reversed and partly OVERSTATED — see
the internal audit `../dtl-coupled-adv/AUDIT.md` and `claim.json` field
`scope_as_repaired` for the corrected statement): every constraint of FC1, of
the complete RP3/RP4/MP6/MP7/M5 arguments as written, and of every DTL count in
the four directions is implied by R_perp, so none of them can prove a bound
L_* > 93/20 (> 233/50 with anchoring) on a domain containing theta*. NOT covered:
non-concurrent sign-aware two-line cell rules (exact counterexample
`../dtl-coupled-adv/offset_rule.py`), >= 3 concurrent sign-aware directions,
other directions, actual chord positions, pairwise SAT, void or weighted points.
In particular none can reach U or G in E1's class. Certificates using more than
per-line count/length capacities, per-point uniqueness and anchoring (e.g.
pairwise SAT) are outside the obstruction's scope.

## Reproduction (run in this directory; spawner replay: all PASS)

    python check_witness.py witness_E1class_L465.json --signs                 # VERDICT: WITNESS VALID (1 s)
    python check_witness.py witness_E1class_anchored.json --anchored --signs  # VERDICT: WITNESS VALID (4 s)
    python check_witness_alt.py witness_E1class_L465.json                     # ALT VERDICT: PASS
    python check_witness_alt.py witness_E1class_anchored.json --anchored      # ALT VERDICT: PASS
    python selftest_checkers.py witness_E1class_L465.json                     # SELFTEST: ALL NEGATIVE CONTROLS REJECTED
    python control_e1.py                                                      # CONTROL: E1 satisfies R_perp up to 1e-40
    python test_concurrent4.py 3000                                           # 0 failures (randomised exact sanity, not a proof)

Negative controls: E1 satisfies R_perp and R4 to 1e-58 (consistency, decimal
data); perturbed inputs rejected by both kernels; the first witness fails R4
with slack -0.1002 identically in both kernels. `explore/`: float discovery only.

## Adversarial checks

Attack first: (1) Thm 10 and Lemma 11, which determine what Prop 17(b) covers —
the key step is that chord profiles in the four directions do not depend on the
sign of the tilt; (2) the checker's continuum line-budget argument (affine
between breakpoints, semicontinuous at breakpoints); (3) whether a proposed
certificate uses more than per-line capacities, per-point uniqueness and
anchoring — if so it is outside the obstruction's scope.

## Coverage gained and exact remaining gap

Removes nothing. Blocks the certificate types listed above on any domain
containing theta*: no bound L_* > 93/20 (> 233/50 with anchoring). What is missing:
R_perp loses exactly the four corner triangles Q \ O of each tilted square.
Recovering them needs sign-aware probes with four concurrent directions
(Thm 12) or tilt-matched frames; three concurrent directions recover only
85-96% of the area (float sampling). Once corners are recovered the point layer
is exact point incidence, and the family reduces to weighted unavoidable points
(L1's family) plus integer line capacities floor(S/h).

Reopening criterion: a concrete sign-aware concurrent probe system with exact
typed minima over tilt boxes that beats capacity at V on a domain outside
FC1/FF1; or an exact fractional witness showing line floors add nothing to the
point-weight bound. Local search found no R_perp witness below ~4.645 nor
anchored below 4.66 (not a proof).
