# Team B run 20260925-03 — B-20260925-013 (queue revision 33)

Receipt: `INTAKE.json` (source `9f56007`, queue revision 33). The queue was re-read
immediately before launch. The master admitted TRIANGLE-AREA. BOUNDARY-TRANSFER
is a master author proof; Team A audits its clipped metric lemma and Delaunay
pairing, and Team B does not duplicate that.

- `btrans` (`prompts/btrans.md`):
  - Step 1: own derivation first, then an independent analytic review of the
    wall-frame theorem and the explicit edge penalty in the frozen
    BOUNDARY_TRANSFER.tex (`663c7194`).
  - Step 2, only if both hold: ONE bounded boundary implication (hull-centre gap,
    actual orientations, area lost toward the wall), or an exact obstruction.
- `btrans-adv` (`prompts/btrans-adv.md`): non-author adversary.

Shared caps (the whole assignment, both roles):
- 45 elapsed minutes from 04:12:00Z; the author runs until 04:39:00Z and the
  adversary until 04:56:00Z;
- 3 CPU-min (author 90 s, adversary 60 s, spawner reserve 30 s);
- <= 2 processes.

Run as two manual launches: the spawner commits in between and re-reads the queue
before the adversary. Resource ledger: `RESOURCES.json`.
