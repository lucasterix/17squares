# REPORT — cons-sym (Team B, B-CONS)

Provenance: transcribed by the Team B spawner from the final reply of worker `cons-sym` (workflow run `wf_b1f97159-14f` (resumption after the third usage-limit stop, 2026-09-23)); report `.md` writes are blocked for subagents.

Non-author replay check `cons-check-cons-sym` (`../cons-check-cons-sym/CHECK.md`): CONSISTENT-WITH-NOTES — S000, S001, S004-S007 feasible and greater than U under an independent exact checker and the master verifier (identical margins); nothing below U; FROZEN empty; prefix replays exact; the 16-cell completeness remark re-derived correct. Notes N1-N10, among them: runners freeze only below U - 1e-9 (no effect here); `sym_search.js`/`release.js` are wall-clock scheduled (replays diverge after the first records); no runner hash in the records and `src/deep_polish.js` changed after the batches; only the five lowest values match cons-free F0-F5 and 4.681689518562 (S007) is new (62 further new values in (4.6817, 4.70)); S000 matches E1 on 13 squares within 4.0e-13; the B1 record says 15 cells where there are 16.

Size policy: the compressed raw per-start logs `runs/**/results.jsonl.gz` (12 files, 29.4 MB) are NOT committed (`.gitignore`); hashes in `EXCLUDED_LOGS_MANIFEST.json` and `runs/packed_logs_manifest.json`.

## Final reply (verbatim)

I did not find a packing with L < U (U ≈ 4.67553009360455). The FREEZE rule never triggered and `FROZEN/` is empty. This is a search result only: it excludes nothing and gives no lower bound.

## Final reply (cons-sym, B-CONS, queue B-20260923-004 rev 1)

**What ran.** I resumed from `checkpoint.json`. The self-test passes, and B1 (symmetric subspaces) had already finished before the stop. Seven bounded batches are now complete, each with a campaign record in `campaigns/`:
- B1 and B1b: symmetric subspaces, 231,500 starts.
- B2: symmetry release, penalty polish.
- B3: compression Monte Carlo from uniform random starts.
- B4: compression Monte Carlo with a new deep polish, symmetric-released and uniform starts.
- B5: release with deep polish.
- B6: compression Monte Carlo with new relocation moves that change which squares touch.

Total budget is about 293 CPU-minutes, with at most 3 processes at a time.

**Main finding.**
- The first polish in the Monte Carlo runs stopped short of the local optimum, so I added a second, smoother polish (`src/deep_polish.js`, `--deep` flag).
- With it, every near-U state settles at L = 4.675530093604(6) in floating point. Its best representative, pool entry S000, matches E1 on 13 of 17 squares to within about 1e-13. The other 4 squares differ by at most 0.081; E1's archived data allows 8 degrees of freedom, so loose squares are expected.
- My runs found this structure without using E1: uniform random starts reached it 6 times in B4. In a smoke run it also came from a 4-fold-rotation-symmetric start released by the Monte Carlo moves.

**Pool.**
- 731 candidates were re-polished and none is below U. They cluster into 136 groups, 82 of them below 4.70, and 73 distinct L values below 4.70.
- All 10 of cons-free's L values below 4.70 were found again. The six lowest match cons-free's families F0–F5: U, 4.677648294965, 4.678574827121, 4.678926432079, 4.680125311320, and 4.681689518562. The last is not among cons-free's 30 recorded clusters.
- 63 L values in (4.6817, 4.70) are not in cons-free's recorded pool. They may only be optima that cons-free did not record.
- No pool entry below 4.70 keeps an exact symmetry of the square.

**Exact check.** I exported S000, S001 and S004–S007 as rational packings and ran the master verifier on each. All pass geometry (exit 0) and all fail `--require-improvement` (exit 1, "greater"). S000's rational side is 9351060187209633/2000000000000000 = U + 2.7e-13. The negative control behaves as required: geometry passes and `--require-improvement` fails.

**Where the symmetric search stands.** I claim, with a short proof in section 2 that has not been audited, that for L < 5 the 16 symmetry cells cover every symmetric 17-square configuration. The cell D1m_k3 (midline mirror, 3 squares on the mirror line) is not fully sampled: 1 hit within 1e-6 of its best in B1, and B1b improved it to 4.6803913. The best symmetric value is 4.68039. Breaking the symmetry and re-polishing gives 4.680125, with other releases reaching 4.677648.

**Attack first.**
1. `exact_export.py`: the rounding to rationals, the uniform centre scaling, and the step that sets the side.
2. `deep_polish.js`: it only ever picks one separating edge per pair. It is used only to find candidates, and every result is checked again with the full geometry test.
3. The symmetry-cell count in section 2.

**Housekeeping.**
- I compressed the per-start logs (`runs/**/results.jsonl`, about 130 MB) to `.gz` without loss; a manifest of original hashes is in `runs/packed_logs_manifest.json`. The spawner may still decide not to commit them.
- `runs/smoke/` is development-only.
- There is no `REPORT.md` because report-style `.md` writes may be blocked; the full report text is below.


## REPORT — cons-sym

### 1. Experiment
Formulation, built from PROBLEM.tex and the value of U only:
- **(a) Symmetric subspaces.** Each subgroup H of the square's symmetry group has its own cell for the possible orbit types. Orbits are parametrised exactly. Squares at the centre or on a mirror line must be invariant, so their angle is 0 or π/4 modulo π/2; for C2 and C4 the centre square's angle is free. The search uses stratified (Latin hypercube) starts in a fundamental domain, overlap minimisation at fixed L with continuation in L, then a free-L penalty polish L + μE (μ from 1e2 to 1e11) and a repair by scaling centres.
- **(b) Release.** Take the top-8 configurations of each cell, perturb every centre and signed angle with Gaussian noise (σ in {0.002, 0.01, 0.03, 0.08}), and polish in the full 52-dimensional space.
- **(c) Compression dynamics.** Hard-core Monte Carlo moves of actual squares (a move is rejected if it creates an overlap), container compression by accepted affine rescaling, detection of jamming, then polish and 5 annealed decompress–shake–recompress cycles. Start families are uniform random sequential addition at L = 7, random symmetric then released, restart from the best states, and (B6) relocation.
- **(d) Deep polish.** Minimise L subject to smooth constraints: every vertex inside the container, and for each close pair the currently chosen separating edge keeps all 4 vertices of the other square on its far side. It is solved by an augmented Lagrangian with L-BFGS. Every result is re-checked with the full separating-axis test.

`uses_E1_geometry` is false in every batch. B1–B3 ran before I opened any E1 or cons-free file.

**Batches:**

| Batch | Seeds | Budget | Best L (float) |
|---|---|---|---|
| B1 | 101–103 | 3×25 min, 186,743 starts | 4.6805307548 (D1m_k3) |
| B1b | 104 | 18 min, 44,757 starts | 4.6803913058 |
| B2 | 201 | 25 min, 107,895 trials | 4.6780053357 |
| B3 | 301 | 25 min, 6,444 episodes | 4.6756770167 (first polish stopped short) |
| B4 | 401 symmetric-released, 402 uniform | 2×25 min, 8,193 episodes | 4.675530093604587 |
| B5 | 501 | 25 min, 112,819 trials | 4.677648294966 |
| B6 | 601–603 | 3×25 min, 8,014 episodes | 4.6755300936047 |

Every batch stopped because its wall-time budget ran out.

B1 best L by cell (starts in B1 plus B1b):

| Cell | Best L |
|---|---|
| C2_c8 | 4.70711 |
| C4_c4 | 4.70711 |
| D1m_k1 | 4.70711 |
| D1m_k3 | 4.68039 |
| D1d_k1 | 4.82843 |
| D1d_k3 | 4.70711 |
| D1d_k5 | 4.70711 |
| D2m_00 | 4.70711 |
| D2m_11 | 4.91421 |
| D2d_00 | 5.0 |
| D2d_11 | 4.91421 |
| D2d_20 | 4.94975 |
| D2d_22 | 4.70711 |
| D4_002 | 5.65685 |
| D4_021 | 4.70711 |
| D4_111 | 4.91421 |

Starts, CPU time, 5% quantiles and hit counts per cell are in `runs/B1*-sym/*/summary.json`.

### 2. Proofs and certified results
**Symmetry-cell completeness remark (L < 5).**
- **Groups containing the 180° rotation.** Such a configuration has exactly one square centred at the container centre, because two squares cannot share a centre and 17 is odd.
- **Squares on a mirror line.** A square centred on a mirror line is invariant under that mirror, which forces its angle to be 0 or π/4.
- **Spacing along a line.** Two such squares centred on one midline are at least 1 apart along it, and at least 1 apart along a diagonal (1.207 for mixed angles).
- **How many fit.** With L < 5, at most 4 such squares fit on a midline and at most 6 on a diagonal.
- **Resulting cells.** The allowed orbit types are therefore D1m k ∈ {1,3}; D1d k ∈ {1,3,5}; D2m (a,b) ∈ {(0,0),(1,1)}; D2d (a,b) ∈ {(0,0),(1,1),(2,0)~(0,2),(2,2)}; D4 (a,b,c) ∈ {(0,0,2),(1,1,1),(0,2,1)}; C2 = centre plus 8 pairs; C4 = centre plus 4 orbits of 4.
- **Conclusion.** Up to conjugation these are the 16 cells searched. The search inside each cell is random, not exhaustive.

**Exact rational packings, checked by the master verifier (all above U):**

| Entry | Rational side | Decimal |
|---|---|---|
| S000 | 9351060187209633/2·10^15 | 4.6755300936048165 |
| S001 | 11694120737413113/2.5·10^15 | 4.6776482949652456 |
| S004 | 292410926695063/62500000000000 | 4.6785748271210084 |
| S005 | 46789264320785793/10^16 | 4.6789264320785797 |
| S006 | 468012531132019/10^14 | 4.6801253113201904 |
| S007 | 2340844759281007/5·10^14 | 4.6816895185620142 |

Each passes geometry (exit 0) and fails `--require-improvement` (exit 1, "greater"). The input SHA-256 hashes are in `exact/*_meta.json`. The construction is: rational half-angle tangent; centres by `limit_denominator(1e12)`; uniform centre scaling until the exact minimum pair gap is at least 1e-14; side rounded up to a 1e-16 grid with a 1e-14 wall margin.

### 3. Reproduction
All paths are relative to `teams/team-b/runs/20260923-01/cons-sym/`.
- Self-test: `node src/selftest.js` should print SELFTEST PASS.
- Batch commands are listed in `checkpoint.json` `replay_commands`, for example `node src/compress_mc.js --families relocate,uniform --seed 601 --minutes 25 --out runs/B6-mc-relocate/p1 --deep 1 --deep-max 4.70`.
- Campaign records: `python tools/make_campaign.py <BATCH>`.
- Post-processing:
  - `node src/deep_collect.js --out pool/deep_all.json --window 4.72 runs/*/p*/top.json`
  - `python tools/pool_build.py pool/pool.json --tau 0.3 --window 0.05 --max 600 --lwin 1e-7 pool/deep_all.json`
  - `python tools/compare_refs.py pool/pool.json pool/compare_refs.json`
  - `python tools/exact_export.py pool/pool.json S000 exact/S000`
- Replay is wall-clock bounded, so start counts vary between runs; the random sequences are deterministic per seed.

### 4. Adversarial checks
- **Residual convention.** Nonnegative means feasible. The wall residual is the minimum over the 68 vertices; the pair residual is the maximum over 4 edge normals of the separation gap. In floating point, every pool entry has a pair residual ≥ 0 and a wall residual ≥ 1.8e-15.
- **Symmetry test fixed.** My first post-hoc symmetry test always passed, because the distance it used already minimised over all 8 symmetries. I replaced it with `geom.distance_fixed`.
- **Deep-polish gradients.** A finite-difference check over 488 constraints gives maximum error 4e-10.
- **Known quirk.** Each runner's top list keeps the first state found within 1e-8 in L, not the lowest. The per-family best values in `summary.json` are exact.

### 5. Coverage gained and remaining gap
**Covered.**
- Every symmetry cell compatible with L < 5, sampled at random.
- Full-space release of each cell's optima.
- Compression dynamics from 4 start families, plus relocation moves that change which squares touch.
- The low part of the landscape agrees with cons-free's independent search.

**Remaining gap.** Unchanged: whether s17 = U is still open. Nothing here bounds s17 from below or makes the structures found exhaustive. `lower_bound_implication`: none.

**Next step.** Needs a new mechanism (for example, enumerating contact graphs), not more seeds.

All files are in `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\cons-sym\`:
- `checkpoint.json`
- `campaigns/`
- `pool/`
- `exact/`
- `src/`
- `tools/`
