<!-- Provenance: full audit text of Team B non-author worker `wp147-adv`, transcribed verbatim by the
Team B spawner from the worker's final reply (the harness blocks report-style .md writes for
subagents). The worker's proofs are in WP147_AUDIT.tex; the spawner replay is recorded in
../../20260922-01/wpoint/REPORT.md. -->

## Summary (worker's final reply)

WP147 audit (non-author, `wp147-adv`), four verdicts:

- **Mathematical implication: SOUND.**
- **Continuum algorithm: SOUND.** Two conditions: the draft's verifier proof must be reworded (wording only), and the verifier options grid, tgrid and maxfail must all be at least 1.
- **Producer implementation (`wp_verify.py`): NOT SOUND unconditionally.** WP-1 is reproduced and there are two more cases, six false acceptances in all. The code is sound when grid, tgrid and maxfail are at least 1. The recorded default run meets that condition, so it is not affected.
- **The 147/32 certificate: VALID.** My own exact checker covers every square position and angle and verifies it on two different grids. I found no load-bearing objection, so s_17 ≥ 147/32 holds, pending master's own inspection.

I did not write `AUDIT.md` because this harness forbids report-style `.md` files. The full proofs are in `WP147_AUDIT.tex` (5 pages, compiles cleanly; built in `%TEMP%`). The audit text for the spawner to save is below.

**What to attack first:** my checker has not been reviewed by anyone else. Start with the 16 coefficient triples in `box_test`, then `r_floor`, then the per-task volume accounting.

---

# AUDIT: WP147 (s_17 ≥ 147/32), independent non-author audit

## 0. Inputs
All three frozen inputs match `PROVENANCE.json` byte for byte (committed bytes at HEAD `86ce301`, source commit `58f2fd1b`):
- `WP_L1176_256.txt`: `b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f`
- `WP_THEOREM.tex`: `2c37e05aa953d35b7e230845887c24069e986cb7999d19e071e9abf738a860b0`
- `wp_verify.py`: `30cd14c96c2ead20792467c635f6ed8ef86f6ecc28cc791c9f848c432b3f6836`

Certificate: K=14, Lint=75264 (L'=147/32), W0=10^9, n=1848 points, total weight 16,973,646,912 < 17·10^9, all weights ≥ 15.

Audit files (LF sha256):
- `wp_adv_check.py`: `0759458b734b37614c759b45a91be683b3d9ce6c3c425d324e182c6ee5c5f3d2`
- `WP147_AUDIT.tex`: `53c11551…`
- `selftest_primitives.py`: `190d143b…`
- `negative_controls.py`: `8038c2ca…`
- `probe_producer_cli.py`: `b046a30d…`

## 1. Mathematical implication: SOUND
Suppose s_17 < L'. By the definition of the infimum there is an admissible packing at some L < L'. Dilate it by λ = L'/L > 1; the dilated squares keep pairwise disjoint interiors. Since Q ⊆ int(λQ), the concentric closed unit squares Q'_i lie inside int(λQ_i). So they are pairwise disjoint as closed sets, and all lie in [0,L']².

Each Q'_i carries weight ≥ W0, and no point of the set lies in two of them. So the total weight is ≥ 17·W0, contradicting total < 17·W0. Hence s_17 ≥ L'.

- Boundary contact is handled: membership uses non-strict inequalities, and the shrinking step makes the squares disjoint.
- The conclusion is s_17 ≥ L', not that no packing exists at L'.
- Rule-6 check: the known packing E1 at U ≈ 4.6755 and the rational packing at V lie above 4.59375, so neither is excluded.

## 2. Continuum algorithm: SOUND, with one wording repair
**Symmetry reduction (Lemma 2).** G = ⟨σ1, σ2⟩ has order 8. It acts on the weighted point set, whose invariance is checked exactly in integers: points are distinct and both generators are checked. It also acts on each single square by gS(c,θ) = S(g(c), det(A)·θ), since AQ = Q and A·R_θ = R_{det A·θ}·A. No symmetry of any packing is assumed.

Reduce the angle modulo π/2 into [−π/4, π/4). Reflect the centre into [0, L'/2]², negating the angle each time. Then swap coordinates if the angle is negative. This gives θ ∈ [0, π/4], i.e. t = tan(θ/2) ∈ [0, √2 − 1].

**Containment and clipping (Lemma 3).** Write r(t) = (cos θ + sin θ)/2 = (1 − t² + 2t)/(2(1 + t²)). For 0 ≤ t ≤ 1, the square is contained iff r ≤ c_x, c_y ≤ L' − r. Also r'(t) = (1 − 2t − t²)/(1 + t²)² ≥ 0 exactly on [0, √2 − 1]. Consequences:
- Clipping with the dyadic floor of r(t₀) keeps every required placement.
- Boxes that straddle √2 − 1 are safe.
- Boxes with t₀ > √2 − 1 hold no required placement, so the overshoot of T_M above √2 − 1 is harmless.
- The upper containment constraint is never used. That is conservative, so the producer's check 2·Lint ≥ 3·2^K is not needed for soundness.

**Wording repair (agrees with master).** The draft's proof of `prop:verifier` says placements with τ ∈ (√2 − 1, T_M] lie in a clipped leaf box. That is false. The proof must track only t ≤ √2 − 1, as the draft's own `rem:tm` already does. This is presentation only.

**Exact membership over a box (Lemma 4, my own derivation).** p lies in S(c,θ) for every centre c in a rectangle R iff R ⊆ S(p,θ), since that set is convex. That holds iff all four corners of R lie in S(p,θ). This gives 16 quadratics in t that must be ≤ 0 on [t₀, t₁]. The characterisation is exact both ways, and it needs neither a sign argument nor t < 1.

The producer's four quadratics q1..q4 are exactly four of my sixteen, taken at the maximising corners. That choice is valid for t ∈ [0, 1) because the coefficient signs are fixed there. Both tests therefore decide the same predicate by different derivations.

**Quadratic maximum (Lemma 5).** The maximum on [t₀, t₁] is ≤ 0 iff both endpoint values are ≤ 0 and not (A < 0, vertex strictly inside, B² > 4AC). The integer scaling keeps signs.

**Shortcuts.** The inscribed-disc shortcut is exact (farthest corner distance ≤ 1/2). The far-point filter is exact (distance > √2/2), and dropping a point is conservative anyway.

**Traversal (Theorem 6).**
- Coverage: top breakpoints ⌊iH/g⌋ run from 0 to H without gaps. Bisection children [a,m] and [m,b] are closed and cover the parent. Every task is finite and fully processed.
- No double counting: points counted at a node are removed from its children's candidate lists, so the counted sets along a root-to-leaf path are disjoint.

## 3. Producer implementation
**WP-1.** I reproduced it with the unchanged `check_cli_objection.py`, run in a scratch `git archive` copy so nothing was written under `research/master`. The regenerated JSON is byte-identical after CRLF normalisation.
- Six false acceptances on the empty certificate `1 10 1 0`: `--grid 0`, `--grid -1`, `--tgrid 0`, `--tgrid -3`, `--maxfail 0`, `--maxfail -1`. Exact counterexample: the square [0,1]² has weight 0 < W0 = 1.
- Cause: a nonpositive grid gives zero tasks; maxfail ≤ 0 stops the loop after the first result.

**Sound under grid, tgrid, maxfail ≥ 1.** Every `break` in `solve_task` follows `fails.append`, and the main loop breaks only when a failure is recorded. So VERIFIED implies every task finished completely.

**Other probes: none gives a false acceptance.**
- `--procs 0/-1`, `--minw nan/inf` and malformed certificates (n too large, trailing token, negative K, non-integer token) crash with a nonzero exit.
- The trailing-data guard is an `assert`, so it is skipped under `python -O`.
- `int()` accepts `1_0`.
- `--nsq` changes which s_n the printed conclusion is about.
- Floats are used only for the give-up width, which can only produce NOT VERIFIED.

**Arithmetic of `process_box` and `rlow`.** Checked line by line against Lemmas 3–5: scales S = K+34 and T = 46, floor direction, vertex test.

**Recorded default run: not affected by WP-1.** I reproduced it with the frozen producer and `--procs 8` in 63 s: 2048 top boxes / 749,512 nodes / 374,871 closed / 909 empty / 0 failures. The counts are identical to `default_replay.json`.

**Differential runs.** The producer rejects my controls N1–N4 and verifies the legacy 4.5625 certificate.

## 4. Independent replay: the certificate is VALID
`wp_adv_check.py` imports no producer code. It enforces a strict parser, option guards (procs 1–8; grid, tgrid, maxdepth ≥ 1), one DONE record for each task id, and exact volume balances per task and in total.

| Run | Top tasks | Nodes | Closed | Empty | Depth | Time | Result |
|---|---|---|---|---|---|---|---|
| 12×12×6 grid | 864/864 | 738,338 | 369,148 | 453 | 34 | 69.5–89.9 s | VERIFIED |
| 7×7×5 grid | 245/245 | 601,259 | – | – | – | 65.5 s | VERIFIED |
| Legacy 4.5625 (positive control) | – | – | – | – | – | 2.9 s | VERIFIED |

- The smallest leaf excess is 996, so every contained square has weight ≥ W0 + 996.
- The corner-touching square at t = 2861299580761/2^45 has exact weight 1,004,000,017. So the true minimum weight is between W0 + 996 and W0 + 4,000,017.
- Self-test: 3000 random boxes checked with exact Fractions for soundness and tightness, plus `r_floor` checks: PASS.

## 5. Negative controls: 27 of 27 behave as expected
- **Mathematical (the traversal fails, and I extracted an exact contained square with weight < W0 for each):**
  - N1 (W0 raised 0.5%): 1,004,000,017 < 1,005,000,000
  - N2 (heaviest orbit halved): 878,897,529
  - N3 (heaviest orbit moved by 1/4): 878,897,529
  - N4 (container enlarged to L' = 4.625): 895,901,260
- **Data:** a single weight lowered or a single point moved fails the invariance check; malformed files and an oversized total are rejected.
- **Coverage and options:** truncated run exits 3; grid 0 or −1, tgrid 0, procs 0 or 9, maxdepth 0 and a non-integer grid all exit 2; a crashing task exits 1; an empty task list is rejected.
- **Mutants:**
  - Caught by the accounting: a gap between children, a dropped child (both variants), a truncated task loop, a dropped task.
  - Double-counting mutant: falsely accepts N1, as designed. This shows the mathematical controls catch an error that no accounting check can see.
- **Informational, not a control:** enlarging by only Lint + 2 (shift by 1) still verifies. The certificate has slack there. I did not pursue it and make no claim about a larger L.

## 6. Replay commands (repo root; Python 3.12; never `-O`)
```
python teams/team-b/runs/20260923-01/wp147-adv/wp_adv_check.py research/master/wp-review-20260923/inputs/WP_L1176_256.txt --procs 8 --json teams/team-b/runs/20260923-01/wp147-adv/runs/replay_147_32.json    # ~70-90 s, VERIFIED
python teams/team-b/runs/20260923-01/wp147-adv/wp_adv_check.py research/master/wp-review-20260923/inputs/WP_L1176_256.txt --procs 8 --grid 7 --tgrid 5    # ~66-74 s, VERIFIED
python teams/team-b/runs/20260923-01/wp147-adv/selftest_primitives.py      # ~80 s, SELFTEST PASS
python teams/team-b/runs/20260923-01/wp147-adv/negative_controls.py        # ~1-4 min, 27/27
python teams/team-b/runs/20260923-01/wp147-adv/probe_producer_cli.py --with-default --procs 8   # ~100 s
```

## 7. Remaining gaps
- My checker has not been audited by a third party.
- Both implementations run on CPython big integers.
- The producer still owes the WP-1 guards and the completed standalone proof. The frozen draft `\input`s three result files that are not in the snapshot.
- Nothing here addresses G or the Lean objective.

---

Everything is in `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\wp147-adv\`:
- `WP147_AUDIT.tex`
- `wp_adv_check.py`
- `selftest_primitives.py`
- `negative_controls.py`
- `probe_producer_cli.py`
- `audit_result.json`
- `checkpoint.json`
- `controls/` (about 550 KB of deterministic control certificates, regenerated by `negative_controls.py`)
- `probes/producer_probes.json`
- `runs/`
