<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_04ce973d-921). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Objection resolution — resolve/verify-manuscript-repairs-f2

- resolution: **repair**
- severity_if_defect: proof-gap
- files: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f2/REPORT.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f2/REPAIR_M5.tex, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f2/check_m5_witness.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f2/check_m5_witness.out

## Derivation

Resolver verify-manuscript-repairs-f2: item M5 (pair witness, SOLUTION.tex lines 1481-1488)
(REPORT.txt, because the harness refused the REPORT.md write.)

RESOLUTION: REPAIR. The defect is real. f1's paragraph is a sufficient repair: I re-derived it from the definitions and replayed its facts exactly. The final text is in REPAIR_M5.tex.
SEVERITY: proof gap, in a remark only. No theorem, corollary or registry claim depends on it.
LABELS: the logical step is PROVED; the witness facts are COMPUTED_RIGOROUS (Fraction).

INPUTS: HEAD f7a2bc1; f1's files at f505750.
Input sha256 prefixes:
- SOLUTION.tex: abaf43c9a5badce7
- phase_witness_certificate.json: 27c85ddd0bc2e8f7
- f1 REPLACEMENT_sec_complement.tex: c901ad1abeda44d0

CONVENTIONS
- Squares are closed and have disjoint interiors; boundary contact is allowed.
- When a line's level is interior to a square's projection, the chord's relative interior is an open segment inside int Q.
- Generic phases avoid all core endpoints, and all but finitely many phases are generic.
- Constants: L0=11689/2500, s=3937/4000, d=3693/5000, gamma=L0-4, D=s+d, I=(d,s).
- C_k=(ks+d,(k+1)s), and B is the union of (j+gamma,j+1).
- A_j and A_j' are the centred open x- and y-intervals of length f_j on which the chords of Q_j exceed gamma (lem:chord).

1. THE DEFECT
ff1's M5 text ("missing row r=3 ... row 2 is full") and the current lines 1483-1488 ("which no full row permits") use the chord budget on row 2. Row 2 is full only if the missing row lambda is not 2, and neither text shows this. If lambda were identically 2, the argument would give nothing. The statement is not false; one step is missing.

2. PROOF OF THE REPAIRED STEP
Suppose Q_1 and Q_2 are the remaining squares of a packing that satisfies hyp:fifteen.

(P1) The hypotheses of thm:tokens hold with n=4 on generic phase pairs (lem:cores, lem:hole):
- m_i(a) and m_i'(b) are nonincreasing;
- each open core inside int Q_i contains exactly one grid point, and distinct cores contain distinct points;
- n_k<=4 and the n_k sum to 15, so the unused cell is (kappa(a),lambda(b)).

(P2) Forced column, from the proof of thm:twoangle. Take x-generic a and k != kappa(a).
- Four selected squares have chords of length at least 1 at x=a+ks, with relative interiors in their interiors.
- If a+ks were in A_j, Q_j would add a disjoint open chord longer than gamma. The total would exceed 4+gamma=L0, which is impossible.
- So a+ks in A_j implies kappa(a)=k. Forced rows work the same way.

(P3) T_1=(A_1 cap C_1)-s ~ (0.73860,0.73980) and T_2=(A_2 cap C_2)-2s ~ (0.98305,0.98425) are nonempty open subintervals of I. So kappa=1 at generic points of T_1 and kappa=2 at generic points of T_2, and kappa is not constant.

(P4) I re-checked the proof of thm:tokens. If kappa increases, some token changes column. That token cannot lie in a full row, so it lies in row lambda(b) for every b. Then l_i=lambda is both nonincreasing and nondecreasing, so it is constant.

(P5) (A_1' cap C_3)-3s is a nonempty subinterval of I. At a y-generic b in it, the forced row gives lambda(b)=3. So lambda is identically 3, and row 2 is full at every y-generic b.

(P6) The row-2 contradiction.
- J=[29/10,3s] lies in the closure of C_2, has 59/20 in its interior, and lies inside both open y-projections.
- Chord length is concave in the level (by convexity).
- The chord sum exceeds gamma at both ends of J (exact excesses 3383053/8400000 and 5157563/8400000), so it exceeds gamma on all of J.
- A y-generic b with b+2s in (29/10,3s) exists, since (29/10-2s,s) is contained in I.
- On that line the four full-row chords and the two chords of Q_1, Q_2 are pairwise disjoint and have total length greater than L0. Contradiction. QED

COUNTEREXAMPLE ATTEMPT
The conclusion could fail only if lambda were not constant (ruled out by P3 and P4) or identically 2 (ruled out by P5). There is none. I also tested the stronger claim "sum > gamma on all of C_2". It is FALSE: at y=2s+d the sum is gamma-0.36977. So the "neighbourhood" wording must stay.

3. WITNESS FACTS
My own Fraction code, with nothing imported: 32 checks, 0 FAIL.
- The centres match the certificate.
- The frames (21/29,+-20/29) are proper rotations and not quarter turns of each other, so "frames +-" is right and the current "the frame" is imprecise.
- Both squares lie in [0,L0]^2, with separation gap 4648201/8410000.
- w=41/29 and f_j=77687/105125.
- lem:chord replays at the ends and centres of A_j and A_j'.
- A_1 meets only C_1, A_2 only C_2, and A_1', A_2' only C_3. The one-band boxes hold.
- T_1<T_2.
- Each square avoids its 24 open rectangles.
- f_1+f_2<=D, with slack 4118497/16820000.
- 59/20 is in C_2 and interior to both projections, and the chord sum is exactly 511433/400000.

4. VERDICT
f1's paragraph is sufficient as written. REPAIR_M5.tex adds three optional precision changes:
- cite the forced-column and forced-row implications of thm:twoangle;
- add "(at generic points of T_1 and of T_2)";
- state the contradiction explicitly (total > 4+gamma=L0).
The derivation also supplies the missing reason for PAIR-WITNESS's "fail joint chord budgets": its checker hard-codes row 2.

DEPENDENCIES
- Used: lem:chord, lem:cores (which uses cor:onesixtyfour), lem:hole, thm:tokens, and the forced column and row in the proof of thm:twoangle. These are TKPG/TA1, with inherited audits; I re-derived the steps I used.
- Not used: RP3/RP4, MP6/MP7, TEAM-A-R01-STRUCT or RP4O1.

CONTROL
The paragraph excludes no packing. E1 has 10 tilts <= 1/64 and 7 above (exact comparison), so hyp:fifteen does not apply to it.

REPLAY
/opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f2/check_m5_witness.py
Expected: "M5-WITNESS: 32 checks, 0 FAIL".

REMAINING GAP
- M5 has none.
- The LaTeX is not compiled (no TeX engine).
- No domain is excluded, and G remains unresolved.
