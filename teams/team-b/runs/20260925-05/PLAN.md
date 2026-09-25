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
