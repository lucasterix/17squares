# Worker prompt: void-couple-adv (internal adversary for TEAM-B-R02-TRANSINT)

Launched by the Team B spawner on 2026-09-23. To resume after an interruption,
relaunch with this text plus the RESUME NOTE.

---

You are Team B adversarial worker `void-couple-adv`. You did NOT author the claim. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\void-couple-adv\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md first and follow it. Write AUDIT.md if allowed, otherwise put the full audit text in your final reply. Maintain checkpoint.json.

Object: teams/team-b/runs/20260923-01/void-couple/ — TI.tex (Theorem 1 transversal integrality, Corollary 2 capacity form, E1V propositions), REPORT.md (spawner transcription), claim.json, check_ti.py, ti_kernel.py. Do NOT import the producer's code; write your own exact checker.

Attack, in this order:
1. Theorem 1(a): chords of F-squares ending exactly at an obstacle (flush contacts, vertex-on-edge, edge-on-edge), squares of F touching the walls, the cut hypothesis (boundary line of H meets no F-interior), exceptional w (finite set), and whether "component of l_w \ O" is well defined with closed obstacles. Try to build an exact admissible configuration where a component holds more F-chords than floor|sigma| or where an F-chord crosses a component end.
2. The integration/capacity step (Fubini, n-width exactly 1, squares partly inside H).
3. The E1V/E1R numbers: recompute at least the axis-vertical certificate, the flex endpoints for squares 13 and 4 (exact admissibility at both ends), the fault-line certificate, and the claim that all 31 unsaturated pieces after the flex are inflation slivers; check certified <= actual per piece and Σ actual = V^2 - 17 exactly. Inputs: teams/team-b/runs/20260922-01/struct-extremal/e1v_certificate.json, teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json.
4. The C6 probe: which exact configurations are excluded, and that nothing of positive measure is claimed.
5. Scope and wording: the report's statement that the "certified fraction" metric is mis-specified, and the reduction of E1's neighbourhood to a first-order question — check these are stated as observations, not theorems, unless proved.
Verdicts per item: SOUND / SOUND-WITH-REPAIR / FALSE (exact counterexample) / OVERSTATED. Final reply under ~600 words plus full audit text.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, continue from next_steps.
