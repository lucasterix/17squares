# CHECK — cons-check-cons-obst (non-author, rules v2)

Provenance: transcribed by the Team B spawner from the final reply of `cons-check-cons-obst` (wave-10 workflow `wf_eab9377a-ce9` (queue revisions 9-10, 2026-09-24)); report `.md` writes are blocked for subagents.

**cons-check-cons-obst: final reply (non-author check of cons-obst, run 20260924-04)**

**Verdict: CONSISTENT-WITH-NOTES.** No exact packing has L < U. Nothing goes to Team A. Lower-bound implication: none.

**Stated first (L < U):** 568 exact files have a rational side below U. They are the raw reconstructions of the FROZEN phase-B end states. All 568 share L = 4439360741262533/949508526998418 (about U − 1e-4), and every one is infeasible:
- my checker finds a least-negative residual of −2.76e-5;
- the master verifier returns FAIL, and `--require-improvement` exits 1.

Their input sha256 values are in `results/own_frozen.jsonl` and `results/mv_frozen.jsonl`.

- **Exact check:** my own Fraction checker (U comparison by Descartes' rule, not Sturm) and a rerun of the master verifier (`ba22bc4`, sha f81c4eab…904a) covered all 2186 exact files in `exact/`.
  - 1488 are feasible, and all are greater than U.
  - 698 are infeasible.
  - `--require-improvement` exits 1 for all 2186. A CLI sample of 164 runs matched the in-process exit codes.
  - There are 0 disagreements between my checker, the rerun and the producer's 1096 decision records.
  - The smallest feasible side is 3769165777477085/806147260742211, about U + 3.5e-15.
  - 810 sides lie inside the isolating interval, so the polynomial comparison was actually exercised.
- **Reconstructions:** every retained record (568 FROZEN, 488 NEAR_U) has a decision, and all source hashes match. The raw reconstructions stay within 2.2e-16 (centres) and 1.0e-15 (angles) of the numeric originals. All 1090 dilated files are exact scalings of the raw ones.
- **Retention:** re-deriving what rules v2 requires from the runner outputs gives 1056 records, and all 1056 were retained, with 0 missing.
- **Replay:** four jobs were replayed and are bit-identical apart from timing: `place_v1` a0156, `place_v2` a0098, `place_v1` c0516, and CMP1 grid #34. Regenerating 11 exact files gave identical hashes.
- **Statistics:** every number in the reply reproduces: the screen table, the job lists, the OBST1 and OBST2 group tables, CMP1 and its prefix, the family-c rate, the surplus 9/52, the pools and the distinct sides.
- **Screen wording:** the screen is described as necessary-condition and discovery-only, and "a screen failure excludes nothing" is stated. See note N1.
- **Budget:** the comparator used the same budget, and all budgets are deterministic. See N3.

**Attack first:** N1 (the scope of the screen) and N5 (dropping the exact files from Git).

---

# CHECK: cons-check-cons-obst

**Object:** `teams/team-b/runs/20260924-04/cons-obst/` (uncommitted, base 130cce63). I did not import the producer's code into my checkers. I ran the producer's own runners only to replay their results.

## 1. Exact check

**Tools:**
- `own_exact_check.py`: projection form of the 4-axis separating-axis test, a closed-form containment check, and root uniqueness by Descartes' rule on the Möbius-transformed polynomial (sign variation 1).
- `run_master_verifier.py`, with the inputs copied from `ba22bc4`. Their hashes equal the producer's copies.

**Controls:**
- The V-control gives exit 0, and exit 1 with `--require-improvement`.
- Lowering L below U, forcing an overlap, and an exact-touching grid: my checker and the verifier agree on all three.

**Results:**

| Set | Files | Feasible and greater than U | Infeasible, L < U | Infeasible, L > U |
|---|---|---|---|---|
| frozen | 1136 | 568 (dilated) | 568 (raw) | 0 |
| near_u | 970 | 843 | 0 | 127 |
| pool | 80 | 77 | 0 | 3 |

There are no equal cases and no feasible file with L < U.

## 2. Rules v2 compliance

- **No tolerance gate.** `retain_v1.js` sends every L < U_FLOAT to FROZEN. `place_v2.js` is a separate versioned file. The comparator is used verbatim and retained post hoc.
- **Negative controls.** The negative controls are present and correct, and they ran at 13:48, before the placements started.
- **Numeric originals.** They are kept separately from the reconstructions and never overwritten.
- **Pins.** Every hash in `pins.json` and `campaign.json`, the result files and the MANIFEST (4485 files) matches the files on disk.
- **Campaign records.** Seeds, per-record budgets and stop reasons are recorded.
- **Wall clock.** No batch is wall-clock limited. `Date.now` is used only for timing fields. CMP1 was run without `--minutes` and stopped with `starts_exhausted`.
- **Retroactive scan.** No descent, polished or SLP value is below U_float, and no CMP1 `L_numeric` is below U.
- **Labels.** OBST2 anchoring is labelled as a procedure choice.
- **Inference.** No lower-bound inference is made.
- **Pre-registration.** File creation times agree with the claimed order: jobs before OBST1, and the CMP1 pins after OBST2 and before CMP1.

## 3. Records, pool and exports

- The best side, 4.6755300936045545 (a0156, CMP1 insert #81), agrees across the records, the pools and the exact files.
- The pools hold 352 and 95 records, 25 and 15 representatives, with largest distance to a reference 0.0511 and 0.0572.
- a0156 comes from the P0 screen-fail control.

## Notes

- **N1.** The screen is a necessary condition only if the obstacles stay fixed at their repaired poses and the other 17 − k squares tilt no more than the core allows. The placements satisfy neither condition. The report should state this hypothesis in one sentence. The same applies to the "E1 cluster drops from 10 to 3" probe: it is a float result with the obstacles fixed and scaled.
- **N2.** The exact cross-check covers only b = 1 strip sums (phases 0, 3 and 6, at U − 1e-4). The 64/65 and 0.923 screens and the flow bound that define arms P1 and P2 were not cross-checked exactly. This affects no claim, but the reply omits "b = 1".
- **N3.** Budgets:
  - Energy evaluations were matched: 740,381,494 for CMP1 against 731,683,917 for OBST1 + OBST2 (+1.2%).
  - CPU time was 4137 s against 4478 s, plus 146 s for the screen. Generation CPU time is not reported.
  - SLP started below 4.70 in CMP1 and below 4.72 in OBST. This changed no count.
  - The pinned BM1 mean is 893,014.33, while my recount gives 893,014.48. N is 274 in both cases.
- **N4.** Retention scope: all 568 phase-B end-state energies are at least 9.2e-9, far above ETOL. One edge case exists: `mbhFixed` never compares a kick made on the last hop with the best state so far. This affects search efficiency only. The pre-repair polish state is not recorded.
- **N5.** The reconstructions call float `math.tan`, so regenerating them identically is confirmed on this machine only. If the `*_exact.json` files (9.7 MB) are excluded from Git, keep at least the smallest-L files, or record the platform.
- **N6.** The NEAR_U and pool decisions have no `--require-improvement` record. This matches the stated rule, and my rerun gives exit 1 for all of them.
- **N7.** `control_require_improvement.json` does not store the exit code. My rerun gives exit 1.
- **N8.** The relayed reply was cut off after "Attempted domain", so this check covers the text as relayed plus the files on disk.

**Replay:** see `replay_commands` in `checkpoint.json`. The directory is `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-04\cons-check-cons-obst\`.
