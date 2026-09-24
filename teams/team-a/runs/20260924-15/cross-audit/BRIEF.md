# Brief: cross-audit (A-20260924-015 revision 2: the existing audit role at its next boundary)

You are NOT an author of any object below.

**Object 1: master candidate ATC-CROSS** (main b90787a:
`research/master/watchdog-review-20260924-05/CROSS_COMPARISON.md`, `check_cross_model.py`, `CROSS_MODEL_CHECKS.json`).
The claim: all 320 exact axis-bar versus full-square separations hold throughout SAC17's rho = 1e-8 pose domain. The
bars cover every core-intersecting line, so every ATC core-line constraint holds there, including exact lengths and one
consistent zero slope in both directions. Meanwhile the shared-angle argument excludes full-square feasibility.
Audit:
- the quantifiers: every line and every pose;
- the strict strip boundaries: core-intersecting lines only, open versus closed;
- the full geometry of the other squares, not just their cores;
- the fixed-normal perturbation bound over the whole rho-domain, using genuine unit frames;
- the scope of the inferred method limitation. The missing information lies in the omitted corner regions. No
  all-chord or TLS ceiling is claimed, and no global method domination.
Use your own exact code; you may read the master's checker but must not import it. Do NOT replace the finite exact
rectangle certificates by dense-line sampling.

**Object 2: the new lemmas of sac-decision** (`teams/team-a/runs/20260924-14/sac-decision/`, REPORT.txt and sd_*.py):
- BS (b-sign of frame normals), including consequence (b): obstacles with one tilt sign give no contradiction;
- VS (vertex sign) and VS-R (robust forcing, rho < 1/6, inner square P0);
- signed TS2;
- the identity between the moving-owned row and the signed chord endpoint;
- the exact examples E-A and the VS3-R fixture.
For each, re-derive from the definitions, check the quantifiers and boundary cases (theta = 0, walls, axis-parallel
neighbours, zero coordinates), and replay the examples with your own code.

For every item give a verdict SOUND / REPAIRABLE / FAILED / UNVERIFIED. For anything not SOUND, give an exact repair or
counterexample. Controls: exact E1V feasible, the rho = 1/8192 fixture excluded, and SAC17 passing the pair tests and
failing the shared angle. At most 2 processes. Bounds: 461300/99853 < s_17 <= U.
