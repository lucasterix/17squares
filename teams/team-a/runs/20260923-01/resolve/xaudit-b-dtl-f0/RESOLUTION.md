<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_b9dfe0c3-85a). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Objection resolution — xaudit-b-dtl finding 0

- resolution: **repair**
- severity_if_defect: statement
- files: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-b-dtl-f0/check_resolution.py

## Derivation

NOTE: REPORT.md was not written. The harness blocked report .md files for subagents ("return findings as text"), and I deleted the skeleton I had started. This text is the report; the checker is the file deliverable.

Replay: /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/resolve/xaudit-b-dtl-f0/check_resolution.py. Expected: 32 'ok' lines, last line 'X-DTL-1 RESOLUTION CHECKS: ALL EXPECTATIONS MET'. Own kernel, Fraction only. No producer or auditor code was imported or run; I read the auditor's AUDIT.md and check_dtl.py Part 2, and Team B's 532630f files, as text.

SETUP. n closed unit squares in [0,L]^2, disjoint interiors, open chords. A(Theta) = {(phi,h,rho): h <= M(fold(theta-phi)) and rho < lambda(fold(theta-phi),h) for all theta in Theta}. Theta(P) = signed angles mod pi/2; Theta+(P) = {+fold theta_i}. N(L;phi,h,rho,c0) = sum_k floor(S_L(c0+k rho)/h) depends only on the container. Three unsigned statements:
- U-A: unsigned covering (each square has a lattice chord >= h).
- U-C: n <= N for every (phi,h,rho) in A(Theta+(P)) and every c0.
- U-B: L >= Phi_n(Theta+(P)).
The signed theorem T-S (n <= N for A(Theta(P))) is re-derived: each window has length lambda > rho, so it is hit; per line, at most floor(S/h) disjoint open chords have length >= h.

Lemma 0 (PROVED): for each P, U-C implies U-B. Monotonicity in L means any counterexample to U-B is one to U-C.

P1 (C3 refutes U-A). Take a = 2atan(1/10) and one square at -a in [0,119/101]^2, with phi=a, h=1, rho=99/100.
- Unsigned fold is 0, so the parameters are in A({a}).
- True fold is 2a, with lambda(2a,1) = 61839641/104060401 < rho.
- At c0 = m_Q + sin2a cos2a - 1/1000 only k=0 meets the square, with chord 37123899599/37227960000 ~ 0.997205 < 1.
- With Team B's literal offset (a instead of 2a) the best chord is ~0.54: covering fails either way.
- The +a mirror square has the same unsigned set but is admissible and covered. This refutes U-A': admissibility is not a function of the unsigned tilts.

P2 (C3 satisfies U-C and U-B). For every c0 and every L >= w(a), the container window {S>=1} is closed with length L w(a) - sin2a >= w(a)^2 - sin2a = 1 (exact) > rho, so N >= 1 = n. Sharpness: N(w(a) - 1/10^4) = 0, so Phi_1({a}) = w(a).

P3 (transfer, PROVED). If some n-packing P* in [0,L]^2 has Theta(P*) contained in Theta+(P), then A(Theta+(P)) is contained in A(Theta(P*)). Apply T-S to P*; N does not depend on the packing.
Corollary: every one-sign packing satisfies U-C and U-B. Take P* = P, or P* = sigma(P) with sigma(x,y) = (y,x). Since sigma R_theta Q = R_{pi/2-theta} Q, angles go to -theta mod pi/2, and the container is preserved. This covers every single square, including C3. It also confirms the auditor's Phi(Theta) = Phi(-Theta): S_{pi/2-phi} = S_phi, checked exactly on 1280 lines.

P4 (PROVED). For phi in (pi/4)Z, fold(theta-phi) = fold(fold theta - phi), because 2phi is in (pi/2)Z. So U-C holds for every packing at these directions. Checked exactly; at phi = 2atan(1/10) the identity fails for all 9 negative test angles.

P6 (exact n=5 instance). Let b = 2atan(1/10) and L* = w + 2/w = 34563/12019. Then Phi_5({+b}) = L*.
- Lower side, analytic: phi=b, h=1, two lattice lines in a window of length < 3rho, each with S < 3. Checked: N = 4 at L* - 1/10^4.
- Upper side: an exact one-sign corner+centre packing at L*, verified by separating axes.
So for five squares with all unsigned tilts b, U-B is equivalent to 'every +/-b five-packing has L >= L*'. This is undecided here.
HEURISTIC: in the corner arrangement, mixed diagonal pairs need offset (1+w(2b))/(2w) > 1/w, so mixed signs do not help that layout.

IMMATERIALITY. No claim uses U-A, U-B or U-C:
- DTLCOMMON uses signed angles (phi = theta0).
- The no-go parts B/C/E and Prop G are sign-independent or signed.
- Draft Part A stays one-sign only; E1 is mixed-sign (1 positive, 6 negative, 10 at 0 mod pi/4) and 3.89 < U.
- grep of teams/team-a, research and control finds no unsigned DTL use.
No exclusion is claimed, so the E1 control is not triggered.

DECISION.
- DTL_REPAIRED.tex ('counterexample C3 to the unsigned reading ... the covering step fails') is valid as written (P1).
- The AUDIT.md row and handoff summary ('the unsigned reading is FALSE', attached to the Phi corollary) also read as 'the unsigned bound is false'. C3 contradicts that reading (P2), and the bound holds on the whole one-sign class (P3).

REPAIR (the auditor's X-DTL-1, sharpened):
'The unsigned admissibility/covering statement is false (exact C3), so the unsigned proof is invalid. The unsigned bound L >= Phi(Theta+) holds in three cases: for one-sign packings; whenever some n-packing in the same container uses only angles from Theta+; and for phi in (pi/4)Z. For mixed-sign packings with phi not in (pi/4)Z it is undecided and immaterial.'

This confirms all of the auditor's points. No dependent claim changes. Remaining gap: U-B for mixed-sign packings (n=17, or the n=5 inequality above).
