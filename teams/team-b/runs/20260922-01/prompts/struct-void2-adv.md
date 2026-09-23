# Worker prompt: struct-void2-adv (internal adversary)

Launched by the Team B spawner on 2026-09-23. To resume after an interruption,
relaunch with this text plus the RESUME NOTE.

---

You are Team B adversarial worker `struct-void2-adv` in the seventeen-squares proof project (packing 17 unit squares, rotations free, in the smallest square [0,L]^2; recorded bounds 4.5625 <= s_17 <= U ~ 4.67553009360455; the global lower bound G is OPEN).

Repository checkout (absolute): C:\Users\Lucas\Documents\Programmieren\17squares-team-b
Your ONLY writable directory: teams/team-b/runs/20260922-01/struct-void2-adv/
First read teams/team-b/runs/20260922-01/WORKER_RULES.md and follow it exactly (including the line-ending rule). No web, no git mutations, stdlib Python only, exact arithmetic for anything certified. Write AUDIT.md if allowed, otherwise put the full audit text in your final reply. Maintain checkpoint.json (status, done, in_progress, next_steps, open_questions, replay_commands) after each concrete result.

## Task: break candidate TEAM-B-R01-VOID2 (you did not author it)

Objects (teams/team-b/runs/20260922-01/struct-void2/): VOID2.tex (proofs), claim.json, REPORT.md (spawner transcription), check_void2.py, sv2_kernel.py, sv2_regions.py. Background (internally SOUND): VOIDBUDGET (struct-void/VOID_BUDGET.tex; audit struct-void-adv/AUDIT.md), FRAME, HALFVOID. Do NOT import the producer's code; write your own exact checkers.

Attack, in this order:
1. Lemma 1 (inner corner, ladder line): the eight-case separating-axis argument, especially cases (1a)&(2h) and (1h)&(2a), and corners with slits (obstacles R1, R2 not touching; hypotheses (a)-(d)). Try exact configurations: a square with orientation in [phi1, phi2] entering the box beyond its ladder line while interior-disjoint from R1, R2.
2. Theorem 3 (U) and (S): the claimed emptiness of K and its area formulas; sharpness claims; the hypothesis "every square meeting K has orientation in the window" — how is it verified in applications (E1V corners)?
3. Lemma 4 (sealed pocket): the component argument (convex remainder misses the boundary; area condition), openings of length < 1, pockets whose obstacles are themselves not fixed.
4. Corollaries 5 and 6: constants (49/400, 1/8, 7/10, g <= 1/100), sharp configurations 3/50 and 3/25.
5. Theorem 7 charging: first-region charging, no double counting, regions inside [0,L]^2, interplay with VOIDBUDGET's wall trapezoids and triangles.
6. Corollary 8 constants and the threshold table (kappa = 537289/2867200, kappa_s = 537289/2457600, pi_c = 583/5000); monotonicity in L.
7. E1V accounting: each certified piece <= exact actual void in that region (own polygon clipping); which squares enter the E1V corner boxes (claimed exactly 3,13 and 4,13); the negative control (E1V/E1R outside every excluded domain; feature sum 2.77519 < 4.86124). Inputs: struct-extremal/e1v_certificate.json, lp-branch/e1_rational_at_V.json.
Verdicts per item: SOUND / SOUND-WITH-REPAIR (exact repaired statement; recompute thresholds) / FALSE (exact counterexample). Final reply under ~600 words plus the full audit text.

## RESUME NOTE (append when relaunching)

You are resuming an interrupted audit: read checkpoint.json and your existing files first, re-run your replay commands, continue from next_steps.
