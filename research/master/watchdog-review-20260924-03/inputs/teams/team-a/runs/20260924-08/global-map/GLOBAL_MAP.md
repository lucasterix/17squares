# GM-v1: global k-partition coverage map (addendum to the C14 residual ledger)

Versioned addendum to the FROZEN ledger `teams/team-a/runs/20260924-06/c14-residual-ledger/`
(ledger.json sha256 627ee0d1..., not edited). Queue A-20260924-014 rev 1, part 1. Bookkeeping only:
no new exclusion, no enumeration, no promotion. Registry: `git show d17ef22:control/claims.json`
(sha256 in global_map.json). Bounds unchanged: 461300/99853 < s_17 <= U. No percentages anywhere.
ACCEPTED and PROPOSED items sit in separate columns and are never added or merged.

## 0. Domain and notation

- A := {(L,P) : 461300/99853 < L <= V = 11689/2500, P an admissible packing in [0,L]^2} (closed unit
  squares, disjoint interiors, boundary contact allowed). The lower end is EXT461 (a bound on L, not a
  class exclusion); WP147 (147/32 < 461300/99853) is implied by it. Pairs with L <= 461300/99853 are empty.
- tau_i in [0,pi/4] unsigned tilt; eps = 1/64 rad; k(P) = #{i : tau_i > eps} (tau_i = eps is near-axis).
  K_k := {(L,P) in A : k(P) = k}, k = 0..17: disjoint and exhaustive (k is a function of P).
- Sorted tau_(1) >= ... >= tau_(17). Width w(tau) = cos tau + sin tau, strictly increasing on [0,pi/4].
  t_a := w^{-1}(a). Certified (global_map_build.py, exact): t_{2289/2000} in (9.02, 9.03) deg,
  t_{5479/5000} in (5.79, 5.80) deg, t_{21/20} in (2.94, 2.95) deg; t_{21/20} > eps since w(eps) <= 1+eps < 21/20.
- RANK := {tau_(1) > t_{2289/2000}} n {tau_(2) > t_{5479/5000}} n {tau_(3) > t_{21/20}} (all strict).
- D_k(e) := {(L,P) in K_k : tau_(i) <= e_i deg for i = 1..k} (closed), for a sorted generator e.

## 1. How the accepted rank-angle conditions cut across classes

- CM9: some width > 2289/2000, i.e. tau_(1) > t_{2289/2000} (> 9 deg). H16-R3: tau_(2) > t_{5479/5000}.
  H16W105: at least three widths > 21/20, i.e. tau_(3) > t_{21/20} > eps. F15: k >= 3.
- Consequence: A = union_{k=3..17} (K_k n RANK). K_0, K_1, K_2 are empty (H16W105 alone and F15 alone
  each give k >= 3). In every class k >= 3 the three rank conditions constrain ranks 1..3 only; ranks
  4..k are only > eps. None of them is vacuous in any class k >= 3.
- Inside K_3 the three exceptional squares ARE ranks 1..3, so in half-angles m = tan(tau/2) every
  exceptional m > r3 = 110276394/2^32, at least two m > r2 = 54310919/2^30 (master MASTER_ANALYSIS
  e0e12a3), and also (CM9, same argument) at least one m > r1 = 339002070/2^32 (my exact dyadic floor,
  w(r1) < 2289/2000 <= w(r1 + 2^-32)). For k >= 4 no pair or triple of exceptional squares may be
  assumed to be ranks 1..3; C14 pair cuts must not be transferred there.

## 2. The map (at L <= V)

| k | ACCEPTED exclusions applying | Accepted remainder | PROPOSED / candidate (separate) | Remainder if every proposed item were admitted |
|---|---|---|---|---|
| 0,1,2 | F15; H16W105 (tau_(3) > t_{21/20} > eps); H16-R3+CM9 give k >= 2 | empty | (RDZB meets these classes; moot) | empty |
| 3 (C14) | RANK; C14-FOUND (necessary conditions, no exclusion by itself); C14-SI20-FULL (constant si20 orbit, uses S2); C14-O20-POINT (inside SI20) | (K_3 n RANK) \ C14[const si20] | round-2 merge L2 (producer counts: 19/21 other constant orbits, 188/190 moving); RDZB_3 = union of D_3(e), 9 generators; MOM (inside si20 neighbourhood: nothing new) | Section 4 |
| 4 (C13) | RANK | K_4 n RANK | T12-RC = K_4 n {tau_(1) <= 12}; RDZB_4 (8 gens, 5 not inside T12); T14 running, not claimed | K_4 n RANK n {tau_(1) > 12} \ union D_4(e), e in {(19,9,9,9), (18,19/2,19/2,19/2), (16,10,10,10), (13,13,19/2,19/2), (25/2,21/2,21/2,21/2)} |
| 5 | RANK | K_5 n RANK | RDZB_5 (8 gens) | K_5 n RANK \ union D_5(e) |
| 6 | RANK | K_6 n RANK | RDZB_6 (7 gens); ER6: five 1/128-neighbourhoods, all inside K_6 | K_6 n RANK \ (union D_6(e) u ER6 nbhds) |
| 7 (E1) | RANK | K_7 n RANK; contains E1 at L = U | RDZB_7 (5 gens, max tau_(1) <= 14) | K_7 n RANK \ union D_7(e); contains E1 |
| 8, 9 | RANK | K_k n RANK | RDZB_8 (5 gens), RDZB_9 (3 gens) | K_k n RANK \ union D_k(e) |
| 10..17 | RANK | K_k n RANK | RDZB_k: 3 gens (21/2, 9^(k-1)), (99/10, (19/2)^(k-1)), (39/4, 39/4, 9^(k-2)) | K_k n RANK \ union D_k(e) |

RDZB maximal generators (degrees, exact; all 60 orthants of zb-spec.json at d17ef22 restricted to the class;
an orthant with tail 1/64rad and n entries meets exactly the classes k <= n; a degree tail meets all k):
- k=3: (21,9,9) (20,19/2,19/2) (18,10,10) (17,21/2,21/2) (16,11,11) (15,15,19/2) (14,14,10) (13,13,11) (25/2,12,12)
- k=4: (19,9,9,9) (18,19/2^3) (16,10^3) (13,13,19/2,19/2) (25/2,21/2^3) (12,12,10,10) (23/2^3,19/2) (11^3,21/2)
- k=5: (17,9^4) (16,19/2^4) (25/2,25/2,9^3) (12,12,19/2^3) (12,10^4) (11^3,19/2,19/2) (11,11,10^3) (21/2^3,10,10)
- k=6: (16,9^5) (15,19/2^5) (23/2,23/2,9^4) (11,11,19/2^4) (21/2^3,19/2^3) (21/2,10^5) (41/4,41/4,10^4)
- k=7: (14,9^6) (12,19/2^6) (11,11,9^5) (21/2,21/2,19/2^5) (41/4^3,19/2^4)
- k=8: (47/4,9^7) (11,19/2^7) (41/4,41/4,19/2^6) (10^3,9^5) (99/10^3,19/2^5); k=9: (21/2,9^8) (99/10,19/2^8) (39/4,39/4,9^7)
Every maximal generator has e_1 > 9.03, e_2 > 5.80, e_3 > 2.95, so each D_k(e) n RANK is a nonempty set of
profiles (take tau = e): RDZB's profile domains reach outside the accepted rank cuts in every class k >= 3.
Whether packings exist there is not claimed. In k = 4, (12,12,10,10), (23/2^3,19/2), (11^3,21/2) lie inside T12.

## 3. Why the C14 counts do not touch E1 (k = 7)

1. The counts 19/21, 188/190 (L2 merge) and the SI20 closure are statements about K_3 only: their
   hypothesis is exactly three tilts > eps with fourteen near-axis cores whose hole orbits (21 constant,
   190 moving) are enumerated. Since k is a function, K_3 n K_7 is empty; every C14 statement is vacuous
   on K_7. E1 has exactly 7 tilts > eps and 10 <= eps (exact check; labels 0,3,4,5,7,8,13), so it has no
   fourteen-core and no hole orbit at all. The counts are orbit counts inside a restricted enumeration,
   not a fraction of anything.
2. E1 is an actual packing at L = U, and U < V. Every accepted theorem at L <= V must hold for it, and
   it does: all seven tilted squares have width > 2289/2000 (so > 5479/5000 > 21/20); its sorted tilts
   are about (39.8^6, 36.6, 0^10) deg (float display). A universal exclusion of any set containing
   (U, E1) at L <= V is impossible, so K_7 can never be excluded on L <= V; the obligation in K_7 is
   K_7 n {L < U}, with E1 as boundary control at equality.
3. E1 is outside all 60 RDZB orthants (certified by exact degree comparisons: some tau_(i) > e_i in every
   class-7 generator), outside T12-RC (k != 4), outside ER6 (only 10 near-axis squares; ER6 needs 11).
   Team B's exact E1V at L = V gives the same results.

## 4. Inside k = 3: the remaining C14 complement

- ACCEPTED remainder: (K_3 n RANK) \ C14[const si20]. Every other constant orbit and every moving
  structure is open at the accepted level.
- PROPOSED (round-2 merge at L2, producer counts from the frozen ledger, pending master admission;
  CONDITIONAL on C14-TOK/C14X beyond C14-FOUND, the coupled rows and triple semantics, including that
  the 21 + 190 orbit list is exhaustive). Remainder after the merge and SI20:
  C14[const si12: 28 multisets, 137 sign classes] u C14[moving si4: 2 multisets, 7 sign classes]
  u C14[moving si138: 11 multisets, 67 sign classes], each intersected with RANK and with the complement
  of RDZB_3 if RDZB is admitted. (si4 multisets {0e001e11,0e111e22,0e111e22} (1 sign class) and
  {0e111e11,0e111e22,0e111e22} (6); si138: AEE BDE BEE BEG BEH CDE CEE DEE EEE EEG EEH, all with 1e220e22.)
- Third-angle comparison (c14-cut3, run 07): PENDING. Its REPORT.md is still IN PROGRESS; an
  intermediate cut3_result.json exists but is unreported and is not used here. The r1 cut of Section 1
  is an additional accepted consequence the c14-cut3 brief does not list (flag for the spawner).
- si4 continuation (run 06 work4) is running; the frozen cff8876f state is used.

## 5. Not listed as class exclusions

RC1 (rational admission, any class); S2 (ingredient of SI20); GRID-DEFICIT (master draft, conditional
containment; its r = 2 use needs 14 widths <= 21/20, E1 has 10); RP3/RP4, MP6/MP7, FF1, FC1 (domains
inside the CM9 cube, no gain beyond RANK); SC1, M1, TA1, TKPG (k <= 2 or subsumed by F15); L1 (< EXT461).

## 6. Replay

`/opt/homebrew/bin/python3 teams/team-a/runs/20260924-08/global-map/global_map_build.py` (from the worktree
root, < 2 s) prints `GLOBAL MAP BUILD PASS` and rewrites global_map.json deterministically.
