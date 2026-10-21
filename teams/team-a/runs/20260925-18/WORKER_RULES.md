# Team A worker rules: run 20260924-04 (inherits run 20260923-01's rules; amendments below)

Checkout: `/Users/lucas/Documents/ChatGPT/maths/17squares-team-a` (Git worktree
on branch `codex/team-a`; baseline `c91f22d4`, `origin/main` `e2db457` merged).
All paths are relative to that directory. Work there; do not `cd` elsewhere.

## Read first

`AGENTS.md`, `PROBLEM.tex`, `control/STATUS.md` (all Corrections),
`control/PROTOCOL.md`, `control/APPROACHES.md`, `control/claims.json`,
`control/dispatch/team-a.json`, `prompts/SPAWNER_TEAM_A.md`,
`templates/REPORT.md`, `templates/claim.example.json`, this run's `PLAN.md`,
`FAMILIES.md`, `../20260922-01/OBJECTION_LEDGER.md`, and your own `BRIEF.md`.

## Hard rules

1. Sources: original reasoning, computation and files inside this worktree only
   (including remote-tracking refs read with `git show`). No web search or
   fetch, no connected or external mathematical sources, no other projects, no
   previous conversations, no MCP tools. Do not read or write anything under
   `/Users/lucas/Documents/ChatGPT/maths/` outside this worktree.
2. Files: create or modify files only inside your assigned directory
   `teams/team-a/runs/20260924-04/<worker>/ (continuing workers: their existing run-03 directory)`. Never edit shared files, other
   workers' directories, Team B paths, `research/`, `control/`, `scripts/`,
   or `archive/`.
3. Git: read-only only (`git show`, `git log`, `git ls-tree`, `git diff`) with
   `/Library/Developer/CommandLineTools/usr/bin/git`. Never fetch, add, commit,
   checkout, switch, stash, reset, merge or push. Read Team B inputs from the
   immutable producer commits named in your brief:
   `git ls-tree -r --name-only <commit> teams/team-b/runs/20260922-01/<dir>/`
   and `git show <commit>:<path>`. Never check out `codex/team-b`.
4. Tools: Python 3.14 standard library only, invoked as
   `/opt/homebrew/bin/python3`. No pip, no network. Certificates use
   `fractions.Fraction` or exact integers, or interval arithmetic with a written
   proof of the enclosure direction. Floats are for labelled discovery only.
   Never `python -O`. There is no `timeout` binary (use
   `perl -e 'alarm shift; exec @ARGV' SECONDS cmd`). Keep single runs under
   about 20 minutes and checkpoint long searches to files. No TeX engine, no
   Lean: check LaTeX structurally and say so.
5. Mathematical discipline: every claim states quantifiers, domain, boundary
   conventions (interiors disjoint, boundary contact allowed, open chords,
   generic phases defined), dependencies, proof, exact replay command and
   remaining gap. Distinguish actual packings from relaxations and continuum
   certificates from samples. Conditional dependencies must be named
   explicitly: RP3/RP4 are Team-A-audited SOUND but NOT master-accepted;
   MP6/MP7 are unaudited; TEAM-A-R01-STRUCT and TEAM-A-R01-RP4O1 are
   candidates. Do not reassign refuted or blocked routes (`FAMILIES.md`).
6. Objections and audits: an objection you raise must name the exact step,
   give your own derivation, and come with either a proposed repair or a
   counterexample attempt; an objection you resolve must be resolved by a
   proof, an explicit repair or a certified counterexample, never by agreeing
   or disagreeing with other reviewers. If you cannot resolve it, say
   "unresolved" and the dependent claim stays pending. Do not import the
   producer's checkers as evidence; you may read and run them on a copy for
   information, and you must disclose that.
7. Mandatory negative control: `V = 11689/2500 > U`, and E1
   (`archive/legacy_workspace/candidate_data.json`, 60-digit decimals as exact
   rationals; also Team B's exact rational packings at `L = V`,
   `git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json`)
   is an actual admissible packing. Any claimed exclusion at `L <= V` must not
   contain it. Check known relaxation witnesses (PAIR-WITNESS, N1, the `s'`
   witness, run-01 `NCORE_r1`) when you claim a relaxation is infeasible.
8. Honesty: an exact counterexample to your own lemma is a result. Never call
   partial work a proof, never convert a failed search or a zero floating
   objective into a theorem, round certified thresholds in the safe direction.

## Labels

PROVED · COMPUTED_RIGOROUS · COMPUTED · HEURISTIC · CONDITIONAL (names its
unproved dependency) · CONJECTURED · REFUTED (with the exact counterexample).

## Deliverables and reporting

- Create `REPORT.md` (template sections) early and update it after every
  concrete result. Proofs in `.md` or `.tex`; exact checkers in `.py` with the
  replay command and expected output in `REPORT.md`; a candidate claim gets
  `claim.json` (id `TEAM-A-R02-<SHORT>`, status `candidate`).
- Keep tool outputs and file writes moderate; never print large JSON.
- Final reply: the structured object requested by the spawner, under about
  600 words of prose fields. The files are the deliverable.

## Amendments for run 20260923-02

- Master inputs for CM9 and WP147 are read with
  `/Library/Developer/CommandLineTools/usr/bin/git show 04b96a7:<path>` (`git ls-tree -r --name-only 04b96a7 research/master/`).
  `origin/main` is NOT merged into this checkout.
- CM9 is unaudited; use it only as the object of audit. WP147 is a Team B
  candidate; the frozen producer inputs are pinned by sha256 in
  `research/master/wp-review-20260923/PROVENANCE.json` at `04b96a7`.
- Use at most two processes (CPUs are shared).
- If the harness refuses a `.md` write, write `.txt`; your structured output
  must contain the full report text in any case.

## Amendments for run 20260923-03

- Objective: outcome-open (`git show ba22bc4:control/RESEARCH_PROGRAM.md`).
  Never assume E1 is optimal. A certified packing below U would refute G.
- Master inputs: `git show 00050cf:research/master/open-search-20260923/<file>`.
  Team B's repaired WP147 producer: `git show 65d74da:teams/team-b/runs/20260922-01/wpoint/<file>`
  (`git ls-tree -r --name-only 65d74da teams/team-b/runs/20260922-01/wpoint/`).

## Amendments for run 20260923-04 (queue revision 4, `be99299`)

- Master-ACCEPTED (canonical registry): WP147 (s_17 >= 147/32), CM9 (some unsigned
  tilt > 9 deg at L <= V), F15 via Route I-X (no packing at L <= V has fifteen
  tilts <= 1/64), and the analytic RC1. The interval is 147/32 <= s_17 <= U.
  The RP3/RP4 and MP6/MP7 numeric domains lie inside CM9.
- Candidates (label CONDITIONAL): C14-TOK, C14X (W14/X14/G14), C13-TOK,
  RD-EXT, the Team B H16-R3 (Team A cross-audit SOUND; awaiting master), S1,
  S2, W+.
- A new area/zone or count result must add an explicit domain OUTSIDE the
  accepted CM9 cube (all tilts <= 9 deg). Decimals inside that cube are not
  coverage.
- Continuing an interrupted worker: read your directory's INTERRUPTED.md,
  your own partial files and logs; continue and do not restart completed
  jobs. Keep the directory; add to it.
- Master inputs: `git show be99299:<path>`, `git show 4c58761:research/master/state-review-20260923/<file>`.

## Amendments for run 20260924-01 (queue revision 5, `eb7d432`)

- Also master-ACCEPTED now: H16-R3 (second-largest unsigned tilt > 5.79 deg at
  L <= V), the scoped C14 analytic foundations (MASTER_LEMMAS.tex), and the
  twelve orbit-20 point certificates. The FULL C14 continuum is NOT closed.
- Master inputs: `git show f2ed548:research/master/h16-c14-review-20260923/<file>`.

## Amendments for run 20260924-02 (queue revision 6, `14a1856`)

- Master inputs: `git show 1184c11:research/master/new-routes-20260924/<file>` (MOM family, centre-capacity). The master's two arithmetic formulations are NOT independent authorship; floating power iterations only select a polynomial.

## Amendments for run 20260924-03 (queue revision 7, `c5e9ba0`): EXT461

- SOURCE POLICY CHANGE: public primary research is authorized
  (`git show c5e9ba0:control/SOURCE_POLICY.md`). Cite authors, record the reading
  depth, pin revisions. Evidence levels are separate (public release, author
  verification, our partial checks, our full acceptance, master acceptance).
- EXT461 workers may READ the acquired external repository at
  `/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/ext461/repo` (pinned a499e2c7), `/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/ext461/exact_parent_side_scan.js`, and use the
  venv `/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/ext461/.venv` (Python 3.12.13, pinned numpy/numba/llvmlite). This is the
  ONLY place outside the worktree you may read. Write external run outputs under
  `/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/ext461/runs/<worker>/`, and copy only SMALL summaries and hashes into your
  team directory. Do not copy external archives or large files into the
  repository.
- No network access during execution. Acquisition is already done
  (`ext461-acquisition/ACQUISITION.md`). `prepare_secondary.py` must be run
  with `--source /private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/ext461/exact_parent_side_scan.js`.
- Node.js is v26.0.0 locally (the release recorded 25.6.1): record this.
- The master triage (`git show ed0775d:research/master/literature-review-20260924/`)
  is NOT a verifier for your purposes. The jlevy review is informative only.

## Amendments for run 20260925-08 (queue revision 34, `a0672b0`): global candidate 4.6198
- The candidate s_17 > 23099/5000 is master-authored on external weights. Team A workers here are NON-AUTHORS.
- The spawner's full replay uses 2 CPU processes. Worker compute stays small: one process, exact spot checks only.
- A timeout or cap means INCOMPLETE, never PASS. Numeric agreement is not a proof audit.

## Amendments for run 20260925-12 (queue revision 38, `0f87e23`): WALL-SHADOW audit (A-025)
- The current accepted interval is 23099/5000 < s_17 <= U (EXT46198, accepted-master-audited).
- WALL-SHADOW and WALL-SHADOW-462-CEILING are master-authored. Team A workers are NON-AUTHORS.
- **HARD CAPS for the whole assignment:** 20 elapsed minutes and 2 aggregate CPU minutes.
  - Each worker keeps its own computation under 30 CPU-s, in one process.
  - Record `date -u` at your start and at your end.
- No full sweep, no production shadow scan, no solver campaign, no 4.62 target work.
- Read the theorem BEFORE the author's numerical controls. Finite controls are not a continuum proof.

## Amendments for run 20260925-13 (queue revision 39, `36ab10e`): TRIANGLE-AREA audit (A-026)
- TRIANGLE-AREA is master-authored (master-proof-audit-pending). Team A workers are NON-AUTHORS.
- SHORT-NEIGHBOUR is accepted-master-audited and may be cited. WALL-SHADOW and WALL-SHADOW-462-CEILING are now accepted, in their scoped form.
- **TOTAL caps for the whole assignment:** 40 elapsed minutes, 3 aggregate CPU minutes, and at most 2 CPU processes at once. These are total assignment caps, not additive worker budgets.
  - tri-reduction and tri-closures may each run at most ONE small exact process (<= 40 CPU-s each).
  - tri-global runs NO computation (analysis only).
  - Resolvers: <= 15 CPU-s each.
  - Record `date -u` at start and at end.
- Read TRIANGLE_PORTS.tex and REPORT.md BEFORE check_formulas.py and CHECKS.json.
- No global mesh, no large nonlinear search, no interval tree, no triangulation census, no rerun of the old 48-start triangle search, no application campaign.
- An objection that needs more than the cap is frozen with its exact status. There is no automatic reset.

## Amendments for run 20260925-14 (queue revision 40, `9f56007`): BOUNDARY-TRANSFER audit (A-027)
- TRIANGLE-AREA is now accepted-master-audited. Cite it; do NOT repeat its eight-branch audit.
- BOUNDARY-TRANSFER is master-authored (master-proof-audit-pending). Team A workers are NON-AUTHORS.
- **TOTAL caps for the whole assignment** (auditors, resolvers and adversaries together): 40 elapsed minutes, 3 aggregate CPU minutes, at most 2 CPU processes at once.
  - xfer-clip: at most one exact process, <= 40 CPU-s.
  - xfer-pairing: at most one exact process, <= 30 CPU-s.
  - xfer-delaunay: NO computation.
  - Resolvers: <= 15 CPU-s each. Adversaries: <= 10 CPU-s each.
  - Record `date -u` at start and at end.
- Read the NEW sections of BOUNDARY_TRANSFER.tex (from "A clipped cotangent inequality" on, line ~474) BEFORE check_transfer.py and TRANSFER_CHECKS.json.
- **Out of scope:** the wall-frame theorem and the boundary-edge penalty (Team B audits them). Do not try to prove the missing global boundary estimate.
- No nonlinear scan, triangulation census, interval tree, E1 sweep or application campaign. A cap leaves an explicit unresolved item; there is no reset.

## Amendments for run 20260925-16 (queue revision 42, `2a892cb`): ALIGNMENT-RIGIDITY audit (A-028)
- BOUNDARY-TRANSFER and BOUNDARY-APEX are now accepted-master-audited. The base of ALIGNMENT_RIGIDITY.tex up to line ~861 (everything before "New candidate: equality forces a common orientation") is ADMITTED: cite it, do not re-audit it.
- ALIGNMENT-RIGIDITY (ALIGNMENT_SECTION.tex = ALIGNMENT_RIGIDITY.tex from line 862) is master-authored and master-proof-audit-pending. Team A workers are NON-AUTHORS.
- **ONE SHARED CAP for the whole assignment:** 45 elapsed minutes, 3 aggregate CPU minutes, at most 2 CPU processes. It covers analysts, resolvers, adversaries and spawner replays.
  - rig-eq-branches and rig-cap may each run at most ONE small exact process (<= 30 CPU-s each).
  - rig-eq-geom and rig-compact run NO computation.
  - Resolvers and adversaries run NO computation (exact hand arithmetic only).
  - Record `date -u` at start and at end.
- Short exact controls only AFTER the argument is written. Never inspect check_alignment.py or ALIGNMENT_CHECKS.json before your own analysis.
- No global mesh, optimum campaign, parameter ladder, old SI4 job or solver call. At the cap, preserve the exact gap; no retry.

## Amendments for run 20260925-18 (queue revision 44, `8e161af`): A-029 audit (ANGLE-COST, PARALLEL-CAP, CAP-LINEAR-OBSTRUCTION)
- Now accepted-master-audited: ALIGNMENT-RIGIDITY (ADMITTED_RIGIDITY.tex), CLIPPED-ETA, and the B-014 residual cut (Z_CUT). Cite them; do not re-audit.
- The objects are `NEW_GEOMETRY_SECTION.tex`, sections "explicit orientation bound" (line 62 on), "exact compensation for parallel caps" (169 on) and "Why the parallel hypothesis cannot be dropped" (261 on). The same text is at GEOMETRIC_CONTINUATION.tex lines 1415 onward, with full context. These are master-authored and master-proof-audit-pending.
- **OUT OF SCOPE:** the strip-cut theorem (lem:stripcapacity, thm:stripcut); Team B audits it.
- **ONE SHARED CAP for the whole task:** 45 elapsed minutes, 3 aggregate CPU minutes, at most 2 CPU processes. It covers workers, resolvers, adversaries and spawner replays.
  - cost-angle and cost-linear may each run at most ONE small exact process (<= 30 CPU-s), and only AFTER their written derivation.
  - cost-pcap, resolvers and adversaries run NO computation.
  - Record `date -u` at start and at end.
- Derive statements independently first. Do NOT open REPLAY.json or the master's checker before your derivation is written.
- No mesh, angle ladder, construction solver or old full replay. The four-square 1/8 gain and the E1V count of 15 are local/consistency controls, NOT scalar bounds.
