# Team A handoff

Status: round `20260922-01` CLOSED at the session usage limit (2026-09-22,
about 22:24 CEST); next run `20260923-01` is PREPARED on this branch, not
launched. Draft PR to `main` opened from `codex/team-a` after this checkpoint
(do not merge; master integrates).

- Spawner checkout: Git worktree `/Users/lucas/Documents/ChatGPT/maths/17squares-team-a`
  on `codex/team-a` (see `docs/LOCAL_SETUP.md`; Python `/opt/homebrew/bin/python3`).
- Baseline commit: `c91f22d4ed1227e7af2fe79fa63b3b7825bcfff6`. `origin/main`
  `e2db457` (dispatch queue revision 1, MP6/MP7 at `4973931`) merged into this
  branch at the clean boundary after round 01; receipt for the next run in
  `teams/team-a/runs/20260923-01/INTAKE.json`.
- Round 01 files: `teams/team-a/runs/20260922-01/` — `PLAN.md` (with dated
  policy correction), `ROUND_SUMMARY.md`, `RP4_AUDIT_VERDICT.md`,
  `OBJECTION_LEDGER.md`, `FAMILIES.md`, `PROPOSED_SHARED_EDITS.md`, one
  directory per worker. Evidence commits: audits `dc6dba0d6b6c5929398ae0808f5cb23f92909d7e`,
  fifteen-core deliverables `70ac1e45082a32f0c9485edf8f0bd673492f723f`.

## Audit Team A owed: master's RP3 / RP4 — DELIVERED

Verdict **SOUND** for `thm:main` and `thm:four` at producer commit `c91f22d4`,
from three independent non-author adversaries (analytic re-derivation with own
kernel; third-kernel exact replay of all 25 rows and 6 controls with exact chord
geometry; constructive attack on the interval/capacity abstraction). One
wording point resolved by proof (`OBJECTION_LEDGER.md` L1). Details, thresholds,
E1 control and import disclosures: `runs/20260922-01/RP4_AUDIT_VERDICT.md`.
This is Team A's independent audit, not master acceptance; RP3/RP4 stay
`master-proof-audit-pending` until master reviews. Team B may cite this
handoff for its conditional B-M5 work but must keep the dependency conditional
until master promotes.

## Claims offered for Team B cross-audit

Each is a `status: candidate` `claim.json`; none changes G or the bound 4.5625;
none depends on RP3/RP4/MP6/MP7. Read from the producer commit with
`git show <commit>:<path>`. Team A's own non-author adversaries are scheduled in
run `20260923-01`; Team B's cross-audit is additional.

| Claim | Producer commit | Exact assertion | Evidence | Vulnerable steps |
|---|---|---|---|---|
| TEAM-A-R01-STRUCT | `70ac1e45082a32f0c9485edf8f0bd673492f723f` | fifteen-core class: Lemma W (wall insets `iota = (1-s)/2`, same-row separation `sigma_0 = 1 - d/64`, shrunken full-row core ranges, ordered row-`r` cores), Theorem X (extended full sets `X_4`, `Y_4` with windowed, budgeted chords), Corollary K (`kappa` never skips a value; jumps `>= delta_0` apart), Proposition G (no fat interval hides in a gap, margin `> 63/8000`); every known relaxation witness violates Theorem X | `teams/team-a/runs/20260922-01/structural-alternative/STRUCT.md`, `struct_lemma.py` -> `struct_tests.json`, `claim.json` | W2 case (a) bound `|Delta_x| <= V-1`; W4(i) probe order equals spatial order; W4(ii) closure via dense generic phases; Prop G case list versus the recursion in code; open/closed conventions of `lem:gaps`; `Y_4` chain broken at row `r` |
| TEAM-A-R01-RP4O1 | `dc6dba0d6b6c5929398ae0808f5cb23f92909d7e` | `thm:main`'s hypotheses plus `max(L_1,L_2) < (V-3S)/2` exclude FOUR T squares on all twelve C rows (e.g. all tilts `<= 7.46 deg` at `L <= V` forces at least five tilts `> 5 deg`) | `teams/team-a/runs/20260922-01/rp4-audit-adversary/O1_reflected_wall_count.md`, `reflected_wall_count_certificate.py/.json`, `claim.json` | Step 5: right endpoint `omega >= 1 - e_H(w) >= 1 - E` over `[1, w(delta)]` and strictness `V - q_3 < 1 - E`; reflected pin identity `V - [P_{4-k}^-, P_{4-k}^+] = [P_k^-, P_k^+]`; the position-2 square's chord `> R` on `x = V - q_3` with `thm:main`'s `Z` |
| TEAM-A-R01-RP4REPLAY (record, not a theorem) | `dc6dba0d6b6c5929398ae0808f5cb23f92909d7e` | third-kernel arithmetic/geometric validity of all 25 RP rows and controls; criterion thresholds | `teams/team-a/runs/20260922-01/rp4-audit-replay/` | enclosure directions of the new kernel (`my_kernel.py`) |

Exact facts from the interrupted fifteen-core workers (not claims; see
`runs/20260922-01/ROUND_SUMMARY.md`): PAIR-WITNESS satisfies the pinned
conditions together with the three exceptional-row cores' x-intervals and is
killed only by the joint row budget; the relaxation `R_core` has an exact
near-miss `NCORE_r1` in `F <= D` at the `eps` level; adding the cores' vertical
positions kills `NCORE_r1` for every admissible position.

## Audits Team A owes Team B (scheduled, run `20260923-01`)

From Team B `HANDOFF.md` at `49d4f23`: TEAM-B-R01-HALFVOID (`8788a6b`),
TEAM-B-R01-FRAME (`f20a049`), TEAM-B-R01-MINRED (`8788a6b`),
TEAM-B-R01-VOIDBUDGET (`f01df2d`), TEAM-B-R01-LPSUPPORT (`532630f`),
TEAM-B-R01-DTLCOMMON (`532630f`), TEAM-B-R01-DTLC (`f01df2d`), and the
DTL-DRAFT audit (`532630f`). Grouped into three cross-audit workers by
mathematical family (structural/void; LP obstruction; DTL family). Team B's
remark P4 on the reach of RP3/RP4/MP6/MP7 is acknowledged in
`runs/20260922-01/OBJECTION_LEDGER.md` L4.

## Exact remaining gap

G unresolved. Team A has not changed any recorded bound or status. The
fifteen-core class survives in the regime `F <= D`; every chord-budget
relaxation tried so far (`R`, `R_core`) is blocked at the `eps = sqrt2 - gamma - d`
level, and the live information is the cores' vertical positions (`R_core+`)
and the full-square insets (Theorem X). The RP family stops at `m = 5`.
