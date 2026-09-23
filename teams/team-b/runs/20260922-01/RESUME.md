# Team B round 20260922-01 — resume package

Purpose: let a fresh Team B spawner session (after a usage-limit stop, crash or
new day) continue this round without the original conversation. Read this file,
then `../../HANDOFF.md`, `PLAN.md`, `FAMILIES.md`, `COVERAGE.md`, `INTAKE.json`.

## 0. First commands of a resumed session

    cd C:\Users\Lucas\Documents\Programmieren\17squares-team-b   # this clone (Windows)
    git status --short --branch        # expect branch codex/team-b
    git fetch origin
    git log --oneline -5 origin/codex/team-b origin/codex/team-b-wip origin/main
    python verification/run_checks.py  # integrity replay

If this clone is missing, clone the repo, `git switch codex/team-b`, then
recover unreviewed worker files from the WIP backup branch:

    git checkout origin/codex/team-b-wip -- teams/team-b/runs/20260922-01/<worker>

(That writes files only for the named directory; review before committing.)

Then do the run-start gate of `control/dispatch/README.md`: read
`git show origin/main:control/dispatch/team-b.json`, compare with `INTAKE.json`
here, and record any new tasks/revisions (new run directory if starting a new
round; otherwise append to this run's `INTAKE.json`).

## 1. State at the time of writing

- Branch `codex/team-b` pushed; draft PR https://github.com/lucasterix/17squares/pull/1
  (do not merge; master integrates). `origin/main` `e2db457` was merged into
  `codex/team-b` at the clean boundary after the first interruption (`00ceca6`);
  merge later main updates only at a clean boundary with no workers writing.
- Claims (all candidates; each passed an internal non-author Team B adversary;
  offered for Team A cross-audit in `../../HANDOFF.md`): FRAME, HALFVOID,
  MINRED, LPSUPPORT, DTLCOMMON, DTLC (obstruction), VOIDBUDGET. None changes G
  or the recorded bound 4.5625.
- Proposed shared-file edits for master: `PROPOSED_SHARED_EDITS.md` P1-P4.
- Queue task B-20260922-001 (MP6/MP7 reconciliation) adopted by `m5-flow`;
  its continue/redirect/blocked decision is still owed (write it into
  `INTAKE.json` and `PLAN.md` when m5-flow reports). B-20260922-002 delivered
  (see INTAKE.json evidence list).

## 2. Workers running when this was written (may have been interrupted)

| Worker | Family | Prompt (verbatim) | Directory | When it returns |
|---|---|---|---|---|
| `m5-flow` | B-M5 (conditional on RP4; reconcile MP6/MP7) | `prompts/m5-flow.md` | `m5-flow/` | replay certificates; transcribe REPORT.md; record B-20260922-001 decision; launch non-author adversary checking conditional dependencies and the coverage difference vs RP4/MP6/MP7 |
| `wpoint` | B-WP weighted points (universal bound / nu* cap) | `prompts/wpoint.md` | `wpoint/` | replay verifier (may be long: run in background); adversary must re-derive the D4 reduction, outward rounding, box coverage, and check any cap witness exactly; a new L' > 4.5625 would be the first improvement of the unrestricted bound — highest scrutiny |
| `struct-void2` | B-STRUCT void budget (inner-corner + different-tilt interface lemmas) | `prompts/struct-void2.md` | `struct-void2/` | replay; adversary on the new lemmas + non-double-counting + E1V regional caps |
| `dtl-offset` | B-DTLC reopened (sign-aware offset two-line rules) | `prompts/dtl-offset.md` | `dtl-offset/` | replay; adversary on rule validity (sign conventions, open chords) and continuum witness/certificate checks |

A worker that was interrupted has lost its conversation but not its files. To
resume one: launch a general-purpose agent with the prompt file's text plus its
RESUME NOTE. Workers were asked to keep `checkpoint.json` in their directory
(status, done, in_progress, next_steps, open_questions, replay_commands).

### Resumption log

- 2026-09-23T00:04:11+00:00: resumed after the usage-limit stop; the four workers above were
  relaunched from their prompt files with the RESUME NOTE; `origin/main` merged
  at the clean boundary (`00ceca6`); two Team A cross-audits added:
  `xaudit-a-struct` (`prompts/xaudit-a-struct.md`, review worktree
  `../17squares-review-a-struct` @ `70ac1e45`) and `xaudit-a-rp4o1`
  (`prompts/xaudit-a-rp4o1.md`, `../17squares-review-a-rp4o1` @ `dc6dba0d`).
  When a cross-audit returns: replay, save AUDIT.md, record the verdict in
  `../../HANDOFF.md` (audits Team B owes) and in a Team B PROPOSED edit for
  master; do not edit Team A files.

- 2026-09-23 (later): delivered and audited since resumption: struct-void2 (VOID2,
  SOUND-WITH-REPAIR), dtl-offset (DTLOFF, witnesses/theorems SOUND, scope limited
  to container-free rules), cross-audits xaudit-a-struct and xaudit-a-rp4o1.
  New worker `dtl-wall` (`prompts/dtl-wall.md`): container-aware two-line rules.
  Still running: `m5-flow`, `wpoint`, `dtl-wall`. All adversary prompts of this
  phase are saved in `prompts/*-adv.md`.

- 2026-09-23 (run 20260923-01 and intake-v3): running workers and their prompt
  files (all under `../20260923-01/prompts/` unless stated): `cons-free`
  (`cons-free.md`, delivered `1908b1a`), `cons-assembly` (`cons-assembly.md`),
  `cons-sym` (`cons-sym.md`), `h16` (`h16.md`), and
  the WP147 wording follow-up `wpoint` (`wpoint-wp147-wording.md`; writes only
  new versioned files in `20260922-01/wpoint/`; pinned files stay byte-identical).
  Delivered and committed: cons-e1local (`bbbf6ce`), CM9X + adversary, TRANSINT +
  adversary, WP147 (Team A cross-audit complete). Relaunch any interrupted
  worker from its prompt file plus the RESUME NOTE; planning-wave records are in
  `../20260923-01/PLAN.md` and `../20260923-intake-v3/INTAKE.json`.

- 2026-09-23T14:13:36Z: third usage-limit stop; `h16`, `cons-assembly`, `cons-sym` relaunched in
  one resumable workflow together with `h16-adv`, the construction replay checks
  and the WP147 v2 cosmetic fix (details and prompts: `../20260923-01/PLAN.md`,
  section "Resumption after the third usage-limit stop").

## 3. Adversary prompt pattern (used for every candidate this round)

"You are Team B adversarial worker `<worker>-adv` ... Your ONLY writable
directory: teams/team-b/runs/20260922-01/<worker>-adv/. First read
WORKER_RULES.md ... Task: break candidate <ID> (you did not author it). Objects:
<files>. Do NOT import the producer's code; write your own exact checkers.
Attack, in order: <the producer's own 'attack first' list>, exact constants,
E1 negative control (E1V: struct-extremal/e1v_certificate.json;
lp-branch/e1_rational_at_V.json), try to construct an exact counterexample.
Verdicts per item: SOUND / SOUND-WITH-REPAIR (exact repaired statement) /
FALSE (exact counterexample). Final reply under ~600 words plus full audit
text." After it returns: replay its checkers, save AUDIT.md (transcribe if the
harness blocked the write), add an `internal_adversary` block to the producer's
`claim.json` (never rewrite the original statement; add `*_as_repaired` fields),
update `FAMILIES.md`, `COVERAGE.md`, `../../HANDOFF.md`, `../../registry.json`,
run `python verification/run_checks.py`, commit only Team B paths (exclude
PDFs), push `codex/team-b`.

## 4. WIP backup (unreviewed)

`teams/team-b/tools/wip_snapshot.sh` snapshots this run directory (all worker
files, tracked or not, excluding PDFs/ignored/huge files) to the separate branch
`origin/codex/team-b-wip` via a temporary index: it never touches HEAD, the real
index, the working tree or `codex/team-b`, and pushes fast-forward only. The
original session ran it every 10 minutes in a background loop:

    for i in $(seq 1 36); do sleep 600; bash teams/team-b/tools/wip_snapshot.sh >> "$TEMP/team_b_wip_snapshots.log" 2>&1; done

WIP snapshots are not claims and not reviewed; only `codex/team-b` (PR #1) is.

## 5. Environment quirks learned this round (Windows host)

- Python 3.12 stdlib only; Node v24 available (discovery only); MiKTeX
  pdflatex at `%LOCALAPPDATA%\Programs\MiKTeX\miktex\bin\x64`; Lean 4.34.0 core
  (no Mathlib; do not fetch).
- Subagents are often blocked from writing report-style `.md` files
  (REPORT.md, sometimes AUDIT.md). The spawner transcribes the worker's final
  reply into the file and states that provenance in the file.
- Git Bash heredocs collapse `\\` to `\`: do not write backslashes (LaTeX
  `\ref`, JSON escapes) through a bash heredoc; use the Edit/Write tools or
  `chr(92)` in Python.
- Git Bash path conversion mangles `':(exclude)...'` pathspecs; avoid them.
- Line endings: git stores LF (`core.autocrlf=input`); Windows Python text
  mode writes CRLF; identify files by commit + path, hash committed bytes.
- A lone CR byte inside a text file makes git treat it as binary for EOL
  conversion (it then keeps CRLF in the commit).
