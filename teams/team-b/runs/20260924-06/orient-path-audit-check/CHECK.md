# CHECK: non-author check of the orient-path audit (B-20260924-010 rev 2)

Checker: Team B `orient-path-audit-check`. I did not write the master object or the audit, and I made no git mutation.

**Object.** `research/master/orientation-path-20260924/ORIENTATION_PATH.tex` at `origin/main` 10e8a54, sha256 `f8dfe54a…1f67`. This equals the audit's `inputs/` copy.

**Audit.** `teams/team-b/runs/20260924-06/orient-path-audit/AUDIT.md`, sha256 `db3c5862…d391`. It is an untracked working copy, not yet committed.

**Conventions.** Closed unit squares with disjoint interiors, so contact is allowed. The container is the closed square `[0,L]^2`.

**Replay.** `python teams/team-b/runs/20260924-06/orient-path-audit-check/oc_check.py`
- Uses the stdlib only, exact Fractions and explicit raises; never run it with `-O`.
- Takes about 37 s and ends with `ORIENT-PATH CHECK PASS`.
- Writes `oc_check_output.json` with LF line endings. Two runs gave byte-identical output, sha256 `b446a0cb…90b0`.
- Reads E1V from 8788a6b and the probe files from cfe8ee49 with `git show`, and checks their sha256.

## 1. Findings that are not SOUND

The audit has **none**: all eight items are SOUND, with three wording notes. I checked each wording note and the load-bearing side claims.

| audit claim | my check | verdict |
|---|---|---|
| "strictly before the right endpoint" should read "strictly increasing on [0,π/4]" | `w' = cos t − sin t > 0` on `[0,π/4)`, and `w` is continuous, so it is strictly increasing on the closed interval. The tex's `B` is the exact inverse: `w(t) = √2 cos(π/4−t)`. | CONFIRMED (wording only) |
| Cor. (boxes): state `H_i` as a sup over the box | In the tex, "throughout their rectangles" qualifies only `R_ij`. The proof needs `H_i ≥ sup_{P_i} min(x,y,V−x,V−y)`, and `h_L ≤ h_V` holds only for the common lower-left corner. | CONFIRMED (wording only) |
| Control: say "for L ≤ V" | The wall and disk facts are stated in `[0,V]^2`, and the contradiction is `L > 5066/1033 > V`. | CONFIRMED (wording only) |
| `k=4` already applies for `N ≥ 10`; the grid of 16 at `L=4` shows `N>(k−1)^2` is needed; 17 axis squares at `L=5` give equality | Exact: the grid of 16 is admissible and the `k=5` value 5 exceeds 4. For the grid of 17 at `L=5`, the chain value and sorted bound both equal 5. | CONFIRMED |
| The rank step for N=17, k=5 is FC1-RANK | The claims.json FC1-RANK statement for N ≥ 17 includes the sorted-bounds clause. | CONFIRMED |
| Control widths < 1033/1000 also violate CM9, H16-R3 and H16W105 | 1.033 is below 2289/2000, below 5479/5000 (so no two exceed it) and below 21/20 (so no three exceed it). | CONFIRMED |

## 2. Spot-checks of SOUND items

**SAT inequality `r ≥ (1+w(δ))/2`, including contact cases: CONFIRMED SOUND.**
- *Independent proof.* `K = A0 + B0` is the Minkowski sum; both squares are centrally symmetric. Every facet normal of `K` is an edge normal `n` of A or B. Its support is `h_A(n) + h_B(n) = 1/2 + w/2`.
- So `K` is circumscribed about the disk of radius `(1+w)/2`. Interiors meet exactly when `q−p ∈ int K`. Hence disjoint interiors force `|q−p| ≥` the inradius, which is `(1+w)/2`.
- *Exact checks (S1).* 381 rotation pairs: 368 octagons, plus 13 squares at δ=0. Every hull edge is parallel to an edge of A or B, and every facet lies at squared distance exactly `((1+w)/2)^2`.
- *Contacts (S2).* 44 placements along facet normals, including δ=0 edge-to-edge and a near-45° case. Each has overlap area exactly 0, and moving `1e-6` inward gives positive area.
- *Boundary contacts (S3).* 400 contacts at the boundary point of `K` along random rational rays. All have area 0 and all satisfy the inequality; each `1e-6` shrink overlaps.
- *Random pairs (S4).* 600 random pairs, 298 of them disjoint by clipping, with 0 violations.
- Equality is exactly the facet-normal (vertex-to-edge or edge-to-edge) contact, which is allowed.

**Mixed-rank chain: CONFIRMED SOUND.** I read every step.
- *Inner squares.* The inner axis square of side `1/w` has each vertex on the unit square's boundary: `max(|c+s|,|c−s|) = |c|+|s|`. It is checked exactly.
- *Colouring.* The greedy colouring of open intervals uses ω colours. Preceding intersecting intervals and the current one all contain `(l, l+ε)`.
- *Chain.* A clique gives disjoint open y-intervals. Otherwise the pigeonhole principle gives a class of k. Sorted disjoint open intervals give gaps `≥ (b+b')/2`, and the wall insets are `≥ w/2`. The `k−2` middle reciprocals are at least the `k−2` smallest.
- *Executed step by step.* Every inequality was checked separately on:
  - both E1V rationalisations (admissible by exact clipping of 136 pairs). Here `ω_x = 4`, the chain runs in x, and `4.1301 ≤ 4.42475 ≤ V`;
  - 18 random exact packings with N=5 and k=3, and 13 with N=10 and k=4. This is a weak test: the minimum `L − bound` is 0.249.
- The sorted-bound lemma held in 2000 random trials.

**Extra (item 8).** Every hand inequality of the rational control holds exactly:
- the wall distance is at least `1251/2500`;
- the minimum squared box distance is `100060009/10^8 > 1`;
- the horizontal sup is `< h+3ρ` and the diagonal sup is `< 101/100 + 3ρ`;
- `w(1/500)` and `w(1/40)` pass their steps, and `5066/1033 > V`.

## 3. Named-consumer proposal (H16W*(107/100)): NEEDS-REPAIR

**Confirmed parts.**
- **Reduction: CONFIRMED.**
  - Take a packing with ≤ 2 widths `> 107/100`. H16-R3 (accepted) gives ≥ 2 widths `> 5479/5000 > 107/100`, so there are exactly two, A and B.
  - A's open inscribed disk `D ⊂ int A` is disjoint from the closed narrow squares and from Z = B.
  - The wall lemma gives `h(p_A) ≥ w_A/2 > 5479/10000`, and `h_V ≥ h_L`. The dihedral normalisation keeps `h`. On the probe root `p ∈ [1/2,V/2]^2`, the cell test `px_hi ≤ 0.5479` is valid even on cells that straddle the diagonal, because `h ≤ p_x`.
  - So H16W* implies M3(107/100), a third tilt `> 4.1657°`.
- **Rule 6 control of the target.** Both E1V versions have 7 widths `> 107/100` and 7 widths `> 5479/5000`, so E1V is not excluded.
- **Added information.** The comparison is right. The width profile `(√2, √2, 1.07, 1, …)` satisfies CM9, H16-R3, H16W105, F15 and also FC1-RANK (4.3488 ≤ V), but not M3(107/100).
- **Pinned inputs.**
  - The two probe hashes match at cfe8ee49. That commit is on `origin/codex/team-b`, not on `origin/main`.
  - The first recorded cell is `p_x ∈ [1/2, 0.50044868]`, and `vol = 0.0385` matches.
  - The work cap and the no-escalation stop gate are present.

**Defects: the input is truncated and the outcome is foregone.**
- **R1.** `fails` holds only the first 2000 of `n_fail` = 111430 (1.8%), and 2000 of 48537 (4.1%) at `N_S = 32`. The proposal treats it as "the recorded failures" and calls a census of them "a precise mechanism result". It is a prefix of the depth-first run, not the failure set.
- **R2.** Every one of the 4000 recorded cells has `px_hi ≤ 0.501346 < 0.5479`, which I checked exactly by input inspection only. So (OW) closes 100% of them trivially, and N1 passes trivially. The "all close ⇒ propose a resumed run" gate would fire on evidence that could not have come out otherwise.
  - About 108k unrecorded failures and 96% of the unexplored volume are uncharacterised.
  - (OW) removes only about 5.1% of the p-root area (display estimate).
  - (ZW) is inert at the recorded cells, because there `h ≈ −0.414` (Z at −45°).
- **R3.** P1 on E1V tests only the (OW) predicate: the wide squares' minimum wall distance is 0.7042. E1V is not an instance of H16W*, since it has 7 wide squares. P2 at `L = 26/5` is not yet constructed, and it too tests only the predicate, not the model. The proposal should say this.

**Repair.**
1. Drop the recorded-fails pass as uninformative.
2. The minimal informative pilot, for master decision only, is **one** capped (≤ 1150 s) generator run of H16W*(107/100) on the (OW)-reduced root `p_x ∈ (5479/10000, V/2]`. It must:
   - record all minimum-width failures with no 2000 cap, or at least a `p_x`/`c`/`h` histogram of them;
   - keep the present stop gate;
   - add the new rule to the exact verifier, together with a non-author audit;
   - rerun the existing H16W E1, zdisk and mutation controls on the modified verifier;
   - include an explicit positive witness (P2) passing through the full rule system, not only through the predicate.
3. Reopening condition, unchanged: interior failures need a new rule, for example the narrow clearance ≥ 1.0140.

## Verdicts

| item | verdict |
|---|---|
| audit items 1–8 SOUND, 3 wording notes | CONFIRMED |
| spot-check SAT inequality + contacts | CONFIRMED |
| spot-check mixed-rank chain | CONFIRMED |
| proposal reduction H16W* ⇒ M3(107/100) | CONFIRMED |
| proposal pilot design (input, outcome, controls) | NEEDS-REPAIR (R1–R3) |

**Assessment.**
- **Validity.** The audit stands. The object is an independently audited and checked candidate proof ingredient; master admission is still pending.
- **Bounds.** Unchanged: `461300/99853 < s17 ≤ U`. No domain is covered.
- **Evidence levels.** My S, R and C runs are exact checks of statements already proved analytically. The random packings are weak evidence.
- **Attack first.** Whether the H16W probe's `minwidth` failures outside the recorded prefix sit at the wall. Nobody has observed this.
