# Team B run 20260925-04 — B-20260925-014 (queue revision 34)

Receipt: `INTAKE.json` (source `2a892cb`, queue revision 34). The queue was re-read
immediately before launch. The master admitted BOUNDARY-TRANSFER and our
BOUNDARY-APEX (S2-i / S2-ii) and closed B-013. It notes that DERIVATION A4's
"closed" should read "measurable"; this is recorded, and the original is preserved.

- `capcut` (`prompts/capcut.md`), in three parts:
  - calibration on the pinned E1V: exact Delaunay triangulation, S_minus, G_rem
    and orientation classes;
  - one containment-sensitive cut restriction, or an exact in-domain obstruction;
  - a consumer test using E_rem only.
- `capcut-adv` (`prompts/capcut-adv.md`): non-author adversary.
- Shared caps for the whole task, all roles: 45 elapsed min counted from 04:44:00Z
  (the author has until 05:14:00Z, the adversary until 05:29:00Z), 3 CPU-min and
  <= 2 processes.
- Two manual launches. The spawner commits in between and re-reads the queue
  before the adversary. Resource ledger: `RESOURCES.json`.

## Delivery (2026-09-25)

- **`capcut` `47a591b2`.**
  - Exact E1V calibration: b = 10, S_minus empty, G_rem one component with three
    orientation classes and 17 mixed edges.
  - Lemma 1: deficient caps have obtuse apices.
  - Theorem Z: G_rem can split only through a Z-chord, i.e. a short interior edge
    between boundary centres, flanked by opposite deficient caps, with the hull in
    a wedge of opening < π/4 or in a strip.
  - Consumer test with E_rem only; the [COND-AR] part is labelled.
- **`capcut-adv`** (non-author):
  - calibration, Lemma 1 and Theorem Z's proof CONFIRMED (5370 random-flip
    triangulation samples, no failure);
  - (d) wording, consumer (i) and consumer (ii) NEEDS-REPAIR;
  - consumer (i) strengthened: every interior centre lies in G_rem for n ≥ 5.
  - Theorem Z does not use containment, so the brief's containment-sensitive
    target is NOT met.
  - The spawner recorded all of this in `capcut/ERRATUM_v2.md`.
- **Resources:** 04:44–05:07Z, about 48 CPU-s (conservative), within the shared
  45 min / 3 CPU-min / 2-process caps.
- **Remaining:** Z-chord exclusion at n = 17, L ≤ V (the containment-sensitive
  step); boundary centres in G_rem; η and the angular-spread theorem.
- **Proposed:** stop this pilot unless a new mechanism is named, for example a
  wedge-capacity bound.
