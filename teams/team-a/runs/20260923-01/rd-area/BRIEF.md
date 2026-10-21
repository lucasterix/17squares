# Brief — rd-area (regime R-D with the new area budgets)

Regime R-D (coverage map): k = n(1/64 rad) >= 5, theta_max in (7.4516, 8.28]
deg. Nearest methods: MP6b/MP7b/RP4 rows, where the count hypothesis fails by
one square. Master's own next target is a saturation-transfer lemma for
MP6/MP7 equality (`control/MASTER_PLAN.md`). Do NOT duplicate it: use a
different mechanism, the area budgets found in this run.

Tools (all at `7bac6d4`, adversary-audited SOUND): the band-grid area budget
BGA and BGA-CURVE (`c14-hole-placement/PLACEMENT.txt`, `bga_cert.py`, `bga_bins.txt`),
the weighted budget C13-AREA with an s-periodic weight phi (`thirteen-core/THIRTEEN.txt`
§3), BGA-COUNT (at most seven tilts > 1/64 forces a tilt > 8.25 deg), and
C13's by-product (all tilts <= 8.28 / 8.17 / 7.82 force k >= 7 / 7 / 8).
FC1's companion constraints (tau_2 > 7.049, tau_3 > 5.890 in R-D).
1. Pin down exactly what remains of R-D after BGA-COUNT, C13 and FC1: the
   minimum k, and the tilt profiles.
2. Combine the area budget with CHORD budgets (MP/RP-type probe capacities,
   FC1 chains) in one certificate. The area budget penalises many moderate
   tilts; chord budgets penalise few tilts. Look for a joint LP or a
   Farkas-type certificate over tilt-profile boxes (sorted t_1 >= ... >= t_17,
   in bins) that excludes R-D or a large part of it. Prove every ingredient
   inequality (exact Fraction certificates; say which result each comes
   from, and its status).
3. Optimise the weight phi only where it buys a named sub-domain (no decimal
   polishing for its own sake).
4. Controls: E1 (k = 7, theta_max ~ 39.8) lies outside R-D, and the FC1
   20-box witness (12 squares at 7.5 deg) lies in R-D as a RELAXATION witness.
   Check that the combined certificate is not contradicted by any actual
   packing you can construct exactly near the boundary.
Deliverables: `RD_AREA.md` (or `.txt`), checkers, and `claim.json` per
candidate (`TEAM-A-R03-RD-...`). Label every use of Team-A-audited results as
not master-accepted.
