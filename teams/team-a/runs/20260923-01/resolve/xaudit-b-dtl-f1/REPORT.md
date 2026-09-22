# Objection resolution — xaudit-b-dtl finding F1 (remark P4)

- Claim ID / approach family: remark P4 of Team B `PROPOSED_SHARED_EDITS.md` @ `49d4f23`
  (scope of TEAM-B-R01-DTLC @ `f01df2d`, repaired `claim.json` @ `3979743`); objection X-DTLC-1/2
  (W1, W2) of Team A worker `xaudit-b-dtl`.
- Producer and immutable base commit: Team B `f01df2d` / `3979743` / `49d4f23`; methods RP3/RP4 @ `c91f22d4`,
  MP6/MP7 @ `4973931`, FC1 archived.
- Status: IN PROGRESS (report created early; updated after every result).

## Work log

1. Read rules, AGENTS, PROBLEM, STATUS, PROTOCOL, claims, templates, PLAN, auditor's BRIEF and AUDIT.
2. Read P4 text at `49d4f23` and DTLC `claim.json` at `3979743`.
3. Own exact kernel `rperp_exact.py` (no imports from Team B or `xaudit-b-dtl`). Replay of Team B's
   witness W* at L = 93/20: R1 PASS (clearance 3.56e-4), R2 continuum in 4 directions PASS
   (max G = -4.18e-5), R3 PASS (min octagon separation 3.06e-4), Rbox PASS; stored signs are not a
   packing (11 overlapping pairs).
4. Exact fold comparison (discovery, then Fraction): six squares of theta* have fold 39.80750 deg
   versus E1's 39.80496 deg, square 7 has 36.60525 versus 36.62379. So theta* is NOT componentwise
   below E1's folds: the FC1-type domain {all folds <= fold_max(E1)} contains E1's tilt vector and no
   variant of theta*. W1 is a genuine gap for the witness W* alone.
5. Discovery: keeping W*'s centres and replacing the seven tilted angles by rational angles within
   ~1e-9 rad of E1's angles keeps R1-R3 feasible at 93/20 (R2 slack improves to ~8.2e-5).
   Next: inflation certificate for a whole neighbourhood of E1's tilt vector.
