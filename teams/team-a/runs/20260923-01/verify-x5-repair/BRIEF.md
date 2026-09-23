# Brief — verify-x5-repair (non-author check of the Theorem X(5) repair)

Object: the repair of STRUCT Theorem X(5) in
`teams/team-a/runs/20260923-01/resolve/adversary-struct-f0/` (`RESOLUTION.md`,
`check_X5.py`, `check_X5.json`) @ `8a8f82d`, of the objection raised by
`adversary-struct` (`RESULT.md`, `AUDIT.md` there). Original: STRUCT.md
§2 @ `70ac1e4` (`teams/team-a/runs/20260922-01/structural-alternative/STRUCT.md`).

You authored none of these. Tasks:
1. Confirm or refute the GAP: the weak chain `m_i <= x <= M_i` gives only
   `x in [U_i, L_i+s]`, while X_4 uses open strips `(U_i, L_i+s)`; the boundary is
   attained (e.g. kappa == 1, x = U_1 = d). Construct the example exactly.
2. Verify the repair's 5-step argument (local constancy of k_i at generic
   phases, open cores, finiteness of the nongeneric set N). Check every
   quantifier: is `a` generic in the sense of TKPG's phase convention? Is the
   open core really containing `ks + a'` for all nearby `a'`?
3. Verify the strictness argument (extra length `>= iota` in both kappa cases)
   and the exact Y_4 extras `7821/160000, 5127/160000, 5127/160000, 7821/160000`
   for r = 0..3 with your own Fraction code.
4. State whether the downstream uses of Theorem X(1)-(4), Corollary K and
   Proposition G depend on (5) (the resolver says (1)-(4) do not).
Verdict per item; exact counterexample if anything fails. Deliverables: report
and checker in this directory.
