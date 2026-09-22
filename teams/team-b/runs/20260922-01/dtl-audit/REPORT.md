# Claim or experiment

- Claim ID / approach family: audit of DTL-DRAFT; new candidate TEAM-B-R01-DTLCOMMON (family B-DTL)
- Producer and immutable base commit: Team B worker `dtl-audit`, base `c91f22d`
  (audited object at the same commit). Spawner transcribed this report and
  `AUDIT.md` from the worker's final reply (the worker's own writes of these two
  files were blocked by the harness) and replayed the checkers.
- Status: DTL-DRAFT lemma SOUND-WITH-REPAIR (internal Team B audit);
  DTLCOMMON candidate, adversary pending.
- Exact domain and quantifiers: see `AUDIT.md` and `claim.json`. DTLCOMMON:
  all admissible packings with L <= V = 11689/2500 whose 17 signed angles mod
  pi/2 lie within eps of one theta0 with fold(theta0) <= beta2, for the four
  certified (beta2, eps) pairs, widest (7.495 deg, 0.1375 deg).
- Exact statement: `claim.json`; theorem "Common-tilt corollary, precise" in
  `DTL_REPAIRED.tex`.
- Dependencies: DTL as repaired and proved in `DTL_REPAIRED.tex` (elementary);
  nothing inherited is assumed.

## Proof or certified construction

`DTL_REPAIRED.tex`: Facts 1-3, repaired window, Theorem DTL, Proposition Phi
(signed angles), common-tilt corollary, Riemann-sum no-go lemma, diagonal
obstruction. `cert_dtl_audit.py` certifies the numeric instances in exact
Fractions via `dtl_exact.py` (floats only in printed output).

## Reproduction

Run from this directory (Python 3.12 stdlib):

- `python -B check_facts.py` -> `ALL CHECKS PASSED` (spawner replay: PASS, 0.3 s)
- `python -B cert_dtl_audit.py` -> `ALL CERTIFICATES PASSED` (spawner replay: PASS, 0.5 s)
- `python -B e1_consistency.py` -> `E1 CONSISTENCY DONE` (consistency test, not a certificate)
- `cd replay_draft && python -B cert_e1_univ.py` -> draft SUMMARY `A1 True | A2 False | B1 True`
- `scan_*.py`, `logs/`: float discovery only.

## Adversarial checks

This worker is the adversary for DTL-DRAFT. Counterexamples C1 (strictness),
C2 (closed chords), C3 (unsigned angles) are exact. DTLCOMMON and the no-go
results need their own non-author adversary; first targets: (1) the proof of
the common-tilt corollary (t_{-1} < 0, edge lines count 0 once S < 1,
monotonicity of F); (2) the Riemann-sum lemma behind the no-go (covering of the
unimodal profile, line count < E/rho + 1); (3) the diagonal branch-and-bound
uses only lines k >= 0 and offsets in [0,1].

## Coverage gained and exact remaining gap

New (candidate): near-common-tilt packings with fold(theta0) in
(7.4516 deg - eps, 7.849 deg], spread eps <= 0.1375 deg — negligible measure.
Certified obstruction: single-direction DTL cannot certify L >= 4.1 universally
and the aligned diagonal version excludes nothing at V. Remaining: everything
else; G requires coupled or non-lattice information.
