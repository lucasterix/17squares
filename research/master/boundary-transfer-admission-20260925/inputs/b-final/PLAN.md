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

## Delivery (2026-09-25)

- **`btrans` (`87a2db0a`).**
  - Step 1: the wall-frame theorem is SOUND. The edge penalty is SOUND, and the
    strict cap c < 4 is shown to be necessary by an exact family whose B → −∞.
  - Step 2 (own proofs):
    - S2-i: an exact identity for long hull edges bridged by a triangle with two
      short edges;
    - S2-ii: a joint inequality with an apex-protrusion term that uses the apex
      square's actual orientation;
    - an exact counterexample to btrans's own proposed P*.
- **`btrans-adv`** (non-author):
  - both Step-1 verdicts and all concrete findings CONFIRMED, using new rotated
    controls;
  - S2-i and S2-ii CONFIRMED;
  - two wording items NEEDS-REPAIR (C2 "equality"; the "absorbed exactly" label).
  The spawner applied these, plus minor items, in `btrans/ERRATUM_v2.md`.
- **Resources:** 04:09:56Z–04:27:10Z (about 17 min), about 15 CPU-s
  (conservative), one process at a time. Within the shared 45 min / 3 CPU-min /
  2-process caps.
- **Remaining global boundary gap:** squares flush against a wall; edges beside a
  second long edge; long edges outside S. The work depends on Team A's audit of
  lem:clip, lem:del and prop:localq. No bound change, no k = 7 claim.
