# FREE-SQUARE-Q4 fixed-obstacle prototype, version 2

This release preserves the independently audited solver.py and rational_poly.py
**byte for byte** from c73df17a. It applies only the independently checked R1
repair to controls.py: after a 60-second case timeout, record INCONCLUSIVE,
write the summary, and stop the suite instead of launching larger cases.
Original evidence is unchanged. No old completed control result was affected.
See PROVENANCE.json and ../watchdog-review-20260924-06/REPORT.md.

Contract:
- Rational positive L and moving side; fixed rational obstacle centres, positive
  sides, exact unit frames; optional rational closed centre box, including points
  and segments. Use rational **strings** for every geometric JSON value. Do not
  pass binary floating-point approximations as if they were exact input.
- Never run with Python -O. The audited code uses assertions for input and
  mathematical invariants; the repository already forbids optimization mode.
- `python3 -B solver.py input.json output.json` returns a feasible exact pose or
  a complete infeasibility result on completion. Impose the declared timeout
  externally; timeout or nonzero exit is not infeasibility.
- For an algebraic witness, use the supplied isolating interval together with
  the defining polynomial. That polynomial need not be irreducible, and a
  `q_algebraic` representation need not denote an irrational number. Centre
  coordinates are rational functions evaluated at the specified root.
- This is one-square extension among fixed obstacles, not a global packing
  decider, obstacle-domain cover, angle-projection exporter or practical runtime
  guarantee. A new consumer requires actual available pose domains and its own
  gate. No large negative sixteen-obstacle campaign is authorized by this release.

Run controls.py only in an isolated copy of the repository layout: it writes
its control inputs/results beside itself and reads the already pinned E1V
input in the sibling spatial-structure package. Preserve the original 60-second,
one-solver-at-a-time gate. A stopped suite's JSON is authoritative; exit zero
alone does not prove feasibility or infeasibility. Do not retry a capped case
without a new approved research gate; that remains an operator rule.

The solver's frozen `audit_status` string and source docstrings are historical
labels retained to preserve audited bytes. Current admission is recorded in
control/claims.json and the linked master report. The bit-complexity supplement
is a separate pending audit. No irreducible cubic/quartic positive packing
control is claimed; exact quartic kernel tests and the general algebraic proof
are distinct evidence.
