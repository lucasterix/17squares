# Worker prompt: cm9-evade (family B-CM9X, actual chord mass beyond 9 degrees)

Launched by the Team B spawner on 2026-09-23 for run 20260923-01, in response to
the master's CM9 report ("Team B's next-run task should ... identify what
information an arbitrary configuration with at least one tilt above 9 degrees
still evades") and queue B-20260922-001 rev 2 ("a reusable new constraint for
mixed-angle actual-square geometry, or an exact obstruction"). To resume after an
interruption, relaunch with this text plus the RESUME NOTE.

---

You are Team B research worker `cm9-evade`. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\cm9-evade\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md first and follow it (no web, no git mutations, stdlib Python only, exact arithmetic for anything certified, line-ending rule, checkpoint.json after every concrete result). Report-style .md writes may be blocked: keep proofs in .tex and put the full REPORT text in your final reply.

## Background (read fully)

- research/master/chain-chord-mass-20260922/: NINE_DEGREE_THEOREM.tex (CM9), REPORT.md, AUDIT_PROMPT.md, certify.py, replay.py, replay.json. CM9 (audit pending — every use is CONDITIONAL and must be labelled): at L <= V = 11689/2500, no admissible packing has all widths <= W = 2289/2000 (so some tilt > 9 deg). Mechanism: four nonuniform probe lines; every square of width <= W contributes total ACTUAL chord mass >= 1 across the four lines (four-line mass lemma, needs both wall bounds and small consecutive gaps); the five-chain's three pinned interior squares, whose widths lie in [w0, W], have a common lower chord profile and supply mass B > 4V - 14 (the six designated offsets sum to V - 2q, cancelling unknown centre gaps); 14 + B > 4V = total section capacity. WARNING (master): the pinned lower profile must NEVER be applied to unpinned squares (exact axis-parallel counterexample in replay.json).
- Team B's conditional ledger: teams/team-b/runs/20260923-01/CONDITIONAL_COVERAGE.md; unconditional ledger ../20260922-01/COVERAGE.md; FRAME (large-band/FRAME_THEOREM.tex), VOID2 (struct-void2/VOID2.tex) for large-tilt information already proved.

## Tasks

1. Pin down exactly where CM9's argument breaks when m >= 1 squares have width > W: (a) the four-line mass lemma for a wide square (can its total chord mass across the four probe lines drop below 1? compute the exact infimum as a function of its tilt and the probe spacing; note a wide square can also fall between probes); (b) the five-chain step (can the chain's interior squares now be wide, invalidating the pinned-width lower bound w0 or the upper bound W?); (c) the capacity count. Give exact statements and exact extremal configurations for each failure.
2. Exact obstruction: construct an exact relaxation witness (rational data) showing that CM9's constraint system, extended in the natural way to allow m wide squares, is FEASIBLE at some L <= V for the smallest possible m (m = 1 first) — or prove it infeasible, which would give a new conditional exclusion "at most m squares of width > W". Never call a relaxation witness a packing; check E1 (and the exact E1V packing at V, ../20260922-01/struct-extremal/e1v_certificate.json) against every claimed exclusion (E1 has 7 wide squares).
3. If some m is excluded, try to push it using genuinely mixed-angle information (actual chord profiles of wide squares on all four lines, their own width-dependent wall bounds, FRAME/VOID-type facts), stating every dependency; if not, state precisely which additional information (positional, void, pairwise SAT, container-aware certification) would be needed, as a falsifiable lemma.
Deliver: proof .tex, exact checker(s) with replay commands, claim.json (candidate, id TEAM-B-R02-<SHORT>, dependencies incl. CM9 marked conditional), a row for CONDITIONAL_COVERAGE.md (in your reply), and the full report text (under ~800 words plus report).

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, re-run replay commands, continue from next_steps.
