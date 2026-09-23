# Brief — rd-zone-2 (the area/zone route past 9 degrees)

Input (commit `061367e`): `teams/team-a/runs/20260923-01/rd-area/` (RD_AREA.txt,
REPORT.txt, weights, checkers; TEAM-A-R03-RD-ZONE, -RD-EMPTY and -RD-EXT,
adversary-SOUND in `xaudit-rd-area/`). RD-EXT: no packing at L <= V has all
tilts <= 9 deg, by Theorem WB (band-weight integral <= 16) plus Lemma Z plus
exact weight certificates. Its own frontier note: "the plain zone count stops
near 9.1-9.2 deg; going past needs a refined zone count, e.g. over pairs of
adjacent zone cells; not built". Team B's CM9X (`git show 5ad22aa:teams/team-b/runs/20260923-01/cm9-evade/`)
shows that CM9's LINE-MASS information cannot go past 9 deg. The AREA route
is not subject to that obstruction; say why, precisely.

Targets, in order:
1. Build the refined zone count: pairs, or larger clusters, of adjacent zone
   cells with joint lower bounds on the W-integral of a square whose centre
   lies in the cluster. Prove each ingredient, and certify every constant
   exactly (Fraction; proved enclosure directions).
2. Prove "all tilts <= theta* is impossible at L <= V" for the largest
   theta* you can certify. The natural milestones are 10 deg, 11.05 deg
   (the BGA-C14 threshold) and 11.18 deg (the C13-AREA-RC threshold). Reaching
   11.18 deg would make the lower parts of R-B' and R-C' obsolete. State
   exactly how much of the coverage-map-v2 regimes
   (`teams/team-a/runs/20260923-01/coverage-map-v2/`) each theta* removes.
3. Count-refined versions: all tilts <= theta* except at most j squares.
4. Controls: E1 (tilts ~36.6 and 39.8 deg) is never excluded, and the
   FCUB class packing at 4 + 1/sqrt2 (`fifteen-core-sanity/`) is consistent
   with every statement.
This is a new mechanism beyond RD-EXT, not decimal polishing. If the refined
count stalls, give the exact obstruction (an exact weight or zone
configuration that shows it). Deliverables: `RD_ZONE2.md` (or `.txt`),
checkers, and `claim.json` per candidate (`TEAM-A-R04-RDZ2-...`). Unconditional
results are labelled as such; nothing depends on CM9, RP or MP.
