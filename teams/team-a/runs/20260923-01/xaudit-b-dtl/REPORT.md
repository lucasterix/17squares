# xaudit-b-dtl — Team A cross-audit of Team B DTL family (run 20260923-01)

- Claim ID / approach family: cross-audit of DTL-DRAFT audit, TEAM-B-R01-DTLCOMMON, TEAM-B-R01-DTLC (remark P4)
- Producer and immutable base commits: `532630f` (DTL audit, DTLCOMMON), `f01df2d` (DTLC); internal audits `6714775`, `3979743`
- Status: IN PROGRESS (report created at start; updated after each result)

## Proof or certified construction
Interim result 1 (COMPUTED_RIGOROUS, own kernel `rperp_kernel.py`, no Team B code):
both DTLC witnesses satisfy R1-R3 (witness 1, L = 93/20) and R1-R4 (witness 2,
L = 233/50) as continuum statements on all lines of the four directions;
witness 1 fails R4 (slack -0.100213 on y ~ 3.04481); both are non-packings for
all 128 sign variants; tilts within 0.0186 deg of E1 (index-matched). E1-derived
exact packings at L = V pass R1-R4 (mandatory control). See `check_dtlc.py`.
(Remaining sections pending.)

## Reproduction
(pending)

## Adversarial checks
(pending)

## Coverage gained and exact remaining gap
(pending)
