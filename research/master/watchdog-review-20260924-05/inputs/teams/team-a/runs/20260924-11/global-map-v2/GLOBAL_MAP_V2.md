# GM-v2: FC1-RANK layer for the global k-partition map (versioned addendum to GM-v1)

Queue A-20260924-014 rev 4. GM-v1 (`runs/20260924-08/global-map/`, GLOBAL_MAP.md sha256 0ab902db..., ERRATA.md,
global_map.json) and `global-map-check/gm_check.py` stay frozen (hashes re-verified). Inputs: master package
fc5bfa7 `research/master/watchdog-review-20260924-03/` (FC1_RANK.tex, check_rank.py), registry 833d690, RDZB
zb-spec d17ef22 (= master copy spec_ZB.json). Bounds unchanged: 461300/99853 < s_17 <= U. No percentages.

## 0. Notation added to GM-v1 Section 0

- L0 := 461300/99853 (EXT461: L > L0 for every packing), V = 11689/2500. A, K_k, RANK, D_k(e) as in GM-v1.
- For a packing P: S(P) := 1/w_(1) + 1/w_(2) + 1/w_(3), widths sorted over ALL 17 squares (w = cos t + sin t).
- FC1-RANK (master accepted): L >= 2 + S(P). Removed set R_k(L) := {P in K_k n RANK : S(P) > L - 2}.
- New accepted remainder in class k at L: K_k n RANK n {S <= L - 2} (k = 3: also minus C14[const si20]).
- In K_3 the three exceptional squares are ranks 1..3 (by definition of k: they are > eps, the rest <= eps).
  For k >= 4 no labelled triple may replace the global order statistics.
## 1. Accepted layer: what FC1-RANK removes beyond RANK (every class k)

- k = 0, 1, 2: already empty (F15, H16W105). No gain.
- k = 3..17: sup of S over K_k n RANK is 2000/2289 + 5000/5479 + 20/21 (not attained), so R_k(L) is nonempty
  exactly for L < L_RANK := 59430082/12541431 (about 4.7387) > V. Hence R_k(L) is a nonempty profile set for
  EVERY k = 3..17 and EVERY L in (L0, V]. Exact witness: the master control, half-angles (7/80, 13/250, 27/1000),
  k-3 tails 1/100, zeros; value 2558551085245749/541630288317671 > V.
- Shape (certified 1/100-degree brackets of the sups): R_k(V) has tau_(1) < 15.73, tau_(2) < 10.16, tau_(3) < 6.71;
  as L decreases to L0 these grow to 24.52, 13.02, 9.10 degrees. Ranks 4..k are free in (eps, tau_(3)].
- Versus the UNION of accepted scopes: CM9, H16-R3, H16W105 (together RANK), F15 (k >= 3) and EXT461 (the L-range)
  are the only accepted profile predicates; FC1-RANK removes R_k(L) beyond them in every class at every L.
  C14-SI20-FULL is a structural predicate (constant si20 hole orbit, K_3 only); FC1-RANK is orbit-independent, so
  R_3(L) with any other structure is new at predicate level. No derivation of FC1-RANK from the other accepted
  theorems is known; at profile level they do not imply it (control above). Actual packings are not asserted.
- GM-v1 Section 5 line "FC1 ... no gain beyond RANK" is correct only for the uniform-angle corollary FC1.

## 2. Candidate layer (separate; nothing here is accepted)

L*_k := 2 + sup{S : sorted profile in K_k n RANK, outside every RDZB_k orthant}. FC1-RANK removes something outside
RDZB_k at L exactly when L < L*_k. All values certified (enclosure width < 10^-9 shown truncated):

| k | L*_k = 2 + 1/w(e deg) + 5000/5479 + 20/21 with e = | L*_k (display) | beyond RDZB_k |
|---|---|---|---|
| 3 | 21 | 4.638980 | only L in (L0, L*_3); L*_3 < U |
| 4 | 19 | 4.651684 | only L in (L0, L*_4); L*_4 < U |
| 5 | 17 | 4.665804 | only L in (L0, L*_5); L*_5 < U |
| 6 | 16 | 4.673429 | only L in (L0, L*_6); L*_6 < U |
| 7 | 14 | 4.689890 | all of (L0, V] |
| 8 | 47/4 | 4.710488 | all of (L0, V] |
| 9..17 | 21/2 | 4.722964 | all of (L0, V] |

- e is the largest e_1 among the class-k RDZB generators; the sup is approached with tau_(1) just above e and
  tau_(2), tau_(3) at the RANK floors. Exact rational witnesses (outside RDZB_k, in RANK, in K_k) reach each L*_k
  within 10^-6 (gm_v2.json per_class_witnesses).
- T12-RC (k = 4) alone: L* = 2 + 1/w(12 deg) + 5000/5479 + 20/21 (about 4.708084) > V: gain on all of (L0, V].
  RDZB_4 u T12-RC: same L*_4 as RDZB_4 (T12 adds nothing to this comparison).
- Union of profile candidates (RDZB u T12-RC): gain only below U in k = 3..6; on the whole range in k = 7..17.
- Round-2 merge (C14 orbits), ER6 (1/128 frame neighbourhoods), MOM: not profile predicates. Subsumption UNKNOWN.

## 3. Hard profiles from area-scope (orthants tau_(i) <= e_i)

| profile | whole-orthant threshold (reject all iff L < T) | T (display) | rejects all at some L in (L0, V]? |
|---|---|---|---|
| U1 = (45 ; 9^16) | 2 + 1/sqrt2 + 2/w(9 deg) | 4.455170 | no (T < L0) |
| TP0 = (45, 6, 6 ; eps^14) | 2 + 1/sqrt2 + 2/w(6 deg) | 4.526859 | no (T < L0) |
| TP1 = (45 ; 6^4 ; eps^12) | 2 + 1/sqrt2 + 2/w(6 deg) | 4.526859 | no (T < L0) |

The corner (45, e, e, ...) lies in RANK and survives FC1-RANK at every L > T. Master expectation CONFIRMED exactly.
But each orthant loses a nonempty part at every L in (L0, V]: the master control point lies in U1, TP0 (k = 3)
and TP1 (k = 5). FC1-RANK therefore trims these targets without closing any of them.

## 4. E1 and the k = 7 class

E1 (at U) and E1V (at V) pass: FC1-RANK value about 4.1301 < L0 (seven widths > 2289/2000). R_7(L) never contains
E1. The obligation in K_7 stays K_7 n {L < U}; FC1-RANK removes part of it beyond all profile candidates.

## 5. Checker v2 and replay

`/opt/homebrew/bin/python3 teams/team-a/runs/20260924-11/global-map-v2/gm_check_v2.py` (worktree root, about 10 s)
prints `GM-CHECK-V2 PASS` (310 checks) and rewrites gm_v2.json deterministically. The consumer sorts certified
width UPPER bounds of all squares and rejects only on L < 2 + sum of reciprocals of the top three (equality passes).
Controls: E1 at U, E1V at V (pass); master profile control k = 3..17 (rejected); label trap (three labelled
tilted squares that are not the widest: label selection would wrongly reject at V, the global sort does not);
a 10^-6 half-angle box around the control (rejected whole). Author code, not an independent audit.
