# Brief — xaudit-b-h16 (Team A cross-audit of TEAM-B-R02-H16-R3)

Object (immutable): Team B producer commit `370fcae2fe3293c676aca305052481c7cf7ddf37`,
audit record `15ace68` (both on `codex/team-b`). Files under
`teams/team-b/runs/20260923-01/h16/`: `H16.tex` (the proof), `REPORT.md`,
`r3_certificate.py`, `controls/random_control.py` and `claim.json`. Team B's
internal adversary is `teams/team-b/runs/20260923-01/h16-adv/` (AUDIT.md,
`adv_r3_thales.py`). Read them with `git show 370fcae:<path>` and
`git show 15ace68:<path>`. You authored none of this.

Claim. Theorem R3: for every L <= V = 11689/2500, sixteen closed unit squares
with disjoint interiors in [0,L]^2, each of width |cos t|+|sin t| <= 5479/5000
(tilt <= 5.7912 deg), leave no open disk of radius 1/2 in [0,L]^2 that is
disjoint from their interiors. Corollary M (unconditional): every admissible
packing with L <= V has at least two squares of width > 5479/5000.

Tasks, with a verdict each (SOUND / GAP with an exact repair / REFUTED with an
exact counterexample / UNVERIFIED):
1. Re-derive the mechanism from PROBLEM.tex: the chord-based 4x4 grid
   labelling, Lemmas A-D (each square contains exactly one point of every
   tight x loose grid, hence a plus-shaped octagon), and the combined-point
   Lemma E. Attack first, as Team B asks:
   - Lemma C's endpoint claims (right end >= A(w0), length >= l(w0) for every
     w <= w0);
   - Lemma D's connectedness step;
   - the rational enclosure of q - Z, and the monotonicity of s^2 and sc on
     each tilt interval;
   - the half-angle bound h0 = 8101/160159.
2. Corollary M from R3: a seventeenth square contains an open disk of radius
   1/2 (its inscribed disk) disjoint from the other interiors. Check the
   quantifiers (sixteen squares of width <= w0, with the seventeenth square
   arbitrary), boundary contact, and the container.
3. An exact covering certificate of your OWN for the 25 junctions (88 cells,
   32 tilt intervals), with your own enclosures (Fraction; proved
   directions). Do not import the producer's or adversary's code; you may
   read it and run copies for information, with disclosure.
4. Controls: E1 has seven squares near 37-40 deg, so it is consistent. Check
   that no exact packing known to Team A contradicts it: E1 at U, Team B's E1
   at V, the FCUB packing at 4+1/sqrt2 in
   `teams/team-a/runs/20260923-01/fifteen-core-sanity/`, and our C14
   relaxation witnesses (which are not packings). Try to construct a
   counterexample: sixteen near-axis squares at L <= V leaving a free unit
   disk.
5. Relation to Team A results: compare with M1+ (at most 15 squares with
   tilt <= 1.28 deg), BGA-COUNT and RD-EXT/CM9. Which is stronger where?
   Tabulate this for the coverage map.
