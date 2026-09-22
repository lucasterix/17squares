# Proposed shared-file edits (for master; Team B does not edit shared files)

## P1 — correction to archived structural Lemma 1 (proposed STATUS correction)

Source: Team B worker `struct-extremal`, `struct-extremal/FRAME_VOID_AND_MINIMIZERS.tex`
(adversary `struct-adv` pending).

`archive/packing17_proof_7pc6f5x7/responses/structural/REPORT.md`, Lemma 1,
states the line-slice inequality (sum of chord lengths <= L) for every
horizontal line with CLOSED chords. It is false on edge lines of axis-parallel
squares: in E1 the line y = 1 carries six closed unit chords, total 6 > U.
Correct form: open chords (interiors), cf. STATUS correction 9. Theorem W of
that report is unaffected (it only uses the line y = 1/2).

## P2 — DTL-DRAFT registry wording (after `dtl-audit-adv` completes)

Proposed `claims.json` DTL-DRAFT update: "lemma sound after repairs (window
translated by lowest support value; SIGNED angles mod pi/2 in Phi; unsigned
reading false); delivered `cert_e1_univ.py` Part A certifies a one-sign tilt
set, not E1's; three planned certificate files undelivered; single-direction
DTL certified unable to exceed 4.1 universally". Evidence:
`teams/team-b/runs/20260922-01/dtl-audit/`. Pending Team B adversary and Team A
cross-audit.

## P3 — APPROACHES row "Fixed-angle translation LP and separating branches"

Proposed state: blocked by proved obstruction TEAM-B-R01-LPSUPPORT (pending
adversary and cross-audit), with reopening criteria listed in
`lp-branch/REPORT.md`.
