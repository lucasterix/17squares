<!-- Materialized by the Team A spawner from the worker's structured final output (wf_9e244eed-ad0). -->

# Result — ext461-indep

## Summary

FULL REPORT (identical to teams/team-a/runs/20260924-03/ext461-indep/REPORT.txt; the harness refused the .md write, so REPORT.md in that directory is an interim stub from 01:49 and this text supersedes it).

# ext461-indep: an independent exact check of the EXT461 certificate (A-20260924-010)

- **Claim.** EXT461 states s_17 > 461300/99853 = 4.61979... It comes from Kleddamag, 17-squares-certified-bound v1.0.0. The method places weighted unavoidable sites and uses strict concentric cores (Mira / Guzhou R038 / J. Levy lineage).
- **Pins.** The external code is at commit a499e2c739ce7853fa04c8bcdc85caf1c2b01b37. The certificate `global-certificate.json` has sha256 0288aaac680131aa675adb63ea6a67e3d363fcca6061d4c788301da7c5d69cec, which I re-hashed. Our worktree is at c5e9ba0 (queue revision 7).
- **My candidate record.** claim.json, id TEAM-A-R02-EXT461-INDEP.
- **Status.** Items 1, 2 and 3 are done. The full alternate cover was feasible, and the run ended with status PASS_FULL_INDEPENDENT_COVER. The computational statements are COMPUTED_RIGOROUS: exact integer arithmetic in my own code. The theorem EXT461 itself stays CONDITIONAL on the separate analytic audit (ext461-analytic) and on master acceptance.

## 0. What I read, and how independent this is

**Read in full:** README.md, PROOF.md, VERIFICATION.md, exact_mixed.py, integer_sweep.py, independent_controls.py, and the certificate's structure.

**Producer evidence:** I used the producer's per-interval minima (evidence/release-replay/python.json) only for comparison, never as evidence.

**Not used:** I imported, copied or ran no producer code. I did not use Node or the venv.

**Disclosure:** I read the producer's checker before writing mine.
- The data conventions come from the certificate format: sites are expanded as sorted(set(D4 orbit)), triples index into that list, and rows are (a, b, t, B) with half-angle tangents.
- I checked these conventions independently:
  - Every one of the 253 triple orbits is exactly the D4 orbit of its first triple.
  - The budget sums exactly: 14,640,116,080 (points) + 2,358,311,276 (triples) = 16,998,427,356 units of 1e-9.
- The mathematical reduction (cores, charge, domain, folding) is the producer's method, which I re-derived.

**What is independent:** the implementation, the algorithm for the minimum, the treatment of the domain, and the direct physical-frame evaluations. This is not an independent proof method.

## 1. Item 1: my own exact per-interval minimum

**Setup for row k = (a, b, t, B).**
- Write t = p/q, C = q^2 - p^2, S = 2pq, R = q^2 + p^2.
- L = 4613/1000 is the container side and A = 99853/100000 the parent side.
- f(u) = (1 + 2u - u^2)/(1 + u^2) = cos phi + sin phi, with phi = 2 atan u.
- r = (A/2) min(f(a), f(b)), H = L/2 - r, and D_k = [-H, H]^2 in coordinates centred on the container.
- f is concave in phi, so its minimum over a row is at an endpoint. The union of the legal centre squares over the row is exactly D_k.

**Charge.** The core is closed. A site is captured when |<s - c, e_i>| <= B/2 for both core axes. The logical charge is the sum of the weights of captured sites plus the weight of every triple with at least two captured sites.

**Lemma U (proved).** The minimum of the charge over the closed square D_k equals its minimum over the open arrangement cells that meet int D_k.
- Proof: capture sets are closed, so each capture indicator is upper semicontinuous.
- A triple indicator is the indicator of a union of closed pair sets, so it is upper semicontinuous too.
- With nonnegative weights the charge is upper semicontinuous and piecewise constant.
- Every point of D_k is a limit of generic interior points, and infinitely many of these lie in a single open cell. So the charge at the point is at least that cell's value.

**How my algorithm differs from the producer's:**

| Step | Producer | This worker |
|---|---|---|
| Sweep direction | along e1 | along e2 |
| Two-of-three charge | signed rectangles ij + ik + jk - 2ijk | logical: the union of the active pair intervals, positive and disjoint, no signed terms |
| Domain | bounding box of the polygon section in each slab (a superset of cells) | exact projection of int D ∩ slab: floor/ceil of the piecewise-linear boundary at the clipped slab ends and at the kinks |
| Range minimum | lazy segment tree (Numba); BigInt in the JS checker | square-root block decomposition, pure Python |
| Witnesses | none per interval | for the argmin cell and random cells: an exact rational interior point by concave maximisation, then the charge recomputed from scratch in the physical frame over all 8,988 sites and 2,008 triples |
| Containment | endpoint argument | four rational quadratics minimised exactly on [a, b] |

- Sentinel breakpoints beyond the domain's extent guarantee that no zero-charge region inside D could be missed.
- The filter drops only sites whose closed capture square misses the domain's bounding box; in practice it dropped none.

**Result on 30 intervals.**
- Targeted rows (18):
  - 0-2 (start) and 7850-7852 (end; row 7852 has b > √2 - 1);
  - 7843-7846 (containment margin exactly 10^-12; I found these rows with my own code);
  - 6236-6238 (the global minimum, equal to Gamma);
  - 6512-6514 (second lowest), 2474 (third lowest), 4305 (second-smallest margin).
- Random rows (12, seed 20260924): 128, 1192, 4481, 4581, 4663, 5174, 5417, 5751, 6446, 6723, 7495, 7705.
- My exact minimum equals the producer's minimum in 30/30 rows. Examples:
  - row 0: 1002070341;
  - row 6237: 1000020517 (Gamma);
  - row 7843: 1000263464;
  - row 7852: 1001963275.
- All 510 direct re-evaluations agree with the sweep.
- Several minima lie in cells that touch the domain boundary, i.e. parents touching a wall (rows 0-2, 128, 1192). My exact domain gives the same values there.

## 2. Item 2: adversarial degeneracy tests (all exact; status PASS, no failures)

**T1-T3: 581 degenerate points over rows 0, 7852, 7843, 6237, 6512, 2474, 4305, 4581:**
- domain corners and edge midpoints: 64;
- random points on domain edges: 96;
- exact crossings of a domain edge with a capture-edge line: 96;
- a site exactly on a core corner: 90, or on a core edge: 102;
- corners and edge midpoints of the argmin-cell closure: 37;
- corners of triple pair rectangles (two triple sites on the core boundary at once): 96.

**Upper-semicontinuity checks at each of those points:**
- The captured set at the point contains the captured set at each of 8 nearby generic points (4,648 neighbours in all).
- The charge at the point is at least the charge at each neighbour.
- Every neighbour inside the domain has charge at least the row minimum.
- 410 sites landed exactly on a core boundary. The lowest charge seen was 1000020517 (= Gamma), never below the row minimum.

**T4: orientation folding end to end, 666 cases.**
- Parent orientations, all rational: exactly 0, pi/2, pi, 3pi/2; ±1e-12 (wraparound at 0); ±1e12 (near pi); approximations of tan(pi/8) and tan(3pi/8) from both sides at precisions 1e-6, 1e-12 and 1e-30; exact row boundaries; 40 random.
- Parent centres touching one wall, two walls, or placed randomly.
- Each case was folded by the explicit D4 map (270 needed the diagonal swap; 126 fell exactly on a row boundary, and both rows were tested), then unfolded.
- Checked in every case:
  - the closed core is strictly inside the open parent;
  - the folded centre lies in D_k;
  - the charge is invariant under D4;
  - the charge is at least Gamma (lowest seen: 1002070341).
- The exact orientation pi/4 is irrational, so no rational test hits it. It is covered by the real-u quadratic containment check.

**T5: touching parents, 60 cases.** Edge-to-edge and vertex-to-edge contacts. In every case the closed cores are strictly separated.

**T6: mutations, to show the checker is not vacuous (row 6237).**
- Lowering one site-orbit weight by 1000 gives exactly Gamma - 1000.
- Lowering one triple-orbit weight by 1000 gives exactly Gamma - 2000.

**Exact census of event ties, all 7,853 rows.**
- Two event lines could coincide only if max(|C/g|, |S/g|) <= N = 461,300,000 (g = gcd(C, S)), or if B·R·D is an integer.
- The minimum over rows of max(|C/g|, |S/g|) is 806,453,250,551, which exceeds N. B·R·D is never an integer. No row has S = 0.
- So there are no event ties in any row: every arrangement vertex is a simple crossing of two lines.

## 3. Item 3: full alternate cover

**Cost, measured.**
- About 1.0 CPU-second per row, or about 2.2 CPU-hours for all rows.
- On the shared machine (load average about 30) it took 1.6-2.5 s wall per row.
- Memory was about 100 MB per process.

**Plan.**
- Two resumable processes, one per half of the rows.
- A frozen, byte-identical checker copy.
- An aggregator that requires every row exactly once, every minimum at least Gamma, and every witness in agreement.

**Run.** Executed 01:47-04:02 CEST with 2 processes. Result: PASS_FULL_INDEPENDENT_COVER.
- All 7853/7853 rows are present.
- Every row minimum is at least Gamma = 1,000,020,517. The global minimum is exactly Gamma, attained only in row 6237.
- Containment, catalogue chaining, D4 closure, the budget, and 17·Gamma = 17,000,348,789 > M = 16,998,427,356 are all checked.
- My per-row minimum equals the producer's in 7853/7853 rows, and the histograms are identical (509 distinct values).
- 39,263 direct re-evaluations agree with the sweep.
- The sweep covered 134,145,215 slabs and 1,904,724,865,425 cells.

## Objections

None raised. No step failed and every per-row value matched.

## Negative control

The side of E1, taken as an exact rational, exceeds 461300/99853 by 0.0557. E1 is therefore not excluded.

## Remaining gap

1. The analytic chain still needs its audit (ext461-analytic) and master review.
2. All three implementations share the same reduction and the same data conventions.
3. Even if EXT461 is accepted, G (s_17 = U) remains open.

## Status: partial

### EXT461-INDEP-COVER — COMPUTED_RIGOROUS

For the EXT461 certificate with sha256 0288aaac...9cec, every row k in 0..7852 and every centre c in the closed square D_k = [-H_k, H_k]^2 (container-centred; H_k = L/2 - (A/2) min(f(a_k), f(b_k)), f(u) = (1+2u-u^2)/(1+u^2)): the logical charge of the closed core (side B_k, angle 2 atan t_k) centred at c is >= Gamma = 1000020517 units of 1e-9. The exact per-row minimum equals the producer's recorded minimum in all 7,853 rows. The global minimum is Gamma, attained only in row 6237.

### EXT461-INDEP-PREMISES — COMPUTED_RIGOROUS

For every row and every real u in [a_k, b_k], the closed core lies strictly inside the concentric open parent (side A, angle 2 atan u): four rational quadratics are positive on [a_k, b_k]. The rows chain exactly from 0, and b_last^2 + 2 b_last > 1. The 253 triple orbits are D4-closed. The budget is M = 16998427356, and 17 Gamma > M.

### LEMMA-U — PROVED

The minimum over the closed square D_k of the logical charge exists and equals the minimum over the open arrangement cells meeting int D_k. The exact cell-selection criterion is x_i < ceil(max hi) and x_{i+1} > floor(min lo) on the clipped slab.

### NO-EVENT-TIES — COMPUTED_RIGOROUS

In no row do two capture-edge lines of the same family coincide: the minimum over rows of max(|C/g|, |S/g|) is 806453250551 > N = 461300000, B R D is never an integer, and no row has S = 0.

### DEGENERACY-TESTS — COMPUTED

581 degenerate points (domain boundary, sites on core edges or corners, the argmin-cell closure, triple pair corners) and their 4,648 neighbours satisfy the upper-semicontinuity inclusion and charge >= row minimum. 666 folding cases (0, pi/2, pi, 3pi/2, near pi/4 on both sides, wraparound, row boundaries, touching walls) satisfy strict core-in-parent, folded centre in D_k, D4 invariance and charge >= Gamma. In 60 touching-parent cases the closed cores are strictly separated. Two mutations are detected exactly.

### EXT461-THEOREM — CONDITIONAL

s_17 > 461300/99853.

## Remaining gap

1. EXT461 as a theorem is still pending. It needs the analytic-chain audit (ext461-analytic) and master acceptance.
2. My check is an independent implementation, not an independent proof method. It uses the same reduction and the same certificate conventions, which I validated through D4 closure and the budget.
3. Even if EXT461 is accepted, 461300/99853 < s_17 <= U leaves G open, and E1 at U is not excluded.
