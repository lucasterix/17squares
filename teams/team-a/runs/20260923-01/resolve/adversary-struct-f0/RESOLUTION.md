<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_b9dfe0c3-85a). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Objection resolution — adversary-struct finding 0

- resolution: **repair**
- severity_if_defect: proof-gap
- files: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/adversary-struct-f0/check_X5.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/adversary-struct-f0/check_X5.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/adversary-struct-f0/REPORT.md

## Derivation

RESOLUTION: REPAIR. The step in Theorem X (5) is invalid as written, but statement (5), strictness included, is true, and the repair below proves it. I re-derived (1)-(4) independently. They are valid as written and do not use (5).

Scope and dependencies. The object is STRUCT.md at producer commit 70ac1e4 (the worktree copy is identical). I used:
- TKPG (inherited-audited): cor:packing and thm:tokens; the chord profile and lem:gaps, both re-derived here.
- STRUCT W3, W4(i)-(iii) and W5, with the W4 definitions of m_i, M_i, L_i, U_i. STRUCT is still a candidate.

I did not use RP3/RP4, MP6/MP7, TA1, SC1, R, RP4O1, Corollary K or Proposition G. I read AUDIT.md and check_W4_K_G.json but ran no producer or auditor code.

GAP. The proof of (5) writes m_i<=x<=M_i, U_i<=m_i and L_i+s>=M_i. These give only x in [U_i, L_i+s], while X_4 is built from the open strips (U_i, L_i+s). The boundary is really attained:
- For kappa==1: U_3=3s+d-iota, U_2=2s+d-iota-delta0, U_1=min(d, s+d-iota-2delta0)=d=m_1. So the weak chain allows x=U_1.
- On an exact grid of 560 kappa, every kappa has an image interval with an endpoint equal to U_i or L_i+s.

REPAIR (Lemma R). Take a generic a in I, k != kappa(a), and i the unique row-r core with k_i(a)=k (W4(i)); let x=ks+a.
1. The nongeneric set N is finite and core i is open with x inside it. So there is eps>0 with (a-eps, a+eps) inside I\N and ks+a' in core i for |a'-a|<eps.
2. An open s-interval holds at most one point of a'+sZ, so k_i(a')=k for those a'.
3. Taking a'=a-eps/2 and a'=a+eps/2 gives m_i <= x-eps/2 < x < x+eps/2 <= M_i.
4. By definition U_i=min(m_i,...) <= m_i and L_i=max(M_i-s,...), so x is in (U_i, L_i+s).
5. Since a is in (d,s), x is in C_k, which is inside G_k. So x is in X_4.

The auditor's form, m_i <= k s+a_j < x < k s+a_{j+1} <= M_i on the open piece (a_j, a_{j+1}), is equivalent. It holds because kappa is locally constant at generic phases (open membership conditions), so a generic a never sits at a value change. The repair does not need L_i<=U_i and holds for every nondecreasing kappa.

Replacement text: "since k_i is constant on the open piece (a_j,a_{j+1}) containing the generic a, m_i<=ks+a_j<x<ks+a_{j+1}<=M_i; with U_i<=m_i and M_i<=L_i+s, x is in (U_i,L_i+s)."

STRICTNESS, proved for all nondecreasing kappa (the k=1 case of Prop G, derived directly):
- If some generic a' has kappa>=1, then k_1=0 on (a',s). So m_1<=a'<s and L_1+s>=s+iota, and X_4 contains (s, s+iota), which is also inside G_0.
- If kappa==0, then U_1<=V-s-iota-2sigma0=s+d-iota-2delta0 and L_1+s>=2s, and X_4 contains (s+d-iota, s+d), which is also inside G_1.

Both intervals lie in the gap [s, s+d], outside every C_k and hence outside the classical set, so the extra length is at least iota.

For Y_4, C_l is inside G'_l, and row 0 (if r!=0) or row 3 (if r=0) gives extra length iota. The exact extras for r=0..3 are 7821/160000, 5127/160000, 5127/160000 and 7821/160000, matching the author's value at r=3.

(1)-(4) RE-DERIVED:
- Chord profile: the chord is 1/cos t on the plateau and (w/2-|xi|)/(sin t cos t) on the tails. It is at least 1 iff |xi|<=ell/2.
- ell' < 0 on [0,1/64], and exactly ell(1/64) >= s+247629/33554432000.
- W3 and W4 place x in the open cores of four distinct near-axis squares, so each has a chord of length at least 1.
- lem:gaps: a gap lies between sup J_m>=m and inf J_{m+1}<=m+gamma.
- Six disjoint open chords in (0,V) give a sum <= gamma. With three long chords the bound is <= 1+gamma. Y_4 is the horizontal analogue.
- The chord exceeds gamma exactly on |xi|<f/2 with f=w-gamma(w^2-1). (4) follows.

(5) matters downstream only for 'A_j meets the missing set' (Prop G) and the auditor's |A_j ∩ M|>iota. Both hold once (5) is repaired.

EXACT CHECKS (Fraction). Replay from the worktree root with /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/resolve/adversary-struct-f0/check_X5.py. It takes about 1s and ends with ALL CHECKS PASS.
- Parts A, B and E are exact: the constants, the ell bound and Y_4 for all r.
- Parts C and D are exact samples or grids, not continuum proofs:
  - C: clipping chords of Pythagorean rotations, with n>=128 certifying tilt <= 1/64.
  - D: 560 kappa per scale for s and s'. Every open image interval lies in (U_i, L_i+s) and in C_{k_i}. The minimum extra length of X_4 is 5127/160000 = (1709/420) iota.

E1 control: no exclusion is claimed. E1 (L<V) has 10 squares with tilt <= 1/64. The other 7 have tan > 1/63 > 128/8191 >= tan(1/64), so E1 is outside the class.

REMAINING. Theorem X excludes nothing by itself. STRUCT stays a candidate pending master review, and G is unresolved.

FILE NOTE. The harness blocked the full REPORT.md write, since subagents may not write report files. The REPORT.md in the directory is therefore a stale 'IN PROGRESS' placeholder I created before the block. The spawner should replace it with this derivation or remove it.
