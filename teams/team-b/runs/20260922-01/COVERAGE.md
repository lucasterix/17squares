# Team B coverage ledger — round 20260922-01

Scope convention: `V = 11689/2500 = 4.6756 > U`. A statement "at L <= V" removes
configurations from the target set `P(V)` = {admissible 17-packings with L <= V}.
Tilt = unsigned folded tilt `fold(theta) in [0, pi/4]`. Status is the inherited
status from `control/claims.json` at `c91f22d`; nothing here is newly audited
unless a Team B audit row says so.

## Inherited results (what each removes, what complement remains)

| Claim | Status | Removes from P(V) | Complement left inside its own family |
|---|---|---|---|
| E1 | inherited-exact | — (upper bound U) | — |
| L1 | inherited-certified | all packings with L < 4.5625 | everything in [4.5625, U) |
| FC1 | inherited-audited | all tilts <= 7.45 deg | any packing with a tilt > 7.45 deg; the single-frame box relaxation is feasible for mixed domains at beta >= 7.46 (exact 20-box witness, not a packing) |
| M1 | inherited-audited | packings with <= 1 tilt > 1/64 rad | >= 2 tilts > 1/64 rad, no upper bound on their number |
| FC1 count form | inherited-audited | e.g. 15 tilts <= 1/64 with other two <= 11.7 deg; <= 2 tilts > 3 deg with all <= 10 deg | larger tilts / more tilted squares |
| TKPG, TA1, SC1 | inherited-audited | inside the fifteen-near-axis class only: F > D | fifteen-core class with F <= D (both exceptional tilts > 2.40 deg, one > 18.19 deg) and every configuration outside the class |
| FF1 | inherited-audited | <= 3 tilts > 1/64 rad and all tilts <= 8.03 deg | >= 4 tilts > 1/64 rad, or some tilt > 8.03 deg |
| RP3/RP4 | master-proof-audit-pending (NOT used as accepted) | conditionally: <= 4 tilts > 1/64 rad with all <= 8.28 deg; all <= 8.20 with < 5 tilts > 4 deg; all <= 8.01 with < 5 tilts > 4.5 deg | >= 5 tilted squares; any tilt > 8.28 deg |
| PAIR-WITNESS | inherited-exact (relaxation) | nothing (obstruction to a lemma) | — |
| DTL-DRAFT | candidate (unaudited) | nothing certified | — |

## Complement at baseline (what Team B targets)

Every packing in P(V) outside the union above. In particular all of:

1. configurations with some tilt > 8.28 deg and at least two tilts > 1/64 rad
   outside the fifteen-core class (essentially the whole large-angle regime);
2. configurations with >= 5 tilts > 1/64 rad in any angle range;
3. the fifteen-core class with F <= D (Team A's programme);
4. in particular every neighbourhood of E1-like tilt multisets
   {0 x10, ~36.6, ~39.8 x6} and every multiset with many tilts in [20, 45] deg.

## Team B rows (updated as results arrive)

| Result | Status | Exact domain removed | Remaining complement | Evidence |
|---|---|---|---|---|
| (none yet) | | | | |
