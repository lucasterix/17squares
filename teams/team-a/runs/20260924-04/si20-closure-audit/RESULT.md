<!-- Materialized by the Team A spawner from the worker's structured final output (wf_c863bfae-48e). -->

# Result — si20-closure-audit (non-author)

## Summary

# si20-closure-audit: non-author audit of the load-bearing SI20 logic (Team A run 20260924-04)
(The harness refused a REPORT.md write; this REPORT.txt is the report.)

- Assignment: A-20260923-007 r3, item si20-closure-audit (queue revision 8, 8aa475b).
- Object: teams/team-a/runs/20260923-04/c14-orbit20-2/ (TEAM-A-R04-C14O20-SINGLES, -TILE2, -SI20, -PT0101x0202, S2-NEEDED) and its adversary xaudit-c14-orbit20-2/. Both are committed unchanged at the immutable commit 431e83ccd300b35ddd68913445e46a7c6f35e41d (git status of 20260923-04/ is clean). All 94 xaudit pins still match.
- Auditor: si20-closure-audit. I authored none of the audited work. My checkers import nothing from the producer, the xaudit or any other worker (one information-only script runs a hash-pinned COPY of the inherited kernel; sec. 9).
- Status: COMPLETE. Nothing here proves G or changes 147/32 <= s_17 <= U. E1 is not in the class.

## 0. Verdicts

| Item | Verdict | Basis |
|---|---|---|
| S2 (T square vs FULL A square, 12 options, K=(1+W)/2) | SOUND | own proof (sec. 2); matches the kernel's ta rows; exact tests |
| Typing (9 cells {1,2,B}^2, 18 types) | SOUND | own derivation of W14, X4, J and labels (sec. 3); kernel box equal in 90 cases |
| Ordering under D, H, DH, DS, HDS; label exchange | SOUND | own maps (sec. 4); all 25 images predicted exactly; binding box[i] <-> (cells[i], signs[i]) |
| Exact domain union (closed boxes, closed domain) | SOUND | own coordinate-compression checker, two methods (sec. 5): 14 singles + 6 pairs CLOSED |
| 1140-multiset closure | SOUND | own enumeration (sec. 6): 0 open; each of the 20 premises is load-bearing |
| Reconciliation with C14-FOUND | SOUND, with a wording repair (F1) | sec. 7: only S2 is still an analytic candidate |
| Rank-cut structural/header/module-pin repair | SOUND: NOT relied upon by SI20 | sec. 8: no rk rows, no cut region, corner covered by certified boxes |

No load-bearing objection. Three non-load-bearing findings (F1-F3, sec. 10) have explicit repairs.

Conclusion: SI20 (no packing at L <= V in the exactly-three class C14 with constant hole set in orbit si 20) holds CONDITIONALLY on exactly two things:
(i) Lemma S2, a candidate that I find SOUND (as do xaudit-c14-orbit20 and xaudit-c14-orbit20-2);
(ii) the computational premise that each of the 4854 records is a valid certificate for its own header.
The premise is checked by the inherited kernel o20_verify.py (bytes 72f6a598..., master-reviewed at f2ed548 for every row family except ta) and in full by the xaudit's own kernel. The non-author si20-kernel-check of this run is pending.

## 1. Setting, quantifiers and conventions

- Constants: V = 11689/2500, s = 3937/4000, d = V-4s = 3693/5000, gamma = V-4, iota = (1-s)/2, sigma0 = 1-d/64, eps = 1/64, MMIN = 1/128, MMAX = 41422/100000.
- Packings: 17 closed unit squares with pairwise disjoint interiors in [0,L]^2, L <= V, hence in [0,V]^2. Boundary contact is allowed; chords are open; generic phases are as in C14-FOUND.
- Class C14^c(H): exactly three unsigned tilts lie in (1/64, pi/4] (the T squares); the other fourteen are <= 1/64 (the A squares, each with a centred open core of side s); the missing cells of the fourteen tokens are constant, equal to H.
- si 20 is the orbit {H0 = {(1,1),(2,2)}, H1 = {(1,2),(2,1)}}.
- A T square has m = tan(t/2) in (tan(1/128), sqrt2-1], which lies in [MMIN, MMAX], and a sign sigma: its rotation angle is sigma*t mod pi/2 (both signs are valid at t = pi/4). Its frame is u = (c, sigma a), v = (-sigma a, c).

## 2. Lemma S2: own proof (SOUND)

Statement.
- T is a T square with tilt in a box [m0,m1] and sign sigma. A is a square of tilt <= 1/64.
- Their interiors are disjoint. D = C_A - z_T.
- Then one of 12 options holds:
  - +-u.D >= K or +-v.D >= K (4 options);
  - s1 D_x + s2 eps D_y >= K or s1 D_y + s2 eps D_x >= K, for s1, s2 in {+1,-1} (8 options).
- Here K = (1+W)/2 and W = w_lo(1-eps^2/2) - |c-a|_hi eps.

Proof.
(a) Separation.
- int T and int A meet iff D lies in int T0 + int A0. This set equals int(T0 + A0): it is open, convex and dense in the convex body T0 + A0.
- T0 + A0 = {x : n.x <= h_T0(n) + h_A0(n)}, with n running over the 8 unit edge normals of T0 and A0.
- So disjoint interiors give some edge normal n of T or A with n.D >= h_T0(n) + h_A0(n).
(b) Half-widths.
- For a unit square, h(n) = wt(relative angle)/2, where wt(x) = |cos x| + |sin x|, which is even and pi/2-periodic.
- Along a T normal: h_T0 = 1/2 and h_A0 = wt(t - tau')/2, where tau' = sigma*tau and |tau'| <= eps. Along an A normal the roles swap.
(c) The bound, for every real x (no range condition, since |y| >= y):
- wt(x) >= cos x + sin x = w cos tau' + (a-c) sin tau' >= w(1-eps^2/2) - |a-c| eps.
- Over the box, w >= w_lo, because w is unimodal on [0,1] and so its minimum is at an endpoint.
- |c-a| <= |c-a|_hi, the magnitude of the interval enclosure.
(d) The options.
- Along a T normal +-u, +-v: |n.D| >= K.
- Along an A normal: |n.D| <= |D_x| + eps|D_y|, or |D_y| + eps|D_x| for the other normal. These give the 8 signed options. QED.

Kernel match.
- tilt() and Inst.ta in o20_verify.py implement exactly this W, this K and the 12 options.
- In coupled mode the core-centre variable is the A centre (the core is centred).

Exact tests (sa_s2.py):
- 8000 exact checks of wt >= W. Minimum difference 1.27e-5.
- 3000 exact contact configurations (the rational exit of the Minkowski octagon along rational directions).
  - The disjunction always holds. Minimum best slack 6.07e-9 with the point K, 4.23e-5 with a box K.
  - Non-vacuity: at 0.99 of the contact distance, all 12 options fail in 2365 of 3000.
- On actual packings, S2 holds on all 70 (T,A) pairs of Team B's exact E1 at V (minimum slack 1.10e-3) and on all 252 pairs of the nine pack16 configurations (minimum 7.35e-3).

## 3. Typing: own derivation (SOUND; sa_struct.py)

Structure and live component.
- W14 bounds come from Fix, W1 and W2 chains, taken as longest paths.
- X4 = (d, s+iota) u (3s+d-iota, 4s) on both axes.
- The components of the complement are:
  - [0,d] and [4s,V], which are dead ((d+gamma)^2 = (7071/5000)^2 < 2);
  - J = [7937/8000, 147339/40000], the unique live component, which meets exactly the bands C_1 and C_2.
- C_0 and C_3 lie in X4.
- A_i is open with length f = w - 2 gamma a c >= sqrt2 - gamma, and it avoids X4 (on X4 the T chord is <= V-4 = gamma). So A_i lies in J.

Labels (g = 2s):
- '1' (A_i misses C_2): x + f/2 <= 2s + d. The piece [3s, e_R] is dead.
- '2' (A_i misses C_1): x - f/2 >= 2s.
- 'B' (A_i meets both): x - f/2 < 2s and x + f/2 > 2s + d.
- Missing both is impossible.
- So there are 9 cells and 18 types, and every T square has at least one type.

Kernel match.
- The kernel's weakest B1-B3 box equals mine exactly in 90 cases (information only).
- My typing reproduces the declared cells of the actual pack16 configurations.

## 4. Symmetries and coordinate ordering (SOUND; sa_symm.py)

The maps.
- D (x,y) -> (y,x): the sign flips and the cell (lx,ly) becomes (ly,lx).
- H (x,y) -> (V-x,V-y): the sign is kept and labels 1 and 2 are exchanged.
- S (label exchange): cells, signs and box coordinates are exchanged.
- Words act right to left. DS takes a (+,-) job to a (+,-) job with the box coordinates swapped. HDS gives (0202+,0202-) with the coordinates swapped.

Checks.
- All 25 derived jobs have exactly the predicted header and the predicted box of every record.
- sym01 is declared only for two squares of the same type.

Soundness.
- The kernel binds box[i] to (cells[i], signs[i]). Every image is kernel-verified under its own header, and the union binds coordinates by header.
- Label exchange is valid only for same-type pairs, which is the only place it is used.
- The ordering is load-bearing, and it is correct:
  - the (+,-) closure fails without the DS/HDS images, with them alone, or with them mis-oriented;
  - the same-type closures fail without the swapped copies.

Transfer to H1.
- x -> V-x maps C_k to C_{3-k} and G_k to G_{4-k}, the phase a to s+d-a, and tokens (k,l) to (3-k,l). So H1 goes to H0.
- Unsigned tilts and the class are preserved, and the image lies in [0,V]^2. All identities are checked exactly.

## 5. Exact domain union (SOUND; sa_union.py)

Pins: the 34 jobs and 4854 records. Every certificate and header sha256 equals both the producer's replay summaries (verifier 72f6a598) and the xaudit pins.

Structural header check (the analogue of rank-cut repair R1/R2):
- holes are exactly two distinct in-grid ints, equal to {(1,1),(2,2)}, with 14 occupied cells. The kernel copy's structure also has 14 cores and one live component per axis.
- si = 20.
- The cells are valid, the signs are +-1, and the lengths match (1 or 2).
- strong is a subset of {wl, aa, ta}. There are no rank_cut or s1_reduced fields.

Record check:
- Each box is closed and rational with 1/128 <= m0 <= m1 <= MMAX.
- The trees use only pk, tt, tc, ch, aa, ta (no rk, rkclip or ad).
- Leaf rows: ta 3,750,148; tt 2,246,620; pk 1,576,960; tc 941,356; aa 816,240; ch 11,480. These equal the xaudit's counts.

Coverage:
- Each box is oriented to a canonical type order, with swapped copies only for same-type pairs.
- Every elementary open cell of the compressed grid must lie in a closed box. Two independent methods must agree, and self-tests detect 1e-30 gaps.

Results:
- All 14 single types are CLOSED, and every box is individually necessary.
- The four same-sign pair types are CLOSED (1002 boxes, 2304 cells each).
- (0101+,0101-) and (0202+,0202-) are CLOSED (1088 boxes, 2601 cells).
- The rank-cut corner [1/128, r]^2 is covered by ordinary certified boxes.

## 6. Closure (SOUND; sa_closure.py)

- Choose a valid type for each of the three T squares. A closed single or pair sub-multiset yields a certified box containing the (canonically oriented) tilt point of a relaxation that the packing satisfies. Dropping squares only weakens the relaxation.
- 0 of the 1140 multisets is open.
- The singles leave only 0101+- and 0202+-. Two of the three squares then share a cell, and all same-cell sign pairs are closed.
- Removing any single premise re-opens 9 (a single), 3 (a same-sign pair) or 2 (a (+,-) pair) multisets.
- The cross pair (0101,0202) is not a premise. The nine master pack16 files, which I re-verified exactly, are ACTUAL 16-square configurations of this structure with cross types covering all four sign pairs. They lie in no closed type. This supersedes PT0101x0202.

## 7. Reconciliation with C14-FOUND

Accepted (registry 8aa475b; MASTER_LEMMAS/REPORT at f2ed548):
- C14-TOK (a),(b),(c),(d),(e),(g), including Fix.
- W14.
- X14, the typing and B1-B3.
- The rows pk np/p/lo/hi/lc/hc, tt, coupled tc, ch.
- S1 (aa) and W+ (wl).

Candidate:
- S2 (ta). The master's kernel review excluded it. It is load-bearing in all 20 closed types.
- The computational premise.
- C14-SI20-FULL itself.

Not used:
- C14X section 4 (F-domains).
- H16-R3 and the rank cut.
- CM9, WP147, F15, RC1, RP3/4, MP6/7, C13-TOK, RD-EXT and the const-0 certificates.

## 8. Rank-cut repair

- SI20 does not rely on it: no rank_cut header, no rk or rkclip records, no cut region, the corner is covered, and H16-R3 is not a dependency. The binding the repair demands holds for SI20 (sec. 5).
- For future use: c14_rankcut_s1red.py at HEAD is still unrepaired (sha dd00b4c7). The repaired copy (d02989df) exists only at the resolver path, and kc_strong.py is committed (ece1cd5). Swap the module before any rank-cut tile is counted (si12, moving orbits).

## 9. Controls

- E1 and B's exact E1 at V have 7 tilts > 1/64, so they lie outside C14. S2 holds on 70 pairs and S1 on 45 pairs of E1 at V.
- pack16: see sec. 6. S1 also holds on all 91 A-A pairs of each.
- Information only: a sha-pinned scratchpad copy of o20_verify accepts each pack16 configuration. All 156 disjunctions have a satisfied option and all 324 ch rows hold.

## 10. Non-load-bearing findings

- F1. The object's dependency list is stale.
  - Repair (wording): cite C14-FOUND as accepted, keep only S2 as a candidate, and drop C14X section 4.
- F2. Hygiene. verify_jobs.py and cover_union.py import the kernel by name and hash the file on disk (the G4-3 class).
  - Not a soundness defect: the xaudit's own kernel replayed everything, and the pins match.
  - Repair: in the frozen release, hash and exec the exact bytes.
- F3. I agree with the xaudit's objection A1 (the S2-NEEDED gloss) and its repair.

## 11. Reproduction

- Command: sh teams/team-a/runs/20260924-04/si20-closure-audit/run_all.sh (about 1 minute; never -O).
- Expected: SA STRUCT, S2, UNION, CLOSURE (open: 0 of 1140), SYMM, CONTROLS and KERNEL ROWS XCHECK (information only) PASS, then SA RUN_ALL PASS.

## 12. Disclosures

- I read o20_verify.py, o20_symm.py, verify_jobs.py, cover_union.py and closure20.py for their formats. I imported none of them.
- The only execution of producer code is the scratchpad copy. It wrote nothing to the worktree.
- Git was read-only.

## 13. Remaining gap

- The non-author kernel traversal (si20-kernel-check).
- Master acceptance of S2 and of C14-SI20-FULL.
- si12, the moving orbits and all other classes of G.
- The Lean objective.
- Unchanged: 147/32 <= s_17 <= U.

## Overall

SOUND on all audited items. No load-bearing objection was found. SI20 is conditional only on Lemma S2 (a candidate, re-proved SOUND here) and on the validity of the 4854 pinned records (kernel check pending). Three non-load-bearing findings each have a repair.

### S2 (T square vs full A square, 12 options) — SOUND

Own proof via the Minkowski-octagon separation, wt(x) >= cos x + sin x (no range condition) and the cos/sin bounds for |tau'| <= 1/64. It matches the kernel's tilt()/Inst.ta/options exactly. Exact tests: 8000 wt >= W checks, 3000 exact contacts (min slack 6.07e-9 with point K), non-vacuity 2365/3000; holds on E1 at V and on 9 actual pack16 configurations.

Repair / gap: Still a candidate lemma awaiting master acceptance (the master's kernel review excluded ta).

### Typing (9 cells, 18 types) — SOUND

Own W14 -> X4 = (d, s+iota) u (3s+d-iota, 4s); unique live J = [7937/8000, 147339/40000] with bands {1,2}; dead pieces [0,d] and [4s,V]; label pieces dead; labels exhaustive. The kernel's B1-B3 box equals my formulas in 90 cases (information only).

Repair / gap: none

### Coordinate ordering under D, H, DH, DS, HDS and label exchange — SOUND

Own maps: D flips the sign and transposes the cell; H keeps the sign and swaps labels 1 and 2; S swaps squares and coordinates; words act right to left. All 25 derived headers and every record box match the predictions. Label exchange is used only for same-type pairs. The kernel binds box[i] to (cells[i], signs[i]). The ordering is load-bearing, and mis-orientation breaks coverage. The transfer to {(1,2),(2,1)} via x->V-x is checked exactly.

Repair / gap: none

### Exact domain union — SOUND

34 jobs and 4854 records, sha-pinned against both the producer's replay summaries and the xaudit pins. Headers are structurally valid (holes {(1,1),(2,2)}, 14 cores). No rk rows. Own closed-box coordinate-compression cover (two methods) closes 14 singles and 6 same-cell pair types over [1/128, 41422/100000]^N.

Repair / gap: Premise: record validity (si20-kernel-check pending; xaudit full replay done).

### 1140-multiset closure — SOUND

0 of 1140 open. The singles leave only 0101 and 0202; pigeonhole then forces a closed same-cell pair. Every one of the 20 premises is load-bearing. The cross pair is not needed; nine actual 16-square cross configurations confirm it cannot be closed.

Repair / gap: none

### Reconciliation with accepted C14-FOUND — REPAIRABLE

All foundations used except S2 are master-accepted: TOK (a-e,g)/Fix, W14, X14 typing and B1-B3, the pk/tt/tc/ch/lc/hc rows, S1, W+. C14X section 4 is not used. The object's list calling these candidates is stale.

Repair / gap: Wording repair F1: cite C14-FOUND as accepted and keep only S2 as a candidate. Not load-bearing.

### Rank-cut structural/header/module-pin repair integration — SOUND

SI20 does not rely on the rank cut: no rank_cut header, no rk/rkclip records, no cut region, the corner is covered by certified boxes, and H16-R3 is not a dependency. The header/structure binding holds for all 34 headers. c14_rankcut_s1red.py at HEAD is still unrepaired (dd00b4c7); the repaired copy is only at the resolver path.

Repair / gap: Hygiene F2: pin the executed kernel bytes in the frozen release. Swap the rank-cut module before any future rank-cut use.

