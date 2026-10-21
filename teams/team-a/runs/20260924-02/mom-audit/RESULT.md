<!-- Materialized by the Team A spawner from the worker's structured final output (wf_fffa3a56-bc4). -->

# Result — mom-audit

## Summary

# mom-audit: non-author audit of the master polynomial-moment family MOM (A-20260924-009 items 1-2, item-3 recommendation)
(The harness refused a REPORT.md write; REPORT.txt in the directory is the report.)

RECOMMENDATION ON ITEM 3: DO NOT RUN the full-square continuation on the designated targets (recommend_continuation = false).
- Why (PROVED, with an exact check): all five exact R14X+ survivor points of the si-20 cross pair (0101,0202) are realized by 16 pairwise interior-disjoint FULL unit squares in [0,V]^2.
  - This holds with near-axis tilts 0 at all five points.
  - For four of the five, it holds for every near-axis tilt vector in [-1/64,1/64]^14.
- Consequence: by the exact-hierarchy theorem below, no moment certificate of any degree can exclude a domain containing these points. Neither can any common-angle cut that is valid for disjoint families.
- First testable target if the route is ever reopened: an exact realizability test on a surviving point or box of orbit20-2's open (0101,0101) boxes. The test asks whether the modelled full squares are pairwise disjoint for some admissible common tilts. Only a domain with NO disjoint realization can carry a moment certificate.

## Scope and conventions
- Package audited: 1184c11:research/master/new-routes-20260924/. My checker verifies the inputs' sha256 against MANIFEST.json.
- Non-author: I read moment_probe.py and replay_moment.py only to learn the formats. I did not run or import them.
- Verdicts: item 1 SOUND. Item 2 SOUND, strengthened; the core-only continuation is BLOCKED. The item-3 suggestion FAILED at the designated targets (a proved no-go there, not a global ceiling).
- Conventions: closed squares, interiors pairwise disjoint, boundary contact allowed. L <= V = 11689/2500 is reduced to C = [0,V]^2.
- Dependencies: S1 and the core lemma (C14-FOUND, master-accepted), and elementary separating-axis sufficiency.

## Item 1: inequality and degree-8 certificate (SOUND)
- **Proofs.** (1)/(2) and the normalisation (3) are re-derived in MOM_AUDIT.tex. The container norm is V^2 delta/((2k+1)(2l+1)).
- **Own integration.** Legendre polynomials come from Rodrigues' formula. Every square integral is computed exactly by Green's theorem on the square's edges.
- **Container norm.** It equals 7253894363539683159793021/6700443750000000000000000 (about 1.082599) by three methods, and equals the certificate value.
- **Point gap.** Exact point gap >= 3576802903/40000000000 (about 0.08942), which is > 89/1000.
- **Rounding.** Flooring my exact moments to 1e-8 reproduces the certificate's lower sum exactly. Floor rounding gives lower bounds, so the direction is safe.
- **Radius 1/65536.** I re-derived the bound b(1+b)(Bx+By)rho; the hypothesis b <= 1 is unnecessary.
  - With a producer-type bound (Bx about 252.4, By about 252.2), the remaining gap is about 0.021785 > 21/1000. Confirmed.
  - With my own valid, sharper bound, the remaining gap is about 0.026853.
  - The largest dyadic radius is 2^-16 with either bound.
- **E1 control.**
  - e1v.json is byte-identical to Team B's 49d4f23 e1_rational_at_V.json.
  - It is an exactly admissible packing: min separation slack about 1.5e-5.
  - It passes the certificate polynomial: sum - norm is about -0.467.
  - It is not in the certificate domain: it has only 10 axis-parallel squares, and the domain needs 14 near-axis squares.
- **No new coverage (exact).** Under rho-perturbation the S1 expression moves by at most 65/2097152.
  - At the witness, S1 fails on 13 core pairs, including 12:21 by -0.01282 and 10:21 by -0.73338. So S1 excludes the whole neighbourhood.
  - Plain core disjointness does too: the cores of cells (1,0) and (2,1) overlap in area 0.52324.
  - The witness's T-core and T-T separations hold exactly. The certificate essentially detects the 10:21 overlap: those two cores alone violate (1).
- **Degree hierarchy at the witness.** H - M^T M is exactly positive definite for degrees 2-7, so the minimal certifying degree is exactly 8.
- **Overlap ceiling.** For any polynomial, the relative excess is at most the largest Gershgorin row sum of overlaps.
  - H2H2 witness: ceiling 0.5403, which is >= the certificate's 0.0826.
  - H1H1 witness: ceiling 2.03e-4 for all degrees. H1H1 is also S1-dead.

## Item 2: core-only ceiling (SOUND; BLOCKED)
- s(1+eps) = 51181/51200 < 1, so S1 implies that the open cores are disjoint. Exact TC/TT options imply disjoint interiors.
- **Theorem H (PROVED).** For closed squares, (1) holds for all polynomials iff every square lies in C and the interiors are pairwise disjoint. The converse direction uses density of polynomials and the explicit function f = A_i^-1/2 1_{R_i} + A_j^-1/2 1_{R_j}.
- **BLOCKED statement.** Take a core-only configuration satisfying S1 on all 91 core pairs, exact TC/TT options and containment. Every moment test of every degree passes there.
  - So any core-only certificate excludes only configurations already cut out by these pairwise rows.
  - The union over all degrees excludes exactly the configurations where model pieces overlap, which is weaker than S1.
- **Exact demonstration.** At the survivors below, the certificate polynomial passes. At survivor 1, the degree-8 test matrix is positive definite.
- Identities (6) and the orientation-blindness of degrees <= 3 check exactly.

## Item 3: no-go at the designated targets
- **Targets.** Four points are frozen at 00eafc0 (c14-rev5-lemmas/obstruction/exact_*). One is uncommitted (orbit20-2 out/exact_0101-0202_pp_m1-128.json, sha256 5f3b4d24...).
- **Separation at tilt 0.** Minimum separation slacks are 0.10959 (three points), 0.01518 and 0.12594.
- **Robustness in the tilts.** Rotating a near-axis square by at most 1/64 changes its support half-width by less than 1415/128000. So four points stay disjoint for all tilt vectors; for pp_8_8, tilt 0 suffices.
- **What is missing (HEURISTIC float scan).** The largest empty disk among the 16 squares has radius at most 0.294 < 1/2. The seventeenth square is the missing information; that is triple-job or empty-disk C14 work, not moments.

## Reproduction
Run from the worktree root:
- `/opt/homebrew/bin/python3 teams/team-a/runs/20260924-02/mom-audit/check_items12.py` gives `ITEMS 1-2 AUDIT CHECK PASS`.
- `/opt/homebrew/bin/python3 teams/team-a/runs/20260924-02/mom-audit/check_item3.py` gives `ITEM 3 TARGET CHECK PASS`.

All accepted comparisons are exact. Proofs are in MOM_AUDIT.tex; its LaTeX was checked structurally only (no TeX engine). The claim is TEAM-A-R02-MOMCEIL (candidate).

## Objections (none load-bearing)
- O1 (cosmetic): the hypothesis b <= 1 is unnecessary.
- O2 (scope): the certificate detects a non-chain core overlap.
- O3: the H1H1 non-rejection has an exact all-degree pointwise ceiling.
- O4: the item-3 suggestion is provably useless at the named survivors.

## Coverage and remaining gap
- **Coverage gained:** NONE.
- **Registry:** core-only degree escalation BLOCKED. The full-square continuation is NOT RECOMMENDED for the (0101,0202) targets.
- **Remaining gap:** G is unresolved (147/32 <= s_17 <= U). No global ceiling is inferred for moment methods on other domains. orbit20-2's (0101,0101) boxes were not tested.

## Overall

Items 1-2 SOUND with no load-bearing defect; MOM adds NO coverage (its certified domain is already excluded by S1 and by plain core disjointness); core-only degree escalation BLOCKED by an exact hierarchy theorem. Item 3: NOT recommended (recommend_continuation=false) — the designated survivors are provably out of reach of any moment or consistent-angle cut.

### 1a Moment inequality (1)/(2), normalisation (3), Legendre container norm — SOUND

Cauchy-Schwarz proof re-derived. The Jacobian b^2/4 gives normalised moment (b/4) int int p. The container norm equals V^2/((2k+1)(2l+1)) per coefficient. Computed exactly three ways, it equals the certificate value 7253894363539683159793021/6700443750000000000000000.

Repair / gap: none

### 1b Degree-8 certificate: rational square integrals and rounding direction — SOUND

Own integration (Green's theorem on edges, Rodrigues Legendre). The exact point gap is about 0.08942 > 89/1000. The producer floors to 1e-8, which gives lower bounds; my floored values reproduce the certificate's lower sum exactly.

Repair / gap: none

### 1c Uniform perturbation radius 1/65536 (derivative bound) — SOUND

Re-derived the bound b(1+b)(Bx+By)rho; the hypothesis b<=1 is unnecessary (cosmetic). At rho=2^-16 the remaining gap is about 0.021785 with the producer-type bound (> 21/1000 confirmed) and about 0.026853 with my own sharper valid bound. 2^-16 is the largest dyadic radius for both.

Repair / gap: cosmetic: drop b<=1

### 1d E1 control — SOUND

e1v.json is byte-identical to Team B's e1_rational_at_V.json. It is exactly admissible (min separation slack about 1.5e-5) and passes the polynomial with sum-norm about -0.467. It is not in the domain: 10 near-axis squares, and the domain needs 14.

Repair / gap: none

### 1e No new coverage beyond S1 — SOUND

The rho-neighbourhood is excluded by S1: 12:21 fails by -0.01282 and 10:21 by -0.73338, and the uniform margin needed is only 65/2097152. Plain disjointness of cores 10:21 also excludes it (overlap 0.52324). The certificate is essentially a detector for that overlap; the minimal certifying degree at the witness is exactly 8 (exact PSD for degrees 2-7).

Repair / gap: Record: no coverage; stronger than stated (also below plain core disjointness)

### 2 Core-only ceiling (s(1+eps)<1; a common exact point passes all moments) — SOUND

Proved and strengthened by Theorem H: the full moment hierarchy holds iff the pieces are pairwise interior-disjoint and contained. With S1 on all 91 pairs, exact TC/TT and containment, every degree passes, so degree escalation on the same model is BLOCKED. An overlap-ceiling lemma bounds any polynomial's excess by the Gershgorin overlap sum (2.03e-4 at H1H1, all degrees). Exact demonstration at five survivors: degree-8 PSD at survivor 1.

Repair / gap: BLOCKED: no degree-only continuation

### Identities (6) and degree<=3 orientation-blindness — SOUND

Exact Green integrals on 5 rational frames match (7-cos4t)/480, -sin4t/480 and (7+3cos4t)/1440. Degree<=3 moments are orientation-independent.

Repair / gap: none

### 3 Full-square common-angle continuation at the designated targets — FAILED

Proved no-go. The five exact (0101,0202) R14X+ survivors are realized by 16 disjoint full unit squares in [0,V]^2 (tilt 0; four points for all tilts in [-1/64,1/64]^14). So no moment certificate or consistent-angle cut can exclude them. The missing information is the 17th square: the largest empty disk is <= 0.294 (HEURISTIC).

Repair / gap: Not recommended. Reopen only on a domain with no disjoint realization of the modelled pieces (first test: orbit20-2's (0101,0101) survivors). Not a global ceiling.

