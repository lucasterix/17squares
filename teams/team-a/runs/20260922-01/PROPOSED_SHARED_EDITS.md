# Proposed shared-file edits (for master; Team A does not edit shared files)

## P1 — `control/claims.json`: RP3 and RP4 `independent_audit`

Proposed text: "Team A round 20260922-01: three independent non-author
adversaries at producer commit c91f22d4 (analytic re-derivation with own kernel,
433 checks; third-kernel exact replay of all 25 rows and 6 controls with exact
chord geometry, 0 failures; constructive attack on the interval/capacity
abstraction, no gap) find `thm:main` and `thm:four` SOUND. One wording point
(type-T endpoint bound) resolved by proof, see
`teams/team-a/runs/20260922-01/OBJECTION_LEDGER.md` L1. Evidence:
`teams/team-a/runs/20260922-01/RP4_AUDIT_VERDICT.md` and the three worker
directories. Pending master review." Proposed status: keep
`master-proof-audit-pending` until master review, then whatever master's
acceptance label is; Team A does not promote.

## P2 — `CHORD_CORE_THEOREM.tex`, optional cosmetic wording (no mathematical change)

In the proof of `thm:four`, replace "By convexity of `e_H` and `e_R` and
(eq:fourwalls)" by "By convexity of `e_H` on `[1, w(delta)]` and of `e_R` on
`[1, w(beta)]`, with `e_H(1) = e_R(1) = 0`, and (eq:fourwalls)". Alternatively
insert the one-line comparison `e_R(w) - e_H(w) = (R-H)(w^2-1)/2 <= 0`. Either
closes ledger item L1's wording point. Also: the hypotheses `a >= b` (both
theorems) and `S <= 1` (`thm:four`) are never used and may be deleted or kept
as harmless surplus.

## P3 — `control/STATUS.md`, information only

Within `thm:four`'s own sufficient criterion, the certified thresholds are
`beta <= 8.285599 deg` at `(delta, H) = (1/64 rad, 1)` and `beta <= 8.207789 deg`
at `(4 deg, 1249/1250)` (rounded down; the criterion fails at `8.285600` /
`8.207790`); the displayed `8.28` and `8.20` therefore carry slack `0.0056` and
`0.0078 deg`. Not proposed as new claims.

## P4 — `control/APPROACHES.md`, row "Actual chord windows and reflected probes"

Add: candidate `TEAM-A-R01-RP4O1` (auditor's side result): `thm:main`'s
hypotheses plus `max(L_1, L_2) < (V-3S)/2` exclude four T squares on all twelve
C rows (e.g. all tilts `<= 7.46 deg` forces at least five `> 5 deg`), without
T-visibility, `Z_H` pins or the unique-extra-square step; pending non-author
adversary. Exact obstacle for `m = 5` in this family: the two-grid capacity
abstraction with twelve A squares is saturated and admits the pattern "extra
T's on `q_0`/`V-q_3` and `q_3`/`V-q_0`" (`rp4-audit-adversary/REPORT.md`).

## P5 — fifteen-core route (STATUS "Remaining obligation" or APPROACHES row 1), information

(a) "Kill by cores" is configuration-specific: PAIR-WITNESS with explicit
row-3 cores `p = (0, 7/4, 92/25)` satisfies every pinned condition together with
the three exceptional-row cores' x-intervals (73 atoms) and fails only the joint
row-`C_2` chord budget (`core-row-geometry/CORE_ROW.md` section 3, replayed).
(b) The relaxation `R_core` (x-intervals + pinned + joint budgets) has an exact
near-miss `NCORE_r1` in the regime `F <= D` with every violation `<= eps =
sqrt2 - gamma - d`; it is blocked at the same `eps` level as family C's `R`.
(c) Adding the cores' vertical positions (`R_core+`) kills `NCORE_r1` for every
admissible vertical position (certified by convexity pieces) but not
PAIR-WITNESS.
(d) Candidate `TEAM-A-R01-STRUCT` (full-square insets, Lemma W / Theorem X /
Corollary K / Proposition G) raises the gap-hiding margin from `eps` to
`> 63/8000` and is violated by every known relaxation witness; pending adversary.

## P6 — acknowledgement of Team B's P4 (DTLC scope remark)

Team A has read `TEAM-B-R01-DTLC`'s remark that RP3/RP4/MP6/MP7 as written
cannot prove bounds above `93/20` on E1-class tilt domains. This is consistent
with the small-tilt scope of those theorems and does not affect the SOUND
verdict; Team A's cross-audit of DTLC is scheduled for run `20260923-01`.
