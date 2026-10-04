# REPORT — cons-pt (B-CONS)

Provenance: transcribed by the Team B spawner from the final reply of `cons-pt` (wave-5 workflow `wf_eb7965eb-8f4` (queue revision 4, 2026-09-23/24)); report `.md` writes are blocked for subagents. Raw per-start logs excluded from Git: see `EXCLUDED_FILES_MANIFEST.json`.

**FINAL REPLY (cons-pt, queue B-20260923-004 rev 2: the free route using parallel tempering over the container side)**

**Result:** no configuration with side below U was found. FROZEN/ contains only the injected negative controls, so nothing needs to go to Team A's `admit_indep_R2.py`. Lower-bound implication: none.

**What ran**
- **Runner and core:** `pt_runner_v1..v4.js`, `ptcore_v1/v2.js`, `slp_v1.js`, in Node. Hashes are pinned in `campaigns/*/pins.json` and `MANIFEST.json`.
  - All 17 centres and signed angles are free.
  - Ten replicas at fixed sides 4.660–4.720, denser below U.
  - Moves are basin-hopping Metropolis steps on the actual-square SAT overlap energy (E = 0 iff admissible). They include raw thermal single-square Metropolis steps, relocate, cluster rotation, angle swaps, resampling and sign flips.
  - Replica swaps use the exchange rule derived in §1 of the report.
  - Low-energy states are polished by my own SLP with a bounded simplex. Every accepted SLP step has float residuals ≥ 0.
- **Calibration:** passed. From random starts with no penalty, CAL1 (v1) and CAL3 (v3) reached E1's structure at U in all 3 processes each; CAL3 first did so at sweeps 297, 1059 and 826.
  - v1's log-energy floor trapped feasible states above U, and v2's linear mode made the bottom replicas greedy. Both are recorded, and the runners were versioned rather than edited.
  - v4 with the penalty off reproduces v3 bit for bit.
- **Production:** seeds 4101–4103 in all three batches, fixed sweep budgets, 3 processes each.
  - **B1-CTRL (no penalty):** U level reached in all 3 processes.
  - **B2-REJ08 (reject states within 0.08 of 135 known structures):** U was still reached by polishing chain states that lay outside the ball.
  - **B3-REJ20 (reject within 0.20):** every replica and every seed ended in the degenerate 4+1/√2 family (4.7071068). That trap is an obstruction to this mechanism only.
- **Totals:** 124,500 sweeps, 2.37M quenches, 8.7e8 energy/gradient evaluations and 1909 SLP polishes, about 3.1 CPU-hours.

**Findings**
1. The best of the 1909 polished outputs is at U (L − U_float = +1.15e-14). The pool has 310 post-hoc clusters. The 135 clusters farther than 0.08 from every known structure all have sides ≥ 4.67798.
2. At L = 4.66, all three unpenalised seeds reach the same lowest energy, E ≈ 1.6666e-4. That state polishes to 4.6776482950 (the F1/F2 family), not to E1. So the overlap energy at the bottom of the ladder does not rank structures by their optimal side.
3. Exact decisions (`exact/INDEX.json`, 418 decisions) cover every retained record plus the 12 lowest pool representatives:
   - The 392 NEAR_U records and 12 pool representatives, once dilated, pass the master verifier and my own Fraction check, and both compare greater than U.
   - The 7 synthetic apparent improvements (negative controls) fail geometry undilated and compare greater when dilated.
   - `--require-improvement` exits 1 in every case, and the two checkers never disagree.
4. The negative-control retention test passes for v1–v4: U−1e-12 goes to FROZEN, U+5e-7 to NEAR_U, and U+2e-6 is not retained.

**Deviations**
- CAL3 p1 hit a Windows EPERM error while saving its checkpoint (twice). It was resumed from the complete temporary state, and its `final.json` was rebuilt and labelled "RECOVERED"; v4 now retries the save.
- The polish budget ran out on the 4.685 replica in B1.
- B3 was cut to 10,000 sweeps before it started, to stay under 30 minutes.
- The retention path examines polished outputs and near-zero-energy chain states. It does not examine large-overlap chain states below U. This interpretation is stated in the report so it can be challenged.

**Attack first:** (1) that E = 0 iff admissible, and the SLP acceptance test; (2) the retention interpretation; (3) the dilation lemma in `exact_export_v1.py`, then re-run the verifier on `exact/records/*_exact.json`.

**Next experiment (a new mechanism):** tempering directly on the polished side L*(x), or a structural exclusion of the 4+1/√2 family combined with the 0.08 rejection.

Files are in `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-02\cons-pt\`: `checkpoint.json`, `MANIFEST.json` (18.5 MB total; 8.6 MB is regenerable checkpoints and exact files that can be left out of Git), `campaigns/*/campaign.json`, `campaigns/SUMMARY.json`, `pool/pool_v1.json`, `exact/INDEX.json` and `control_run/`.

---

# REPORT — cons-pt (Team B, B-CONS free route: parallel tempering over the container side)

- **Claim ID / family:** B-CONS, formulation `cons-pt`. No claim, so no claim.json. This is a construction-search record.
- **Queue:** B-20260923-004 revision 2: preserve an unrestricted construction route, with a new mechanism.
- **Producer:** worker cons-pt.
  - Base checkout `codex/team-b` at HEAD `106a8fa` when the run started. All cons-pt files are uncommitted.
  - Executable bytes are pinned by sha256 in every `campaigns/<ID>/pins.json` (LF bytes of the working copy) and in `MANIFEST.json`.
  - Policy and verifier files come from `ba22bc4`: `inputs/verify_rational_packing.py` sha256 `f81c4eab…904a`, `reference_U.json` `5442c892…fa47`, `control_packing_at_V.json` `80517f41…dc70`. Their bytes are identical to `git show ba22bc4:…`.
- **Control:** geometry PASS with exit 0; with `--require-improvement` exit 1 (`control_run/`).
- **Status:** heuristic discovery (floats) plus exact decisions (Fractions) for every retained record.
- **Headline:** NO configuration with side below U was found. **Lower-bound implication:** NONE.
- **Domain:** 17 closed unit squares `c_i + R(θ_i)[−½,½]²` in `[0,L]²`.
  - All centres and signed angles are free; there is no class, tilt bound, contact pattern or symmetry.
  - Contact is allowed; interiors must be disjoint.

## 1. Formulation

### Energy (ptcore)

For a pair (i, j):
- `Δ = c_j − c_i` and `φ = θ_j − θ_i`.
- On each edge normal n in {u_i, v_i, u_j, v_j}, the gap is `|Δ·n| − H`.
- `H = ½ + (|cos φ| + |sin φ|)/2` is the same for all four normals.
- The penetration is `pen = max(0, −max_n gap)`.

For the walls:
- `h = (|cos θ| + |sin θ|)/2`, and the slacks are `x−h`, `L−x−h`, `y−h`, `L−y−h`.

The energy is `E = Σ pen² + Σ (wall violation)²`.
- `E = 0` iff the configuration is admissible (SAT for convex polygons).
- A pair is skipped only when `|Δ| ≥ √2(1+m)`. This is safe because the best edge-normal gap is at least Euclidean distance/√2: consecutive normals of the Minkowski-difference octagon are at most 90° apart.
- Gradient check against finite differences: relative error 2.3e-8. E1 (float) at its own side: E = 4.9e-32.

### Replica ladder

- `L = 4.660, 4.665, 4.669, 4.672, 4.674, 4.675 | 4.677, 4.685, 4.700, 4.720`.
- Configurations are in absolute coordinates at L_r. The map between replicas `φ_{r→s}` multiplies centres by `L_s/L_r` (normalised coordinates).

### Replica Hamiltonian

`H_r(z) = f_r(Ẽ_r(z)) + A·B(z)`, where `Ẽ_r = E(Q_r z; L_r)` and Q_r is a deterministic L-BFGS quench (at most 300 iterations).

- **v1:** `f = ln(E + 1e-22)/T_r`.
- **v2:** `f = E/T_r`.
- **v3/v4:** `f = ln(E + ε_r)/T_r`.
  - `T = 0.15, 0.17, 0.19, 0.21, 0.24, 0.27, 0.35, 0.5, 0.8, 1.2`.
  - `ε = 1e-9` (six times), then `1e-8, 1e-7, 1e-6, 1e-5`.
- **Distance used by the penalty:** the trimmed D4 + relabelling distance

  `d = min over 8 symmetries g and relabellings p of the 15th smallest of |c_i − g c'_p(i)| + fold(θ_i − ε_g θ'_p(i))`

  - Coordinates are centred and rescaled to side 4.68; fold is the distance mod π/2.
  - It is computed exactly by threshold bipartite matching.
- **Penalty modes (v4):** `smooth`, `step`, or `reject`. In `reject`, `H = +∞` inside the union of d0-balls around 135 reference structures.
  - The references are `refs/refs_v1.json`: the pools of cons-free, cons-assembly and cons-sym plus E1, 188 in total, deduplicated to 135 at d ≤ 0.03. Sources are hashed.
  - This is labelled a SEARCH BIAS, not a restriction.

### Moves (each followed by the quench, then Metropolis on H_r)

- thermal: 51 raw single-square Metropolis steps on E, with T_raw from 1e-5 to 1e-3.
- jiggle.
- relocate: the most-stressed or a random square, to the best of 64 holes.
- swapAngles.
- rotateCluster: 3–6 squares, 5–90°.
- angleResample.
- flipSign.
- swapNeighbours.

### Swap rule (derivation)

The target is the product density `Π_r exp(−H_r(z_r))`. In normalised coordinates every replica has the same Lebesgue reference measure.
- Exchanging the configurations of replicas r and s is an involution.
- In absolute coordinates its Jacobian is `(L_s/L_r)^34 (L_r/L_s)^34 = 1`.
- The Metropolis–Hastings acceptance is therefore `min(1, e^{−Δ})` with

  `Δ = H_r(φz_s) + H_s(φ⁻¹z_r) − H_r(z_r) − H_s(z_s)`.

- For raw energies: `Δ = β_r[E(φz_s; L_r) − E(z_r; L_r)] + β_s[E(φ⁻¹z_r; L_s) − E(z_s; L_s)]`.
- Implemented: every sweep, alternating neighbour parity, using quenched energies. The rule is exact only up to `Q_r(φQ_s y) = Q_r(φy)`.
- In `reject` mode the forbidden set is the same for all replicas, so swaps into it are rejected consistently.
- Within-replica moves are basin hopping with asymmetric proposals, so the sampler is a search heuristic; no statistical inference is drawn from it.

### Polish (slp_v1)

- SLP on L. It linearises the near-active vertex–wall constraints and the four vertex constraints on each near pair's best edge normal.
- The LP solver is my own bounded primal simplex, with a trust region.
- After each step the ACTUAL float residuals are evaluated and a dilation repair is applied. A step is accepted only if L decreases and all residuals are ≥ 0.
- Check: E1 variants perturbed by up to 0.05 converge to U + 1.4e-14.
- **Triggers:**
  - `Ẽ ≤ 1e-20` at `L_r ≤ 4.685`.
  - A new record low (below 98% of the previous record) at `L_r < U`, after the warm-up.
  - Final and best states at the end of a batch.
- **Budget:** 60 or 150 per replica, with de-duplication at 0.02 against inputs and 0.03 against outputs.

### Seeds

Centres uniform in `[h, L_r − h]²` and signed angles uniform in `[−π/4, π/4)`, quenched. Seeds are independent of E1 and all known structures. The RNG is sfc32 seeded by splitmix32; the final RNG states are in `final.json`.

## 2. Calibration

| Campaign | Mode | Seeds | Sweeps × procs | U level reached (first sweep) | Swap rate 4.675↔4.677 / 4.677↔4.685 | Verdict |
|---|---|---|---|---|---|---|
| CAL1 | v1 log, ε 1e-22 | 1001–1003 | 2500×3 | all 3 (493, 941, 179) | 0.08–0.35 / 0.01–0.17 | PASS. Flaw: feasible states above U sit in a well of depth ~50/T. |
| CAL2 | v2 linear | 1001–1003 | 2500×3 | all 3 (952, 492, 2046) | ≤ 0.06 | Weak: greedy bottom (best E at 4.66 ≈ 1.58e-3). |
| CAL3 | v3 log, ε_r | 1001–1003 | 2500×3 | all 3 (297, 1059, 826) | 0.15–0.36 / 0.10–0.31 | PASS; adopted. |

- "U level" means an SLP output within 1e-9 of U. Its distance to E1 is 0.000–0.02; E1 is used for post-hoc labels only.
- The final `pt_runner_v4` (sha `3a859e93…`) with A = 0 reproduces the CAL3 p2 trace bit for bit up to sweep 300 (`tests/v4equiv_final_RESULT.txt`).
- B2-REJ08 p3 replays bit-identically over 300 sweeps (`tests/replay_B2p3_RESULT.txt`).
- **CAL3 p1 crashed twice** with Windows EPERM in `renameSync(state.json.tmp → state.json)`:
  - First at sweep 2000: resumed from the complete sweep-2000 tmp state (`state_sweep1750_before_EPERM.json` kept).
  - Then at the final checkpoint, after all 2500 sweeps and the end polishes had completed. `final.json` was rebuilt by `recover_final_v1.py` and labelled RECOVERED.
  - p1's retention counter covers only the resumed segment; its 17 NEAR_U records are all in the file.
  - v4 retries the rename with back-off, falls back to a direct write, and writes final.json first.

## 3. Production batches (v4, log mode, same ladder and temperatures, seeds 4101–4103 in all three)

| Campaign | Penalty | Sweeps × procs | Wall s/proc | Quenches | Polishes | U-level polishes (first sweep) | Best E at 4.66 | Best polished side |
|---|---|---|---|---|---|---|---|---|
| B1-CTRL | none | 12000×3 | 924–940 | 684,030 | 610 | 57/52/23 (729, 1625, 407) | 1.6673e-4 / 1.6666e-4 / 1.6659e-4 | 4.6755300936045625 |
| B2-REJ08 | reject d0 = 0.08 (seeds resampled) | 12000×3 | 975–1101 | 684,031 | 520 | 2/32/19 (9017, 759, 457) | 2.37e-4 / 2.52e-4 / 2.35e-4 | 4.6755300936045625 |
| B3-REJ20 | reject d0 = 0.20 | 10000×3 (reduced from 12000 before the start; see pins.json) | 1312–1323 | 570,031 | 48 | 0 | 7.40e-4 (all 3) | 4.707106781186558 |

- **Swap rates:** per pair, in each `campaign.json`. For example, B1 4.675↔4.677 is 0.11–0.14 and 4.677↔4.685 is 0.03–0.07.
- **Penalty rejections per process:**
  - B2: 12,087–19,614 moves and 7,177–11,071 swaps.
  - B3: 5,152–6,509 moves and 459–569 swaps.
- **Stopping reason:** the deterministic sweep budget.

### Post-hoc identification (`identify_v1.js`: SLP of every final and best state with L_r ≤ 4.685)

- **B1:**
  - The lowest-energy state at 4.66, reached by all three seeds, polishes to 4.6776482950 (the F1/F2 family; distance to E1 0.247), not to E1.
  - E1 holds the replicas from 4.665 to 4.677.
- **B2:**
  - The bottom states polish to 4.6801253113 (F5).
  - U is still reached by polishing states outside the 0.08 balls. E1's polish basin is wider than the rejection ball.
  - p1 sat in the 4+1/√2 family until sweep ~9000.
- **B3:**
  - Every state is in the 4+1/√2 family (4.7071067812), just outside the 0.20 balls.
  - Distance-based rejection cannot cover that degenerate family.

## 4. Pool (`pool/pool_v1.json`, post-hoc, not imposed during the search)

- 1909 SLP outputs, grouped into 310 clusters (215 distinct sides at 1e-8). **None lies below U**; the minimum of L − U_float is 1.15e-14.
- **Converged structures with at least 3 members:**
  - U level: 373 members.
  - 4.67764829 (539 members), plus new variants at 4.67764830–4.67764849.
  - 4.6777275, 4.6777392, 4.6777461, 4.6777859, 4.6778045, 4.6781116, 4.6781745, 4.6782922, 4.6783012, 4.6783383, 4.6788027, 4.6789073, 4.67892643 (66), 4.6789701, 4.6790696, 4.6793086, 4.6795105, 4.6799041, 4.68012531 (201), 4.6801259, 4.6802290, 4.6809065, 4.6819902, 4.68271639, 4.68302828, 4.68383132, 4.68810339, 4.68843741, 4.6886478.
  - 4.70710678 (161 members).
- Clusters farther than 0.08 from every known structure: 135, all at sides ≥ 4.67798.
- Singletons just above U are mostly flagged `slp_hit_iteration_cap_400` (the SLP did not converge). They are not claimed as local optima.

## 5. Retention and exact decisions

### Retention path

`retain()` inside the runner receives:
- every SLP output (no tolerance gate);
- replica states with `L_r < U_float` and `Ẽ ≤ 1e-16` (none occurred);
- the negative controls.

The classification is:
- side < U_float gives FROZEN;
- side in [U_float, U_float + 1e-6], or a residual in (−1e-9, 0), gives NEAR_U.

The files are append-only.

**Interpretation, open to challenge:**
- Chain states below U with large overlaps are penalty states, not candidate configurations. A replica at 4.66 has side < U by construction.

### Negative controls (v1–v4)

- U−1e-12 goes to FROZEN; U+5e-7 goes to NEAR_U; U+2e-6 is not retained.
- The classify unit cases pass.

### Counts

- FROZEN: 0 search records (7 negative-control lines only).
- NEAR_U: 385 search records.
  - 338 from runners: CAL1 109, CAL2 7, CAL3 37, B1 132, B2 53.
  - 47 from post-hoc identification.

### Exact decisions (`exact_decide_v1.py`)

- **Reconstruction:**
  - theta folded mod π/2;
  - `t ≈ tan(θ/2)` with denominator ≤ 1e15, then `c = (1−t²)/(1+t²)` and `s = 2t/(1+t²)`;
  - rational centres;
  - dilation by rational k to a margin of 1e-13.
- **Dilation lemma:** under `c → kc` the edge-normal gap becomes `kg + (k−1)H` with `H ≥ 1`, and the wall slack becomes `kw + (k−1)h` with `h ≥ ½`. The residuals are then recomputed exactly.
- **Own check:** 68 vertices and 136 pairs × 4 axes, in Fractions.
- **Own U comparison:** a Sturm sequence gives 1 root in (9351/2000, 11689/2500), bracketed to 1e-40.
- **Results (418 decisions, `exact/INDEX.json`):**
  - 7 negative-control apparent improvements: undilated, both checkers report FAIL; dilated, both report PASS and "greater".
  - 392 NEAR_U records and 12 pool representatives: PASS and "greater than U".
  - `--require-improvement` exits 1 in all 418 cases.
  - Own check and verifier disagree 0 times; "less than U" occurs 0 times.
  - The largest inflation of L from dilation and rounding is 2.3e-12.

## 6. Attempted domain (NO lower-bound inference)

- The six campaigns above: 124,500 sweeps, 2.37M quenches, 8.7e8 evaluations and 1909 SLP polishes, about 3.1 CPU-hours.
- Starts: random seeds 1001–1003 and 4101–4103.
- Sides fixed at the ladder values. The side is free only inside the SLP polish of states with L_r ≤ 4.685.
- Only the recorded trajectories were visited. Nothing is excluded.
- CM9, F15 and H16-R3 were not used.

## 7. Defects and deviations

1. v1 and v2 had dynamics flaws (recorded as calibration campaigns; runners versioned, not edited).
2. CAL3 p1 hit the EPERM crash and the recovered `final.json`.
3. The polish budget was exhausted at the 4.685 replica in B1. The 4.677 replica used at most 48 of 150, so a structure feasible at 4.677 would still have been polished.
4. De-duplication can skip states whose polish would lead elsewhere. The post-hoc identification covers only the final and best states.
5. The energy at the bottom side is a weak proxy for the optimal side.
6. Rejection at 0.20 traps the chains in the 4+1/√2 family.

## 8. Reproduction (run from the `cons-pt/` directory)

- `node tests/test_core.js`; `node tests/test_slp.js`.
- `node pt_runner_v4.js --negative-control`.
- `sh campaigns/<ID>/run.sh`.
- `python finalize_campaign_v1.py <ID>`.
- `node identify_v1.js <ID>`.
- `node pool_v1.js`.
- `python exact_decide_v1.py --pool 12`.
- `python summarize_v1.py`.
- Spot check: `python inputs/verify_rational_packing.py exact/pool/pool_v1_c000_dil_exact.json` gives PASS, greater, L = 74808481497687886887818036927/16000000000000000000.

## 9. Attack first

1. That E = 0 iff admissible, and the SLP acceptance test.
2. The retention interpretation.
3. The dilation lemma in `exact_export_v1.py`, and re-verifying `exact/records/*_exact.json`.
4. Scan every `polish.jsonl` for L < 4.67553009360455 (the expected count is 0).

## 10. Next experiment

Tempering on the polished side L*(x) instead of the overlap energy at fixed sides, or a structural (non-distance) exclusion of the 4+1/√2 family combined with the 0.08 rejection.
