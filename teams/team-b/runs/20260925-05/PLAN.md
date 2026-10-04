# Team B run 20260925-05 — B-20260925-015 (queue revision 35)

Receipt: `INTAKE.json` (source `8e161af`, queue revision 35). The queue was re-read
immediately before launch. The master closed B-014 and admitted the calibration
and the repaired Z-cut theorem.

- `capdef` (`prompts/capdef.md`), in three parts:
  1. an independent audit of the master's strip-capacity lemma and `thm:stripcut`
     (excluding γ in [0, 1/22] at n = 17, L <= V);
  2. the cap-deficit target D_cap <= 1/64. The rounded-square reduction is proved
     by the worker itself before use, and 1/64 is a target, not a premise; the
     alternative outcome is a certified obstruction;
  3. the exact missing consumer implication.
- `capdef-adv` (`prompts/capdef-adv.md`): non-author adversary.
- Shared caps for all roles: 45 elapsed min counted from 05:31:00Z (the author
  has until 06:00:00Z, the adversary until 06:15:00Z), 3 CPU-min, <= 2 processes.
- Resource ledger: `RESOURCES.json`.

## Delivery (2026-09-25)

- **`capdef` (`be275f36` and continuation `73468a4a`).**
  - Stripcut audit SOUND (8/8 items, exact constants).
  - Reduction D_cap <= F proved.
  - F < 1/64 proved on θ = 0, on θ = π/4, on region I, and on the region-II
    main case (exact degree-12 Sturm certificate).
  - Exact obstruction: the one-shift route fails at t = 2/7. This is not an F
    violation.
  - P1-P3 open.
  - Consumer: the missing one-to-one charge is named.
- **`capdef-adv`** (non-author): all five checks CONFIRMED, with its own exact
  polynomial and Sturm run. Two NEEDS-REPAIR points (the obstruction wording;
  the P1 plan fails where y > 1/2), applied in `capdef/ERRATUM_v3.md`.
- **Resources:** 05:31-05:53Z, about 20 CPU-s (conservative), within the
  shared caps.
- **Proposed:** continue P1-P3 only under a new queue entry. The local result
  is a proof ingredient for a relaxation; the consumer charge is missing.
