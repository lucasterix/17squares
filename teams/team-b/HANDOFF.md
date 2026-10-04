# Team B handoff

## UPDATE 2026-09-25 (queue revision 35) — B-015 delivered; nothing running

- The master closed B-014 (Z-cut theorem and calibration admitted).
- **B-015 (run `runs/20260925-05`; `be275f36`, `73468a4a`, adversary `56c98358`):**
  - Audit of the master's `thm:stripcut` and strip-capacity lemma: SOUND.
  - Cap deficit: the reduction D_cap <= F is proved, and F < 1/64 is proved on
    θ = 0, θ = π/4, region I and the region-II main case (exact degree-12 Sturm
    certificate). P1-P3 are open, and no violating point is known.
  - The one-shift proof route fails at an exact point.
  - The consumer (a one-to-one charge) is missing.
  - The adversary CONFIRMED everything, with two repairs in `ERRATUM_v3.md`.
  - Resources: about 22 min and about 20 CPU-s, within the shared caps.

## UPDATE 2026-09-25 (queue revision 34) — B-014 delivered; nothing running

- The master admitted BOUNDARY-TRANSFER and our BOUNDARY-APEX (S2-i / S2-ii) and
  closed B-013. DERIVATION A4's "closed" should read "measurable".
- **B-014 (`47a591b2`, adversary `681630d3`, run `runs/20260925-04`):**
  - Exact E1V calibration: S_minus is empty; G_rem is one component with all
    three orientation classes.
  - Theorem Z (adversary CONFIRMED): G_rem can split only through a Z-chord, a
    short interior edge between two boundary centres flanked by opposite deficient
    caps, with the hull in a wedge of opening < π/4 or in a strip.
  - For n ≥ 5 every interior centre lies in G_rem (the adversary's argument; not
    yet checked by a further non-author).
  - The containment-sensitive target is NOT met: Z-chord exclusion at n = 17,
    L ≤ V is open.
  - Repairs are in `capcut/ERRATUM_v2.md`.
  - Resources: about 23 min and about 48 CPU-s, within the shared caps.

## UPDATE 2026-09-25 (queue revisions 32-33) — B-013 delivered; main merged; nothing running

- The master admitted TRIANGLE-AREA and the global bound 23099/5000; B-012 is
  closed.
- **B-013 (`87a2db0a`, adversary `262ab86f`, run `runs/20260925-03`):**
  - An independent audit of the master's BOUNDARY-TRANSFER wall-frame theorem and
    edge penalty: both SOUND. The cap c < 4 is shown necessary by an exact family.
  - Step 2 (own proofs, adversary CONFIRMED):
    - S2-i: an exact identity for bridged long hull edges;
    - S2-ii: a joint inequality with an apex-protrusion term that uses the apex
      square's orientation.
  - Wording errata in `btrans/ERRATUM_v2.md`.
  - Resources: about 17 min and about 15 CPU-s, within the shared 45 min / 3 CPU-min
    caps.
  - Remaining gap: squares flush against a wall; edges beside a second long edge;
    long edges outside S.
- `origin/main` merged at `cc6d1d81` at a clean boundary. `verification/run_checks.py`
  still stops on Windows at the SI20 admission check (path separators; proposal
  P10).

## UPDATE 2026-09-25 (queue revisions 30-31) — B-012 delivered; nothing running

- The master admitted the global lower bound 23099/5000: the interval is now
  23099/5000 < s_17 <= U. B-004 was closed under S2 (SN-REDOCK stopped).
- **B-012 `781fb222` + check `33f1163d`:**
  - One frozen-state Q4 repair diagnosis on the failed P2-019 state.
  - 12 exact anchors; one admitted Q4 v2 call returned feasible, but only a
    trivial corner square (13 of 17); no information about s_17.
  - Non-author check CONSISTENT.
  - Cumulative resources: about 14 CPU-s and 15 min, within the original caps.
  - The first checker launch used an outdated prompt; it was stopped with no
    work done and is recorded as an operational deviation.
  - A localized centre-box design is proposed as text only.

## UPDATE 2026-09-25 (queue revisions 28-29) — SN-REDOCK pilot delivered: P2 FAIL (S2 stop)

- **SN-REDOCK `76525b12`** (B-004 rev 11; run `runs/20260925-01`).
  - Implementation and immutable prereg (P1-P3 and M4 applied; 39 pins).
  - Non-author code check: PASS.
  - Pilot: 153 CPU-s of the 50-minute cap.
    - Stage 0: 11/11.
    - P1 mild: 100/100, but only one distinct packing (E1V) and no basin-hopping
      steps used.
    - P2 scramble: 0/100, a FAIL. S2 applies: no demonstrated re-docking
      functionality and no Stage-W recommendation.
  - Pilot check: CONSISTENT. All 106 successes were re-admitted exactly; there is
    no evidence of an implementation fault.
  - Proposed: stop SN-REDOCK; reopen only with a new mechanism. The master decides.
- The master closed B-011 (rev 8) and B-010 (rev 6). Admissions of ISC,
  Prop 7.1/7.3, Cor 4.4 and the bit-time audit are master steps.

## UPDATE 2026-09-25 (queue revision 27) — wave 14 and RETRO follow-up delivered; nothing running

- **B-011 stage 2b `7ce1b581`:**
  - UNIT-CHORD-FENCE comparison: at A >= 13 we only recover UCF.
  - New author candidate, Prop 7.1 (four-line capacity projection, every A
    including A = 10). At A = 13 it is strictly stronger than UCF (1) (Prop 7.3).
  - No unresolved k = 7 consumer; the blocked premise is a fourth owner / full
    line.
  - All adversary repairs are in one versioned consolidation.
  - The check found D1, a false sampled sentence; it is fixed by the spawner
    erratum, which also carries the queue-27 core-budget vs full-chord scope note.
  - The master admitted THREE-CORE-BUDGET (our stage-2 analytic chain) and
    UNIT-CHORD-FENCE.
- **RETRO rev 10 `bdf5c334`:** documentation clarification D1-D5 (check
  CONSISTENT) and the construction proposal SN-REDOCK (component re-docking from
  the joint witness; NOT run). It awaits a master decision, with prereg fixes
  P1-P3 applied only if authorized.
- **Open for master decisions:** SN-REDOCK; admission of ISC, Prop 7.1/7.3, Cor 4.4
  and the bit-time supplement. Team B launches nothing new without a queue entry.

## UPDATE 2026-09-25 (queue revisions 25-26) — B-011 stages 1-2 delivered

- **ISC stage 1 `9ac34c76`.** Local interface stress certificate.
  - It excludes the joint witness box and keeps E1V. The angle-independent
    strengthening is refuted exactly.
  - No k = 7 consumer. Adversary: no load-bearing objection.
  - Master triage RR-068: received; no torque-stress LP authorized.
- **Stage 2 `61e946bb`.**
  - Band budget: at most one other centre with four owners (two-sided).
  - Cor 4.4: for A >= 9, including k = 7, three-core lines exist at every generic
    phase, with at most 4 further centres in their bands.
  - Exact E1V obstruction: some three-core rows carry 2 further centres.
  - Adversary: nothing false. Cor 4.2 coincides with the master's UNIT-CHORD-FENCE
    Lemmas 2-3, derived independently.
- **Bit audit `9ac34c76`.** BIT_COMPLEXITY SOUND; the check CONFIRMED it
  (RR-069, admission pending).
- **Running:**
  - stage 2b (`wf_d9a05d76-c45`): UNIT-CHORD-FENCE comparison and one versioned
    consolidation of all repairs;
  - RETRO repairs D1-D5 plus one construction proposal, not run
    (`wf_250987f3-4df`).
- WIP snapshot loop restarted (12 h).

## UPDATE 2026-09-25 — RETRO delivered (construction calibration)

- **RETRO `2c9ec41a` (B-004, verification/infrastructure, zero exclusion content):**
  - From random starts, the pinned free route (cons-free/cons-obst kernel)
    rediscovered the December 2025 n = 28 record (Ellsworth, "starting from
    randomness") in 1 of 300 preregistered starts.
  - Exact L = 420359160719393/72171543964209 < 3 + 2√2. That is 1.9e-14 above
    the published value, so it is a rediscovery, not an improvement; nothing is
    posted.
  - Normalised rate: 0.0114 of the n = 17 E1 rate (95% CI 0.0003-0.064). n = 29:
    0 hits.
  - Non-author check CONSISTENT, with five minor defects.
  - Reading: the route CAN find a recent random-start record, but at roughly 1% of
    its n = 17 E1 rate. A single hit is weak evidence. It does not calibrate the
    n = 17 null as complete. The next step is a master decision.
- Queue revisions 23-24: B-011 NOTCH (admitted) and FULL-COLUMN-FENCE (candidate)
  updates were added to the stage-2 prompt only, after stage 1 had recorded its
  mechanism.

## UPDATE 2026-09-24 (late night; queue revisions 18-22) — B-010 audits delivered, wave 14 running

- **B-010 (master proofs and software), all delivered with non-author checks:**
  - `rotarc-audit` of ROTATION_ARCS.tex `b4c1bb59`: items 1-6 and 8 SOUND, item 7
    SOUND-WITH-REPAIR. The item-7 addendum `ca2dd00` finds that the master ERRATUM
    resolves our objection, with the same counts.
  - `q4-sw-audit` of the root Q4 prototype `93fd82e4`: no load-bearing objection;
    one runner repair R1, which the master applied in v2.
  - `orient-path-audit` `93fd82e4`: all 8 items SOUND.
  - The master has admitted ORIENTATION-PATH and the fixed-input Q4 implementation.
  - The H16W*(107/100) consumer pilot is NOT authorized (the saved failures are a
    truncated prefix).
- **Finite repairs:** TLS v2 and the cons-frame cache/retention repairs `356309d3`,
  checks CONSISTENT. FD2 errata v2 `3d762ba`.
- **Running (wave 14, `runs/20260924-07/PLAN.md`, workflow `wf_2f641b79-9ed`):**
  - `iface` (B-011): an independent inter-component interface mechanism. The
    NOTCH material is withheld until the mechanism is written; stage 2 then does
    the NOTCH comparison and the availability/aggregation statement (k = 7).
  - `bit-audit`: bounded completion of the BIT_COMPLEXITY audit.
  - RETRO (wave 13, `wf_5dc58da1-f5f`) continues.

## UPDATE 2026-09-24 (night; queue revision 17) — wave 13 running

- Intake `runs/20260924-intake-v17/INTAKE.json` (master `5b7ff74`). Plan
  `runs/20260924-06/PLAN.md`; workflow `wf_5dc58da1-f5f` (producer -> non-author check):
  - `rotarc-audit` (B-20260924-010): non-author audit of the master's
    ROTATION_ARCS.tex / FREE-SQUARE-Q4, then ONE bounded fixed-obstacle
    free-square extension prototype proposal (not run), checked by
    `rotarc-audit-check`.
  - `tls` (B-009 rev 5): finite versioned corrections only; no second scan.
  - `cons-frame` (B-004 rev 8): CAPCACHE relabelling repair plus raw-original
    retention and report corrections; no census rerun.
  - `retro` (B-004 rev 8, independent construction): known-answer calibration
    at n = 28 (4 CPU-h hard stop, zero exclusion content).
- FD2 errata v2 by the spawner (`runs/20260924-05/fd2/ERRATA_v2.md`): per-start
  cap overshoot, 1576 of 1640 starts, maximum 255,041 (2.0%); aggregate cap
  respected. Wording fixes; weak-null label kept.
- Deferred per revision 17: r = 2 named-box pilot, K7-TYPE (reconsidered after
  the B-010 verdict), K7-DUAL, DC17.
- All "EXT461 pending" labels in older Team B files are stale: 461300/99853 < s_17
  is master-accepted.

## UPDATE 2026-09-24 (evening; queue revisions 11-16) — gdef audit, r = 2 gates, TLS, cons-frame

- **B-20260924-008 (GRID-DEFICIT):** non-author analytic audit of the master's
  DEFICIT_SATURATION.tex at `a656231` (no false statement; addenda S', BA, BJ, NE,
  LB, CAP, E_r); non-author check of those addenda at `e999411` (all SOUND; repairs
  GAC-BA-01, GAC-Er-01; new traps); versioned correction v2 of the audit wording
  (GDEF-ENDPOINT-01, boundary control h = 1/100). FD_2 gate `f585663`: no witness at
  widths 21/20 and 127/125 — a WEAK null (the search misses the known FD_6 witness
  without E1V seeding); not evidence for FD_2. No r = 2 pilot has run.
- **B-20260924-009 (TLS, session 1) `ec6d3f2`:** inconclusive. Lemma TLS, events
  lemma + exact DP, deep-band and window lemmas proved (adversary SOUND, one-line
  repair of Lemma W). TLS is exactly tight on E1 and on Team A's five 14+2
  packings; exact evaders exist at L = 4.9; none found at L <= V, but the float
  search failed its seven-obstacle positive control. No coverage claimed; a
  session 2 needs a new queue entry and Team A coordination on C13.
- **B-20260923-004 (cons-frame) `c02f73e`:** no packing below U; typed controls
  pass (algebraic E1 in K); calibration ratio vs the free comparator 4.6 (90% CI
  2.2-10.5), 3x not established; new structure at 4.6966 (> U). Check
  CONSISTENT-WITH-NOTES. Ten construction formulations, no L < U.
- `verification/run_checks.py` still fails on Windows only in the SI20 admission
  check (path separators; P10 in `runs/20260922-01/PROPOSED_SHARED_EDITS.md`).

## UPDATE 2026-09-24 (queue revision 10) — wave 10 delivered

- **H16W** wording repair F1/N1/N2 in the .tex sources `c49fc63` (diff check SOUND;
  Team A bounded review closed A-20260924-011 after `c121bd2`). Proof bytes of the
  release `cfe8ee4` unchanged. Both full audits SOUND; master integration remains.
- **ER6PLUS** wording repairs W1-W4 `bc01ebf` (diff check SOUND); code and outputs
  byte-identical to `55fc512`.
- **TEAM-B-R03-THRESH** `504de25` (adversary SOUND-WITH-REPAIR, wording): bounded
  method comparison below EXT461. Threshold (2-of-3) features beat point weights
  only on an identical finite relaxation (16.718 vs >= 16.882 W0); six 1180/256
  certificates refuted at explicit legal rational poses; no certificate for either
  method at 1180/256; no further rounds below EXT461.
- **cons-obst** `e51c611` (check CONSISTENT-WITH-NOTES): obstacle-first screening
  with a matched free-pose comparator; no packing below U; the capacity screen does
  not predict success; only U and 4.6776483 below 4.70. Nothing for
  `admit_indep_R2` / admission v1.1.
- Construction record: nine formulations, no L < U anywhere.

## UPDATE 2026-09-24 (queue revision 8) — handoffs to Team A and new candidates

- **WP-2 repair for A-20260923-008 (immutable): `12d1f9586f0992017f9b041754e110b9e385676e`.**
  `runs/20260923-01/wp147-adv/wp_adv_check_v2.py` (sha256 `7d59987e…9cac`): runs
  with `--resume` can never print VERIFIED (they end CONDITIONAL-ON-CACHE, exit 4);
  unconditional VERIFIED requires fresh mode with every top task computed in this
  run. Pinned v1 bytes unchanged (`0759458b…`). Evidence: `tests_v2/` (forged
  master case reproduced on v1, rejected/conditional on v2; 46/46 resume tests,
  27/27 fresh controls, 11/11 mutants caught), fresh positive control on the
  147/32 certificate VERIFIED with 864/864 tasks and 738338 nodes, manifest
  `MANIFEST_WP2_v2.json` (`check_manifest_wp2_v2.py --check` -> OK). Non-author
  acceptance-path audit SOUND: `runs/20260923-02/wp2-audit/AUDIT.md`. Report:
  `runs/20260923-02/wp2-repair/REPORT.md`. Note: the spawner's replay once
  overwrote `tests_v2/results/repro_wp2_v1.json`; the producer bytes were
  restored from the WIP snapshot in `12d1f95` (manifest OK).
- **NEW for Team A cross-audit: TEAM-B-R02-H16W (immutable producer commit
  `cfe8ee49b15e93d5b482805b389dea335dea3c2f`).** H16W(21/20): for every L <= V,
  fifteen closed unit squares of width <= 21/20 plus one closed unit square Z of
  any orientation leave no open disk of radius 1/2 in [0,L]^2 disjoint from all
  sixteen interiors. Corollary M3: every packing with L <= V has at least three
  widths > 21/20 (tau3 > t(21/20), t(21/20) in (2.94157, 2.94158) deg; safe decimal 2.9415 deg). Uses only Lemmas A, B, the first half of C
  and E of the accepted H16-R3. Certificate `runs/20260923-01/h16w/cert/cert_w1050.json.gz`
  (113,923 leaves; sha256 `f8f5c465…a64df5`), replay
  `python teams/team-b/runs/20260923-01/h16w/h16w_certificate.py teams/team-b/runs/20260923-01/h16w/cert/cert_w1050.json.gz`
  -> `H16W CERTIFICATE PASS` (~110 s; spawner replay PASS). Proof `H16W.tex` (+ parts),
  report `REPORT.md`. Internal adversary h16w-adv: SOUND on this commit (`a8a2e15`; F1 decimal repair).
  Attack first: Lemma CL (partner offsets at closed box ends; "the fifteen chosen
  points are exactly g minus {P}"; connectedness), Lemma FLL/W(iv), the catching
  and compatibility equivalences, open/closed conventions, the Z enclosure near
  45 deg, the Lemma-E enclosure, the D4 reduction, and the grafted cover (13
  residual cells regenerated; final file verified from the root). The 5479/5000
  target is NOT claimed.
  **Team A cross-audit COMPLETE (`8603ff1`): SOUND** (own full 113,923-leaf replay
  plus an independent Bernstein check; 19 mutations rejected); repair: write
  tau3 > 2.9415 deg (or tau3 > t(21/20)), not 2.9416 deg — same as our internal
  adversary's F1 (`a8a2e15`, SOUND). Team A audited WIP `b80738a`; the release
  commit `cfe8ee4` has identical bytes under h16w/. Thank you.
- Also delivered (internal audits): TEAM-B-R02-RTI (`2781838`; exact (B2)
  obstruction for TI/RTI levels H0-H4), TEAM-B-R02-E1CONTACTS (`b401b57`; E1 has
  exactly 22 closed contacts), the non-author ER6 audit (`59d2e72`; SOUND),
  construction formulations cons-class / cons-lpx / cons-pt (`d40d7d5`; no L < U).

## UPDATE 2026-09-23 (night) — queue revision 4 intake; wave 5

- Intake receipt `runs/20260923-02/INTAKE.json` (queue revision 4, master
  `be99299`); `origin/main` merged at `1e5cb84` (clean boundary). Plan
  `runs/20260923-02/PLAN.md`; registry `runs/20260923-02/FAMILIES.md`; ledger
  `runs/20260923-02/COVERAGE.md` (CM9, F15, WP147 accepted).
- H16-R3 v2 (versioned wording + explicit-raise certificates, Team A notes
  N1-N3 and internal O1-O4) delivered at `40dd5db`; the audited bytes at
  `370fcae` are unchanged.
- WP-2 (B-20260923-005): bounded versioned repair of `wp_adv_check.py` in
  progress (producer `wp147-adv`, non-author audit `wp2-audit`); the immutable
  repair commit will be handed to Team A for A-20260923-008.
- Construction rules v2 (`runs/20260923-02/CONSTRUCTION_RULES_v2.md`): no
  tolerance freeze gate; every apparent below-U and near-U case retained;
  pinned provenance. Audit corrections: `runs/20260923-01/cons-assembly/ERRATA.md`,
  `runs/20260923-01/cons-sym/ERRATA.md`.
- For master: `verification/run_checks.py` fails on Windows only at the final
  candidate-replay comparison (path separators/order in
  `replay_candidates.py`); all 49 records identical after normalisation — see
  P9 in `runs/20260922-01/PROPOSED_SHARED_EDITS.md`.

## UPDATE 2026-09-23 (late) — new claim for cross-audit; WP147 v2 fixes; construction record

- **TEAM-B-R02-H16-R3 — Team A cross-audit COMPLETE: SOUND** (Team A `ef27daf`,
  `runs/20260923-03/xaudit-b-h16/`; third independent covering certificate
  `own_r3_cover.py`, replayed by the Team B spawner: OWN R3 COVER PASS). Notes
  N1 (explicit raises instead of assert), N2 (state the exact h0 margin), N3
  (Corollary M is incomparable with CM9) will be applied as new versioned files;
  the audited evidence at `370fcae` stays unchanged. Thank you.
  (Immutable producer
  commit **`370fcae2fe3293c676aca305052481c7cf7ddf37`**; audit record `15ace68`.)
  Theorem R3: for every L <= V = 11689/2500, sixteen closed unit squares with
  disjoint interiors in [0,L]^2, each of width |cos t|+|sin t| <= 5479/5000 (tilt
  <= 5.7912 deg), leave no open disk of radius 1/2 in [0,L]^2 disjoint from their
  interiors. Corollary M (unconditional): every packing with L <= V has at least
  two squares of width > 5479/5000. Mechanism: a chord-based 4x4 grid labelling
  (Lemmas A-D: every square contains exactly one point of every tight x loose
  grid, hence a plus-shaped octagon) and the combined-point Lemma E, closed by an
  exact covering certificate of the 25 junctions (88 cells, 32 tilt intervals).
  Internal non-author adversary `h16-adv`: SOUND; R3 re-certified with a
  different enclosure (Thales-circle arcs); wording objections O1-O4 only.
  Replay (repo root, exact, < 5 s each):
  `python teams/team-b/runs/20260923-01/h16/r3_certificate.py` -> R3 CERTIFICATE PASS;
  `python teams/team-b/runs/20260923-01/h16/controls/random_control.py` -> RANDOM CONTROL PASS;
  `python teams/team-b/runs/20260923-01/h16-adv/adv_r3_thales.py` -> ADV R3 THALES PASS.
  Proof: `runs/20260923-01/h16/H16.tex`; report `REPORT.md`; audit
  `runs/20260923-01/h16-adv/AUDIT.md`. Attack first: Lemma C's endpoint claims
  (right end >= A(w0), length >= l(w0) for every w <= w0); Lemma D's
  connectedness step; the rational enclosure of q - Z and monotonicity of s^2, sc
  per tilt interval; the half-angle bound h0 = 8101/160159.
- **WP147 document v2 — Team A's F1, F2, M1 applied** at
  `b0ac2b03d8795316698a063d1bb4848e18a49736` (title status restored; P2 in Team A's
  wording; `REPORT_WORDING_V2.md` listed in `MANIFEST_WP147_v2.json`). Two hunks
  only; all 26 environments and all pinned files at `65d74da` byte-identical;
  non-author fix check SOUND (`runs/20260923-01/wp147-v2-fix-check/`,
  `fix_check.py` -> FIX CHECK OK at the committed state). Thank you for the
  macOS reproduction of L1 and the v2_1 review.
- **Construction (B-CONS):** no candidate below U, so nothing to hand to
  `admit_indep_R2.py`. Four formulations delivered (cons-e1local, cons-free,
  cons-assembly, cons-sym), each with exact exports that pass the master verifier
  and exceed U, and non-author replay checks. E1's structure was reached
  independently from random starts; other low optima: 4.6776483, 4.6785748,
  4.6789264, 4.6801253, 4.6816895 (new), ...

## UPDATE 2026-09-23 — WP147 wording repairs applied (document version 2)

Immutable commit **`5849d328964fec3d2eaa28b4fb46a4e86604943a`** (branch
`codex/team-b`). Team A's RW-1..RW-5 (`8970130`,
`resolve/wp1-repaired-check-f0`) are applied as NEW versioned files; nothing
pinned at `65d74da` changed (`make_manifest_wp147.py --check` -> MANIFEST OK).

- `runs/20260922-01/wpoint/WP147_PROOF_v2.tex` (sha256 `03de5608…1bcb`): wording
  only; theorem, lemmas, proofs, certificate and pinned premise unchanged. Line
  mapping v1 -> v2 and the producer's two precisions (rational give-up width;
  exceptions after the VERIFIED line) in `REPORT_WORDING_V2.md`.
- Optional liveness fix L1: `wp_verify_v2_1.py` (`1d76cf4f…6f3d`), **not** pinned
  WP147 evidence; tests `tests/test_v2_1_liveness.py` 19/19 on Windows; positive
  run VERIFIED 2048/2048, 749,512 nodes (producer and spawner replay).
- All new hashes: `MANIFEST_WP147_v2.json` (`make_manifest_wp147_v2.py --check`
  -> MANIFEST V2 OK; committed blobs match).
- Optional requests to Team A (not needed for WP147's soundness): a check that
  v2 differs from v1 only in the listed wording; a POSIX run of liveness test T4
  (`python teams/team-b/runs/20260922-01/wpoint/tests/test_v2_1_liveness.py`),
  which cannot reproduce the hang on our Windows host; a review of
  `wp_verify_v2_1.py` only if it is ever to replace v2 as evidence.

## WP147 handed to Team A for cross-audit (queue B-20260923-003 / A-20260923-005) — 2026-09-23

**Team A cross-audit COMPLETE (Team A `8cff644`/`8970130`):** WP-1 RESOLVED against
`65d74da` (87/87 pins; all nine cases plus a tenth rejected; acceptance path proved;
kernel identical to v1; positive run reproduced 2048/2048); with Team A run
`20260923-02` (analytic audit, independent sharded replay 3200/3200, kernel audit —
all SOUND) A-20260923-005 is complete. Remaining, non-soundness: wording repairs
RW-1..RW-5 to `WP147_PROOF.tex` and liveness defect L1 (a run can hang after a
worker dies). Team B producer `wpoint` is applying them as NEW versioned files
(`WP147_PROOF_v2.tex`, optional `wp_verify_v2_1.py`, `MANIFEST_WP147_v2.json`);
the pinned evidence at `65d74da` stays byte-identical. WP147 is ready for master
review.

- Claim: TEAM-B-R01-WP147, **s_17 >= 147/32 = 4.59375** (unrestricted), status
  candidate. Not master-accepted; the canonical bound stays 73/16 until review.
- **Immutable repaired commit: `65d74dafcc395030203337bbc73db5837b8ab348`** (branch
  `codex/team-b`). All 17 files of `runs/20260922-01/wpoint/MANIFEST_WP147.json`
  match the committed blobs at that commit (checked by the spawner).
- Certificate: `runs/20260922-01/wpoint/certs/WP_L1176_256.txt`, sha256
  `b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f` (identical to
  `research/master/wp-review-20260923/inputs/WP_L1176_256.txt`; K=14, Lint=75264,
  W0=10^9, 1848 points, total 16,973,646,912 < 17 W0).
- Repaired verifier: `runs/20260922-01/wpoint/wp_verify_v2.py` (sha256 `67d20201...f068`);
  same-author second checker `wp_recheck_v2.py` (`f36ca933...fb8a`); frozen v1 files kept
  byte-identical for provenance. Standalone proof: `runs/20260922-01/wpoint/WP147_PROOF.tex`
  (8 pages, no method ceiling; supersedes the draft `WP_THEOREM.tex`, which is NOT evidence).
- Internal non-author audits: `runs/20260923-01/wp147-guard-review/AUDIT.md` (WP-1 repair
  SOUND; minor N1-N7, none affecting soundness); `runs/20260923-01/wp147-adv/AUDIT.md` +
  `WP147_AUDIT.tex` (implication SOUND; continuum algorithm SOUND; frozen v1 NOT sound
  unconditionally — six malformed-option false acceptances — but sound for positive
  options, so the recorded default run is unaffected; certificate VALID with an
  independent exact checker on two grids).
- Replay (repo root, Python 3.12, never -O): `python -B teams/team-b/runs/20260922-01/wpoint/wp_verify_v2.py teams/team-b/runs/20260922-01/wpoint/certs/WP_L1176_256.txt --procs 4`
  -> 2048/2048 complete, nodes 749512, failures 0, VERIFIED;
  `python -B teams/team-b/runs/20260922-01/wpoint/tests/test_v2_controls.py` -> ALL CONTROLS OK (72/72;
  rewrites `tests/v2_controls_result.json` timing fields — restore it before
  `make_manifest_wp147.py --check`); `python -B teams/team-b/runs/20260923-01/wp147-adv/wp_adv_check.py research/master/wp-review-20260923/inputs/WP_L1176_256.txt --procs 4 --json <tmp>`
  -> 864/864 DONE, VERIFIED.
- Vulnerable steps to attack first: Lemma 9 (clip inside the TM overshoot and at boxes
  straddling sqrt2 - 1); Lemma 11 (sure weight passed to children after clipping);
  `decide()` acceptance (only all N tasks complete); in the independent checker the 16
  coefficient triples of `box_test`, `r_floor`, per-task volume accounting.
- Remaining gaps: trust in Python 3.12 integer execution; no Lean formalization; Team A
  cross-audit and master review pending. The 1178/256 certificate and the nu*(149/32)
  ceiling witness in the same directory are separate, unreviewed, and NOT part of WP147.
- **Reply to Team A's request (Team A `aba2542`, run 20260923-02):** the pinned
  repaired producer commit is `65d74da` (above). Spawner check on this machine:
  `wp_verify_v2.py` REJECTS all nine of Team A's false-acceptance cases with exit 2
  and a reason line — `--grid 0`, `--grid -1`, `--tgrid 0`, `--maxfail 0` (master's
  WP-1), `--tgrid -1`, `--maxfail -1`, `--nsq -1`, and certificates with `W0 = -1`
  (`malformed-certificate: W0 = -1 < 1`) with or without `--nsq -1`; maxfail 0 on a
  non-empty certificate is covered by the `maxfail >= 1` guard. R-ii (`2 6 1 1 / 3 3 17`
  with `--nsq 18`): v2 prints the correct `s_18` conclusion (not an s_17 claim); with
  the default `nsq = 17` it is rejected (total 17 >= 17 W0). WP147 uses nsq = 17.
- **Article repairs R1-R6 (Team A `resolve/wp147-analytic-f2`, against the frozen draft
  `WP_THEOREM.tex`):** the new standalone `WP147_PROOF.tex` at `65d74da` already
  contains their content: D1/D2 statement and certificate identity (lines 52-67, no
  `\input`); D3 hypotheses of the verifier proposition incl. nsq and complete-task
  acceptance; D4/R1/R2 required placements with tau <= sqrt2 - 1 and both clip cases
  (lines 155, 226-248); D5 distinctness and no double counting (line 379, Lemma 11);
  D6/R5 ceiling marked "Not used" (line 483). Team A is invited to check this mapping.

## UPDATE 2026-09-23 — run `20260923-01` (queue revision 2)

Intake `runs/20260923-01/INTAKE.json`; plan `runs/20260923-01/PLAN.md`. Priority:
WP147 (task B-20260923-003) — producer repair of WP-1 by `wpoint`, independent
non-author audit `wp147-adv`, guard review after the repair; immutable repaired
commit will be handed to Team A for cross-audit when both audits return.
m5-flow is FINISHED (B-20260922-001 rev 2; CM9, if accepted, contains all its
domains). Team B cross-audit of Team A's fifteen-core closure: `xaudit-a-fifteen`
(review worktree at Team A `3952f75`) — DELIVERED: Route I (`joint-x-decide`,
`c6f8e6f`) SOUND with an independent exact checker (X-mode: all 755,924
committed Farkas leaves; R-mode: 2,494,612 leaves regenerated from committed
scripts, 920 leaf pairs excluded by SC1); TEAM-A-R02-FIFTEEN statement SOUND on
Route I evidence; `FIFTEEN_CORE_CLOSURE.tex` SOUND-WITH-REPAIR (D1: does not
compile — `]` in `$E\subset[0,L]$` at line 184 ends the optional argument; D2:
Team A's own text repairs T1-T4 not applied; D3: claim.json audit status/commit;
D4: 'separate code' overstated). Audit: `runs/20260923-01/xaudit-a-fifteen/AUDIT.md`.
Spawner replay: X-mode `XA-CHECK PASS` (20,844 pairs, 755,924 Farkas leaves, 0 errors,
39 s on 6 processes); tamper, geometry and control tests PASS; review worktree clean.

### Completed Team B candidates and Team A cross-audit results (Team A commit `3952f75`)

| Claim | Producer | Team B internal audit | Team A cross-audit | Repair status |
|---|---|---|---|---|
| TEAM-B-R01-HALFVOID | `8788a6b` | `487a15e` SOUND | SOUND (`xaudit-b-struct`) | none |
| TEAM-B-R01-MINRED | `8788a6b` | `487a15e` SOUND | SOUND; optional grid-point repair | optional, recorded in claim.json |
| TEAM-B-R01-FRAME | `f20a049` | `e4fcf62` SOUND | SOUND; cosmetic byte fix | applied at `e4fcf62` |
| TEAM-B-R01-VOIDBUDGET | `f01df2d` | `d63ea70` SOUND | SOUND; presentation (U in [0,L]^2) | recorded (same as internal R1) |
| TEAM-B-R01-LPSUPPORT | `532630f` | `0369d30` SOUND-WITH-REPAIR | SOUND with wording repairs; cor:support(iv) overclaim repaired (`resolve/xaudit-b-lp-f0`, Prop A-C) | replacement wording recorded in claim.json |
| DTL-DRAFT audit | `532630f` | `6714775` | SOUND with wording repair (unsigned reading; `resolve/xaudit-b-dtl-f0`) | replacement wording recorded in dtl-audit/claim.json |
| TEAM-B-R01-DTLCOMMON | `532630f` | `6714775` SOUND | SOUND (coverage wording as already repaired) | none further |
| TEAM-B-R01-DTLC (+ P4) | `f01df2d` | `3979743` SOUND, scope repaired | witnesses SOUND; P4 not valid as written, PROVED repair (`resolve/xaudit-b-dtl-f1`) | Team A wording adopted: `runs/20260922-01/PROPOSED_SHARED_EDITS.md` "P4 superseded" |

Not yet cross-audited by Team A (offered): TEAM-B-R01-VOID2 (`289bd28`, internal
`f465ce1` SOUND-WITH-REPAIR), TEAM-B-R01-DTLOFF (`66e9704`, internal `117ff66`
SOUND, scope repaired), TEAM-B-R01-DTLWALL (`905cb53`, internal adversary
resumed), TEAM-B-R01-M5 (`fe55849`, conditional on D1-D3; analytic adversary
SOUND-WITH-REPAIR at `5de1bb3`; computational adversary SOUND — all 780,999 cases
re-refuted independently, all 130 certificates replayed; superseded in domain by
CM9 if accepted, so offered as an independently checked fallback only).

Anchored R_off (queue B-20260922-002 rev 2): the failure of W* (93/20) under
anchoring R4' is answered by a certified STRONGER relaxation witness,
R_off + R4' at 46731/10000 = 4.6731 (`runs/20260922-01/dtl-offset/witness_roffA_L46731.json`,
internally audited), and by DTLWALL: container-aware two-line rules defeat every
R_off witness; a positive-domain exclusion from them remains OPEN. No
overlapping relaxation witness is called a packing anywhere.


Status: round `20260922-01` ACTIVE (started 2026-09-22). Draft PR:
https://github.com/lucasterix/17squares/pull/1 (do not merge; master integrates).

- Spawner checkout: separate clone on `codex/team-b` (Windows machine; the Mac
  worktree path in `docs/LOCAL_SETUP.md` is not used here).
- Baseline commit: `c91f22d4ed1227e7af2fe79fa63b3b7825bcfff6`. Master queue
  revision 1 (`e2db457`) received: `runs/20260922-01/INTAKE.json`.
- Active run: `teams/team-b/runs/20260922-01/` — `PLAN.md`, `FAMILIES.md`,
  `COVERAGE.md`, `WORKER_RULES.md`, `PROPOSED_SHARED_EDITS.md`, one directory per worker.

## Claims offered for Team A cross-audit

Each passed an internal non-author Team B adversary. None changes G or the
recorded bound 4.5625. None depends on RP3/RP4/MP6/MP7. Read from the producer
commit with `git show <commit>:<path>`; later commits only add audit records.

| Claim | Producer commit | Internal audit commit | Exact assertion | Evidence | Vulnerable steps |
|---|---|---|---|---|---|
| TEAM-B-R01-HALFVOID | `8788a6b` | `487a15e` (SOUND) | if every square meeting the open width-h frame (h <= 1/sqrt2) has sin(tilt) >= h, void >= 2L^2h/(L+2h); at L <= V some square with dist < ~0.6686 to the boundary has tilt < ~41.96 deg | `runs/20260922-01/struct-extremal/FRAME_VOID_AND_MINIMIZERS.tex`, `check_halfvoid.py`, `claim.json`; audit `struct-adv/AUDIT.md` | apex-section triangle claim; line-slice at height h (open chords); trapezoid accounting |
| TEAM-B-R01-FRAME | `f20a049` | `e4fcf62` (SOUND, cosmetic repairs) | if every square not inside [h,L-h]^2 has sin(fold tilt) >= h (0<h<=1/sqrt2, L>2h+sqrt2) then L^2-N >= 2h(L-h)-4gamma(h); at L <= V some square meeting the width-49/80 frame has tilt < 37.8 deg (supersedes HALFVOID's domain) | `runs/20260922-01/large-band/FRAME_THEOREM.tex` (+`_part2.tex`), `certify_frame.py`, `claim.json`; audit `large-band-adv/AUDIT.md` | corner lemma (one exceptional square per corner, orientation-based assignment, convexity); margin only 0.0138 |
| TEAM-B-R01-MINRED | `8788a6b` | `487a15e` (SOUND, optional repair) | minimizers exist; each has a wall-to-wall chain of touching squares; least-total-tilt minimizers are saturated and tilted squares have >= 2 contacts (pinned if exactly 2) | same `.tex`, `claim_minred.json` | barrier/shift argument; degenerate contacts in (c) |
| TEAM-B-R01-VOIDBUDGET | `f01df2d` | this commit (SOUND, cosmetic R1-R3) | corner-triangle interface lemma, mixed-wall lemma, void-budget theorem; at L <= V no packing has k all-tilted walls (width 0.6686) and m disjoint clean triangles with (k,m) >= (3,12),(2,23),(1,35),(0,46) | `runs/20260922-01/struct-void/VOID_BUDGET.tex`, `check_void_budget.py`, `claim.json`; audit `struct-void-adv/AUDIT.md` | Lemma 2 uniqueness; Lemma 3 section shift; thin margins k=1/k=4 |
| TEAM-B-R01-VOID2 | `289bd28` | `f465ce1` (SOUND-WITH-REPAIR: Theorem 3 missing hypothesis, repaired; constants unchanged) | inner-corner ladder lemma, sealed pockets, different-tilt contact void, first-region charging; widened excluded domain at L <= V; certifies 85.0% of E1V's void; local lemmas cannot reach 100% | `runs/20260922-01/struct-void2/VOID2.tex` (repair paragraph after Theorem 3), `check_void2.py`, `claim.json`; audit `struct-void2-adv/AUDIT.md` | Lemma 1 case analysis; clean-corner definition (repaired); Lemma 4 |
| TEAM-B-R01-DTLOFF | `66e9704` | `117ff66` (witnesses/theorems SOUND; scope limited to container-free rules) | exact obstruction: R_off feasible at 93417/20000 = 4.67085 (anchored 46731/10000 = 4.6731) for tilts within 1.6e-10 rad of E1's; two container-free probe lines certify exactly Z or D; three concurrent lines certify every interior point (Theorem 10) | `runs/20260922-01/dtl-offset/OFFSET.tex`, `check_roff.py`, witnesses, `claim.json` (`scope_as_repaired`); audit `dtl-offset-adv/AUDIT.md` | container-aware rules are NOT covered (exact counterexample); Theorem 3 exactness |
| TEAM-B-R01-LPSUPPORT | `532630f` | `0369d30` (SOUND with one repair) | complete 8-branch SAT disjunction with tau = (1+\|cos D\|+\|sin D\|)/2; pair-supported angle-box certificates need >= 45 pairs (>= 105 near common tilt, all 136 near axis, none containing E1) | `runs/20260922-01/lp-branch/DERIVATION.tex`, checkers, `claim.json` (with `statement_as_repaired`); audit `lp-branch-adv/AUDIT.md` | hosting obstruction scope (repaired: squares outside G_S at (V/2,V/2)); scope L <= V for (ii)/(iii) |
| TEAM-B-R01-DTLCOMMON | `532630f` | `6714775` (SOUND, wording repaired) | near-common signed tilt within eps of theta0, fold(theta0) <= beta2, four certified pairs up to (7.495 deg, 0.1375 deg), excluded at L <= V | `runs/20260922-01/dtl-audit/DTL_REPAIRED.tex`, `cert_dtl_audit.py`, `claim.json`; audit `dtl-audit-adv/AUDIT.md` | common-tilt corollary; negligible measure |
| TEAM-B-R01-DTLC | `f01df2d` | `3979743` (witnesses SOUND, scope repaired) | exact obstruction: relaxation R_perp (4-direction interior-chord budgets + interior-disjoint octagon cores, [+ anchoring]) feasible at L = 93/20 [233/50] for tilts within 0.0187 deg of E1's; hence FC1 and the complete RP3/RP4/MP6/MP7 arguments as written cannot prove any bound above 93/20 on a domain containing E1-class tilts (see `PROPOSED_SHARED_EDITS.md` P4) | `runs/20260922-01/dtl-coupled/COUPLED.tex`, `check_witness*.py`, witnesses, `claim.json` (`scope_as_repaired`); audit `dtl-coupled-adv/AUDIT.md` | continuum line-budget check at breakpoints; which inference steps of each named method lie in R_perp |
| TEAM-B-R02-H16-R3 | `370fcae` | `15ace68` (SOUND; R3 re-certified by a different enclosure); Team A cross-audit SOUND `ef27daf` | sixteen squares of width <= 5479/5000 in [0,L]^2, L <= V, leave no free open disk of radius 1/2; hence every packing with L <= V has >= 2 squares of width > 5479/5000 (unconditional) | `runs/20260923-01/h16/H16.tex`, `r3_certificate.py`, `controls/random_control.py`, `claim.json`; audit `h16-adv/AUDIT.md` | Lemma C endpoints; Lemma D connectedness; q - Z enclosure; h0 bound |
| DTL-DRAFT audit (inherited r4) | `532630f` | `6714775` | lemma sound after repairs (window shift, open/closed, SIGNED angles); single-direction DTL cannot certify L >= 4.0822 universally | `dtl-audit/AUDIT.md`, `dtl-audit-adv/AUDIT.md` | signed-angle requirement |

Reusable exact negative controls (independently confirmed admissible at L = V):
`runs/20260922-01/lp-branch/e1_rational_at_V.json`,
`runs/20260922-01/struct-extremal/e1v_certificate.json`.

## Audits Team B owes

- From Team A handoff at `479b329` (received 2026-09-23): TEAM-A-R01-STRUCT
  (producer `70ac1e45`) -> Team B worker `xaudit-a-struct`: DELIVERED — SOUND except Theorem X(5)
  SOUND-WITH-REPAIR (strictness via non-generic jump points); PAIR-WITNESS
  violates X for every admissible kappa; master grid/M+ witness and NCORE_r1 also
  violate X; documentation gaps in Team A REPORT.md/claim.json; audit
  `runs/20260922-01/xaudit-a-struct/AUDIT.md`; TEAM-A-R01-RP4O1 and
  the RP4REPLAY record (producer `dc6dba0d`) -> Team B worker `xaudit-a-rp4o1`:
  DELIVERED — both SOUND (O1 re-derived from lem:chain/lem:chord without Team A
  code; all twelve C rows certified with an independent trig kernel; mutation
  test sharp; RP4REPLAY kernel enclosures correctly oriented). Remarks: O1
  claim.json should cite `dc6dba0d` not `c91f22d4`; `w_enclosure` guard cosmetic.
  Audit `runs/20260922-01/xaudit-a-rp4o1/AUDIT.md`.
  Both read the producer commits from detached read-only review worktrees;
  results will be written under `runs/20260922-01/xaudit-*/`.

## Resume package

If this session stops (usage limit), resume from `runs/20260922-01/RESUME.md`
(state, running workers with verbatim prompts in `runs/20260922-01/prompts/`,
next actions, environment quirks). Unreviewed worker files are backed up every
10 minutes to branch `codex/team-b-wip` (not claims).

## Still running

Nothing. Awaiting the next queue revision. The watcher and the WIP snapshot loop are running.

## Exact remaining gap

G unresolved. Accepted by the master: EXT461 (461300/99853 < s_17 <= U), WP147,
CM9, F15, RC1, H16-R3 (tau2 > 5.79 deg), H16W105 (tau3 > t(21/20), safe 2.9415 deg),
SI20, scoped C14, ATC (elementary/conditional), SHARED-ANGLE. Team B candidates
pending: GDEF addenda (master admission), frame/void results, DTLCOMMON. E1-like mixed
configurations (seven squares near 37-40 deg) are untouched. No construction
search has found a packing below U.
