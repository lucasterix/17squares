# Worker prompt: cm9-evade-adv (internal adversary for TEAM-B-R02-CM9X)

Launched by the Team B spawner on 2026-09-23. To resume after an interruption,
relaunch with this text plus the RESUME NOTE.

---

You are Team B adversarial worker `cm9-evade-adv`. You did NOT author the claim. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\cm9-evade-adv\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md first and follow it. Write AUDIT.md if allowed, otherwise put the full audit text in your final reply. Maintain checkpoint.json.

Object: teams/team-b/runs/20260923-01/cm9-evade/ — CM9X_EVADE.tex, REPORT.md (spawner transcription), claim.json, cm9x_core.py, failure_analysis.py, check_witness.py, e1v_control.py, cross_packing.py, six witness_*.json. Background: research/master/chain-chord-mass-20260922/NINE_DEGREE_THEOREM.tex (CM9; Team A audits SOUND; master review pending — treat as conditional). Do NOT import the producer's code; write your own exact checkers.

Attack, in this order:
1. The six witnesses: re-verify each over the CONTINUUM with your own code — containment, the five-chain, pairwise-disjoint inscribed boxes, and chord-sum <= section on EVERY line in each claimed direction (0/45/90/135 deg as stated per relaxation; your own breakpoint argument incl. one-sided limits, STATUS correction 9); confirm exactly one wide square (width > 2289/2000) and that each is NOT a packing (exact overlapping points).
2. Task 1(a): the exact four-line mass bound Phi_w(G) and its attainment; W+ = 1 + sqrt(83529)/2000; the 45 deg deficit and the 12/29 witness; outer/middle cell claims.
3. Task 1(b): the chain-step failure threshold 5722500/4588621 and the extremal chain mass ~3.786; the E1V statistics (144 five-chains all with a wide pinned square; gaps up to 1.028).
4. Theorem A (wall constraint for m = 1): the step "a centre in an interior cell forces M_Z >= 2(sqrt2 - G_out)", the width bound w_A and the 0.04815 wall distance; conditional dependencies on CM9 lemmas (including the master's warning: the pinned lower profile must never be applied to unpinned squares — check the proof does not do this).
5. The dichotomy (16 squares: a five-chain or a 4x4 box-projection split) and Lemma AX (tilt 0) with its sharpness packing at 4 + 985/1393.
6. Scope: H16 is stated as open; nothing excluded beyond the stated conditional m = 1 domain; E1 control.
Verdicts per item: SOUND / SOUND-WITH-REPAIR / FALSE (exact counterexample) / OVERSTATED. Final reply under ~600 words plus full audit text.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, continue from next_steps.
