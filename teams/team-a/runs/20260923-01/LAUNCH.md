# Launching run 20260923-01 (prepared 2026-09-23; LAUNCHED 2026-09-23 by the takeover spawner, ten workers)

## Before launching (spawner checklist)

1. `export PATH="/Library/Developer/CommandLineTools/usr/bin:$PATH"` and work in
   `/Users/lucas/Documents/ChatGPT/maths/17squares-team-a` on `codex/team-a`.
2. `git fetch origin`; compare `origin/main` with the merged `e2db457`. If the
   queue `control/dispatch/team-a.json` changed revision, re-read it and either
   amend `INTAKE.json` (same run, new items) or open a new run with
   `scripts/next_run.py`; record decisions in `PLAN.md`.
3. `git fetch origin codex/team-b`; if Team B's `HANDOFF.md` moved beyond
   `49d4f23`, update the three `xaudit-b-*` briefs' producer commits only if the
   claims changed; the immutable commits already named remain valid inputs.
4. `/opt/homebrew/bin/python3 verification/run_checks.py` must PASS.
5. Clean tree: `git status --short` shows nothing.

## Launch

Use the Workflow tool with the script `launch_workflow.js` in this directory
(plain JavaScript; reads the nine `BRIEF.md` files by directory name). Eight
agents run concurrently on this machine; the ninth queues. Expected wall time
about 60 to 90 minutes for stage 1 plus 20 to 40 minutes for stage 2.
Alternatively launch each worker with the Agent tool using the prompt pattern
in the script (rules block + assignment + directory), and run the stage-2
resolvers/adversaries by hand.

Stage 2 is proof-based: each FAILED/REPAIRABLE audit finding gets ONE
objection-resolver agent whose output is `proof-step-valid`, `repair`,
`counterexample` or `unresolved` (never a vote); each new PROVED /
COMPUTED_RIGOROUS statement of `core-plus-x` or `joint-lp-decide` gets one
non-author adversary. Anything `unresolved` keeps its claim pending.

## After the run (spawner checklist)

1. Re-run every delivered checker (no `timeout` binary: use
   `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 x.py`) and
   confirm regenerated JSON is identical.
2. Fill `OBJECTION_LEDGER.md` of this run (one row per finding, with the
   resolution's derivation or "unresolved"), `FAMILIES.md`, `ROUND_SUMMARY.md`,
   `PROPOSED_SHARED_EDITS.md`; update `teams/team-a/HANDOFF.md` and
   `registry.json`; record MP6/MP7 verdicts in `INTAKE.json` items as delivered.
3. Commit per separable claim (Team A paths only), run `run_checks.py`, push,
   update the draft PR body.
4. If Team B's cross-audit of TEAM-A-R01-STRUCT / RP4O1 has arrived, read it
   from their producer commit and record it in the ledger.

## Environment quirks

System `git` and PATH `python3` may be blocked or too old; use the full paths
above. No TeX engine, no Lean, no numpy/sympy. `kill_plus.py` and
`rcore_check.py` need a candidate JSON argument.
