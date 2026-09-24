<!-- Transcribed verbatim by the Team B spawner on 2026-09-25 from the retro worker's
final reply (workflow wf_250987f3-4df); the worker's PROPOSAL_NEXT_v1.md write was blocked. -->

# PROPOSAL_NEXT v1: SN-REDOCK (n = 17)

**Full title:** SN-REDOCK, rigid re-docking of the short-neighbour components of the below-U joint witness.

**Status:** proposal only. Nothing has been run, and a proposal is not authorization. Task B-20260923-004 rev 10, independent construction route. The seeds are E1-dependent by design. There is no relaxation claim and no bound claim.

## 1. Mathematical information used

- **M1: SHORT-NEIGHBOUR (admitted; `short-neighbour-v2-20260924/ADMISSION.md`).**
  - Scope: every finite unit-square packing, with centres joined when their distance is strictly below √5/2.
  - Properties: four ports; degree ≤ 4; triangle-free; planar; at most 2N − 4 edges; 3-degenerate; winding budget.
  - Use here: a canonical group decomposition, applicable to any configuration.
- **M2: the witness W and its components (master-checked; `short-neighbour-20260924/REPORT.md` and `check.py`, ff414b7f).**
  - W is the exact joint-model witness at L = 2337/500 < U.
  - W and E1V have the same 13 short edges and the same six components: {0,3,4,5,7,8,13}, {1}, {2,6,9,15}, {10}, {11,12,16}, {14}.
  - In W, every intra-component pair is disjoint and every square is contained.
  - All ten overlaps lie between distinct components: (0,10), (0,14), (1,7), (3,6), (3,15), (4,16), (7,10), (7,15), (9,13), (12,13). The list is from ISC `CHECKS.json`.
  - The master's conclusion: the interfaces, not the components, must carry the obstruction.
- **M3: W's immediate neighbourhood is already handled.**
  - The witness point is already excluded by admitted results (ISC REPORT, overlap section: all-chord via squares 0, 10, 12; WALL-ADAPTIVE-CORE radius-1e-6 neighbourhoods).
  - Candidate results, not admitted and not relied on here:
    - ISC Cor. 5.2 gives L ≥ 4.67456 on a box of 1e-3 rad and 1/200 around W.
    - ISC Prop. 6.1 shows that a finite rotation escapes the frame-local bound.
  - The unexplored directions are therefore finite rigid rotations and discrete rearrangements of whole components.
  - The existing moves make neither of these moves as a single step:
    - moveset v1 (the pinned route) acts on single squares;
    - cons-assembly and cons-pt rotate 2–6 nearby squares and never reflect or exchange groups.
- **M4: class.** Rigid moves keep the seven-square tilted component intact. The search therefore stays in E1's class k = 7, which no admitted exclusion touches.

**Hypothesis H-SN (falsifiable).** Some rigid placement of W's six components (a rotation, a translation, and optionally a D4 reflection about each component's centroid), possibly followed by an unrestricted local polish, is an actual packing with L < U. A hit proves H-SN exactly; a miss does not refute it.

## 2. Target and pinned inputs

**Target.** An exact rational configuration of 17 closed unit squares in [0,L]², with pairwise disjoint interiors and contact allowed, and L < U (U algebraic).

**Pinned inputs:**
- **W:** `origin/main:research/master/joint-model-20260924/WITNESS_SIMPLE.json` @1a66aa9b, sha256 1436aff5aa0165546fa591204e3eb72493163b4f9a5721b28a2d8dadb5811628. The same bytes are at `teams/team-b/runs/20260924-07/iface/inputs/` @9ac34c76.
- **E1V:** `teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json`, sha256 80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70.
- **Kernel:** `teams/team-b/runs/20260924-04/cons-obst/lib/core_v1.js`, d517369f6d942c49c463112546a7c7ae279628c89e3a3fd84d8a8171eb4257ce.
- **Existing retro tools:** `retro/slp_polish_n_v1.js` 3c0fdfa3…, `retro/retain_n_v1.js` 981f2f14…, `retro/retro_search_v1.js` 0becbff9….
- **New code:** `retro_search_v2.js`, a versioned copy that adds a start-file option; control a must stay bit-identical. `sn_redock_v1.js`, which uses the rigid parametrisation and calls core_v1.js unchanged. Both new files are hashed in a prereg before any CPU is spent.
- **Admission:**
  - `retro/exact_admit_n_v2.py --reference U` (960eb2a2…);
  - master verifier `origin/main:research/master/open-search-20260923/verify_rational_packing.py` @00050cfb (f81c4eab…);
  - `reference_U.json` @00050cfb (5442c892…);
  - Team A's `admit_indep_R2.py` @dad9678a (6549fc62…87ae);
  - E1 in K only via `rti/kfield.py` @2781838.
- **Exact short-neighbour test:** |c_i − c_j|² < 5/4 in rationals.

## 3. Procedure

**Stage 0 — cheap rejection (exact; at most 10 CPU-min).**
- (a) Recompute the components of W and E1V; they must equal M2. Check exactly that every intra-component pair of W is disjoint and every square is contained. If not, STOP.
- (b) Admission controls:
  - W itself must be REJECTED, with its ten overlaps.
  - E1V must PASS, comparing "greater".
  - Both SAC17 pose choices must be rejected, each with its single conflict, (3,15) or (7,15). SAC17 is never a seed.
- (c) Rigid energy equals the core_v1.js energy on the expanded poses, bit-identically, at 20 random rigid poses.
- (d) Retention negative control per CONSTRUCTION_RULES_v2.

**Smoke (at most 10 CPU-min).** The smoke sets per-start caps only; it never changes a threshold.

**Stage P — positive control with a known answer (at most 30 CPU-min).** The pieces are E1V's own six components at L = V; a legal arrangement is known, since E1V itself is one.

| Arm | Starts | Perturbation per component | Threshold |
|---|---|---|---|
| P1 mild | 100 | rotation U[−0.05, 0.05] rad, translation U[−0.05, 0.05]² | ≥ 80/100 |
| P2 scramble | 100 | centroid uniform in the container, rotation U[0, π/2), random D4 element | ≥ 10/100 |

- A start succeeds when the search reaches rigid zero overlap and the result is exactly admissible at L ≤ V (`--reference rat:11689/2500`).
- Why these thresholds: P2 must exceed the pinned route's per-start E1 rate from random starts (56/822 = 6.8%). Otherwise re-docking shows no power beyond the pinned route.
- The thresholds may be changed only in the prereg, before any Stage-P CPU and with a written reason.

**Stage W — main run (at most 60 CPU-min).**
- **Seeds:** W's six components only.
- **Starts (preregistered, 300):**
  - 100 mild, as P1;
  - 100 medium: ±0.3 rad and ±0.3 translation, plus, with probability ½, one exchange of two components' centroids;
  - 100 scramble, as P2.
- **Rigid basin hopping** at fixed L_t = 4.6755 (float, U − 3.0e-5):
  - 18 continuous degrees of freedom;
  - discrete moves: a D4 flip of one component, an exchange of two centroids, re-seating one component at a random free point;
  - caps per start: 200 steps and 2e5 energy evaluations.
- **Starts that do not reach zero overlap:** rigid bisection upward to the smallest overlap-free L. Cap: 10 steps × 2e4 evaluations. The result is a float record only, labelled discovery.
- **Full-DOF polish** (moveset v1 with in-run SLP; maxMin 300, maxEvals 2e6), applied to:
  - every rigid output with zero overlap;
  - the 30 outputs with the lowest residual (preregistered rule).
- **Retention:** per rules v2. Exact admission of every retained record and of the best record per stratum.

## 4. Success criterion (exact)

**Admission gate.** An L < U packing counts as a success only when all of the following hold:
- exact admission of L < U: own exact check against algebraic U, AND the master verifier PASS with `--require-improvement` and comparison "less", AND Team A's `admit_indep_R2.py`;
- then a non-author audit;
- then master review (CONSTRUCTION_RULES_v2 §4).

**Consistency gate.**
- Classify every admitted L < U output: number of tilts above 1/64 rad, the maximum tilt, and whether it has exactly four tilts, all ≤ 13.5°.
- Check it against the admitted scopes: F15, CM9, C13-T135, S1J-78, WALL-ADAPTIVE-CORE, MULTI-NOTCH and FULL-COLUMN-FENCE.
- Any contradiction stops everything and goes to the master before any claim.

## 5. Budget and stop rules (templates/EXPERIMENT_GATE.md)

**Limits:**
- hard stop at 2 CPU-h for the whole session, controls included;
- at most 3 processes;
- deterministic per-start caps;
- seeds in `prereg.json` before any Stage-P CPU.

**Stop rules:**
- S1: a Stage-0 control fails → stop, repair as a versioned file, report no results.
- S2: P1 or P2 falls below its threshold → stop before Stage W. Record "no demonstrated re-docking power".
- S3: the first exact L < U admission → stop all CPU, preserve the bytes, begin admission.
- S4: the consistency gate finds a contradiction → stop and escalate.
- S5: the budget is exhausted → stop, and list the starts not run.

**No scale-up:** no automatic scaling, and no new seeds, witnesses, L_t values or budgets without a new queue entry.

## 6. What a null means and does not mean

**What it means:** at budget B, rigid rearrangements of W's six component shapes, plus the pinned local polish, produced no exactly admissible L < U packing. This holds with an engine that re-docked E1V's components at the measured P1 and P2 rates. The run also leaves discovery records: the per-stratum rigid minimal L and which discrete arrangements came closest.

**What it does not mean:**
- It excludes no configuration and no class. The search is incomplete, and the component interiors are frozen except in the final polish.
- It says nothing about s17, G, coverage of k = 7, other skeletons or unknown structures.
- The P2 rate is not a detection probability for unknown packings.
- It is no exact statement that W's interfaces are unrepairable.
- It gives no input to ISC or to any proof.

**What a hit would mean:** it refutes the optimality of U (G) and gives s17 ≤ L < U. It does not determine s17.

## 7. Added information, risks and reopening

**Added information.**
- No earlier run seeded from a below-U relaxation witness, or moved short-neighbour components as rigid units. Checked: cons-free and cons-obst (moveset v1), cons-assembly and cons-pt (rotateCluster), cons-e1local (rattlers and sliders), and the TLS/fd2 E1V seeding.
- How the scramble starts compare with the union of accepted exclusions is unknown, and is stated as unknown.

**Risks:**
- The prior probability of a hit is very low. Ten formulations found nothing below U, and the pinned route among them was calibrated by RETRO. The public list shows no change at n = 17 since 1998, although December 2025 annealing records exist at n = 28 and n = 29 (source-reported, weak evidence).
- W's shapes are tight, with intra-component gaps of about 2.7e-6, so re-docking may simply drift back to E1's arrangement.
- The implementation is about half a session.

**Reopening condition:** new mathematical information, never more seeds. Examples: a below-U witness with a different short-neighbour skeleton whose components are individually legal; or an admitted interface theorem that forces a named interface pattern.

**Alternatives considered and rejected:**
- **ISC stress-network starts:** these are E1-local. The exact data (E1_CONTACTS; design-wave13 record) admit an equilibrium stress in each of E1's 512 first-order face selections, so local descent is expected to return to E1. E1's second-order optimality is unproved (ISC gap G1).
- **Starts shaped by NOTCH/FENCE (at least 13 near-axis squares, k ≤ 4):** these overlap cons-class's class searches and target classes that are under active proof.
- **Short-neighbour moves inside the free route from random starts:** this is E1-independent, but it would be a separate queue entry, only after Stage P shows power.
- **DC17:** deferred in design-wave13, pending the RETRO outcome. RETRO gave R1a, so DC17's trigger did not fire, and it stays deferred.
- **More seeds for the pinned route:** excluded by the brief.

**Deliverable, if authorised:** `teams/team-b/runs/<run>/sn-redock/` containing the prereg, the code, controls/, stageP/, stageW/, exact/, FROZEN/, NEAR_U/, MANIFEST.json and a report, followed by a non-author check.
