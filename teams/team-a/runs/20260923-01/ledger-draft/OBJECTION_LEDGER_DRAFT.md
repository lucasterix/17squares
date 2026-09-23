# Objection ledger — Team A run 20260923-01 (DRAFT for the spawner)

Drafted by worker `ledger-draft` (wave 5). Bookkeeping only: no mathematical
judgement is added here. Every row was compiled from the auditor's `RESULT.json`
/ `RESULT.md` and, where a resolution exists, from the resolver's
`RESOLUTION.md`, which was opened for each row (`git show 7bac6d4:<path>`).
Input: commit `7bac6d4`. Wave-5 directories that exist only in the working tree
(uncommitted) are named but are NOT used as resolutions; their rows stay
`pending`.

Paths are relative to `teams/team-a/runs/20260923-01/`. "Severity" is the
resolver's own `severity_if_defect` field. "Status" states only whether a
resolution file of the required type (proof / repair / counterexample) exists;
it is not an acceptance. Master review of every repair is still required.

Resolution-type vocabulary (from the brief): proof-step-valid / repair /
counterexample / unresolved / pending.

## Carried over from run 20260922-01

| # | Object | Carried entry | Where it went in this run | Status at `7bac6d4` |
|---|---|---|---|---|
| L3 | TEAM-A-R01-RP4O1 | "new candidate, pending non-author adversary" | `adversary-rp4o1/RESULT.md`: SOUND, CONDITIONAL on lem:chain/lem:chord (RP3/RP4 file, not master-accepted); one REPAIRABLE hygiene item = row R2-01 below | adversary done; see R2-01 |
| L4 | Team B remark P4 (scope of RP3/RP4/MP6/MP7 on E1-class tilts) | "scope statement, cross-audit this run" | `xaudit-b-dtl/RESULT.md`: REPAIRABLE = row R2-19 below | repair on file (R2-19) |

## Ledger rows: FAILED / REPAIRABLE / GAP findings of this run

No auditor or adversary in this run returned a FAILED verdict. All rows below
are REPAIRABLE or GAP.

| # | Object | Raised by (directory) | Objection (one line) | Resolution type | Resolution location | Status |
|---|---|---|---|---|---|---|
| R2-01 | TEAM-A-R01-RP4O1 (Theorem O1) claim record / statement hygiene | `adversary-rp4o1` (item 9, REPAIRABLE) | (O1-extra) redundant; nonemptiness of W' also uses S in (1/2,1] and E>=0; a>=b, n0<=4 unused; claim.json dependency wording | repair (severity: statement) | `resolve/adversary-rp4o1-f0/RESOLUTION.md` (+ `check_item9.py`) | repair on file; checker replayed by `closeout/replay-resolve` (note: its part G depends on moving HEAD) |
| R2-02 | TEAM-A-R02-O1R (Lemma R) claim metadata | `adversary-o1r` (item 7, REPAIRABLE) | producer_commit missing and wording "ALONE" in claim.json; mathematics stated SOUND | repair (severity: cosmetic) | `resolve/adversary-o1r-f0/RESOLUTION.md` (+ `claim_patch_proposed.json`, `check_item7.py`) | repair on file |
| R2-03 | TEAM-A-R01-STRUCT Theorem X(5) | `adversary-struct` (item 5, REPAIRABLE) | written weak chain gives only x in [U_i, L_i+s]; the closed bound is attained, so the strict step is not proved as written | repair (severity: proof-gap) | `resolve/adversary-struct-f0/RESOLUTION.md` (+ `check_X5.py`) | repair on file; the repair itself audited by `verify-x5-repair` (verdict SOUND, all items) |
| R2-04 | E1 producer certificate `archive/legacy_workspace/certificates/exact_certificate.txt` | `e1-exact-at-U` (REPAIRABLE) | certificate says "24 with a contact" (auditor: true count 22); two certificate copies differ in the isolating-interval line; archived replay depends on sympy | repair (severity: cosmetic) | `resolve/e1-exact-at-U-f0/RESOLUTION.md` (+ `f0_check.py`) | repair on file |
| R2-05 | SOLUTION.tex lines 708-1491 (FF1/SC1 write-up) faithfulness | `ff1-manuscript-audit` (T2, REPAIRABLE) | overclaims against Correction 5 (sampled 0.0115 called true sup-norm slack; "every pair" for a sample; same-cell "never realised") and precision gaps (thm:fivechain chain property, corner-lemma non-sequitur and t=0, eps_n undefined, decimals rounded up); edit list in `ff1-manuscript-audit/PROPOSED_MANUSCRIPT_EDITS.md` | repair (severity: proof-gap) | `resolve/ff1-manuscript-audit-f0/RESOLUTION.md` | repair on file; vetted by `verify-manuscript-repairs` (item "Resolution f0 (T2)": SOUND) |
| R2-06 | SOLUTION.tex sec:complement (lines 1464-1490) | `ff1-manuscript-audit` (T3, REPAIRABLE) | complement description valid but not exact (omits f1+f2<=D, uses 8 deg / 0.895 deg / L<L_B, cites superseded corollary) | repair (severity: statement); new candidate TEAM-A-R02-FC1TWO | `resolve/ff1-manuscript-audit-f1/RESOLUTION.md` (+ `complement_check.py`) | repair on file; vetting returned REPAIRABLE = row R2-17 |
| R2-07 | SC1 evidence integrity | `sc1-audit` (REPAIRABLE) | the 9 replay logs listed in family-B SHA256SUMS and the old auditor's logs are absent from the archive | repair (severity: cosmetic) | `resolve/sc1-audit-f0/RESOLUTION.md` (+ `check_evidence.py`) | repair on file |
| R2-08 | SC1 producer control statements (family-B REPORT Sec. 3 / S6) | `sc1-audit` (REPAIRABLE) | rectangles-disabled controls misreported: (18,18) deg passes with Lemma 2 kept; (0,45) deg control statement inexact | repair (severity: cosmetic) | `resolve/sc1-audit-f1/RESOLUTION.md` | repair on file |
| R2-09 | SOLUTION.tex M3 (title line 1299, lines 1301-1303) | `verify-manuscript-repairs` (M3, REPAIRABLE) | "same-cell configuration never realised" overclaims; only f1+f2>D is excluded (F<=D unproved, not refuted) | repair (severity: statement) | `resolve/verify-manuscript-repairs-f0/RESOLUTION.md` (+ `REPLACEMENT_M3.tex`) | repair on file |
| R2-10 | SOLUTION.tex M4 + f1's REPLACEMENT_sec_complement (lines 1466-1477) | `verify-manuscript-repairs` (M4, REPAIRABLE) | f1's replacement text needs the auditor's changes; auditor's M4 block proposed | repair (severity: statement) | `resolve/verify-manuscript-repairs-f1/RESOLUTION.md` (+ `M4_REPLACEMENT_auditor.tex`, `resolve_check.py`) | repair on file |
| R2-11 | SOLUTION.tex M5 (pair witness, lines 1481-1488) | `verify-manuscript-repairs` (M5, REPAIRABLE) | auditor's text assumes r=3 without justification; use f1's paragraph | repair (severity: proof-gap) | `resolve/verify-manuscript-repairs-f2/RESOLUTION.md` (+ `REPAIR_M5.tex`) | repair on file |
| R2-12 | SOLUTION.tex M7 (pinning, lines 899-903) | `verify-manuscript-repairs` (M7, REPAIRABLE) | pinning bounds need precise form p2 >= 1+b_min/2, p4 <= L0-1-b_min/2 | repair (severity: cosmetic) | `resolve/verify-manuscript-repairs-f3/RESOLUTION.md` (+ `check_pinning.py`) | repair on file |
| R2-13 | SOLUTION.tex M9 (lem:corner proof, lines 1367-1378) | `verify-manuscript-repairs` (M9, REPAIRABLE) | three gaps: chord at u=X not in C_{k+1}; X>s-d possible; t=0 omitted; uncited standing assumption | repair (severity: proof-gap) | `resolve/verify-manuscript-repairs-f4/RESOLUTION.md` (+ `REPLACEMENT_M9.tex`) | repair on file |
| R2-14 | SOLUTION.tex M10 (lem:pinnedcols, a = inf T, lines 1350-1355) | `verify-manuscript-repairs` (M10, REPAIRABLE) | case split omits generic phase a = inf T; changing only '<' to '<=' makes the strict bound false when k-k'=1 | repair (severity: proof-gap) | `resolve/verify-manuscript-repairs-f5/RESOLUTION.md` | repair on file |
| R2-15 | SOLUTION.tex M12 (decimals, lines 1065, 1082-1083) | `verify-manuscript-repairs` (M12, REPAIRABLE) | "1/64 rad = 0.89525 deg" false equality; "delta < 0.8958548 deg" rounds the wrong way (certified counterexample delta0 = 0.8958548 deg) | repair (severity: statement) | `resolve/verify-manuscript-repairs-f6/RESOLUTION.md` (+ `check_m12.py`) | repair on file |
| R2-16 | SOLUTION.tex N1 (line 1336, "by that theorem") | `verify-manuscript-repairs` (N1, REPAIRABLE) | facts cited from the statement of thm:twoangle come from its proof | repair (severity: cosmetic) | `resolve/verify-manuscript-repairs-f7/RESOLUTION.md` (+ `check_n1.py`) | repair on file |
| R2-17 | resolution `resolve/ff1-manuscript-audit-f1` (T3 text) | `verify-manuscript-repairs` (item "Resolution f1 (T3)", REPAIRABLE) | needs threshold consistency with cor:threetilted (8.0317 vs 8.031) and three wording fixes | repair (folded into M4/M5 text, as the auditor states) | `resolve/verify-manuscript-repairs-f1/RESOLUTION.md` (corrections C1-C4 to f1's text) and `resolve/verify-manuscript-repairs-f2/RESOLUTION.md` (M5) | repair on file (no separate resolver directory) |
| R2-18 | Team B DTL-DRAFT sentence "unsigned reading is FALSE" (counterexample C3) | `xaudit-b-dtl` (REPAIRABLE) | C3 invalidates the unsigned covering/admissibility step, but does not refute the unsigned bound; the sentence needs a scope repair | repair (severity: statement) | `resolve/xaudit-b-dtl-f0/RESOLUTION.md` (+ `check_resolution.py`) | repair on file |
| R2-19 | Team B remark P4 (TEAM-B-R01-DTLC) = carried L4 | `xaudit-b-dtl` (REPAIRABLE) | auditor: every inference is valid on R_perp, scope statement logically correct but its wording needs a scope repair; resolver: "P4 is not valid as written" | repair (severity: statement) | `resolve/xaudit-b-dtl-f1/RESOLUTION.md` (+ `check_p4.py`, `rperp_exact.py`) | repair on file (resolver: stronger than auditor's W1) |
| R2-20 | TEAM-B-R01-LPSUPPORT cor:support(iv) | `xaudit-b-lp` (REPAIRABLE) | "any rigid motion or reflection" of E1 is too broad: a generic rotation takes E1 out of [0,V]^2 | repair (severity: statement) | `resolve/xaudit-b-lp-f0/RESOLUTION.md` (+ `rf_check.py`) | repair on file |
| R2-21 | TEAM-A-R02-C14-FOOT (FOURTEEN.tex thm:demand (ii)/(iii), LLR/LRR case) | `xaudit-fourteen-core` (GAP) | proof falsely asserts R disjoint from both L-intervals (counter-configuration to the step supplied) | repair (severity: proof-gap) | `resolve/xaudit-fourteen-core-f0/RESOLUTION.md` (+ `check_demand_ii.py`) | repair on file |
| R2-22 | C14-LABELWIT (FOURTEEN.tex prop:labelwit) | `xaudit-fourteen-core` (GAP) | written witness satisfies only the E-level labels (E_L starts at s, violates Prop. labels) | repair (severity: statement): written witness certified invalid, existential conclusion kept with repaired witness | `resolve/xaudit-fourteen-core-f1/RESOLUTION.md` (+ `resolve_labelwit.py`) | repair on file |
| R2-23 | coverage-map / fourteen-core statement that TEAM-B-R01-VOIDBUDGET may cover part of C14 | `xaudit-fourteen-core` (extra item, GAP) | count k=2,1,0 needing 23/35/46 triangles covers only m2=0 | repair (severity: proof-gap); resolver proves the sub-domain empty; new candidate TEAM-A-R02-VBC14 | `resolve/xaudit-fourteen-core-f2/RESOLUTION.md` (+ `vb_c14_check.py`, `claim.json`) | repair on file |
| R2-24 | joint-lp-decide witness "C2 near-miss" wording | `xaudit-joint-lp-decide` (GAP) | "Exact R configuration" overstated: the configuration violates 7 atoms (total 7.26e-5); it is eps-close to R | repair (severity: statement) | `resolve/xaudit-joint-lp-decide-f0/RESOLUTION.md` (+ `rc2.py`, `c2check.py`) | repair on file |
| R2-25 | TEAM-A-R02-FIFTEEN item CERT-PROVENANCE | `xaudit-closure-writeup` (GAP) | "byte-identical to the adversary pins" covers only Route I (108 pins) and two Route II prefixes; 5 of 6 Theorem-J files, all `certs_full`, all 41 Route III `cert2` files have no adversary pin | pending | assigned wave 5: `closeout/pin-route2/`, `closeout/pin-route3/` (working tree only, not at `7bac6d4`; no result file) | pending (auditor states: not load-bearing because Route I is fully pinned) |
| R2-26 | TEAM-A-R02-FIFTEEN item CONSTANTS | `xaudit-closure-writeup` (GAP) | the 52 checks miss X-mode component-end orderings, G_{k+-1} end identities, chord >= 1 threshold identity; Taylor series inequalities cited not checked | pending (auditor supplied `xaudit-closure-writeup/xc_constants.py`, 53 checks) | assigned wave 5: `resolve/xaudit-closure-writeup-fw5f0/` (working tree only, no RESOLUTION.md) | pending |
| R2-27 | TEAM-A-R03-C14P-PAT, part HP-CLASS | `xaudit-c14-hole-placement` (GAP) | missing step "a hole moves one column per breakpoint" (two same-row tokens sliding at one phase); auditor supplies exact repair (same-row separation) | pending | assigned wave 5: `resolve/xaudit-c14-hole-placement-fw5f1/` (working tree only, no RESOLUTION.md) | pending (statement also CONDITIONAL on C14-TOK (c)/(d)) |
| R2-28 | TEAM-A-R03-C14P-PAT, part PAT (LINE-near) | `xaudit-c14-hole-placement` (GAP) | LINE-near proof misses T squares whose box set is a diagonal pair (17 of 35 LINE-near orbits); auditor repair via Lemma HOME, conclusions unchanged | pending | assigned wave 5: `resolve/xaudit-c14-hole-placement-fw5f2/` (working tree only, no RESOLUTION.md) | pending |

Counts: 28 rows; 24 with a repair file at `7bac6d4`; 4 pending (wave 5);
0 unresolved; 0 counterexample-type resolutions (R2-15's resolver and R2-22's
resolver contain certified counterexamples to written wording, but the
resolution type they record is `repair`).

## Other non-SOUND verdict labels (not FAILED/REPAIRABLE/GAP)

| Object | Raised by | Label | Content | Disposition on file |
|---|---|---|---|---|
| `mp-audit-replay/REPORT.md` deliverable | `mp-audit-replay` (own item) | UNVERIFIED | harness blocked the report write; REPORT.md was an early stub | record hygiene; `closeout/replay-mp` notes REPORT.md still early; no resolver assigned |

## Repair notes inside SOUND verdicts (no resolver assigned; for spawner triage)

These are not ledger rows under the brief's definition. Listed so none is lost.

| Object | Raised by | Note (auditor's own classification) |
|---|---|---|
| TEAM-A-R02-FIFTEEN text | `xaudit-closure-writeup` | T1 chord length is lower semicontinuous, not continuous (exact example Q=[0,1]^2 at x=1); T2 add {R,AH1},{R,CF1},{R,Route III} to the common-mode list; T3 psum limit from outside; T4 reverse Lemma 7 sentence |
| TEAM-A-R02-CORE-INTERIOR / -WALL replay | `xaudit-core-plus-x` | Repair O1: replay must check each 'U' pair against parent child list and child's own boxes; implemented in `xaudit-core-plus-x/xverify.py`, passes |
| TEAM-A-R02-JX / JX-R | `xaudit-joint-x-decide` | N1: `jx_verify.py` should accept only statuses inf/outF/open; N3: depth-9 refinement file not delivered (claim does not depend on it) |
| FCS-EXACT-RATIONAL side remarks | `xaudit-fifteen-core-sanity` | O1: "w >= 1.4037" rounds unsafely, repaired to 1.4036 (F <= 1.4966 < D certified); O2: "F <= D regime" at L > V is only an arithmetic label |
| TEAM-A-R02-JOINT-TILE text | `xaudit-joint-lp-decide` | finest const11 weak boxes are MMAX/256 not /128; JB-COR: drop "with M1", name TKPG, xaudit-C sec. 1, SC1; RUN01-W-BUG wording |
| C13 claims text | `xaudit-thirteen-core` | T15NU "86 tabulated rows, 53 certify"; NURP optional L0 marking of 64 rows; C13-FOOT citation W3/W5 -> W1/W2 re-derivation (removes STRUCT dependency) |
| TKPG / TA1 presentation | `chain-audit-tkpg-ta1` | five presentation and interface repairs (see its RESULT.md) |
| MP6/MP7 text | `mp-audit-analytic` | cosmetic notes (a>=b unused; eps<1-E implied; MP6a/MP7a implied by b rows; master REPORT understates MP6b) |
| checker records | `closeout/replay-adv`, `-mp`, `-resolve`, `-xb` | documentation only: stale REPORT.md skeletons, time estimates, `cd` persistence in replay lists; all checkers exit 0, outputs sha256-identical to `8a8f82d` |

## In progress at drafting time (not part of this ledger)

`c14-struct-decide/` (wave 3, uncommitted, REPORT.txt "IN PROGRESS"; claims
TEAM-A-R03-C14X-CONST / -W14 with "FILLED AT THE END" placeholders): no audit
yet, so no ledger rows. Wave-5 workers `coverage-map-v2`, `rd-area`,
`c13-residual`, `closeout/pin-route2`, `closeout/pin-route3` and the three
`resolve/*-fw5f*` resolvers: no result files at `7bac6d4`.
