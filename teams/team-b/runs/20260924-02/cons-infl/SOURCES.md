# SOURCES — cons-infl (Team B, queue B-20260924-007 rev 1 / B-20260923-004 rev 2)

Policy: `teams/team-b/runs/20260924-02/WORKER_RULES_ADDENDUM_rev7.md` (public primary sources may be
read; no downloads into the repository, no external code executed).

## GR05 — the method implemented here

- Authors: Thierry Gensane, Philippe Ryckelynck.
- Title: "Improved Dense Packings of Congruent Squares in a Square".
- Venue: Discrete & Computational Geometry 34 (2005) 97–109 (online 20 Oct 2004).
- DOI: https://doi.org/10.1007/s00454-004-1129-z (master source list id `GR05`,
  `origin/main:research/master/literature-review-20260924/SOURCES.json`).
- Access: 2026-09-24, WebFetch of `https://link.springer.com/content/pdf/10.1007/s00454-004-1129-z.pdf`
  (publisher PDF, 262.7 KB). The harness cached the PDF in its own tool-results directory outside the
  repository; it was NOT copied into the repository or into this directory. It was read twice, once in the
  first session and again in full on resumption.
- Reading depth: FULL ARGUMENT, all 13 pages. That covers Sections 2–5 (the notation, the
  maximal-inflation functions psi and phi in Propositions 1–3, and the contact graph), Section 6
  (Procedures 1–4 and the parameters used) and Section 7 (results for n = 5, 10, 11, 17, 18, 29 and 37).
- Parts used (my reimplementation; no code by the authors was seen or run):
  - The container is `[-L, L]^2` with L = 1. Size is measured by the half-diagonal c, so the side is
    c·sqrt(2). Maximal inflation is `omega(C) = min(psi(C), phi(C))` (Prop. 3). A global maximiser gives
    `omega = sqrt(2) L / s_n`.
  - RandomWalking(C, Na, eps, c) (Procedure 1): Na moves of a randomly (or sequentially) chosen square.
    The new centre is uniform in `B(centre, eps) ∩ [-1,1]^2` and the new angle uniform in
    `B(theta, eps)`. A move is accepted iff `min_j psi(z, q_j) >= c` and `phi(z) >= c`.
  - BilliardOfSquares(C, eps1, eps2, Na) (Procedure 2): set eps = eps1 and c = omega(C). While
    eps > eps2, run RandomWalking; if omega(C) > c, set c = omega(C) and double eps, else halve eps.
  - Perturbation(C, eps) (Procedure 3): move every square as above WITHOUT a feasibility test, then
    set c = omega(C), i.e. shrink.
  - WithPerturbations(C, eps1, eps2, factor, Na) (Procedure 4): perturb, then run
    BilliardOfSquares(C, eps, eps/factor, Na). Keep the result and double eps if omega improved;
    otherwise restore C0 and halve eps.
  - Parameters (Section 6): BilliardOfSquares(C, 0.1, 1e-8, 1000) "some thousand times on random
    configurations", then WithPerturbations(C*, 0.1, 1e-12, 1.5, 1000) on good starting
    configurations C*. How the C* were picked is not specified.
- Our mapping: container `[0,1]^2`, common side s. The position radius is eps/2 (`posScale = 1/2`)
  because GR's container has width 2. The angle radius stays eps. psi and phi were re-derived for the
  side s from the separating-axis theorem; see the header of `gr_infl_v2.js`. GR's psi_0 formula
  (Prop. 1) was not transcribed. Our SAT form gives the same quantity: the largest common side at which
  the two squares' interiors are disjoint.
- Results GR report (quoted as literature, not relied on as proof):
  - n = 10: the best known packing is confirmed. Its side is 3 + 1/sqrt(2), as they cite from the
    literature.
  - n = 11: s_11 = 3.87708359..., found several times. Their Fig. 3 caption gives s_11 < 3.877084.
  - n = 17: their Section 6 program leads to Bidwell's packing (Fig. 4, s_17 < 4.675531). They print
    s_17 = 4.6755300960455.
- Note on that printed value: it is 2.4e-9 above U = 4.67553009360455095... It looks like a dropped
  digit ("…0093604…" vs "…009604…"), but that is only our reading. The exact value we compare against
  is always the algebraic U of `inputs/reference_U.json`.
- GR's scope: heuristic upper bounds (constructions) only. They make no optimality or lower-bound claim,
  and none is inferred here.

## Project artifacts used (not external)

- Master verifier and inputs: `ba22bc4:research/master/open-search-20260923/{verify_rational_packing.py,
  reference_U.json, control_packing_at_V.json}`, copied to `inputs/`. sha256 values are in
  `checkpoint.json` and the campaign records.
- Baseline runner: `1908b1a:teams/team-b/runs/20260923-01/cons-free/{cons_free_search.js, slp_polish.js}`,
  copied to `baseline/` (sha256 bd7db178…a1e0 and 6ed31667…132b, equal to the committed bytes).
- Reference structures for family identification: see `inputs/refs_pooled_v1.json` "sources". It holds
  the committed pools of cons-free, cons-assembly and cons-sym, plus E1's float data (committed), plus
  cons-pt's pool. cons-pt's pool was UNCOMMITTED when read; the sha256 of its working copy is recorded.
