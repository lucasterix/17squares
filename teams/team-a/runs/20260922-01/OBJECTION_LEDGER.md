# Objection ledger — Team A round 20260922-01

Policy (queue task `A-20260922-003`, adopted 2026-09-23 and binding for all later
runs): a concrete load-bearing objection is resolved only by a valid proof, an
explicit repair, or a certified counterexample. Independent agreement is
evidence for triage, never a resolution. An unresolved objection keeps the
dependent claim pending regardless of how many reviewers dismiss it. The
round-01 `PLAN.md` sentence "majority of independent votes decides" is
superseded (see the dated correction appended to `PLAN.md`).

| # | Object | Raised by | Objection | Resolution type | Resolution | Status |
|---|---|---|---|---|---|---|
| L1 | `thm:four`, proof paragraph "By convexity of `e_H` and `e_R` and (eq:fourwalls), each [interval] lies in `[0,V]` and has left endpoint at most `V-1+E`" (type-T windows `K_R`) | `rp4-audit-analytic`, item 8 | (eq:fourwalls) bounds `e_R(w(beta))` and `e_H(w(delta))` but the text does not write why `e_R(w(delta))` (left end of the T range) is `<= E` | PROOF (three independent derivations, each with exact checks) | `e_R(w) = 1 - w + R(w^2-1)/2` is convex (`e_R'' = R > 0`) and `e_R(1) = 0`; `w` is increasing on `[0, pi/4]` with `w(0) = 1`, so every T width lies in `[1, w(beta)]`; a convex function on a closed interval is at most the larger endpoint value, hence `e_R(w) <= max(e_R(1), e_R(w(beta))) = max(0, e_R(w(beta))) <= E`, where the last step is (eq:fourwalls) verbatim (its `0` term is the value at `w = 1`). Alternative valid route (the auditor's): `e_R(w) - e_H(w) = (R-H)(w^2-1)/2 <= 0` since `R < H` (from `5H > V`) and `w >= 1`, so `e_R(w(delta)) <= e_H(w(delta)) <= E`. Exact checks: `refute/rp4-audit-analytic-f0-l1/check_item8.py` (222/222), `.../f0-l2/check_item8.py` (428/428) and `chord_examples.py` (401/401), `.../f0-l3/check_item8.py` (ALL_PASS); in every certified row `e_R <= 0` on the whole T range (`w(beta) < 1/R`). | RESOLVED: not a defect. The step is valid as written; naming the interval `[1, w(beta)]` or inserting the auditor's one-line comparison is an optional cosmetic improvement (proposed to master, `PROPOSED_SHARED_EDITS.md` P2). No dependent claim is held by L1. |
| L2 | `thm:main`, `thm:four` hypothesis lists | `rp4-audit-analytic` item 13; `rp4-audit-adversary` (e) | `a >= b` (both theorems) and `S <= 1` (`thm:four`) are displayed but never used | not an objection to validity (surplus hypotheses only weaken the statement) | verified by both auditors' used-versus-displayed tables (`hypotheses_used.md`) | CLOSED: cosmetic; proposed shared edit P2 |
| L3 | `TEAM-A-R01-RP4O1` (auditor's side result: `thm:main` hypotheses + `2c + 3S < V` exclude four T squares on all 12 C rows) | `rp4-audit-adversary` | none raised; this is a NEW candidate, not an objection; its own weakest steps are named by its author (Step 5 right-endpoint bound `omega >= 1 - E` and strictness `V - q_3 < 1 - E`; reflected pin identity) | pending non-author adversary | — | OPEN (candidate, next run `adversary-rp4o1`) |
| L4 | scope of RP3/RP4 on E1-class tilt domains | Team B `TEAM-B-R01-DTLC` / P4 (commit `49d4f23`) | the relaxation `R_perp` is feasible at `L = 93/20` for tilts within `0.0187 deg` of E1's, so the RP3/RP4 inferences as written cannot prove any bound above `93/20` there | scope statement, not an objection to validity (the theorems claim only `beta <= 8.28 deg` domains) | Team A cross-audit of DTLC scheduled (next run) | OPEN (cross-audit), no effect on the SOUND verdict |

Findings of the three fifteen-core workers are candidates or partial results,
not objections; they are tracked in `FAMILIES.md` and `ROUND_SUMMARY.md`.
Their adversaries are scheduled for the next run (`adversary-struct`,
and the continuation workers for A-CORE and A-JOINT).
