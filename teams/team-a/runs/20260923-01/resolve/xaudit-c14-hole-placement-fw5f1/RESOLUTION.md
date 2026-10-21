<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_ada48bba-bae). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Objection resolution — resolve/xaudit-c14-hole-placement-fw5f1

- resolution: **repair**
- severity_if_defect: proof-gap
- files: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-c14-hole-placement-fw5f1/REPORT.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-c14-hole-placement-fw5f1/hp_sep_check.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-c14-hole-placement-fw5f1/hp_enum.py

## Derivation

RESOLUTION fw5f1: HP-CLASS objection (auditor: xaudit-c14-hole-placement). Verdict: REPAIR. Severity: proof-gap. The HP-CLASS statement and all enumeration counts are unchanged. (The harness refused REPORT.md, so the full text is in REPORT.txt.)

Inputs (unchanged since 350180e):
- PLACEMENT.txt b974575c
- auditor's REPORT.txt 64d88e98
- FOURTEEN.tex fa3bc7d4

Conventions:
- Closed unit squares with disjoint interiors in [0,V]^2, V=11689/2500. Boundary contact is allowed.
- s=3937/4000, d=3693/5000, I=(d,s).
- A squares have unsigned tilt <= 1/64. Their open cores (p,p+s)x(q,q+s) are centred at the square centres.
- Generic phase: no probe lies on a core endpoint. For a slider with p in C_k, the only non-generic phase in I is its breakpoint p-ks.

1. The step is not valid as written.
PLACEMENT (X) says "each slide moves one token one column left, i.e. one hole one column right". The "i.e." needs the target cell to be a hole. TOK(a),(e) and the mu_j argument do not give this.

Exact counterexample to the inference (hp_sep_check.py P2), with beta=(d+s)/2 and q=ls:
- Fourteen disjoint open s-cores in [0,V]^2: row 0 at p=beta, beta+s, 3s; row 1 at p=0, s, 2s; rows 2 and 3 at p=0, s, 2s, 3s.
- They satisfy Lemma counts and all of C14-TOK (a),(b),(c),(d),(e),(g).
- Two row-0 sliders with p_i-p_j=s share breakpoint beta. The holes go from {(0,0),(3,1)} to {(2,0),(3,1)}, a jump of two columns.
- The support pair {(0,0),(2,0)},{(3,1)} is absent from the enumeration (hp_enum.py). So the gap is load-bearing.
- Only the unit-square geometry excludes this configuration, and the written proof never uses it.

2. Repair.

Lemma S (PROVED). Two squares of tilt <= 1/64 with disjoint interiors have max(|dx|,|dy|) >= 64/65 > s.
Proof:
- Take edge normals u=(cos phi, sin phi) and v=(-sin phi, cos phi) with |phi|=t<=1/64.
- For |z_x|,|z_y|<=r: |u.z|,|v.z| <= r(cos t+sin t) <= 65r/64.
- With r=32/65, the open box c+(-r,r)^2 lies in int Q.
- If |dx|,|dy|<64/65, the midpoint of the two centres lies in both open boxes, a contradiction.
- 64/65-s = 19/52000 (exact).
The auditor's separating-axis bound, s(1+sin(1/64)) <= 255905/256000 < 1, is also correct.

Lemma R (PROVED). Fix a generic b and a row l. If token i in row l slides from k+1 to k at a0=p_i-ks, then just before a0 no token of row l has column k.
Proof:
- Suppose token j has column k just before a0.
- After a0, i has column k, and cells are distinct. So j must leave column k at a0.
- By TOK(e), j then drops to k-1 at a0. So p_j=a0+(k-1)s and p_i-p_j=s.
- Both cores contain b+ls, so |q_i-q_j|<s. This contradicts Lemma S.
The transpose holds as well.

Corollary H (PROVED). Fix a breakpoint a0 and a row l. Let H- and H+ be the row's hole columns just before and after a0, and T the set of slider targets.
- T is contained in H-, T+1 in the occupied columns, and H+ = (H-\T) u (T+1).
- Sorted: h_r+ = h_r+[h_r in T], strictly increasing, because h_r in T implies h_r+1 is occupied, so h_r+1<h_{r+1}.
- So every hole moves 0 or 1 column and the order is kept.
- A one-hole row has at most one slider per breakpoint.
- Hence each sorted hole column is nondecreasing with unit steps, and its support is an interval.
Exhaustive check (P3), rows of 2 or 3 tokens:
- There are 15 transitions. The 10 that satisfy R all have unit moves and keep order.
- Two sliders move together only from columns {1,3} (p_i-p_j=2s, allowed).
- The 5 that violate R all have adjacent sliders and a jump of at least 2.

3. Sufficiency.
- (C) follows from TOK(g).
- (X): the rows are constant (TOK(g)).
  - If l1!=l2, the supports are intervals [a_j,b_j].
  - If l1=l2, the supports are ordered, with a1<a2 and b1<b2.
- (XY): take b0 with lambda(b0)!=l*. At b0 row l* has one hole, in column kappa(a).
  - By H, kappa takes every value in [a1,b1]. By the transposed argument, lambda takes every value in [a2,b2].
  - If k* is in [a1,b1] and l* is in [a2,b2], both holes would be (k*,l*), which is impossible. This justifies the XY exclusion.
- My own enumeration (hp_enum.py) gives:
  - C: 21 = 13 HOME-far + 4 HOME-near + 4 LINE-near
  - X/Y: 154 = 55 GLOBAL + 74 LINE-far + 25 LINE-near
  - XY: 42 = 24 GLOBAL + 12 LINE-far + 6 LINE-near
  These match. The patterns are necessary conditions only.

Wording fix for PLACEMENT (X): replace the "i.e." clause with "a token slides only into a hole of its own row (Lemma R, from Lemma S); at each breakpoint every hole moves 0 or 1 column and the order is kept (Corollary H)". A precision note on the auditor's text: "exactly one column" should read "at most one, and one exactly when a token of its row enters it".

4. Status.
- (C), (X), (Y): PROVED from the core lemma, Lemma counts, TOK(a),(b),(e),(g) and Lemmas S and R.
- (XY), and so the whole trichotomy: CONDITIONAL on C14-TOK (c) via (d). TOK(c) is a candidate audited SOUND, not master-accepted.
- Not used: RP3/RP4 (Team-A-audited SOUND, not master-accepted), MP6/MP7 (unaudited), and the candidates TEAM-A-R01-STRUCT and TEAM-A-R01-RP4O1.

5. Controls (P4).
- Lemma S holds on all near-axis pairs of Team B's exact rational E1 at V (49d4f23): minimum Chebyshev distance 1.000015 >= 64/65.
- It also holds on the 60-digit E1 at U (numerical control): about 1.000000.
- Nothing is excluded here, and E1 lies outside C14.

Replay, from the resolver directory:
- /opt/homebrew/bin/python3 -B hp_sep_check.py -> HP_SEP_CHECK PASS
- /opt/homebrew/bin/python3 -B hp_enum.py -> HP_ENUM PASS C 21 X/Y 154 XY 42
P1-P4 are exact. P5 is a sampled sanity check only.

Disclosure: I read the producer's holes_classify.py and the auditor's xa_classify.py header. I neither imported nor ran them.

Remaining gap: only the named TOK(c) dependency. PAT (resolver fw5f2) and G are untouched.
