# Claim or experiment

- Claim ID / approach family: adversarial audit of TEAM-B-R01-FRAME (B-LARGE).
- Producer and immutable base commit: `large-band`, Team B commit `f20a049` (base `c91f22d`).
- Status: audit complete; verdict SOUND (cosmetic repairs R1-R4). Full text: `AUDIT.md`.
- Exact domain and quantifiers: as in the producer's `claim.json` (unchanged).
- Exact statement: unchanged; certified margin Phi(V) = -0.0138319847...
- Dependencies: none.

## Proof or certified construction

See `AUDIT.md` items 1-6 (independent re-derivation of Lemmas 3-6 and the accounting).

## Reproduction

`python teams/team-b/runs/20260922-01/large-band-adv/adv_frame_check.py` -> last line
`ADV VERDICT: PASS` (about 60 s; Fraction and exact Q(sqrt2); no producer imports).
`discovery_corner_float.py` is float discovery only.

## Adversarial checks

Exact clipping of the corner excess (16,779 rational placements + 89 at 45 deg),
exact random per-square stress test (1,236 corner-free and 1,433 corner squares,
all assignments, degenerate snaps), negative controls E1/E1V/E1-rational-at-V
(outside the domain), exact tight frame F1 (void = 2h(L-h)) and 45-degree packing F2.

## Coverage gained and exact remaining gap

No coverage change beyond the producer's claim; remaining gap as in `AUDIT.md`.
