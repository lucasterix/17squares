# B-M5 (m5-flow): conditional two-extra obstruction at m = 5 tilted squares

- Claim ID / approach family: B-M5 reflected probes, m >= 5 (conditional on RP4 lemmas)
- Producer and immutable base commit: Team B worker `m5-flow`, base `c91f22d`
- Status: candidate (conditional); see M5_THEOREM.tex, certify_m5.py, claim.json
- Exact domain and quantifiers: L <= V = 11689/2500, closed unit squares, disjoint
  interiors, boundary contact allowed, unsigned tilts in [0, pi/4]; rows F1-F13 = the
  master's (delta, beta, H, S) choices (F1: delta = 1/64 rad, beta = 8.28 deg).
- Exact statements (ALL CONDITIONAL on D1-D3 below):
  * M5 (human proof + exact certificate): all tilts <= beta and at most FIVE tilts > delta
    is impossible, rows F1-F13.
  * M6 (computer-assisted, exact branch-and-bound): same with at most SIX, rows F1-F13.
  * M7 (computer-assisted, exact branch-and-bound with gap probes): same with at most
    SEVEN, row F1 (all tilts <= 8.28 deg forces at least EIGHT tilts > 1/64 rad).
- Dependencies (conditional): D1 lem:chain, D2 lem:chord, D3 thm:four framework (RP4) of
  research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex @ c91f22d. Re-derived
  in M5_THEOREM.tex Sec. 1; not independently audited.

INTERIM STATE (being updated): M5 certified (13 rows); M6 certified (13 rows);
M7 certified for F1 (12 chunks); m = 8 discovery running.
