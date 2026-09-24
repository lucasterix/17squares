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

## P4 — reach of the probe/chord family on E1-class tilts (information for master)

Source: TEAM-B-R01-DTLC (`dtl-coupled`, producer commit `f01df2d`) with internal
adversary `dtl-coupled-adv` (witnesses SOUND; scope repaired). Exact witnesses
show the relaxation R_perp (containment; interior-chord budgets on every line in
directions 0/45/90/135 deg; interior-disjoint octagon cores) is feasible at
L = 93/20 (and with chord anchoring at 233/50) for a signed tilt vector within
0.0187 deg of E1's. The adversary verified that every inference of FC1 and of
the complete RP3, RP4, MP6/MP7 arguments as written is valid for all R_perp
configurations. Consequence: those arguments, unchanged, cannot prove any bound
above 93/20 on a tilt domain containing E1-class tilts. (They claim only
small-tilt domains, so nothing they state is contradicted.) Extending them
toward E1's class needs information outside R_perp: e.g. non-concurrent
sign-aware two-line cell rules, >= 3 concurrent sign-aware directions, actual
chord positions, pairwise SAT, or void/weight arguments. Proposed APPROACHES
note for the "Actual chord windows" and "Adjacent chord sums" rows.

Caveat added 2026-09-23 (from the TEAM-B-R01-DTLOFF adversary): point-uniqueness
statements in these obstructions are proved for certification rules valid for
every centre in R^2 (container-free). Container-aware rules, whose validity uses
containment in [0,L]^2 (as wall-limited chords do), are outside that scope: an
exact container-aware two-line rule defeats every current R_off witness. Whether
the P4 conclusion survives for methods that use container-aware certification
is open (worker `dtl-wall`). The DTLC adversary's verification that the
RP3/RP4/MP6/MP7 inference steps hold for all R_perp configurations is unaffected
for per-line capacity steps; any container-aware point-certification step would
need re-checking.

## P5 — Team B cross-audits of Team A claims (for master's claim registry)

- TEAM-A-R01-STRUCT (producer `70ac1e45`): Team B cross-audit SOUND except
  Theorem X(5) SOUND-WITH-REPAIR (strict inclusion: X_4 contains
  {a + ks : a generic, k != kappa(a)} because jump points are non-generic).
  Every known relaxation witness violates Theorem X, incl. PAIR-WITNESS for
  every admissible kappa, the master grid/M+ witness and NCORE_r1. Evidence
  `teams/team-b/runs/20260922-01/xaudit-a-struct/AUDIT.md`, replay
  `xaudit_struct.py` (ALL ASSERTIONS PASSED). Documentation gaps in Team A's
  REPORT.md/claim.json (producer_commit null).
- TEAM-A-R01-RP4O1 and TEAM-A-R01-RP4REPLAY (producer `dc6dba0d`): Team B
  cross-audit SOUND. O1 depends only on lem:chain, lem:chord and thm:main's
  hypothesis list (not on the truth of thm:main/thm:four). All twelve C rows
  certified with an independent kernel; numeric corollary C12 is exact (no
  rounding). Suggest promoting O1 as a named theorem next to thm:four with the
  hypothesis 2c + 3S < V. Evidence
  `teams/team-b/runs/20260922-01/xaudit-a-rp4o1/AUDIT.md`.

## P4 superseded (2026-09-23)

Team A's cross-audit (`teams/team-a/runs/20260923-01/resolve/xaudit-b-dtl-f1/`, at `3952f75`) found
P4 not valid as written and PROVED a repaired, stronger statement, which Team B
adopts and proposes instead of P4:

> Let U be the tilt vectors whose folds are within 4e-6 rad of E1's folds
> (after relabelling), plus the fold class of theta*. No argument whose
> inferences all hold on R1-R3 can prove L >= L* > 93/20, or L > 93/20, on any
> domain D meeting U. In particular this covers any D containing E1's tilt
> vector. This class includes all arguments built from FC1/RP3/RP4/MP6/MP7
> inference types, with any parameters. The written theorems' hypotheses are
> unsatisfiable on such D. The anchored 233/50 (R4) statement stays certified
> for theta* only.

The container-aware caveat added to P4 above still applies to certification
rules outside R1-R3 (see TEAM-B-R01-DTLOFF/DTLWALL).

## P6 — Team B cross-audit of TEAM-A-R02-FIFTEEN, Route I (2026-09-23)

Evidence: `teams/team-b/runs/20260923-01/xaudit-a-fifteen/AUDIT.md` (review of
Team A `3952f75`; Route I first committed at `c6f8e6f`). Verdicts: TEAM-A-R02-JX
(X-mode) SOUND; TEAM-A-R02-JX-R (R-mode) SOUND (SC1 inherited, not re-audited);
the fifteen-core statement SOUND on Route I evidence; the closure document
SOUND-WITH-REPAIR (D1 compile error at line 184; D2 Team A's T1-T4 text repairs
not yet applied; D3 claim.json metadata; D4 "separate code" overstated).
Findings for master: F1 — X-mode uses only W1-W5, Pin and the X-lines from
STRUCT (not X(5), Corollary K or Proposition G), so the exclusion has a proof
that uses neither SC1 nor those parts; the dependency can be narrowed from
"STRUCT" to "W1-W5". F2 — R-mode no longer depends on local-only files: it
regenerates from committed scripts (~18 min on 8 processes) and verifies.
Routes II and III were not audited by Team B.

## P7 — WP147 status for master (2026-09-23)

TEAM-B-R01-WP147 (s_17 >= 147/32): WP-1 repaired, complete standalone proof, two
internal non-author audits positive (certificate VALID by an independent exact
checker), handed to Team A at immutable commit `65d74dafcc395030203337bbc73db5837b8ab348`. Proposed claims.json
status after Team A's cross-audit: independently-audited candidate awaiting master
review. Details: `teams/team-b/HANDOFF.md` (WP147 section).

Update to P7 (2026-09-23, later): Team A's cross-audit of WP147 is complete and
positive (WP-1 resolved against `65d74da`; analytic audit, independent replay and
kernel audit SOUND). Proposed claims.json status for WP147: independently audited
by both teams, awaiting master review; canonical unrestricted bound 147/32 upon
master acceptance. Cosmetic wording repairs RW-1..RW-5 and an optional liveness fix
are being delivered as new versioned files without changing the pinned evidence.


Update to P7 (2026-09-23, late): the RW-1..RW-5 wording repairs are delivered as
`WP147_PROOF_v2.tex` (`5849d32`), Team A's cosmetic findings F1/F2/M1 on it are
applied at `b0ac2b0` (non-author fix check SOUND); `wp_verify_v2_1.py` (liveness
fix, not pinned evidence) is SOUND per Team A (`86881f7`). The pinned evidence at
`65d74da` is unchanged. Only master review remains.

## P8 — new candidate TEAM-B-R02-H16-R3 for control/claims.json (2026-09-23)

Proposed entry (status: candidate, internally audited; Team A cross-audit
requested): Theorem R3 — for every L <= V, sixteen closed unit squares with
disjoint interiors in [0,L]^2, each of width <= 5479/5000 (tilt <= 5.7912 deg),
leave no open disk of radius 1/2 in [0,L]^2 disjoint from their interiors;
Corollary M — every admissible packing with L <= V has at least two squares of
width > 5479/5000. Unconditional (no CM9/RP3/RP4 dependency). Producer commit
`370fcae`; internal non-author adversary SOUND (`15ace68`, R3 re-certified by a
different enclosure). Suggested APPROACHES note: this proves the conjecture H16
of CM9X on tilts <= 5.79 deg; the remaining H16 range (5.79, 9.03] deg needs a
structure lemma other than the chord-grid labelling (its tight sets are empty for
widths >= 1.0958768). Not a closure of G; it does not touch E1-like
configurations (seven wide squares).

Update to P8 (2026-09-23, evening): Team A's cross-audit of TEAM-B-R02-H16-R3 is
complete — SOUND, no load-bearing objection (Team A `ef27daf`,
`runs/20260923-03/xaudit-b-h16/`, own covering certificate with exact Bernstein
enclosures). Proposed claims.json status: audited by both teams, awaiting master
review. Team A's coverage remarks: Corollary M implies M1, M1+ and all T16 rows and
is incomparable with FIFTEEN, FC1, BGA-COUNT, CM9 and RD-EXT.


## P9 — platform bug in `research/master/state-review-20260923/replay_candidates.py` (2026-09-23)

On Windows (Python 3.12.10) `verification/run_checks.py` fails at its last step:
`replay_candidates.py` writes `str(path.relative_to(HERE))` (backslash
separators) and iterates `sorted(rglob(...))`, whose Windows order differs, so
the regenerated `master_candidates_replay.json` differs from the committed one.
Team B checked on merge `1e5cb84`: after replacing backslashes by `/`, all 49
records are identical field by field (same sha256, L, margins, comparisons) and
the other top-level keys are equal; only the record ORDER differs. Proposed fix
(master-owned file): use `path.relative_to(HERE).as_posix()` and sort by that
POSIX string. Every earlier check in `run_checks.py` passes on this machine.

P9 RESOLVED (queue revision 5, master `eb7d432`): a new master-owned portable 49-candidate wrapper; the frozen files are unchanged; no further team patch.

P8 RESOLVED: H16-R3 accepted by master at queue revision 5 (`eb7d432`).

## P10 — Windows path bug in the SI20 admission check (2026-09-24, queue revision 11)

`verification/run_checks.py` fails on Windows (Python 3.12.10) at
`si20-admission-20260924 admission evidence check`: the pinned kernel
`research/master/si20-admission-20260924/inputs/teams/team-a/runs/20260924-04/si20-kernel-check/sk_closure.py`
compares `os.path.relpath(...)` (backslash separators on Windows) with the POSIX
keys of `INPUTS_SHA256.txt`, so every job reports "pinned bytes changed". Team B
re-ran the unchanged kernel with `os.path.relpath` wrapped to return `/`
separators: `records 4854, PASS 4854, FAIL 0, UNSUPPORTED 0, MISSING 0, leaves
7732624`; 14 closed singles, 6 closed pairs, 0 of 1140 open triples — i.e. the
check passes. Proposed fix (master/Team A owned bytes, so only in a new version):
normalise `relh`/`reld` with `.replace(os.sep, '/')` (or `Path(...).as_posix()`)
before the pin lookup. All other `run_checks.py` items pass on this machine.
