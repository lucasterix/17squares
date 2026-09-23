<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_6460ae73-908). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — verify-x5-repair

## Summary

I checked the resolver's repair of STRUCT Theorem X(5) (resolve/adversary-struct-f0 at 8a8f82d; original STRUCT.md §2 at 70ac1e4). I authored none of these files. I checked all four brief items with my own derivations and my own exact Fraction code, and ran none of the producer, auditor or resolver checkers. The only inputs used are TKPG cor:packing/thm:tokens (inherited-audited) and STRUCT W1-W5 (a candidate). RP3/RP4, MP6/MP7, RP4O1, TA1, SC1 and R were not used.

1. The gap is real, but it is a missing step in the proof, not a false statement. The weak chain gives only x in [U_i, L_i+s], and the closed bound is attained. Exact example at s = 3937/4000: kappa == 1 gives U_1 = m_1 = d = 3693/5000. The abstract row-r core triple p = (d, 2s, 3s+delta0) satisfies W4(ii)-(iii) with p^(1) = U_1, so the weak chain admits x = p^(1), which is not in the open core. For kappa == 0 the right end is attained too: L_1+s = M_1 = 2s. No classical point equals U_i, because a > d.
2. The 5-step repair is sound. Generic means the same as in TKPG (lines 84-87), and |N ∩ I| <= 30. eps = min(dist(a, N ∪ {d,s}), distance of x to the endpoints of core i) gives, for every |a'-a| < eps, that a' is generic and ks+a' lies in core i. Hence k_i(a') = k by geometry alone, then m_i < x < M_i, then x is in (U_i, L_i+s) and in X_4. Neither kappa monotonicity nor L_i <= U_i is needed.
3. Strictness is sound, and the extra length is at least iota in both cases. In case 1 the bound m_1 <= a' < s follows directly from the definition, so the resolver's appeal to monotonicity is not needed. My own W5 code reproduces the Y_4 extras exactly: 7821/160000, 5127/160000, 5127/160000, 7821/160000 (= 3iota+6delta0 or 3iota+2delta0). The s' values are also recorded.
4. X(1)-(4) and Corollary K do not depend on (5). In Proposition G, the displayed containment, the d-iota bound, the margin and the wall-gap remark do not depend on it either. The final sentence of Prop G ("A_j meets the missing set") and the adversary's |A_j ∩ M| > iota do use the non-strict half of (5). No proof uses the strictness half.

The harness refused REPORT.md, so the full report is in REPORT.txt. REPORT.md is still the early 'IN PROGRESS' stub and should be replaced by REPORT.txt's content.

## Overall

SOUND. The GAP is confirmed as a proof gap: the closed bound is attained (U_1 = m_1 = d at kappa==1), but X(5) itself is true. The resolver's 5-step repair and its strictness argument are correct, and all exact extras were reproduced. Objection O1 is closed. TEAM-A-R01-STRUCT stays a candidate pending master review, and dependents such as A-JX stay CONDITIONAL on it. Theorem X excludes nothing by itself, G is unresolved, and the bound stays 4.5625.

### 1. GAP: the weak chain gives only x in [U_i, L_i+s], and the boundary is attained — SOUND

The objection is confirmed as a gap in the written proof. Exact example at s: kappa==1 gives U_3 = 147339/40000, U_2 = 172481/64000 and U_1 = min(d, s+d-iota-2delta0) = d = m_1. The abstract row-r core triple p = (d, 2s, 3s+delta0) satisfies W4(ii)-(iii) with L_i <= p^(i) <= U_i and p^(1) = U_1 exactly, so the weak chain admits x = p^(1), which is outside the open core. For kappa==0 the right end is attained: L_1+s = M_1 = 2s. The classical points d+1/n tend to U_1, so no uniform margin exists. x = U_1 is never classical (a > d), so (5) itself is not false. The same example holds at s'.

Repair / gap: None needed. The gap is the one the repair addresses.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/verify-x5-repair/check_x5_repair.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/verify-x5-repair/check_x5_repair.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/verify-x5-repair/REPORT.txt

### 2. Repair steps 1-5: local constancy, open cores, finiteness of N, quantifiers — SOUND

The genericity convention is the same as TKPG cor:packing (probe = core endpoint). N ∩ I is finite with at most 30 points, because the translates I+ks are disjoint. Take eps = min(dist(a, N ∪ {d,s}), dist of x to the endpoints of core i) > 0. Then every a' with |a'-a| < eps is generic and ks+a' lies in the open core i. So k_i(a') = k by the at-most-one-point argument, which uses neither kappa nor monotonicity. This gives m_i <= x-eps/2 < x < x+eps/2 <= M_i, hence x in (U_i, L_i+s) (L_i <= U_i is not needed), and x in C_k ⊂ G_k. The auditor's open-piece form is equivalent, since the breakpoints of kappa and of k_i lie in N. Exact sample: 800 rational row-r triples (80 extremal) and 9,342 classical points, with 0 failures. The sample is not the proof.

Repair / gap: Wording only: the replacement text should say that the piece is a piece of k_i (or kappa) with endpoints in N ∪ {d,s}.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/verify-x5-repair/REPORT.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/verify-x5-repair/check_x5_repair.py

### 3. Strictness (extra length >= iota in both kappa cases) and the Y_4 extras for r = 0..3 — SOUND

Case 1 (some generic a' has kappa >= 1): m_1 <= a' < s holds directly, so monotonicity is not needed. (s, s+iota) lies in strip 1 and in G_0. Case 2 (kappa==0): U_1 = s+d-iota-2delta0 and L_1+s >= 2s, so (s+d-iota, s+d) lies in strip 1 and in G_1. Both intervals lie in the gap [s, s+d], which is disjoint from every C_k. This was checked exactly at s and s'. Grid of 455 kappa: extra >= iota for all of them; the minimum over the W4-feasible ones is 5127/160000 = (1709/420) iota, matching the resolver. My own W5 gives Y_4 extras 7821/160000, 5127/160000, 5127/160000, 7821/160000 = 3iota+6delta0 or 3iota+2delta0 (at s': 19581/400000 and 12831/400000).

Repair / gap: None.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/verify-x5-repair/check_x5_repair.json

### 4. Do X(1)-(4), Corollary K and Proposition G depend on (5)? — SOUND

The resolver's claim is confirmed. X(1)-(4) use W3, W4 (L_i <= p^(i) <= U_i), W5 and the chord level set, and not (5). Corollary K uses W4 and pinning only. In Prop G, the end-interval containment, the d-iota bound, the margin (which needs eps >= 339/25000000; checked exactly, official scale only) and the wall-gap remark do not depend on (5). The final sentence 'A_j meets the missing set' and the adversary's |A_j ∩ M| > iota do use the non-strict containment half of (5) together with X(4). No proof uses strictness. Informational only, not at an immutable commit: the working-tree A-JX draft takes its band facts from TA1, not from X(5).

Repair / gap: None. The repair covers both halves of (5).

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/verify-x5-repair/REPORT.txt

### E1 negative control — SOUND

No exclusion is claimed. Exact count from E1's 60-digit data: 10 squares have tan t <= 1/64 (indices 1,2,6,9,10,11,12,14,15,16), 7 have tan t > 1/63 > tan(1/64), and 0 are undecided. So E1 (L < V) is outside the fifteen-core class.

Repair / gap: None.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/verify-x5-repair/e1_control.py

## excluded_domains_if_sound

None. This is an audit of a necessary-condition statement and excludes no part of the fifteen-core class or any tilt domain.

## adversary_should_attack

(1) The inherited input: that some row-r core contains every probe with k != kappa(a) (cor:packing counting, which needs L < 5 and chords >= 1). (2) Whether the definition of X_4 should be the explicit formula (as used here) rather than claim.json's semantic wording. (3) The step in Prop G's final sentence where A_j meets some C_k in an open set; it relies on A_j not lying in a gap, which itself uses the Prop G margin, valid at the official scale only.

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/verify-x5-repair/REPORT.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/verify-x5-repair/REPORT.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/verify-x5-repair/check_x5_repair.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/verify-x5-repair/check_x5_repair.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/verify-x5-repair/e1_control.py
