# Brief — c14-rev5-lemmas (A-20260923-007 revision 2: independent audit and integration of master's rank cut and reduced S1)

Master inputs (read with `git show f2ed548:<path>`):
`research/master/h16-c14-review-20260923/MASTER_LEMMAS.tex` (in particular the
section that uses H16-R3), `REPORT.md`, `TEAM_A_NEXT.md` and
`check_master_math.py`. Accepted: H16-R3 (every packing at L <= V has at
least two squares of width > 5479/5000) and the scoped C14 foundations. You
authored none of these.
1. **Pair rank cut (exactly-three C14).** Every exceptional pair has a width
   > 5479/5000, so the pair tilt box [1/128, r]^2 with
   r = 54310919/1073741824 (in m = tan(t/2)) is excluded. Re-derive this
   from H16-R3 yourself: which of the three exceptional squares, why a PAIR
   (not only the maximum), the exact conversion from width 5479/5000 to
   m-threshold r (safe direction, exact rational bracketing), and the
   closed/open boundary. Then check master's covering of the complement by
   the TWO closed rectangles, intersected with the sign-specific F-domains:
   complete coverage of every sign pair, and no box lost at the boundaries.
   Explain exactly why the old small cross-pair witness at m1 = m2 = 1/64
   (c14-struct-decide / shard float points) is now excluded.
2. **Reduced diagonal S1.** For the ordered diagonal pair 12:21, S1's eight
   options reduce on the proved core boxes to A + B/64 >= 1 OR B + A/64 >= 1
   with A, B > 0. Prove the equivalence independently (which options are
   impossible on those boxes, and why), and state the exact box hypotheses.
3. **Integration plan (code).** Write an exact, independently coded
   pre-filter or row set that (a) removes the rank-cut region from every C14
   pair job's tilt domain and (b) replaces the 8-option S1 disjunction for
   12:21 by the reduced 2-option form. Show that the certificate verifiers
   (`o20_verify.py` in `teams/team-a/runs/20260923-03/c14-orbit20/`, and the C14
   kernels) can check certificates that use them. Give a statement of exactly
   what a certificate using the rank cut depends on: H16-R3 (accepted), the
   scoped foundations (accepted), and C14X (candidate). Do NOT run large
   tilings; the si-20 closure workers will use your plan.
Verdict per item: SOUND / REPAIRABLE (proved repair) / FAILED (exact
counterexample). Deliverables: report, your own exact checkers, and the
integration module with tests (explicit raises, -O safe).
