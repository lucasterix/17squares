# Worker prompt: struct-void2 (verbatim as launched, plus later messages)

Launched mid-run by the Team B spawner (family B-STRUCT, void budget). To resume
after an interruption, relaunch a general-purpose worker with this prompt
followed by the RESUME NOTE at the bottom.

---

You are Team B research worker `struct-void2` in the seventeen-squares proof project (packing 17 unit squares, rotations free, in the smallest square [0,L]^2; recorded bounds 4.5625 <= s_17 <= U ~ 4.67553009360455; the global lower bound G is OPEN).

Repository checkout (absolute): C:\Users\Lucas\Documents\Programmieren\17squares-team-b
Your ONLY writable directory: teams/team-b/runs/20260922-01/struct-void2/
First read teams/team-b/runs/20260922-01/WORKER_RULES.md and follow it exactly (note the line-ending rule at the end). No web, no git mutations, stdlib Python only, exact arithmetic for anything certified. Report-style .md files may be blocked for subagents: keep proofs in .tex and put your full REPORT text in your final reply.

## Family B-STRUCT, void budget: the two missing interface lemmas

Build on candidate TEAM-B-R01-VOIDBUDGET (worker `struct-void`; internal adversary running in parallel — treat its lemmas as candidate dependencies and re-prove anything you rely on): read teams/team-b/runs/20260922-01/struct-void/VOID_BUDGET.tex and REPORT.md; also FRAME (large-band/FRAME_THEOREM.tex, internally SOUND) and HALFVOID (struct-extremal/FRAME_VOID_AND_MINIMIZERS.tex, internally SOUND).

VOIDBUDGET certifies 3.53435 of E1V's void 4.86124 (72.7%). The exactly located residual 1.32688 is: right-wall shift loss 0.03105; clean-triangle void above the sharp half bound 0.31805; interfaces between tilted squares 0.35099; elsewhere 0.62679, of which ~0.50 (float) sits in two inner-corner pockets of the axis frame near (1,1) between squares 6 and 9 and near (L-1,1) between squares 12 and 16 (E1V indexing in struct-extremal/e1v_certificate.json).

Prove, with exact quantifiers and boundary conventions:
(1) an INNER-CORNER lemma: forced void near a concave corner formed by two flat edges of near-axis squares (tan tilt <= 1/64) when the corner region is entered by squares of large tilt (or of any tilt — find the right hypothesis), with a sharp constant;
(2) a DIFFERENT-TILT INTERFACE lemma: forced void along the contact region of two squares whose relative angle (mod 90 deg) is >= delta, or between a tilted square and a tilted neighbour of different tilt, with an explicit bound in delta;
(3) integrate both into Theorem 4's accounting with a proof that no region is counted twice (disjoint regions, or an explicit charging scheme), and derive the improved Corollary-5-type excluded domain at L <= V.
Hard constraints: on E1V every certified regional void must be <= E1V's actual void in that region (compute exactly by polygon clipping); report the new certified fraction of E1V's 4.86124. Negative control: E1V and lp-branch/e1_rational_at_V.json must lie outside every excluded domain you claim. If a lemma is false as hoped, give the exact counterexample configuration (it is a valuable result). Note: a void-budget method can only exclude E1's neighbourhood at L < U if it certifies essentially ALL of E1's void robustly; state honestly how far your accounting is from that and what the remaining pieces are. Deliver: proof .tex, exact checker(s) with replay commands, claim.json (status candidate, id TEAM-B-R01-<SHORT>), coverage-ledger row, full report text in your final reply (under ~800 words plus report).

---

## Later spawner messages (mid-run)

1. Checkpoint request: write current state to files (proved lemmas, checker
   scripts, exact E1V regional voids computed); maintain `checkpoint.json`
   (status, done, in_progress, next_steps, open_questions, replay_commands)
   after every concrete result.

## Status of dependencies at the time of saving

VOIDBUDGET's internal adversary `struct-void-adv` has since returned SOUND
(cosmetic repairs R1-R3; Theorem 4 permits 0.81520 instead of 0.81114 for the
E1V triangle row, total 3.53841, unexplained 1.32283).

## RESUME NOTE (append when relaunching)

You are resuming an interrupted run. Your directory already contains your
previous work: read `checkpoint.json` (if present), your `.tex`, `sv2_*.py`
and `discovery/` first, re-run the replay commands, and continue from
`next_steps`. Do not delete earlier results; add new files or versioned names.
