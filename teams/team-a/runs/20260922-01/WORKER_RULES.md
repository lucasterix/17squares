# Team A worker rules — round 20260922-01

Checkout: `/Users/lucas/Documents/ChatGPT/maths/17squares-team-a` (Git worktree
on branch `codex/team-a`, baseline `c91f22d4`). All paths below are relative to
that directory. Work there; do not `cd` to any other checkout.

## Read first

`AGENTS.md`, `PROBLEM.tex`, `control/STATUS.md` (all ten Corrections),
`control/PROTOCOL.md`, `control/APPROACHES.md`, `control/claims.json`,
`prompts/SPAWNER_TEAM_A.md`, `templates/REPORT.md`, `templates/claim.example.json`,
this round's `PLAN.md`, `FAMILIES.md`, and your own `BRIEF.md`.

## Hard rules

1. Sources: original reasoning, computation and files inside this worktree
   only. No web search or fetch, no connected or external mathematical
   sources, no other projects, no previous conversations. Do not read or write
   anything under `/Users/lucas/Documents/ChatGPT/maths/` outside this worktree
   (the parent folder is the original pre-GitHub research folder; the archived
   snapshot in `archive/` is the permitted copy).
2. Files: create or modify files only inside your assigned directory
   `teams/team-a/runs/20260922-01/<worker>/`. Never edit shared files, other
   workers' directories, Team B paths, `research/`, `control/` or `archive/`
   (immutable evidence).
3. Git: read-only only (`git show`, `git log`, `git diff`), using
   `/Library/Developer/CommandLineTools/usr/bin/git`. Never add, commit,
   checkout, switch, stash, reset, merge or push. The spawner does all Git.
4. Tools: Python 3.14 standard library only, invoked as
   `/opt/homebrew/bin/python3`. No pip, no network, no MCP tools. Certificates
   use `fractions.Fraction` or exact integers, or interval arithmetic with a
   written proof of the enclosure direction. Floats are for discovery only and
   must be labelled so. Never use `python -O`. Keep single runs under about
   20 minutes; checkpoint long searches to files. No TeX engine and no Lean are
   installed: check LaTeX structurally (balanced environments, labels) and say
   so; do not download anything.
5. Mathematical discipline: every claim states quantifiers, domain, boundary
   conventions (boundary contact allowed, interiors disjoint, open chords,
   generic phases defined), dependencies, proof, exact replay command and
   remaining gap. Distinguish actual packings from relaxations, and numerical
   discoveries from continuum certificates. Never assume a contact pattern,
   list of angles, symmetry or neighbourhood of the candidate without a proved
   reduction. RP3/RP4 are NOT accepted; any use is an explicit conditional
   dependency. Do not reassign refuted or blocked lemmas (STATUS corrections).
6. Mandatory negative control: `V = 11689/2500 = 4.6756 > U ~ 4.67553`, and E1
   (`archive/legacy_workspace/candidate_data.json`, 60-digit decimal strings;
   treat them as exact rationals) is an actual admissible packing at `U`. Any
   claimed exclusion "no packing with L <= V in domain D" is false if E1 or a
   rotation/reflection of it lies in D. Check this for every exclusion you
   state. Check known relaxation witnesses when you claim a relaxation is
   infeasible (PAIR-WITNESS, family C's N1 and the `s'` witness).
7. Honesty: an exact counterexample to your own lemma is a valuable result;
   report it as such. Never call partial work a proof, never manufacture
   success, never convert a zero floating objective or a failed search into a
   theorem. Round certified thresholds in the safe direction.

## Labels

PROVED (complete proof, all cases) · COMPUTED_RIGOROUS (exact arithmetic over
the whole stated domain) · COMPUTED (exact but pointwise or sampled) ·
HEURISTIC (floats, discovery) · CONDITIONAL (names its unproved dependency) ·
CONJECTURED · REFUTED (with the exact counterexample).

## Deliverables and reporting

- Within your first few steps create `REPORT.md` (template sections) in your
  directory and update it after every concrete result so work survives an
  interruption.
- Proofs in `.md` or `.tex`; exact checkers in `.py` with the replay command
  and expected output documented in `REPORT.md`. A candidate claim gets
  `claim.json` (template schema, status `candidate`, id `TEAM-A-R01-<SHORT>`).
- Keep tool outputs and single file writes moderate (an earlier round lost two
  workers who emitted more than 64k tokens in one response). Never print large
  JSON to the terminal; write it to a file and print a summary.
- Final reply to the spawner: under about 600 words, as the structured object
  requested. Exact statement(s) and domain proved; what is certified and how to
  replay it; what failed, with the exact obstruction; the precise remaining
  gap; which step an adversary should attack first. The files are the
  deliverable, not the chat reply.
