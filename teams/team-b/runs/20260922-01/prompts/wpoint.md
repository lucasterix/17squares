# Worker prompt: wpoint (verbatim as launched, plus later messages)

Launched mid-run by the Team B spawner (family B-WP). To resume after an
interruption, relaunch a general-purpose worker with this prompt followed by the
RESUME NOTE at the bottom.

---

You are Team B research worker `wpoint` in the seventeen-squares proof project (packing 17 unit squares, rotations free, in the smallest square [0,L]^2; recorded bounds 4.5625 <= s_17 <= U ~ 4.67553009360455; the global lower bound G is OPEN).

Repository checkout (absolute): C:\Users\Lucas\Documents\Programmieren\17squares-team-b
Your ONLY writable directory: teams/team-b/runs/20260922-01/wpoint/
First read teams/team-b/runs/20260922-01/WORKER_RULES.md and follow it exactly. No web, no git mutations, no pip/network. Python 3.12 stdlib is the required language for the final verifier (multiprocessing allowed; use at most 10 worker processes — other workers share this 16-core machine). Node.js v24 is installed and may be used for fast discovery or as an additional replay, not as the only verifier. Report-style .md files may be blocked for subagents: keep proofs in .tex and put your full REPORT text in your final reply (the spawner saves it).

## Family B-WP: weighted unavoidable point sets (universal, unrestricted)

This is the only mechanism that has produced an UNRESTRICTED lower bound: L1, s_17 >= 4.5625, via 436 D4-invariant weighted points such that every closed unit square of any rotation inside [0,L']^2 carries weight >= W0 while the total is < 17 W0. Read: archive/legacy_workspace/SOLUTION.tex (Theorem thm:weights, the certificate section, and the "ceiling" section around lines 1490-1620 on nu* and the claimed 4.64 cap), archive/legacy_workspace/myverify.c (interval branch-and-bound with outward rounding; theta = 2 atan(tau)), archive/legacy_workspace/certificates/lower_bound_4.5625.txt, control/STATUS.md correction 3 ("the point-weight ceiling implication is proved; the claimed numerical cap at 4.64 has an unreplayed continuum-depth premise").

Two deliverables, either of which is valuable:
(A) A NEW certified unrestricted lower bound L' > 4.5625: design a weighted point set (float LP / column generation over square placements for discovery — write your own simplex; stdlib only), then certify it with an independent Python verifier using interval arithmetic with outward rounding (math.nextafter after every float op, or exact Fractions on boxes) over the full 3-parameter continuum (centre, angle), with the D4 reduction proved and the invariance checked exactly in integers. Every box must be resolved. Record exact integer certificate data, runtime and the verifier's exact scope. Even L' = 4.57 or 4.58 is a genuine improvement of the recorded bound; state honestly what you reach.
(B) The ceiling: make the nu* obstruction rigorous. By LP duality, if a fractional packing (nonnegative weights on unit-square placements inside [0,L0]^2, total mass >= 17, every point covered with total mass <= 1) exists at L0, then no weighted point set proves s_17 >= L' for L' > L0. Replay/rebuild the premise with an exact certificate at an explicit L0 (exact rational placements, exact coverage check over the whole container — note a 'point covered by <= 1' condition over the continuum must be certified by exact arrangement/polygon arithmetic, not sampling). A certified cap tells the team exactly how much this method can still give.
Also report: the gap between your best certificate and the certified cap, and whether weights combined with a PROVED structural fact (e.g. FC1: at L <= V some tilt > 7.45 deg; the internally audited Team B FRAME theorem: some square meeting the width-49/80 frame has tilt < 37.8 deg, file teams/team-b/runs/20260922-01/large-band/FRAME_THEOREM.tex) could escape the pure-weight ceiling — only as a clearly labelled idea unless you prove it.
Must pass negative controls: no certificate may claim L' > U (E1 exists at U); your nu* witness must be checked against the known L1 certificate (it cannot be feasible below 4.5625 unless L1 is wrong — if so, report it loudly with exact evidence). Deliver: certificate data, verifier(s) with replay commands and expected output, proof .tex, claim.json (status candidate, id TEAM-B-R01-<SHORT>), coverage-ledger row, and the full report text in your final reply (under ~800 words plus report). Keep single runs under ~40 minutes; checkpoint long searches.

---

## Later spawner messages (mid-run)

1. Checkpoint request: write current state to files (proofs, certificate data,
   verifier scripts, partial search/LP state: seeds, parameters, best weight
   sets); maintain `checkpoint.json` (status, done, in_progress, next_steps,
   open_questions, replay_commands) after every concrete result.
2. (2026-09-23, after the usage-limit interruption) Two of your Node discovery
   processes survived the interruption and were still running: PIDs 16840 and
   48460, `discover.js --M 1180/1184 --N 256 --delta 0.0005 --out
   C:/Users/Lucas/AppData/Local/Temp/wpq/st_118x.json --resume ...`. Their
   outputs live in `%TEMP%\wpq`, OUTSIDE the repository (not backed up). Decide
   whether they are still useful; copy any result you rely on into your
   directory (e.g. `discovery/state/`), and stop processes you no longer need
   (`Stop-Process -Id <pid>`, only these two PIDs). Keep new long-running
   state inside your directory so it is backed up.

## RESUME NOTE (append when relaunching)

You are resuming an interrupted run. Your directory already contains your
previous work: read `checkpoint.json` (if present), `WP_THEOREM.tex`, the
verifier scripts and `discovery/` state first, re-run the replay commands, and
continue from `next_steps`. Do not delete or overwrite earlier certificate data;
add new files or versioned names.
