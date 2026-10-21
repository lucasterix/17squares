# Claims table — Team A run 20260923-01 (DRAFT for the spawner)

Drafted by worker `ledger-draft` (wave 5). Bookkeeping only; no mathematical
judgement is added. Sources: every `claim*.json`, `RESULT.json`, `RESULT.md`
and `RESOLUTION.md` under `teams/team-a/runs/20260923-01/` at commit
`7bac6d4`, plus the uncommitted `c14-struct-decide/` (marked IN PROGRESS).
Directories below are relative to that run directory; replay commands are as
written in the claim files (run from the repository root unless they `cd`).

"Status label" = the producer's own label (PROVED / COMPUTED_RIGOROUS /
CONDITIONAL / ...) and the registry status in the claim file. "Verdict" = the
non-author adversary's verdict as recorded in its `RESULT.json`. Ledger rows
`R2-nn` refer to `OBJECTION_LEDGER_DRAFT.md`.

## Master-acceptance key for dependencies

- In the master registry (`control/claims.json`) with inherited status:
  E1 (inherited-exact), L1 (inherited-certified), FC1, M1, TKPG, TA1, SC1, FF1
  (inherited-audited). Fresh Team A audits in this run: E1, TKPG, TA1, SC1, FF1
  (see section A).
- **NOT master-accepted** (marked `[NMA]` below): RP3, RP4, MP6, MP7 (registry:
  master-proof-audit-pending; RP3/RP4 Team-A-audited SOUND in run 01; MP6/MP7
  audited SOUND in this run by `mp-audit-analytic` and `mp-audit-replay`);
  TEAM-A-R01-STRUCT and TEAM-A-R01-RP4O1 (candidates); every TEAM-A-R02-* and
  TEAM-A-R03-* id; family C's relaxation R (derivation `xaudit-family-C` sec. 1
  in the archive; freshly audited SOUND by `audit-shared-deps`) and type
  reduction T1; run-01 Proposition 1 / Lemma 3 of `CORE_ROW.md` (claim files
  say UNAUDITED; `xaudit-core-plus-x` records them as re-derived and audited);
  AH1 and CF1 (named as audited in `control/STATUS.md`, not entries of
  `control/claims.json`).

## A. Inherited, master and Team B objects audited in this run

| Object | Statement (one line) | Registry status | Auditor directory: verdict | Ledger rows | Replay (auditor) |
|---|---|---|---|---|---|
| E1 | exact admissible packing in [0,U]^2, U the root of degree-18 P_L in (4.6755,4.6756), U < V | inherited-exact | `e1-exact-at-U`: SOUND (COMPUTED_RIGOROUS, proofs P1-P9) | R2-04 | see `e1-exact-at-U/RESULT.md` |
| TKPG | token structure, pinned gaps, lem:gaps (repaired E subset [0,L]), cor:pin | inherited-audited | `chain-audit-tkpg-ta1`: SOUND (five presentation repairs, no ledger row) | — | five checkers, see `chain-audit-tkpg-ta1/RESULT.md` |
| TA1 | thm:twoparameter: F <= D or F + 2p_12 <= 2D; cor:thirteen | inherited-audited | `chain-audit-tkpg-ta1`: SOUND | — | as above |
| SC1 | in the fifteen-near-axis class, F > D excluded (16,120 leaves) | inherited-audited | `sc1-audit`: SOUND, conditional on TKPG and TA1 steps | R2-07, R2-08 | `sc1-audit/claim.json` replay (coverage_check, leaf_replay, aggregate) |
| FF1 | at most three tilts > 1/64 rad and all tilts <= 8.03 deg excluded at L <= V | inherited-audited | `ff1-manuscript-audit`: T1 SOUND | — | see `ff1-manuscript-audit/RESULT.md` |
| SOLUTION.tex 708-1491 (FF1/SC1 write-up) | manuscript version of FC1/M1/FF1/SC1/TA1 | (manuscript) | `ff1-manuscript-audit`: T2, T3 REPAIRABLE, T4 SOUND; edits vetted by `verify-manuscript-repairs` (none rejected; `APPROVED_EDITS.md`) | R2-05, R2-06, R2-09..R2-17 | see those directories |
| MP6 / MP7 | all tilts <= 8.17 (7.82) deg forces >= 6 (7) tilts > 4.8 (5.25) deg at L <= 4.6756 | master-proof-audit-pending `[NMA]` | `mp-audit-analytic`: SOUND; `mp-audit-replay`: SOUND (REPORT.md item UNVERIFIED, record only) | — | `mp-audit-replay/claim.json` replay list |
| Shared inputs of the fifteen-core routes | E0, P1-P6, K1/K2, packing => R, TY, T1, T2, T3, CL, WL, SAT, AH1, CF1, SC1 interface, artifact versions | mixed (R, T1 `[NMA]`) | `audit-shared-deps`: SOUND on every item, no open objection | — | four checkers, see `audit-shared-deps/RESULT.md` |
| TEAM-B-R01-HALFVOID | half-void exclusion (thm:hv, cor:hv) | Team B candidate @ `8788a6b` `[NMA]` | `xaudit-b-struct`: SOUND | — | see `xaudit-b-struct/RESULT.md` |
| TEAM-B-R01-FRAME | frame exclusion (thm:main, cor:V) | Team B candidate @ `f20a049` `[NMA]` | `xaudit-b-struct`: SOUND | — | as above |
| TEAM-B-R01-MINRED | existence/barrier/budget/rot/norm reductions | Team B candidate @ `8788a6b` `[NMA]` | `xaudit-b-struct`: SOUND | — | as above |
| TEAM-B-R01-VOIDBUDGET | void budget (thm:vb, cor:dom) | Team B candidate @ `f01df2d` `[NMA]` | `xaudit-b-struct`: SOUND; its use for C14 addressed in R2-23 | R2-23 | as above |
| TEAM-B-R01-LPSUPPORT | LP obstruction: 8-branch SAT disjunction, pair-support counts, hosting obstruction (repaired @ `0369d30`) | Team B candidate @ `532630f` `[NMA]` | `xaudit-b-lp`: SOUND with wording repair | R2-20 | `resolve/xaudit-b-lp-f0/rf_check.py` |
| DTL-DRAFT (audit by Team B) | signed DTL lemma, single-direction no-go | registry candidate `[NMA]` | `xaudit-b-dtl`: SOUND; "unsigned reading is FALSE" REPAIRABLE | R2-18 | `resolve/xaudit-b-dtl-f0/check_resolution.py` |
| TEAM-B-R01-DTLCOMMON | near-common signed tilt excluded at L <= V | Team B candidate @ `532630f` `[NMA]` | `xaudit-b-dtl`: SOUND | — | see `xaudit-b-dtl/RESULT.md` |
| TEAM-B-R01-DTLC (+ remark P4) | R_perp witnesses at L = 93/20 and 233/50 (not packings); P4 scope remark | Team B candidate @ `f01df2d` `[NMA]` | `xaudit-b-dtl`: witnesses SOUND; P4 REPAIRABLE | R2-19 | `resolve/xaudit-b-dtl-f1/check_p4.py` |

## B. Team A candidates from run 20260922-01 audited in this run

| Claim id | Statement (one line) | Status label | Producer | Adversary: verdict | Dependencies (`[NMA]` = not master-accepted) | Ledger | Replay |
|---|---|---|---|---|---|---|---|
| TEAM-A-R01-RP4O1 | thm:main hypotheses + (O1-extra) exclude four T squares on all twelve C rows (Theorem O1) | candidate | run-01 `rp4-audit-adversary` @ `dc6dba0` | `adversary-rp4o1`: SOUND, CONDITIONAL | lem:chain, lem:chord of RP3/RP4 file `[NMA]` | R2-01 | `adversary-rp4o1/o1_audit_certificate.py` (ALL CHECKS PASS) |
| TEAM-A-R01-STRUCT | Lemma W1-W5, Theorem X, Corollary K, Proposition G (full-square insets, fifteen-core class) | candidate | run-01 `structural-alternative` @ `70ac1e4` | `adversary-struct`: SOUND with X(5) repaired; `verify-x5-repair`: SOUND | TKPG, TA1 | R2-03 | `resolve/adversary-struct-f0/check_X5.py` |

## C. New claim ids of this run (TEAM-A-R02-*, TEAM-A-R03-*)

| Claim id | Statement (one line) | Status label | Producer | Adversary: verdict | Dependencies (`[NMA]` marked) | Ledger | Replay (from claim file) |
|---|---|---|---|---|---|---|---|
| TEAM-A-R02-O1R | Lemma R: (O1-extra) is implied by thm:main's hypotheses (E' = max(0,e_H(w(delta))), w(delta) < 109/100) | candidate; Lemma PROVED, packing consequence CONDITIONAL | `adversary-rp4o1` | `adversary-o1r`: SOUND | TEAM-A-R01-RP4O1 `[NMA]`; lem:chain/lem:chord `[NMA]` | R2-02 | `adversary-rp4o1/o1_audit_certificate.py` |
| TEAM-A-R02-SC1U | uniform SAT penetration >= 47/10000 on F > D in every cell (SC1 relaxation) | candidate; COMPUTED_RIGOROUS | `sc1-audit` | `adversary-sc1u`: SOUND | SAME_CELL Lemmas 1-2; TKPG, TA1 steps (for the packing application) | — | `sc1-audit/`: coverage_check.py; leaf_replay.py own ...; aggregate.py own |
| TEAM-A-R02-SC1UB | sharp constant bracket 0.009403595408 <= m* <= 0.010582256923 | candidate | `adversary-sc1u` | none on file | none mathematically (relaxation); SC1 for interpretation | — | `adversary-sc1u/adv_verify.py k r out` (16 cells); aggregate_adv.py; coverage_adv.py; witness.py |
| TEAM-A-R02-MPREPLAY | third-kernel exact replay and geometry audit of MP6a/b, MP7a/b and controls | candidate (exact-replayed, geometry-audited) | `mp-audit-replay` | none on file (complementary analytic audit `mp-audit-analytic`: SOUND) | FC1; object MP6/MP7 `[NMA]` | — | `cd mp-audit-replay && python3 replay_mp.py` (+6 scripts) |
| TEAM-A-R02-FC1TWO | every packing at L <= V has >= 2 tilts > 0.924 deg (M1 from FC1 alone) | candidate | `resolve/ff1-manuscript-audit-f1` | no dedicated adversary; `verify-manuscript-repairs` item "Resolution f1" records 0.924 deg verified | FC1 | R2-06, R2-17 | `complement_check.py` (section G) in the resolver directory |
| TEAM-A-R02-VBC14 | VOIDBUDGET Corollary 5 hypotheses never hold for C14 packings (excludes no C14 packing) | candidate | `resolve/xaudit-fourteen-core-f2` | none on file | none | R2-23 | `cd resolve/xaudit-fourteen-core-f2 && python3 vb_c14_check.py` (VB_C14 PASS) |
| TEAM-A-R02-CORE-FACTS | exact facts F1-F7 on PAIR-WITNESS, N1, s', NCORE_r1 in R_core^0 / R_core / R_core+ | candidate; COMPUTED_RIGOROUS | `core-plus-x` | `xaudit-core-plus-x`: SOUND | run-01 candidate files @ `70ac1e4` | — | `cd core-plus-x && python3 facts_replay.py out/facts.json` |
| TEAM-A-R02-CORE-CORNER | Lemma 6 / Theorem A / Cor. A1: corner exclusion for missing row r in {1,2} | candidate; PROVED | `core-plus-x` | `xaudit-core-plus-x`: SOUND (also Lemma 6*, Lemma 7) | TKPG; run-01 Prop 1, Lemma 1 `[NMA]` | — | `cd core-plus-x && python3 theorem_a_check.py out/theorem_a.json` |
| TEAM-A-R02-CORE-INTERIOR | Theorem B1: missing core row of a fifteen-core packing at L <= V is not 1 or 2 (R_cert empty) | candidate; COMPUTED_RIGOROUS | `core-plus-x` | `xaudit-core-plus-x`: SOUND (replay repair O1 noted) | TKPG, SC1, thm:anisotropic; run-01 Prop 1, Lemma 3 `[NMA]`; CORE-CORNER, Lemma 6*, 7 `[NMA]` | — | `cd core-plus-x && python3 bb2_verify.py cert2/r1_jb --procs 8 ...` |
| TEAM-A-R02-CORE-WALL (+ Corollary B) | Theorem B0: missing row not 0 or 3; Cor. B: no packing at L <= V with <= 2 tilts > 1/64 | candidate; B0 COMPUTED_RIGOROUS, Cor. B CONDITIONAL | `core-plus-x` | `xaudit-core-plus-x`: SOUND (B0, Cor. B) | as B1, plus CORE-INTERIOR `[NMA]`, M1 | — | `cd core-plus-x && python3 bb2_verify.py cert2/r0_jb --procs 8 ...` |
| TEAM-A-R02-JOINT-TILE | Theorem J: no configuration of R with f1+f2 <= s+d; strong form in 5 classes; JB-COR (fifteen-core closure) | candidate; J COMPUTED_RIGOROUS, JB-COR CONDITIONAL | `joint-lp-decide` | `xaudit-joint-lp-decide`: SOUND (JB-COVER, TILE-WEAK, STRONG5, COR, W-BUG, s' control); C2 near-miss GAP | R derivation (xaudit-C sec. 1) `[NMA]`; SC1 (const11, F > D only); M1 | R2-24 | `cd joint-lp-decide && python3 verify_certs.py switch0 switch1 const00 const01 const10 const11` |
| TEAM-A-R02-JX | R and X typed LP infeasible in all 36 classes: no packing at L <= V with >= 15 tilts <= 1/64 | candidate; CONDITIONAL | `joint-x-decide` | `xaudit-joint-x-decide`: SOUND (also JX-PROPG, JX-SPRIME, JX-CONTROLS) | TEAM-A-R01-STRUCT `[NMA]`; TKPG, TA1; R, T1 `[NMA]` | — | `cd joint-x-decide && python3 jx_verify.py certs --mode X` |
| TEAM-A-R02-JX-R | same exclusion without STRUCT; 920 LP-open leaves in F > D covered by SC1 | candidate; COMPUTED_RIGOROUS | `joint-x-decide` | `xaudit-joint-x-decide`: SOUND | TKPG, TA1, SC1; R, T1 `[NMA]` | — | `cd joint-x-decide && python3 jx_verify.py certs_R --mode R --sc1` |
| TEAM-A-R02-FIFTEEN | for every L <= V no packing has >= 15 tilts <= 1/64 rad (three routes: I = JX/JX-R, II = Theorem J, III = B0/B1) | candidate; COMPUTED_RIGOROUS (relative to TKPG, TA1, SC1, R, T1) | `closure-writeup` | `xaudit-closure-writeup`: statement SOUND, Route I-X SOUND; CERT-PROVENANCE GAP, CONSTANTS GAP | TKPG, TA1, SC1; R, T1 `[NMA]`; Route I-X: STRUCT `[NMA]`; Route III: run-01 Prop 1/Lemma 3 `[NMA]` | R2-25, R2-26 (pending) | `closure-writeup/closure_hashes.py`, `closure_constants.py`, `cert2_consistency.py`, `check_tex.py` (+ adversary verifiers) |
| TEAM-A-R02-FCUB | for every L >= 4 + 1/sqrt2 an explicit packing with 16 tilts 0 exists (class threshold <= 4 + 1/sqrt2) | candidate; PROVED | `fifteen-core-sanity` | `xaudit-fifteen-core-sanity`: SOUND (FCS-EXACT-RATIONAL also SOUND) | none | — | `cd fifteen-core-sanity && python3 exact_q2.py`; `python3 replay.py` |
| TEAM-A-R02-C14-TOK | token structure for fourteen cores (a)-(h); (f) negative witness | candidate; PROVED / COMPUTED_RIGOROUS | `fourteen-core` | `xaudit-fourteen-core`: SOUND ((a,b,d,e,g), (c,h), (f)) | TKPG core/chord lemma | — | `fourteen-core/tok14_witness.py`; `tok14_enum.py` |
| TEAM-A-R02-C14-FOOT | C14 footprint, window, wall and demand lemmas; thm:demand | candidate; PROVED | `fourteen-core` | `xaudit-fourteen-core`: GAP (thm:demand (ii) LLR); LABELWIT GAP | FC1 (item 7); C14-TOK `[NMA]` | R2-21, R2-22 | `fourteen-core/controls14.py` |
| TEAM-A-R02-C14-M1PLUS | Thm 5.1/5.2; M1+: at most 15 tilts <= 1.28 deg at L <= V; C14-MAP tables | candidate; PROVED / COMPUTED_RIGOROUS | `fourteen-core` | `xaudit-fourteen-core`: SOUND (Thm 5.1/5.2, M1+, C14-MAP, C14-CHAIN) | none | — | `fourteen-core/sixteen_inset_cert.py`; `c14_map.py`; `reductions_cert.py` |
| TEAM-A-R02-C14-RED15 | Thm 5.4: fifteen squares with ell >= s' and two of width <= W excluded; T15 table | candidate; PROVED | `fourteen-core` | `xaudit-fourteen-core`: SOUND | TKPG, TA1 re-derived at scale s' | — | `fourteen-core/c14_map.py` |
| TEAM-A-R03-C13-TOK | token structure for thirteen cores; at most one both mover; negatives W13-DIAG/SWEEP/XK | candidate; PROVED (negatives REFUTED as stated) | `thirteen-core` | `xaudit-thirteen-core`: SOUND | TKPG (re-derived) | — | `thirteen-core/tok13_witness.py`; `tok13_enum.py` |
| TEAM-A-R03-C13-AREA | band-area budget sum m_W(t_i) <= 16h^2; certified mu tables | candidate; PROVED + COMPUTED_RIGOROUS | `thirteen-core` | `xaudit-thirteen-core`: SOUND (budget and certificates) | TKPG core lemma | — | `thirteen-core/area_run.py run`; `area_cert_w.py`; `controls13.py` |
| TEAM-A-R03-C13-AREA-RC | in R-C: t1 > 11.18 deg and orthant rows | candidate; COMPUTED_RIGOROUS | `thirteen-core` | `xaudit-thirteen-core`: SOUND | C13-AREA `[NMA]` | — | `thirteen-core/c13_map.py` |
| TEAM-A-R03-C13-T15NU | Thm 2.2 nonuniform fifteen-plus-two exclusion; R-C rows | candidate; PROVED | `thirteen-core` | `xaudit-thirteen-core`: SOUND (wording: 86 tabulated, 53 certify) | TKPG at scale s'; C14-RED15 argument `[NMA]` | — | `thirteen-core/c13_tables.py` |
| TEAM-A-R03-C13-NUFF1 | Thm 2.3 per-rank FF1; R-C and R-B rows | candidate; PROVED | `thirteen-core` | `xaudit-thirteen-core`: SOUND | FC1, FF1 | — | `thirteen-core/c13_tables.py` |
| TEAM-A-R03-C13-NURP | Thm 2.4 per-rank reflected probes, 192 rows | candidate; CONDITIONAL | `thirteen-core` | `xaudit-thirteen-core`: SOUND as conditional | RP4 thm:four argument `[NMA]`; FC1 | — | `thirteen-core/c13_tables.py`; `controls13.py` |
| TEAM-A-R03-C13-FOOT | R-C label capacities, footprints, wall lemma, vacuous 1-D budget | candidate; PROVED | `thirteen-core` | `xaudit-thirteen-core`: SOUND (citation fix) | FC1, TKPG | — | (none listed in claim file) |
| TEAM-A-R03-C13-AREA-EXT-XA | edge-weight certificate extends to 11.22: t1 > 11.22 in R-C | candidate (auditor by-product) | `xaudit-thirteen-core` | none on file | C13-AREA `[NMA]` | — | see `xaudit-thirteen-core/RESULT.md` |
| TEAM-A-R03-C14P-BGA | Theorem BGA (band-grid area) + BGA-CURVE + BGA-C14 + BGA-COUNT | candidate; PROVED / COMPUTED_RIGOROUS | `c14-hole-placement` | `xaudit-c14-hole-placement`: SOUND (all four) | TKPG core lemma | — | `c14-hole-placement/bga_cert.py bga_bins.txt ...`; `bga_consequences.py`; `bga_controls.py` |
| TEAM-A-R03-C14P-PAT | HP-CLASS hole classification, Lemma HOME/LINE, pattern consequences | candidate; CONDITIONAL | `c14-hole-placement` | `xaudit-c14-hole-placement`: HOME-LINE SOUND; HP-CLASS GAP; PAT GAP | C14P-BGA `[NMA]`; C14-TOK (a)-(e),(g) `[NMA]` | R2-27, R2-28 (pending) | `holes_classify.py`; `bga_local_cert.py home/line ...`; `pattern_consequences.py` |
| TEAM-A-R03-C14P-WIT | Lemma LP, TIP-45, 19 exact three-square witnesses (17 of 21 orbits) failing R14 and LP | candidate; PROVED / COMPUTED_RIGOROUS | `c14-hole-placement` | `xaudit-c14-hole-placement`: SOUND (LP, TIP-45, WITNESSES) | FOURTEEN budgets and R14 direction `[NMA]` | — | `witness_summary.py`; `witness_all_constant.py` |
| TEAM-A-R03-C14X-W14 | Lemma W14 / Theorem X14 / typing / Prop G14 for fourteen fixed cores | candidate, IN PROGRESS (uncommitted) | `c14-struct-decide` | none yet | C14-TOK (c),(e),(g) `[NMA]`; STRUCT W2 (re-proved) | — | `c14-struct-decide/w14_struct.py`; `w14_patterns.py` |
| TEAM-A-R03-C14X-CONST | per listed hole structure, no C14 packing with constant K, Lambda (statement "FILLED AT THE END") | candidate, IN PROGRESS (uncommitted) | `c14-struct-decide` | none yet | C14-TOK `[NMA]`; C14X-W14 `[NMA]` | — | `c14-struct-decide/c14x_verify.py` (VERIFY PASS expected) |

## D. Refutations and negative results recorded in this run

| Label | Content | Producer | Audit |
|---|---|---|---|
| C2-REFUTED | family C's conjectured C2 (excess >= 2 eta) false as literally stated (exact rational configuration, excess ~7.26e-5) | `joint-lp-decide` | `xaudit-joint-lp-decide`: wording GAP -> R2-24 (eps-close to R, not in R) |
| CONST11-FD-UNRESOLVED | 230 LP-feasible boxes remain in const11 with F > D (HEURISTIC) | `joint-lp-decide` | not load-bearing: SC1 used there |
| C13-TOK negatives | "no token changes both indices", "some column always full", K-part of C14-TOK(h) false for 13 cores | `thirteen-core` | `xaudit-thirteen-core`: witnesses SOUND |
| C14-TOK (f) negative | TKPG's one-constant-missing-index step fails for 14 cores (exact configuration) | `fourteen-core` | `xaudit-fourteen-core`: SOUND |
| RUN01-W-BUG | run-01 `joint_lp.py` w_lo not a lower bound on some boxes; fixed in `jlp.py` | `joint-lp-decide` | `xaudit-joint-lp-decide`: SOUND (wording) |
| written-wording counterexamples | M12 decimal (R2-15); X(5) closed bound attained (R2-03); C14-LABELWIT written witness invalid (R2-22); unrepaired lem:gaps wording, exact counterexample E=(10,11), L=9/2 (`chain-audit-tkpg-ta1`; the repair E subset [0,L] is already in force) | resolvers / auditors named | on file; none refutes a theorem statement per the files |

## E. Syntheses and replays without claim ids

| Directory | Content | Checks | Audit on file |
|---|---|---|---|
| `coverage-map` | exact coverage map, five surviving regimes R-A..R-E; E1 outside every excluded set; no new exclusion claimed | `coverage-map/check_coverage.py` (96/96, COVERAGE CHECK: ALL PASS) | its VOIDBUDGET statement: R2-23; successor `coverage-map-v2` (wave 5, in progress) |
| `closeout/replay-adv`, `-mp`, `-resolve`, `-xb` | non-author replays of wave-1 checkers at `8a8f82d` | all exit 0, outputs sha256-identical | documentation notes only |
| `verify-manuscript-repairs` | vetted edit list `APPROVED_EDITS.md` for SOLUTION.tex | see its RESULT.md | R2-09..R2-17 |

## F. Heuristic / discovery statements (not claims)

`core-plus-x` float landscape; `fifteen-core-sanity` FCS-SEARCH (no class
packing found at L <= V; best ~4.7071115) and FCS-CONTROL-E1 (COMPUTED);
`fourteen-core` R14-DISCOVERY; `thirteen-core` mu float curve. All labelled
HEURISTIC or COMPUTED by their producers.
