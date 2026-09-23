# Brief — cm9-audit-analytic (queue A-20260923-004; non-author ANALYTIC audit)

Object (immutable): master commit `04b96a7`,
`research/master/chain-chord-mass-20260922/NINE_DEGREE_THEOREM.tex`, with
`AUDIT_PROMPT.md` (your itemised brief, binding), `REPORT.md`, `MANIFEST.json`,
`certificate.json`, `certify.py`, `replay.py`, `replay.json`. Read them with
`git show 04b96a7:<path>` and record the sha256 of the .tex file. Claim: at
L <= 11689/2500 some square has width > 2289/2000, so some unsigned tilt
exceeds 9 deg, with no restriction on the number of tilted squares. It uses
neither RP4 nor MP6/MP7, and you must not use them either.

First derive the decisive geometry yourself from PROBLEM.tex. Only then read
the producer text line by line. Give a verdict for each of the seven
AUDIT_PROMPT items and for the final theorem: SOUND / REPAIRABLE (with a
complete corrected proof text) / FAILED (with an exact counterexample). In
particular:
- the five-chain extraction with open intervals, and endpoints that need not
  be axis-parallel; the SAME three interior squares and their width bound
  `>= 1/(V-2-2/W)`;
- the four-line mass lemma for EVERY square of width <= W: tilt 0, both signs,
  support lines, unit-chord windows, windows missing every probe, both wall
  bounds, and the sum of two neighbouring sloping chords with a possible zero
  contribution;
- probes that depend on the actual centres: ordering, endpoint bounds and
  maximum gaps, holding simultaneously for every admissible chain, with no
  external lattice or unproved generic phase;
- the pinned lower profile, only on [w0, W]: concavity, the factored endpoint
  inequality, the offset range [b/2, D], the chord-threshold equality, and
  h in (0,1). The axis counterexample in `replay.json` refutes extending it
  to unpinned squares, so check that the proof never does;
- the six-offset cancellation (V - 2q), the same three identities throughout,
  no double count within a line, and legitimate multiple counts across lines;
- w(9 deg)^2 = (3 + sqrt5)/4 without decimals, and the squaring direction;
- scope: the whole 17-dimensional cube of tilts up to 9 deg; NOT a side-length
  lower bound.
Write your own Fraction checks for every constant you use. No TeX engine
exists: check the LaTeX structurally and say so. Deliverables: report,
per-lemma verdict table, checkers, and any corrected proof text.
