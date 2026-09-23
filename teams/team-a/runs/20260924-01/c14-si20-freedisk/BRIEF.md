# Brief — c14-si20-freedisk (A-20260923-007: close si 20 at the 17-square level with a free-disk argument)

Background (commit `cbf9cf1`):
- `adversary-rks1/` shows that the (0101,0202) cross-pair obstruction points
  are ACTUAL 16-square packings (14 near-axis A squares in the non-hole cells
  plus two T squares in the holes (1,1) and (2,2)), for all four sign pairs.
  So pair certificates cannot close si 20, and the third T square must be
  used.
- At those configurations the float clearance left for a 17th square is only
  0.11-0.29 < 1/2.
- H16-R3 (master-accepted; `git show 370fcae:teams/team-b/runs/20260923-01/h16/H16.tex`,
  plus Team A's own covering certificate in
  `teams/team-a/runs/20260923-03/xaudit-b-h16/own_r3_cover.py`) proves: sixteen
  squares of width <= 5479/5000 leave no free open disk of radius 1/2.
  Here two of the sixteen are WIDE (T squares, tilts well above 5.79 deg), so
  H16-R3 does not apply directly.

Target: in class C14 with constant holes {(1,1),(2,2)} (si 20), prove that
every admissible configuration of the 14 A squares plus two T squares placed
per the typing (cells 0101/0202, or the cross cells in the open multisets)
leaves NO open disk of radius 1/2 in [0,V]^2 disjoint from their interiors.
Then the third T square (whose inscribed disk has radius 1/2) cannot exist,
and the corresponding multisets are excluded.
1. Mechanism: adapt H16-R3's grid labelling and junction covering to
   14 fixed A cores (W+ boxes and Fix, from MASTER_LEMMAS.tex, accepted) plus
   two T squares in the hole cells, with their typing constraints and tilts.
   The T squares are wide, so they cover MORE; use that. Prove every lemma.
2. Certificate: an exact covering certificate over the full parameter domain
   (core positions in the W+ boxes, T centres in their typed regions, T tilts
   over [1/128, M] with the rank cut where it applies), with proved enclosure
   directions and an independent verifier (Fraction). The four exact
   16-square packings of adversary-rks1 are the stress test: at each one, the
   largest free disk must certify < 1/2.
3. Scope: state exactly which si-20 multisets this closes (same-cell pairs,
   cross pairs, triples), and what remains. CONDITIONAL on C14X where it is used.
   Dependencies: H16-R3 and the scoped foundations (accepted), and the rank cut
   and reduced S1 (Team-A-audited SOUND).
4. If the full domain does not close, give the exact obstruction: a
   configuration of 16 squares, of this type, with a free disk of radius >= 1/2.
   Then try to realise a 17-square packing from it, and check it exactly with
   `teams/team-a/runs/20260923-03/resolve/adversary-admit-f0/repaired/admit_indep_R2.py`.
   A C14 packing at L <= V would be a major result.
Coordinate with `teams/team-a/runs/20260923-04/c14-orbit20-2/` (a different
approach: LP tilings; read its files, do not write there). Team B's `h16w`
(mixed-width H16) is related but independent; read its committed files on
`origin/codex/team-b` if useful, and cite them.
