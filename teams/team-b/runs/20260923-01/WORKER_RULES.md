# Team B worker rules — round 20260923-01

Checkout: `C:\Users\Lucas\Documents\Programmieren\17squares-team-b` (branch
`codex/team-b`, baseline `c91f22d`). Paths below are repository-relative.

## Read first

`AGENTS.md`, `PROBLEM.tex`, `control/STATUS.md` (all ten Corrections),
`control/APPROACHES.md`, `control/claims.json`, `prompts/SPAWNER_TEAM_B.md`,
`templates/REPORT.md`, `templates/claim.example.json`, this round's `PLAN.md`,
and run 20260922-01's `COVERAGE.md`, `FAMILIES.md` (Team B's ledger so far).
Also read `control/MASTER_HANDOFF.md` and `control/dispatch/team-b.json`
(queue revision 2): WP147 is the current priority; master CM9 (audit pending)
claims exclusion of every packing with maximum tilt <= 9 deg.

## Hard rules

1. Sources: original reasoning, computation and files in this repository only.
   No web search/fetch, no connected or external mathematical sources, no other
   projects, no previous conversations.
2. Files: create/modify files only inside your assigned directory
   `teams/team-b/runs/20260923-01/<worker>/ (continued run-01 workers keep their run-01 directory)`. Never edit shared files, other
   workers' directories, Team A paths or `archive/` (immutable evidence).
3. Git: read-only only (`git show`, `git log`, `git diff`). Never commit, add,
   checkout, switch, stash, reset, merge or push. The spawner does all Git.
4. Tools: Python 3.12 standard library only, invoked as `python`. No pip, no
   network. Certificates use `fractions.Fraction` or exact integers, or interval
   arithmetic with a written proof of the enclosure direction. Floats are for
   discovery only and must be labelled so. Never use `python -O`. Keep single
   runs under about 20 minutes; checkpoint long searches. Installed at the
   user's request: MiKTeX 25.12 (`%LOCALAPPDATA%\Programs\MiKTeX\miktex\bin\x64\pdflatex.exe`,
   auto-installs LaTeX packages; build in a temp dir such as `%TEMP%\tb_tex`,
   never commit build products) and Lean 4.34.0 core without Mathlib
   (`%USERPROFILE%\.elan\bin\lean.exe`, `lake.exe`). Compile your `.tex`
   proofs. Never run `lake update`/Mathlib cache fetches or other dependency downloads.
5. Mathematical discipline: every claim states quantifiers, domain, boundary
   conventions (boundary contact allowed, interiors disjoint), dependencies,
   proof, exact replay command and remaining gap. Distinguish actual packings
   from relaxations, and numerical discoveries from continuum certificates.
   Never assume a contact pattern, list of angles, symmetry or proximity to the
   candidate without a proved reduction. RP3/RP4 are NOT accepted; any use is an
   explicit conditional dependency. Do not reassign refuted/blocked lemmas.
6. Mandatory negative control: `V = 11689/2500 = 4.6756 > U ~ 4.67553`, and E1
   (`archive/legacy_workspace/candidate_data.json`, 60-digit data) is an actual
   admissible packing at `U`. So any claimed exclusion "no packing with L <= V in
   domain D" is false if E1 (or any rotation/reflection of it) lies in D. Check
   this for every exclusion you state. Similarly check known relaxation
   witnesses when you claim a relaxation is infeasible.
7. Honesty: an exact counterexample to your own lemma is a valuable result;
   report it as such. Never call partial work a proof, never manufacture
   success, never convert a zero floating objective into a theorem.

## Deliverables and reporting

- Within your first few steps create `REPORT.md` (template sections) in your
  directory, and update it after every concrete result so work survives an
  interruption. The harness has blocked some workers from writing report-style
  `.md` files; if that happens, keep proofs in `.tex`, and put the full
  REPORT/AUDIT text in your final reply so the spawner can save it (do not try
  to circumvent the block).
- Negative-control resource: `lp-branch/e1_rational_at_V.json` is an exact
  rational admissible packing at L = V derived from E1 (independently confirmed
  admissible); likewise `struct-extremal/e1v_certificate.json` (paths under
  `teams/team-b/runs/20260922-01/`).
- Do not commit-style add PDFs or build products; build in `%TEMP%`.
- Proofs in `.md` or `.tex`; exact checkers in `.py` with the replay command and
  expected output documented in `REPORT.md`. A candidate claim gets
  `claim.json` (template schema, status `candidate`, id `TEAM-B-R01-<SHORT>`).
- Keep tool outputs and single file writes moderate in size (an earlier round
  lost two workers who emitted >64k tokens in one response).
- Final reply to the spawner: under ~600 words. Exact statement(s) and domain
  proved; what is certified and how to replay it; what failed, with the exact
  obstruction; the precise remaining gap; which step an adversary should attack
  first. The files are the deliverable, not the chat reply.

## File identity and line endings

Git stores LF (`core.autocrlf=input`); Python on Windows writes CRLF in text
mode. Write text files with `open(path, 'w', encoding='utf-8', newline='\n')`.
Identify inputs by Git commit + path (`git show <commit>:<path>`); if you quote
a SHA-256, hash the committed bytes (`git show <commit>:<path> | sha256sum`).
Hashes quoted in Team B reports before commit `f01df2d` were computed on
Windows CRLF working copies and may not match committed bytes.

## Usage-limit resilience

The session has been interrupted by usage limits twice. Keep `checkpoint.json`
(status, done, in_progress, next_steps, open_questions, replay_commands) in your
directory, updated after every concrete result, and keep any long-running
computation's state inside your directory (never only in `%TEMP%`).

