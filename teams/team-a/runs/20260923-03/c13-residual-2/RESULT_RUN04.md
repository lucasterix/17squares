<!-- Materialized by the Team A spawner from the worker's structured final output (wf_53dad7be-c5f). -->

# Result — c13-residual-2 (resumed in run 20260923-04)

Status: **partial**

## Report

# c13-residual-2: family A-13, a relaxation that couples both directions for moving three-hole patterns
The harness refused REPORT.md, so this text is also in REPORT.txt. The worker resumed in run 20260923-04 after the usage-limit interruption. The pre-interruption report is kept as scratch/REPORT_run03_snapshot.txt.

## Result in brief
**Headline result:** Theorem T12-RC (COMPUTED_RIGOROUS; depends on the core lemma only). No admissible packing at L <= V = 11689/2500 has exactly four unsigned tilts > 1/64 rad with all four of those tilts <= 12 deg. No hole pattern is assumed, so constant, X, Y and XY patterns are all excluded.
- **Certificate:** one symmetric box [9/10,12]^4 with 8 roots, all closed: 488,914 nodes and 0 leaves. `pf_ledger.py pf/ledger_T12.json` prints LEDGER PASS.
- **Candidate claim:** TEAM-A-R04-C13R2-T12RC (`claim_c13r2_t12rc.json`). The independent audit is still pending.

**Everything else is partial, and none of it is claimed:**
- **T14:** the symmetric box [9/10,14]^4 has 3 of its 8 roots closed. The run is resumable.
- **17 deg:** exploration only.
- **HOME class (task 3):** undecided. The only evidence is heuristic.

## Header
- **Claim IDs / family:** TEAM-A-R04-C13R2-T12RC (candidate, `claim_c13r2_t12rc.json`); family A-13, regime R-C. The extension T14-RC is not claimed.
- **Producer and base:** Team A worker c13-residual-2 (run 20260923-03 research wave, resumed in run 20260923-04, queue revision 4 at be99299).
  - Inputs read at 061367e: c13-residual, thirteen-core, xaudit-c13-residual.
  - No commit by this worker (git read-only).
  - Status: candidate, exact-replayed by the producer; independent audit pending.
- **Domain:** every admissible packing of seventeen closed unit squares in [0,L]^2 with L <= V.
  - Interiors pairwise disjoint; boundary contact allowed.
  - R-C means exactly four unsigned tilts > 1/64 rad: these are the T squares.
  - The other thirteen squares have tilt <= 1/64 rad and carry open cores of side s = 3937/4000.
  - Chords are open. Generic phases avoid the finitely many core endpoints.
- **Dependencies:** the core lemma only (TKPG / THIRTEEN 0.1-0.2, inherited-audited). Its two numerical facts are re-checked exactly by `core_check.py`.
- **Not used:** CM9, WP147, F15, RC1, RP3/RP4, MP6/MP7, C13-TOK, C13-AREA-RC, C14-TOK, C14X, RD-EXT, H16-R3, S1/S2/W+.

## Proof (C13_RESIDUAL2.txt)
### Sections 0-4 (run 03)
- **Relaxation R2M:** the four T squares with their actual centres, tilts and signs, plus the hole field H(a,b) with marginals K(a) and Lambda(b). It includes MRS, hole motion, the probe coupling, and line packing in both directions.
- **Theorem R2M-SOUND:** packing implies relaxation, checked constraint by constraint.
- **Lemma P3:** at every generic phase, the four T squares together contain at most three points of (a,b)+sZ^2.
- **Lemma FREE:** for tilt t <= 28.6 deg, the free set of a square is a tilted square of half-side r(t) = (s w(t) - 1)/2.
- **Lemma PIN:** for tilts <= 12 deg there is a bijection from the four free squares onto the four corners of cl(I^2). So each centre is pinned to a gap cross at 1/3 or 2/3 of the gap, the sites lie in {0,1,2}^2, and the sites are distinct.
- **Symmetry** reductions.

### Section 5 (new in run 04)
- **Lemma FOLD-SUM:** at a generic a, the sum over columns of the maximal number of probe cells (maximum taken over b) is <= 3. Reason: K(a) does not depend on b.
- **Lemma HM:** holes move up as b grows, but the probe index of a fixed square decreases. So a square that the vertical phase segment passes beside forces two holes in its column.
- **Lemma SIDE:** the side of the free square on which a phase lies determines the column (or row) of the probe.
- **Lemma PIN':** PIN holds up to 17 deg, with sites -1..3 filtered by the container.
- **Exact certifier `p3fold.py`:** branch and bound over options (tilt interval, sign, corner, offset box). Every refutation is recomputed in Fractions:
  - option validity;
  - rank order;
  - P3 at sample phases (Lemma K2 inner rectangles and the free-set reach test);
  - FOLD-HM for each x/y site tuple, with refuted tuples inherited by descendants;
  - distinct sites.
- `pf_fast.py` (floating point) only proposes what to verify.

### Section 6
T12-RC follows from R2M-SOUND, PIN, FOLD-SUM/HM/SIDE and the certificate for the symmetric box [9/10,12]^4. The labels are exchangeable, which leaves 8 sign patterns once the square at corner (d,d) is normalised.

### Section 7 (task 3)
- **Lemma CONST-REDUCTION (PROVED):** for constant patterns, R2M reduces to labels plus line packing. The new mechanisms add nothing there.
- **Level W+** (actual cores, plus anchored packing on band lines and on gap lines) is sound. The only evidence about it is floating-point.

## Reproduction
Run in `teams/team-a/runs/20260923-03/c13-residual-2` with `/opt/homebrew/bin/python3`:

| Command | Expected output |
|---|---|
| `core_check.py` | CORE_CHECK PASS |
| `pin_check.py` | PIN_CHECK PASS |
| `selftest_pf.py 5 8` | SELFTEST_PF PASS (9072 side attributions checked exactly) |
| `controls_pf.py` | CONTROLS_PF PASS |
| `pf_ledger.py pf/ledger_T12.json` | LEDGER PASS (68 shards + 4 frontier files, 488,914 nodes; cover cells 1) |

- **Full re-run:** `PF_SHARDS=pf/replay python3 pf_run.py pf/manifest_T12.json 100000 4`. Every shard is deterministic.
- **Nodes per root:** 58815, 11035, 12049, 70185, 13069, 69249, 240027 (sharded), 14485. Hashes are in `pf/FROZEN_SHA256_T12.txt`.
- **Enclosures:**
  - the tau intervals enclose the degree boxes (rounded outward);
  - TD >= |tan(t - phi)|;
  - rho = r_max(1+TD) contains every free square;
  - r_max(1 + TD^2/2) >= r_max sqrt(1+TD^2).
- **Sample phases:** they may be non-generic. Every condition used is open, so it persists at nearby generic phases.
- **Independent partial replay:** `p3cert2.py` (P3 only) closed [6,12]^3 x [9/10,6] with 48 roots and 14,783,312 nodes (`pf/A_p3cert2_6_12_*`).
- **Non-vacuity control:** with the budget 3 changed to 4, the certifier does not close [11.9,12]^4 root 6 within 20,000 nodes. The original closes it in 8,965 nodes.

## Adversarial checks
Negative controls (`controls_pf.py`, exact):
- **E1:** it has seven tilts > 1/64 rad, so it is not R-C.
- **W-RS witnesses:** they violate PIN.
- **W-H:** t1 = 40.2 deg, outside the domain.
- **Not applicable:** PAIR-WITNESS, N1, s' and NCORE_r1 concern the fifteen-core class.

## Coverage gained and remaining gap
**Gained** (candidate): the domain {exactly four tilts > 1/64 rad, max tilt <= 12 deg} is empty at L <= V. Outside the accepted CM9 cube this removes {exactly four tilts > 1/64 rad, 9 < t1 <= 12}. It supersedes the conditional T12 / T12-C of c13-residual.

**Remaining:**
- **T14** (not claimed): roots 0, 1 and 2 of [9/10,14]^4 are closed (1,153,161 / 238,230 / 231,859 nodes). Root 4 is checkpointed at 218,496 nodes. Roots 3, 5, 6 and 7 were not started.
  - Resume with `python3 pf_run_ck.py pf/manifest_T14a.json 1100` and `python3 pf_run_ck.py pf/manifest_T14b.json 1100`. Then `pf_ledger_ck.py pf/ledger_T14.json` must print LEDGER PASS before any claim.
- **17 deg:** exploration only. One open subtree at resolution 7 was a resolution artefact and closes at resolution 9. It is not known whether the relaxation is empty up to 17 deg.
- **Beyond 17.45 deg:** PIN' fails, because a free square may contain two corners.
- **HOME class (t1 > 28 deg):** R2M says nothing there (CONST-REDUCTION). Heuristically, local float searches at level W+ stay at residual >= 2e-2, against 1.7e-6 when the gap-line packing is dropped. Undecided.
- Also open: G, and the Lean objective.

**Cost of going further:** T14 root 1 alone needs 238k nodes, against 11k for T12 root 1. An optional DISJ strengthening is only a prototype (`scratch/p3fold_ck2_DISJ_experimental.py`) and is not used by any certificate.

## Adversary should attack
1. PIN / PIN':
   - the covering argument;
   - the claim that only one translate meets cl(I^2);
   - the claim that no free square contains two corners (8r^2 < h^2 at 12 deg; d cos t + s sin t < 1 at 17 deg);
   - the container corollary.
2. FREE and SIDE:
   - the corner conditions;
   - the sigma = -1 reflection;
   - the reference-angle bound;
   - p in [-s/2,s/2]^2.
3. HM: that holes move up while the probes of a fixed square move down.
4. FOLD-SUM: that K(a) is independent of b.
5. `p3fold.py`:
   - that every refutation is exact;
   - inheritance of refuted tuples;
   - symmetric-box labels and sign normalisation;
   - the initial e-boxes.
6. Openness at non-generic sample phases.
7. Sharding:
   - determinism of the frontiers and paths;
   - the ledger's recursion and hash pinning;
   - the coverage check.

## Exact statements

- **T12-RC** [COMPUTED_RIGOROUS] (R-C (exactly four tilts > 1/64 rad; the other thirteen <= 1/64 rad) at L <= V; max tilt <= 12 deg. Depends on the core lemma only. Outside the accepted CM9 cube it removes {exactly four tilts > 1/64 rad, 9 < t1 <= 12}.): No admissible packing of seventeen closed unit squares in [0,L]^2 with L <= V = 11689/2500 (interiors disjoint, boundary contact allowed) has exactly four unsigned tilts > 1/64 rad with all four of these tilts <= 12 deg. No hole pattern is assumed.
  Replay: cd teams/team-a/runs/20260923-03/c13-residual-2 && /opt/homebrew/bin/python3 pf_ledger.py pf/ledger_T12.json  (LEDGER PASS); full: PF_SHARDS=pf/replay /opt/homebrew/bin/python3 pf_run.py pf/manifest_T12.json 100000 4
- **FOLD-SUM** [PROVED] (R-C, all hole patterns): For every element of R2M (so for every R-C packing) and every generic a: sum over columns k of sup over generic b of #{l : (a+ks, b+ls) in the union of int T_j} <= 3. The transposed statement also holds.
  Replay: -
- **HM** [PROVED] (R-C, all hole patterns): If one T square contains the probes (a+cs, b1+(l+1)s) and (a+cs, b2+ls) with b1 < b2 (generic), then column c has at least two holes, i.e. mult_c(K(a)) >= 2. The transposed statement also holds.
  Replay: -
- **SIDE** [PROVED] (single unit square vs the lattice z+sZ^2): For tilt <= 28.6 deg and p = c - c0 in [-s/2,s/2]^2: u > r(t) implies X_UR or X_LR is in int T; u < -r implies X_UL or X_LL; v > r implies X_UR or X_UL; v < -r implies X_LL or X_LR.
  Replay: -
- **PIN'** [PROVED] (R-C, tilts <= 17 deg): If all four T tilts are <= 17 deg, the free sets are in bijection with the corners of cl(I^2), the centres are pinned (c_j = kappa_j + (s/2,s/2) + e_j + lattice), sites lie in {-1..3} and are container-filtered, and sites are distinct.
  Replay: /opt/homebrew/bin/python3 pin_check.py
- **CONST-REDUCTION** [PROVED] (constant patterns (includes the HOME class)): For a constant hole pattern, R2M is equivalent to: labels (int T misses the occupied band boxes), pairwise disjointness, container, and line packing. P3, FOLD-SUM and HM are then automatic.
  Replay: -
- **BOX-A** [COMPUTED_RIGOROUS] (R-C, t1,t2,t3 in [6,12], t4 in [9/10,6]): P3 alone excludes the rank-labelled box [6,12]^3 x [9/10,6] (pinned configurations).
  Replay: -
- **T14-partial** [COMPUTED] (R-C, tilts <= 14 deg, restricted to three sign-pattern roots): In the symmetric box [9/10,14]^4, sign-pattern roots 0, 1 and 2 of the p3fold_ck search are closed; roots 3-7 are not. No theorem is claimed.
  Replay: /opt/homebrew/bin/python3 pf_ledger_ck.py pf/ledger_T14.json (currently LEDGER FAIL: roots 3-7 not closed)
- **HOME-W+** [HEURISTIC] (HOME class, t1 > 28 deg): At level W+ (actual cores plus anchored packing on band and gap lines), local float searches for the diagonal HOME orbit reach residual >= 2.1e-2, against 1.7e-6 without line packing. The class is undecided.
  Replay: -

## Remaining gap

R-C with some T tilt > 12 deg is still open.
- T14: only roots 0, 1 and 2 of [9/10,14]^4 are closed. The run can be resumed with pf_run_ck.py, and pf_ledger_ck.py must print LEDGER PASS before any claim.
- 17 deg: the tools are valid up to 17 deg, but it is unknown whether the relaxation is empty there. Beyond 17.45 deg, PIN' fails because a free square can contain two corners. That case needs an enumeration of corner-sharing and corner-free squares.
- HOME class (constant patterns, t1 > 28): R2M provably adds nothing there. The named next datum is level W+ (actual core positions plus anchored packing on gap lines). There is only heuristic evidence so far; it needs an exact certificate, or an exact witness that would name the next lost datum.
- Beyond R-C: other count regimes, G, and the Lean objective are not addressed.
- T12-RC itself still needs its independent audit.

## Adversary should attack

1. PIN / PIN':
   - the covering argument (Free_j closed, generic phases dense);
   - the claim that only one translate meets cl(I^2);
   - the claim that no free square contains two corners (12 deg: 8r^2 < h^2; 17 deg: d cos t + s sin t < 1);
   - the container corollary.
2. FREE and SIDE:
   - the corner conditions;
   - the sigma = -1 reflection;
   - the reference-angle bound p.n1(t) >= (p.n1(phi) - TD|p.n2(phi)|)/sqrt(1+TD^2);
   - p in [-s/2,s/2]^2.
3. HM: that holes move up with b while the probe indices of a fixed square move down.
4. FOLD-SUM: that K(a) is independent of b.
5. p3fold.py:
   - that every refutation is recomputed exactly (lb, verify_cell, side_exact, hm_exact, option validity);
   - inheritance of refuted site tuples;
   - the symmetric-box label argument and the sign normalisation;
   - the initial e-boxes [-R,R]^2.
6. Openness at non-generic sample phases.
7. Sharding: determinism of the frontiers and paths, the ledger's recursion, hash pinning, and pf_cover's order tightening.
