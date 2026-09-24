<!-- Materialized by the Team A spawner from the worker's structured final output (wf_c863bfae-48e). -->

# Objection resolution — si20-closure-audit f0

- resolution: **repair**
- severity: cosmetic

# Objection resolution: si20-closure-audit, item "Reconciliation with accepted C14-FOUND" (finding F1)
(The harness refused a REPORT.md write, so REPORT.txt in resolve/si20-closure-audit-f0/ is the report. This text is its full content.)

RESOLUTION: REPAIR. Severity: cosmetic.
The disputed reconciliation step is mathematically correct. The object's dependency list is stale, as the auditor says, and needs a wording repair. I supply that repair below in exact form. It is F1 plus three refinements: R2 (the premise and sub-claims stay named), R3 (the H1 -> H0 transfer is named) and R4 (the other SI20-internal steps are named).

I prove that the repaired list is exactly right: every statement the SI20 certificates and closure use is one of the following:
- in the accepted C14-FOUND;
- Lemma S2;
- the computational premise;
- an SI20-internal step with a written proof.

Nothing changes the truth or the scope of SI20. The list as written over-declares candidates, which is conservative, never unsound.
Labels: PROVED (mapping, sec. 3) + COMPUTED_RIGOROUS (rc_check.py, exact).

- Resolver: resolve/si20-closure-audit-f0 (Team A run 20260924-04). I wrote neither the object nor the audit.
- Object: teams/team-a/runs/20260923-04/c14-orbit20-2/ at immutable commit 431e83c. Files: claim_si20.json, claim_singles.json, claim_tile2.json and PROOF_SI20.txt, plus 34 jobs with 4854 records.
- Auditor's evidence: si20-closure-audit/REPORT.txt, sec. 7 and F1 (sec. 10).
- Accepted reference:
  - control/claims.json at 8aa475b: C14-FOUND, accepted-master-audited.
  - f2ed548:research/master/h16-c14-review-20260923/: MASTER_LEMMAS.tex, REPORT.md, and the frozen C14X.md, DERIVATION.md and o20_verify.py.

## 1. The disputed step
Auditor's detail (summarising its sec. 7): all foundations used except S2 are master-accepted, and C14X sec. 4 is not used. The object calls them candidates, which is stale.

Proposed repair F1: cite C14-FOUND as accepted and keep only S2 as a candidate.

The object's list as written (claim_si20.json; SINGLES and TILE2 are the same):
- "C14-TOK (e),(g) [candidate]";
- "C14X.md sections 1-4";
- "coupled rows [candidate]";
- W+, S1, S2;
- SINGLES and TILE2.

To decide the step I need three things:
- (A) the exact set of statements SI20 uses;
- (B) for each of them, whether it lies inside the accepted scope;
- (C) whether C14X sec. 4 is used.

## 2. (A) Exact inventory (rc_check.py C1-C3, C8)
- C1, kernel identity. The SI20 kernel o20_verify.py has sha256 72f6a5986e5edd24e6f2cc4ebb140b30c21d511d6042c92e15831608a607b7bd.
  - It is byte-identical in three places: the working tree, the object at 431e83c, and the master-reviewed frozen copy at f2ed548.
  - PROVENANCE.json names that copy's source as runs/20260923-03/c14-orbit20/o20_verify.py. The object's COPIED_FROM file records the same sha256.
- C2, pinning. All 68 files of the 34 jobs (9 computed + 25 images) equal their git blobs at 431e83c.
- C3, inventory over every header and every record:
  - Header keys are only {job, si, holes, cells, signs, init, depth, sym01, half, seeds, strong, aa_pairs, ta_cores, derived_from}. There is no rank_cut and no s1_reduced.
  - holes = {(1,1),(2,2)}; si = 20; cells lie in {1,2,B}^2; signs are +-1; strong is a subset of {wl, aa, ta}.
  - Every box satisfies 1/128 <= m0 <= m1 <= 41422/100000.
  - Leaf rows: ta 3,750,148; tt 2,246,620; pk 1,576,960; tc 941,356; aa 816,240; ch 11,480.
  - pk parts: lo and hi 616,522 each; np 181,644; p 112,768; lc and hc 24,752 each.
  - Branches: ta 282,222; tt 250,592; pk 181,488; aa 110,324; tc 108,936.
  - 426,924 spatial splits; 0 empty-box leaves; no other row family.
  - All of these equal the auditor's totals.
- C8. 1644 of the 4854 records use no ta row, and their union closes no type at all. So S2 is load-bearing in all 20 closed types.

## 3. (B) Mapping to the accepted scope (own derivation)
Setting:
- Constants: V = 11689/2500, s = 3937/4000, d = V - 4s, gamma = V - 4, iota = (1-s)/2, sigma0 = 1 - d/64, eps = 1/64.
- Squares: closed unit squares with disjoint interiors in [0,L]^2, L <= V, hence in [0,V]^2. Contact is allowed, chords are open, and generic phases avoid all core projection endpoints.
- Class: exactly three tilts lie in (1/64, pi/4]; the other fourteen are <= eps; the hole set is constant, H0 = {(1,1),(2,2)} or H1 = {(1,2),(2,1)}.

The used statements, in turn:
1. Cores, tokens, monotonicity and Fix. This includes "constant index k <=> p in [ks, ks+d]" (let a -> d+ and a -> s-) and "constant K => all indices constant".
   - Source: MASTER_LEMMAS "Cores and tokens". ACCEPTED.
   - The registry says (a,b,c,d,e,g) and the note says (c),(e),(g). They differ only in parts that SI20 does not use.
2. W1 (p >= iota), W2 (sigma0) and W14 longest paths.
   - Source: MASTER_LEMMAS and C14X sec. 1. The kernel's w14_bounds matches. ACCEPTED.
3. X14, the typing lemma (f >= sqrt2 - gamma > d), and B1-B3.
   - Source: C14X secs. 2-3 and the master REPORT. ACCEPTED.
   - Kernel B3: label 1 gives x <= g + d - f_lo/2; label 2 gives x >= g + f_lo/2; label B gives g + d - f_hi/2 <= x <= g + f_hi/2. These are the weakest forms, with g = 2s.
   - H0 instance, by my own longest paths (C10): X4 = (d, s+iota) u (3s+d-iota, 4s). The dead pieces are [0,d] and [4s,V] (d < 141421356e-8 - gamma). J = [7937/8000, 147339/40000] is the unique live component, with bands C_1 and C_2. So the 18 types are exhaustive.
4. pk np/p/lo/hi.
   - Source: C14X (P). ACCEPTED.
   - The signs of the normals are constant over a box (c > 0 and a > 0).
5. pk lc/hc.
   - Source: C14X coupled mode and DERIVATION.md sec. 4. ACCEPTED.
6. tt.
   - Source: C14X (TT). ACCEPTED.
7. Coupled tc: axis options (w+s)/2; normal options 1/2 + s w/2.
   - Source: C14X and DERIVATION.md sec. 3. ACCEPTED.
8. ch: X_b - X_a >= sigma0 under the asserted guard.
   - Source: C14X ch and DERIVATION.md sec. 2. ACCEPTED.
9. aa: these are exactly the 8 signed forms of S1, on core centres (which are the square centres).
   - S1 holds for every near-axis pair.
   - Source: MASTER_LEMMAS. ACCEPTED.
10. wl: lo >= nb, hi <= V - s - na, gaps >= s + #between. This is exactly W+, and SI20 has constant holes.
    - Source: MASTER_LEMMAS. ACCEPTED.
11. Tilt-box enclosures.
    - Source: C14X sec. 3; the master checked "weakest box directions". ACCEPTED.
    - Exact identities (C4): c' = -4m/(1+m^2)^2, a' = 2(1-m^2)/(1+m^2)^2, w' = -2(m^2+2m-1)/(1+m^2)^2, f' = 1 - 2 gamma w < 0.
12. Certificate, branch and Farkas logic: the same bytes (C1). ACCEPTED.
13. ta = S2. The master explicitly excluded it. CANDIDATE, not re-audited here.

Scope of C14-FOUND:
- The holes are constant.
- There are fourteen A squares of tilt <= 1/64.
- SI20 drops the condition t_max > 8.03 deg. This is inside scope: C14X sec. 0 states that none of its results use it, and the token facts concern only the near-axis squares.
- m = tan(t/2) lies in [1/128, 41422/100000].
- The registry's exclusions (orbit list, merged tilings) are not used.

## 4. (C) C14X sec. 4 is unused (C5, C6)
C14X sec. 4 builds pair jobs on F-domains. SI20 uses no F-domain.

C5, my own cover test (coordinate compression over the full closed domain, boxes oriented by their headers, label exchange only for same-type pairs):
- 14 singles are closed on the full domain: 0102, 0201, 010B, 0B01, 020B, 0B02, 0B0B, each with sign +-.
- 6 pairs are closed on the full domain: (0101 and 0202) x {++, +-, --}. This tested 14,418 elementary cells.

C6: 0 of the 1140 multisets are open. So "C14X sections 1-4" should read "1-3".

## 5. Omissions in the object's list and in F1
- R2. F1's "keep only S2" applies only to the analytic foundations. The repaired list must also keep:
  - the computational premise (each record is a valid certificate for its own header; si20-kernel-check is pending);
  - SINGLES and TILE2.
- R3. The transfer H1 -> H0 is used but named nowhere: PROOF_SI20 treats H0 only, and all certificates have H0. Own proof:
  - Reflect by R(x,y) = (V-x, y). The image lies in [0,V]^2, and unsigned tilts are preserved.
  - Fix gives p in [ks, ks+d], so p' = V - p - s lies in [(3-k)s, (3-k)s+d], which is a constant index 3-k.
  - So the image holes are {(3-k, l)} = H0, and the image lies in C14^c(H0).
  - Exact identities (C9): C_k maps to C_{3-k}, G_k maps to G_{4-k}, and V - 4s - d = 0.
  - The same step is proved in the audit, sec. 4.
- R4. The other SI20-internal steps are: the H0 typing instance, label exchange, checked images, the union and the closure (audited SOUND).

## 6. The repair (claim_si20.json; SINGLES and TILE2 likewise)
dependencies:
- C14-FOUND [master-ACCEPTED; MASTER_LEMMAS.tex, C14X secs. 1-3, DERIVATION.md at f2ed548]. It covers Fix/TOK (e),(g), W1/W2/W14, X14 + B1-B3, pk (np,p,lo,hi,lc,hc), tt, coupled tc, ch, S1 (aa), W+ (wl), the box enclosures, and the certificate logic of kernel sha256 72f6a598 (byte-identical to the master copy).
- Lemma S2 [CANDIDATE; load-bearing in all 20 types; audit SOUND; master acceptance pending].
- The computational premise, 4854 records pinned at 431e83c [pending si20-kernel-check].
- SINGLES and TILE2 [candidates].
- SI20-internal steps with written proofs: H0 typing, label exchange, H1 -> H0 reflection, whole-domain union, 1140 closure.

Drop "C14X sections 1-4" and every "[candidate]" tag on TOK, the coupled rows, W+ and S1. The remaining_gap becomes: S2 and the premise, si12, the moving orbits and G.

Why this suffices:
- Secs. 2-5 show that the list contains exactly the statements used, correctly labelled.
- The change is cosmetic: items only move from candidate to accepted.
- The only unnamed step (R3) has a complete elementary proof.

## 7. Negative control
E1 at V (Team B, 49d4f23) and the legacy E1 each have 7 tilts > 1/64. The bound used is tan(1/64) <= 1/64 + 4/64^3, and the other 10 squares are exactly axis-parallel. So E1 is outside the class, and no exclusion is claimed here.

## 8. Replay
- Command: /opt/homebrew/bin/python3 teams/team-a/runs/20260924-04/resolve/si20-closure-audit-f0/rc_check.py
- Run it from the worktree root, never with -O. It takes about 80 s and prints C1-C10, then RC CHECK PASS.
- It uses the standard library and Fraction only, and imports no code from the producer or other workers.
- Git use was read-only (show, ls-tree). Hashes are in MANIFEST_SHA256.txt.

## 9. Remaining gap
- SI20 stays CONDITIONAL on S2 and on the computational premise.
- Still open: master acceptance of C14-SI20-FULL, si12, the moving orbits, G and the Lean objective.
- 147/32 <= s_17 <= U.
