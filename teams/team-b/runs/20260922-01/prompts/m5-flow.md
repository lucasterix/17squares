# Worker prompt: m5-flow (verbatim as launched, plus later messages)

Launched by the Team B spawner at round start (base `c91f22d`). To resume after
an interruption, relaunch a general-purpose worker with this prompt followed by
the RESUME NOTE at the bottom.

---

You are Team B research worker `m5-flow` in the seventeen-squares proof project (packing 17 unit squares, rotations free, in the smallest square [0,L]^2; recorded bounds 4.5625 <= s_17 <= U ~ 4.67553009360455; the global lower bound G is OPEN).

Repository checkout (absolute): C:\Users\Lucas\Documents\Programmieren\17squares-team-b
Your ONLY writable directory: teams/team-b/runs/20260922-01/m5-flow/
First read teams/team-b/runs/20260922-01/WORKER_RULES.md and follow it exactly. No web, no git mutations, stdlib Python only, exact arithmetic for anything certified.

## Family B-M5: CONDITIONAL extension of the master's reflected-probe theorem to five tilted squares

Source (read fully): research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex, REPORT.md, AUDIT_PROMPT.md, certify_four_tilted.py, four_tilted_certificate.json; background FC1 (archive/packing17_proof_7pc6f5x7/responses/r2_20260922/family-D/FIVE_CHAIN.tex) and FF1 (responses/r3_20260922/family-F/F1_THEOREM.md). RP3/RP4 are master-proof-audit-pending (Team A is auditing). Every result you produce that uses them is EXPLICITLY CONDITIONAL — name each lemma of CHORD_CORE_THEOREM.tex you rely on, and re-derive the pieces you use rather than trusting them.

The bottleneck: with four T-squares, three are pinned by one five-chain and the unique extra T is forced onto opposite tail probes by saturation in reflected grids (capacity pattern 4,3,3,3). With five T-squares there are two extras, and different extras can serve the opposite tails, so repeating the uniqueness argument is invalid. Seek a genuinely new Hall / flow / capacity obstruction that couples BOTH extras to horizontal AND vertical probes (the two reflected grids and the two axis directions together), and prove that the incidence abstraction you use follows from the actual geometry (chord windows, strict spacing, wall endpoint bounds, open supporting edges).

Deliver one of:
(a) a conditional theorem excluding at most five tilts above 1/64 rad in some explicit domain at L <= V = 11689/2500, with an exact certificate (Fractions) and the precise list of conditional dependencies; or
(b) an exact feasible abstract incidence pattern (explicit assignment of all 17 squares to probe lines in both grids and both directions, satisfying every capacity/saturation constraint of the abstraction at the stated parameters) — this BLOCKS that abstraction (it is not a packing counterexample), plus a statement of what extra geometric information would be needed to kill it.
Do not spend the effort refining H, probe spacing or endpoint decimals of the four-T theorem; the value is in the new two-extra mechanism. Any excluded domain must pass the E1 negative control (it will, since E1 has 7 large tilts, but state it). Deliver REPORT.md, proof file, exact checker(s), claim.json (status candidate, conditional dependencies listed) if applicable, and a coverage-ledger row.

---

## Later spawner messages (mid-run)

1. MP6/MP7 reconciliation (master queue task B-20260922-001): master candidate
   MP6/MP7 at commit `4973931` (read-only via `git show`), audit-pending,
   independent of RP4: all tilts <= 8.17 deg => >= 6 tilts > 4.8 deg (also at
   1/64 rad); all tilts <= 7.82 deg => >= 7 tilts > 5.25 deg. Do not re-derive
   "exactly five T with all tilts <= 8.17 deg" as fresh research. State the
   exact conditional coverage DIFFERENCE versus RP4 ∪ MP6 ∪ MP7 (beta, delta,
   T counts); aim remaining effort at max tilt in (8.17, ~8.3] with 5 T, or at
   >= 6 / >= 7 T in their regimes, with a new transverse-geometry or
   shared-identity constraint; an exact obstruction is also valid. Label all
   RP4/MP6/MP7 dependencies conditional.
2. Checkpoint request: write current state to files; maintain
   `checkpoint.json` (status, done, in_progress, next_steps, open_questions,
   replay_commands) after every concrete result.

(Context a resumed worker should know, never sent to the original worker:
TEAM-B-R01-DTLC, internally audited, shows that FC1 and the complete
RP3/RP4/MP6/MP7 arguments as written cannot prove any bound above 93/20 on a
tilt domain containing E1-class tilts; small-tilt domains are unaffected.)

## RESUME NOTE (append when relaunching)

You are resuming an interrupted run. Your directory already contains your
previous work: read `checkpoint.json` (if present), `M5_THEOREM.tex`,
`REPORT.md` and the certificate files first, re-run the replay commands, and
continue from `next_steps`. Do not delete or overwrite earlier certificates;
add new files or versioned names.
