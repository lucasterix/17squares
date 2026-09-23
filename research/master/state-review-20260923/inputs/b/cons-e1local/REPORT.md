# REPORT — cons-e1local (LABELLED local comparison track, family B-CONS)

Provenance: replaces the stale "IN PROGRESS" skeleton; transcribed by the Team B
spawner from the worker's final reply (the harness blocked the final report
write). Queue B-20260923-004 (rev 3). Producer base `4ea6138`; policy `ba22bc4`;
inputs `00050cf`. Runner hashes per session in `campaigns/*/meta.json`
(`pack.js` b3418694..., `branches.js` bd8ce30c...).

- Status: heuristic / numerical search record. NO claim and no `claim.json`.
- Scope: LOCAL to E1 only; it does NOT substitute for the independent searches
  `cons-free` / `cons-assembly`. No lower-bound implication; a failed search
  excludes nothing.
- Outcome: no packing below U in 3,621 recorded runs (all final L >= U within
  float noise); nothing frozen; FREEZE rule never triggered.

## Goal 1 — local analysis of E1 (floats; not a certificate)

- Contacts: 22 touching square pairs, 29 vertices on walls; smallest non-tight
  pair gap 0.02316 (squares 4, 5).
- First order: the 8,192 choices of separating face per touching pair reduce to
  512 distinct linearised cases (the two axis-parallel face options coincide at
  first order, tau = 0). In every case the container cannot shrink to first
  order: equilibrium-stress (Farkas via NNLS) residual <= 3.6e-16; independent
  interior-point LP min dL >= -1.8e-21. Dropping the 7 pairs with more than one
  separating face raises the residual to 0.263 (they carry load). For one case
  the stress (sum 5.2363655, smallest multiplier 0.00498) matches the legacy
  SOLUTION.tex values.
- Rigidity: only squares 2, 4, 9, 13 can move without changing L (9 rattles;
  4 and 13 slide between a face contact and an opposite corner; 2 moves only in
  +x taking 9 along); the other 13 are first-order rigid.
- Second order: OPEN (no analytic proof); numerically all 130 random kicks with
  sigma <= 0.03 settle back at U.

## Goal 2 — branch exploration near E1 (budget ~9,000 s, <= 3 processes)

Optimizer: penalty L-BFGS restores feasibility, then SLP (interior-point LP on
the linearised actual geometry with a trust region) minimises L; after every
step centres and L are rescaled so that all residuals are >= 1e-14.

| Campaign | Branches | Final at U | Other outcomes |
|---|---|---|---|
| B0 small kicks, sigma <= 0.01 | 90 | 90 | none |
| B1 release one contact / force a face | 172 | 164 | +0.0021, +0.0034 |
| B2 release two contacts, delta in {0.03, 0.15} | 1,332 | 1,206 | 12 at +0.0021, 110 at +0.0034, 4 at >= +0.0129 |
| B3 sign flips / tilt axis squares | 91 | 79 | none |
| B4 axis <-> tilted swaps | 123 | 7 | >= +0.0021 |
| B5 kicks, sigma = 0.03 / 0.1 / 0.2 / 0.35 | 160 | 40/40, 28/40, 8/40, 1/40 | none |
| B6 relocate rattler / move sliders | 92 | 14 | >= +0.003045 |
| B7 basin hopping (seed defect, below) | 360 | 149 | none |
| B8 basin hopping, hashed seeds | 300 | 134 | none |
| C1 cluster angle ±15 deg | 62 steps | V-shaped minimum at 0 | one-sided slopes 0.708 and 0.101 per rad |
| C2 square 7 angle ±15 deg | 62 steps | V-shaped minimum at 0 | slopes 0.0148 and 0.284 per rad |
| C3 open one contact to delta <= 0.4 | 777 steps | — | all > U for load-bearing contacts |

All final configurations at U (1,920) stay within distance 0.135 of E1 (rattler
and sliders). Next-best local minima: U + 0.002118 (tilted cluster flips sign,
square 7 joins it; distance 0.267); U + 0.003045 (rattler joins the cluster; core
distance 0.018); U + 0.003396 (0.258); U + 0.004595 (0.863). Forcing any
load-bearing contact open raises L at first order (slope 0.018-0.324).

Distance metric: minimum over the 8 container symmetries and all relabellings of
max_i(|Δcentre_i| + folded angle difference_i [rad]) after scaling the candidate
to side U (exact bottleneck assignment); "core" variant ignores E1's squares 4, 9,
13. Residual convention: nonnegative = feasible; wall residual = min(x, y, L-x,
L-y) over vertices; pair residual = max over the 4 edge normals of the separating
gap.

## Goal 3 — exact export

Master verifier control: passes geometry; `--require-improvement` exits 1 as it
should. The best five groups were converted exactly to rational form (no
inflation needed); all pass geometry in the master verifier and all compare
GREATER than U (no improvement); `--require-improvement` not run (no L < U).
Spawner check: `exact/cand_final_rank1.json` (sha256 0cac93ff...) passes geometry
with L = 46755300936046691/10^16 > U.

## Defects recorded (not hidden)

- B7 random-number defect: seeds differing by small amounts gave each chain the
  same move type (chain 1 swaps/kicks, 2 kicks, 3 flips); rerun as B8 with hashed
  seeds.
- Some sessions stopped to respect the 30-minute batch limit (recorded in each
  `meta.json`); one C3 step warm-started from E1 by the unpatched runner
  (annotated).

## Reproduction (from this directory)

    python e1_contacts.py
    python e1_firstorder.py                      # ~70 s
    python dump_rows.py && node rigidity.js      # ~14 min
    node smoke.js
    node branches.js <campaign> [--limit N] --out <fresh dir>
    node pool.js
    python records.py
    python exact_export.py exact/num_final_rankK.json OUT.json
    python inputs/verify_rational_packing.py OUT.json

Files: `pool/pool.json` (187 groups of distinct final L, 17-digit data,
residuals, distances, contacts; grouping post hoc), `campaigns/ALL_BRANCHES.tsv`
(every branch), `campaigns/*/campaign_record.json` (campaign.example.json
schema), `exact/` (numerical originals `num_final_rank*.json`, exact candidates
`cand_final_rank*.json`, verifier outputs), `analysis/`.

## Attack first / remaining gaps

(1) SLP linearises each pair with a single separating face (random tie-breaking
plus a re-polish reduce the risk) — could miss a descent via another face;
(2) Goal 1's tightness classification uses gap < 1e-40 on the 60-digit data — not
a certificate for the algebraic E1. Remaining: exact second-order local
optimality of E1 on its free motions; everything far from E1. Next step: none
planned near E1 — construction effort should go to the far-from-E1 searches.
