<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_04ce973d-921). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Objection resolution — resolve/xaudit-fourteen-core-f0

- resolution: **repair**
- severity_if_defect: proof-gap
- files: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-fourteen-core-f0/check_demand_ii.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-fourteen-core-f0/check_demand_ii.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-fourteen-core-f0/REPORT.txt

## Derivation

RESOLUTION: REPAIR (severity: proof-gap). The statement of FOURTEEN.tex thm:demand (ii)/(iii) is unchanged, but the written LLR/LRR step is a non sequitur. The replacement proof below is complete.

The harness refused REPORT.md, so the same content is in resolve/xaudit-fourteen-core-f0/REPORT.txt.

Object. The object is TEAM-A-R02-C14-FOOT, second half of item (4): FOURTEEN.tex at f505750 (sha256 fa3bc7d4…, identical to the working tree). The objection is the auditor's O1 in xaudit-fourteen-core/REPORT.txt at f505750.

Domain: the class C14.
- 17 closed unit squares in [0,L]^2 with L <= V = 11689/2500. Interiors are disjoint and boundary contact is allowed.
- Exactly three tilts are > 1/64 rad, and the largest is > 8.03 deg.
- Chords are open segments. A phase a in I = (d,s) is generic if no probe a+ks is an endpoint of a core projection.
- Constants: s = 3937/4000, d = 3693/5000, gamma = 1689/2500, h = 4913/20000, D = s+d = 34457/20000.

Dependencies. The repaired proof uses only:
- lem:chord and lem:core (I re-checked ell(1/64) >= 1-t-t^2/2-t^3/6 > s, margin 451/196608000);
- the counting in lem:counts;
- the part of prop:labels re-derived below.
It uses none of RP3, RP4, MP6, MP7, TEAM-A-R01-STRUCT, RP4O1 or any other CONDITIONAL item.

1. The disputed step, re-derived from the definitions.

Premise (P). At a generic phase, the 14 cores contain exactly one probe each, so K(a) is a multiset of size 2. If a+ks lies in A_i, the line carries n_k(a) disjoint chords of length >= 1 and one chord > gamma. Their total is <= V = 4+gamma, so n_k(a) <= 3 and k lies in K(a). Hence at most two distinct labels are demanded at any generic phase.

Phase sets under (ii). The bands are pairwise distinct, so the labels are pairwise distinct.
- W: P = I.
- L on band k: P = (d, beta) with beta-d >= f-d. The left end is >= ks, since otherwise A meets C_{k-1}; for k = 0 this follows from containment.
- R on band k: P = (alpha, s) with s-alpha >= f-d. The right end is <= (k+1)s+d, or <= V when k = 3.
- These three types are exhaustive, because |A| > d > h.

The written step says: "LLR forces the R-interval to be disjoint from both L-intervals, giving f_R + max f_L <= D". But (P) forbids only a phase lying in all three sets. That triple intersection is (alpha_R, beta_*) with beta_* = min beta. So (P) is exactly alpha_R >= beta_*, not alpha_R >= max beta. The written inference is therefore invalid. None of the other stated premises closes the gap: the wall lemma, monotone kappa, the K = {k,k} rule (not applicable, since the labels are distinct), E-exclusivity (which concerns shared labels) and T14-TOK are all satisfied by the counter-configuration in section 3.

2. Repair (PROVED): replacement proof of (ii).

Let P_i be the phase set of T_i. Each P_i is a nonempty open interval.
- A nonempty triple intersection would be open and would contain a generic phase with three labels, contradicting (P). So the triple intersection is empty.
- Two W's: the triple intersection is the third P_i, which is nonempty. Impossible.
- One W: LL and RR have nonempty intersections, so the other two are L and R with disjoint phase sets.
- No W, LLL or RRR: nonempty triple intersection, impossible.
- LLR: alpha_R >= beta_*, so P_R is disjoint from P_{L*}, where L* is the L with the smaller beta.
- LRR: symmetrically, P_L is disjoint from P_{R*}, where R* is the R with the larger alpha.
- In every surviving case, two non-W phase intervals in I are disjoint. So (f_i-d) + (f_j-d) <= |P_i| + |P_j| <= h, that is, f_i + f_j <= D.

Part (iii) follows in the same way with rows.

Consequences:
- The stated conclusion "some i != j with f_i+f_j <= D" holds.
- Item (4) of the claim JSON is unchanged.
- The intermediate "f_R + max f_L <= D" is dropped. Also f_R + min f_L <= D holds.
- Cosmetic: the one-W case should also exclude RR.
- Proposal only: replace lines 289-292 of FOURTEEN.tex with this paragraph. I did not edit the producer's file.

3. Certificates (check_demand_ii.py, Fraction only).

(A) The auditor's configuration, made exact.
- L on band 1 with phases (d, d+1/20); L on band 3 with (d, d+1/5); R on band 2 with (s-3/20, s).
- f = d+1/20, d+1/5, d+3/20. Each lies in [sqrt2-gamma, 1] exactly.
- Checked: interval footprints, types, bands, phase sets and wall bounds.
- The labels active on successive phase intervals are {1,3}, {3}, {2,3}, {2}.
- K runs {1,3} -> {2,3}, which is monotone.
- Written step fails: f_R + max f_L - D = 2087/20000 > 0.
- Repaired step holds: f_R + f_L* - D = -913/20000.

(B) Realisation by three actual unit squares with rational rotations (tan(t/2) = 1/4, 3/40, 1/8), stacked in y inside [0,V]^2.
- Interiors are disjoint (separating axis test).
- All tilts are > 1/64, since tan t >= 1/48 and tan x <= 4x/pi on [0, pi/4].
- The largest tilt is > 8.03 deg, since tan t = 8/15 > 8.03/45.
- Each A_i is certified exactly: the chord equals gamma at both ends, exceeds gamma at the centre, and the chord is concave.
- Types: L on band 1, L on band 3, R on band 2.
- At most two labels are demanded at each phase.
- f_R + max f_L - D = 23811590312023/218760444500000 > 0, while f_R + f_L* - D < 0.
- This is NOT a C14 packing, because the 14 A squares are absent. It refutes the inference, not the theorem.

(C) COMPUTED_RIGOROUS enumeration over all weak orders of the phase endpoints (complete, because every intersection has the form (max alpha, min beta)).
- 3375 patterns, of which 1020 are feasible under (P).
- Only LLR, LRR and LRW are feasible.
- The repaired conclusion holds on all 1020.
- The written step fails on 120 LLR and 120 LRR patterns.

(D) Sanity sample (not proof): 4000 random configurations, with 0 failures of the repaired inequality.

Replay: PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/resolve/xaudit-fourteen-core-f0/check_demand_ii.py. Expected last line: DEMAND_II RESOLUTION CHECKS: ALL PASS. No producer or auditor code is used.

E1 control: not applicable. No exclusion is claimed, and E1 (10 near-axis squares) lies outside C14.

Remaining gap:
- None for (ii) and (iii).
- Whether f_R + max f_L <= D holds for actual C14 packings is open. It would need the A squares, and nothing depends on it.
