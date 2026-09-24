# Worker prompt: iface — independent inter-component interface mechanism (B-20260924-011, stage 1)

Queue task B-20260924-011 (rev 1 at `a47d209`, rev 2 at queue revision 22 `7779d0f`).
Master briefs: `research/master/short-neighbour-20260924/TEAM_B_NEXT.md` and
`research/master/watchdog-review-20260924-06/TEAM_B_NEXT.md`. Launched by the
Team B spawner on 2026-09-24. To resume, relaunch with this text plus the RESUME
NOTE.

---

You are Team B research worker `iface`. You are an analytic worker; this is a bounded design gate, not a coverage campaign.

Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-07\iface\ .

Rules:
- Read teams/team-b/runs/20260923-01/WORKER_RULES.md and teams/team-b/runs/20260924-02/WORKER_RULES_ADDENDUM_rev7.md. Public web reading is allowed; no downloads.
- No git mutations. Read master files with `git show origin/main:<path>`.
- Stdlib Python with exact arithmetic (Fractions / exact algebraic), explicit raises, never -O, newline='\n'.
- Write checkpoint.json within your first 15 minutes and keep it updated.
- If .md/.tex writes are blocked, put the full text in your final reply.

INDEPENDENCE (mandatory): do NOT read anything under `research/master/centre-stars-20260924/` or `research/master/centre-stars-followup-20260924/`, or any NOTCH material, before your MECHANISM.md is written and recorded in checkpoint.json. The master wants your own mechanism first. A later stage compares it with the NOTCH theorem.

Inputs you may use:
- `research/master/short-neighbour-20260924/` (REPORT.md, SHORT_NEIGHBOURS.tex, CHECKS.json; the SHORT-NEIGHBOUR theorem is master-admitted).
- `research/master/structural-admission-20260924/LATE_DELIVERIES.md`.
- `research/master/joint-model-20260924/`: WITNESS.json / WITNESS_SIMPLE.json (the exact joint witness at L = 2337/500 < U), REPORT.md, ADAPTIVE_CORE.tex, JOINT_CEILING.tex. Both are admitted.
- `control/STATUS.md`, `control/claims.json` for accepted scopes: ATC, SHARED-ANGLE, WALL-ADAPTIVE-CORE, ROTATION-ARC, FREE-SQUARE-Q4, ORIENTATION-PATH, SHORT-NEIGHBOUR, JOINT-CEILING.
- E1V: `teams/team-b/runs/20260922-01/struct-extremal/e1v_certificate.json` or the master's `research/master/spatial-structure-20260924/inputs/e1v.json`.
- Team B's E1 contacts: `teams/team-b/runs/20260923-02/e1-contacts/`.

Question (the master's brief): independently develop ONE concrete inter-component invariant or shared geometric inequality with a provable, noncircular domain.
- Mandatory adversarial control: the joint witness. Its six short-neighbour components are {0,3,4,5,7,8,13}, {1}, {2,6,9,15}, {10}, {11,12,16}, {14}.
  - Each component is a genuine legal subpacking in the container.
  - All ten overlaps cross components.
  - So a component-only necessary condition cannot reject it.
- Your inequality must use geometry that couples components. Examples: full corner geometry across components, shared transversals, component convex hulls, union constraints, or something altogether different.
- It must exclude the joint witness, or, if not, you must record exactly why not.
- It must retain legal E1V exactly.
- Distinguish genuinely new information from the already accepted shared-angle / wall-core / all-chord / distance-angle tests. Show that the witness passes those, or cite where this is established.

Do NOT:
- assume E1's seven-member cluster or six-component partition is universal;
- rename full SAT or a global missing lemma as progress;
- launch a numerical skeleton/coverage census;
- re-solve component interiors;
- increase any cap after an inconclusive result.
A single tiny exploratory computation (<= 5 CPU-min, discovery only) is allowed to find the first candidate inequality. Its outputs are not evidence.

Deliverables (stage 1):
1. MECHANISM.md: the proposed inequality in one paragraph, with exact quantifiers, domain, boundary conventions (closed squares, contacts allowed) and dependencies.
2. INTERFACE.tex: the lemma with a COMPLETE proof, full English, compiled in %TEMP%.
3. An exact control script (own code) showing:
   - the joint witness: its verdict under your lemma, as a whole or on its centre neighbourhood;
   - E1V: retained;
   - at least one contact/degenerate legal control.
4. A named consumer with inputs that are actually available in an unresolved class (explicitly assess k = 7), or an exact counterexample to your first proposed strengthening, or the explicit remaining mathematical gap.
5. REPORT.md per control/RESULT_REVIEW.md:
   - validity stage;
   - exact gain versus accepted scopes;
   - remaining gap;
   - continue/stop decision justified by new information.

Final reply: under ~700 words, plus the full MECHANISM/REPORT text, ending with 'FILES:' and sha256 of every file.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first; the independence rule still applies until MECHANISM.md exists.
