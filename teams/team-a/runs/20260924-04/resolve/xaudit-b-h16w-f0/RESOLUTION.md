<!-- Materialized by the Team A spawner from the worker's structured final output (wf_5a908fe4-94c). -->

# Objection resolution — resolve/xaudit-b-h16w-f0

- resolution: **repair**
- severity_if_defect: statement

## Derivation

Objection resolution: xaudit-b-h16w item 3 (Corollary M3 to the third-largest tilt rounding). The harness refused the REPORT.md write, so the report is REPORT.txt. This text is its full content.

Objection: auditor xaudit-b-h16w (run 20260924-04), verdict REPAIRABLE. Resolver: resolve/xaudit-b-h16w-f0. I wrote neither H16W nor the audit.

Object: Team B preview b80738a23fd4fdd0af763ee730b789c2cbc9fa22. There is no release commit for h16w/ on origin/codex/team-b. Files hashed:
- H16W_results.tex, sha256 0c6a6587...98a2
- H16W_limits.tex, sha256 d7654075...8fe9
- claim.json, sha256 41ca0d77...8f66

RESOLUTION: REPAIR. Severity: statement. A displayed summary claims more than its proof gives. Corollary M3 itself is unaffected. Labels: PROVED + COMPUTED_RIGOROUS.

DISPUTED STEP
H16W_results.tex line 104 reads: "combined accepted-plus-candidate necessary conditions at L<=V are tau_1>9 deg, tau_2>5.79 deg, tau_3>2.9416 deg (the last one candidate)". The tau_3 entry comes only from Corollary M3: every admissible 17-square packing with L<=V=11689/2500 has at least three squares of width >21/20, "i.e. tau_3>t(21/20)".

DERIVATION (own)
Setting: packings as in PROBLEM.tex (closed squares, disjoint interiors, boundary contact allowed), L<=V. The unsigned tilt tau is in [0,pi/4]. The width is w=|cos theta|+|sin theta|=f(tau), where f(x)=cos x+sin x=sqrt2 sin(x+pi/4).

(D1) f is strictly increasing on [0,pi/4], since f'=cos-sin>0 on [0,pi/4). Also f(0)=1<21/20<sqrt2=f(pi/4). So there is a unique t1 in (0,pi/4) with f(t1)=21/20, and t1=arcsin(21/(20 sqrt2))-pi/4.

(D2) Put m=tan(x/2). Then f=w(m)=(1-m^2+2m)/(1+m^2), and 20(1-m^2+2m)-21(1+m^2)=-(41m^2-40m+1). w is increasing on [0,sqrt2-1]. Its only root in that range is m*=(20-sqrt359)/41, so t1=2 arctan m*.

(D3) By D1: at least three squares of width >21/20 iff tau_3>t1. So M3 gives exactly tau_3>t1. M3 is conditional on H16W(21/20) and Theorem PR(a),(b).

(D4) The display follows from M3 iff t1>=2.9416 deg. The checker certifies, by two independent routes:
- t1 is in (2.94157493, 2.94157494) deg and in (0.0513401678, 0.0513401679) rad.
- 2.9416 deg - t1 > 2.50635e-5 deg.

So t1<2.9416 deg and the deduction FAILS. Every tau_3 in the nonempty window (t1, 2.9416 deg] satisfies M3's conclusion but violates the display. For example, the tilt profile (10, 6, 2.94158) deg satisfies CM9, H16-R3 and M3 and still violates the display.

This refutes the implication step. It is not a counterexample about packings: that would need an actual admissible packing with L<=V and tau_3 in the window. None is known, since E1 and E1V have seven tilts above 2.9416 deg. So the 'counterexample' resolution is not available; the display is simply unproved.

(D5) Keeping "2.9416" would need H16W at some certified width w' >= f(2.9416 deg), which is in (1.0500004144, 1.0500004145). No such certificate exists.

REPAIR (proved sufficient)
Replace "tau_3>2.9416^\circ" with "tau_3>t(21/20)>2.9415^\circ". The proof is D3 plus t1>2.9415 deg, by transitivity. Other certified safe forms:
- 2.94157, 2.941574 and 2.9415749 deg are safe; 2.9415750 deg is NOT.
- 0.05134 rad (pi-free route) and 0.0513401678 rad are safe.
- C14 half-angles: m_i > r3 = 110276394/2^32, because r3 < m* <= r3+2^-32 exactly.

Other values on the same line:
- tau_2>5.79 deg is safe, since t(5479/5000) is in (5.79, 5.797) deg.
- tau_1>9 deg is CM9's own statement.
- f(1/64) is in [1.0155022963, 1.0155022964). So the stated bounds 1.0155030 and 1.0155023 are valid, and M3 contains F15.
- The '~2.9416', '~0.051340' and '~2.942' approximations assert no inequality. They need no repair.

N1 (confirmed, cosmetic): H16W_limits.tex line 74 and claim.json's remaining_gap call packings with tau_1>9, tau_2>5.79 and tau_3>2.94 deg "untouched". That set is a superset of the truly unexcluded set. It claims no coverage, so it is conservative and not a soundness defect. Suggested wording: "tau_2>t(5479/5000), tau_3>t(21/20)".

DEPENDENCIES
- The resolution uses only the definitions and exact arithmetic.
- The repaired display is CONDITIONAL on M3, that is, on the Team B candidate H16W(21/20) plus Theorem PR at b80738a. The Team A cross-audit found it SOUND; it is not master-accepted.
- The tau_1 and tau_2 entries rest on the master-accepted CM9 and H16-R3.
- Not used: RP3/RP4, MP6/MP7, WP147, RC1, the admission prototype, TEAM-A-R01-STRUCT, RP4O1, the fifteen-core closure.

REPLAY
Command: /opt/homebrew/bin/python3 teams/team-a/runs/20260924-04/resolve/xaudit-b-h16w-f0/resolve_m3_rounding.py
Expected last line: RESOLVE M3 ROUNDING PASS (runtime under 1 s).
- sha256 of the .py: a184d9f9...53de9
- sha256 of the .log: 7cc36ded...a675

Method:
- Fraction and integer arithmetic only.
- Alternating series with strictly decreasing terms; the bracket directions are proved in the report.
- pi from Hutton's formula, atan(1/2)+atan(1/3), with a bracket narrower than 1e-30.
- Route A: 2 atan(m*), with m* bracketed by isqrt.
- Route B: the sign of f-21/20 at the rounded angles, using monotonicity. For radians it is pi-free.

INDEPENDENCE AND CONTROLS
- I imported and ran nothing from Team B.
- I read the auditor's own_constants.py and .log for information only. My checker uses a different pi formula and extra routes.
- E1 at U<V (60-digit decimals read as exact rationals, width compared exactly): 7 squares of width >21/20 and 7 with tilt >2.9416 deg.
- Team B's exact E1V at L=V (commit 49d4f23): 7 and 7.
- Neither packing is excluded by the original display or by the repair. As expected they do not discriminate, because the objection is a deduction gap.

REMAINING GAP
No new coverage. After the repair: tau_3 > t(21/20) > 2.9415 deg at L<=V, conditional on H16W(21/20), which is a candidate pending master review. No accepted or candidate result excludes tau_3 in (t(21/20), 2.9416 deg]. H16W(w) for w in (21/20, w_T) is open. G and the Lean objective remain unresolved.
