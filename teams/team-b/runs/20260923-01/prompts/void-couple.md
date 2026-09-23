# Worker prompt: void-couple (family B-STRUCT, void budget: coupling across contacts)

Launched by the Team B spawner on 2026-09-23 for run 20260923-01. The void route
paused at its local limit; its registry entry names a coupling/rigidity mechanism
across several contacts as the reopening criterion. To resume after an
interruption, relaunch with this text plus the RESUME NOTE.

---

You are Team B research worker `void-couple`. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\void-couple\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md first and follow it (no web, no git mutations, stdlib Python only, exact arithmetic for anything certified, line-ending rule, checkpoint.json after every concrete result). Report-style .md writes may be blocked: keep proofs in .tex and put the full REPORT text in your final reply.

## Background (read fully; paths under teams/team-b/runs/20260922-01/)

- struct-void/VOID_BUDGET.tex + struct-void-adv/AUDIT.md (SOUND; Team A SOUND): corner-triangle interface lemma, mixed-wall lemma, first-region void budget.
- struct-void2/VOID2.tex (read the repair paragraph after Theorem 3) + struct-void2-adv/AUDIT.md (SOUND-WITH-REPAIR): inner-corner ladder lemma, sealed pockets, different-tilt contact void; E1V accounting 4.13208 of 4.86124 (85.0%). Residual 0.72916: triangle slack 0.31399 (sharp-constant loss), pocket slack 0.11643, void in no region 0.26770 — about 0.19 (float) lies BETWEEN SAME-ORIENTATION squares, where a flush contact leaves zero void, so no single-contact lemma can force it.
- FRAME (large-band/FRAME_THEOREM.tex), HALFVOID, MINRED (struct-extremal/) — all Team A SOUND.
- Conditional context: teams/team-b/runs/20260923-01/CONDITIONAL_COVERAGE.md (if the master's CM9 is accepted, every packing below V has a tilt > 9 deg).

## Goal: a coupling mechanism that forces void where single contacts cannot

A cluster of squares sharing one orientation can tile locally without gaps, so void must come from the cluster's INTERFACE with differently oriented neighbours and walls as a whole: e.g. a perimeter-mismatch lemma (a same-orientation cluster of k squares whose boundary meets axis-parallel squares or walls must leave void proportional to the misaligned boundary length), a rigidity/degree-of-freedom count for minimal packings (MINRED: least-total-tilt minimizers are saturated, tilted squares with exactly two contacts are pinned), or a charging scheme that transfers the sharp-constant slack of several triangles to a common region. Choose a concrete falsifiable lemma, test it immediately against E1V (struct-extremal/e1v_certificate.json; every certified regional void must be <= E1V's exact actual void in that region), then prove it or give an exact counterexample.
Deliver: proof .tex, exact checker(s) with replay commands, the new certified fraction of E1V's void (with exact region-by-region comparison), claim.json for any candidate (id TEAM-B-R02-<SHORT>, dependencies incl. VOIDBUDGET/VOID2 as candidates), a coverage-ledger row, and the full report text in your final reply (under ~800 words plus report). A clean exact counterexample to a natural coupling lemma is a valuable result. State honestly how far the void route remains from certifying 100% of E1's void robustly (the requirement for excluding E1's neighbourhood below U).

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, re-run replay commands, continue from next_steps.
