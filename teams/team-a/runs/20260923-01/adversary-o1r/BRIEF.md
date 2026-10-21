# Brief — adversary-o1r (non-author adversary of TEAM-A-R02-O1R)

Object: `TEAM-A-R02-O1R` (Lemma R: hypothesis (O1-extra) of TEAM-A-R01-RP4O1 is
redundant under thm:main's hypotheses; so thm:main's hypotheses alone exclude
up to FOUR T squares). Producer: worker `adversary-rp4o1`, files at commit
`8a8f82d`: `teams/team-a/runs/20260923-01/adversary-rp4o1/claim.json`,
`o1_audit_certificate.py` (the proof is the docstring of `lemma_R()`),
`o1_audit_certificate.json`, `o1_kernel.py`, `RESULT.md`. Upstream:
`research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex` @ `c91f22d4`
(thm:main, eq:bounds1 to eq:zonecond), and Theorem O1
`teams/team-a/runs/20260922-01/rp4-audit-adversary/O1_reflected_wall_count.md` @ `dc6dba0`.

You did not author any of these. Re-derive Lemma R from thm:main's hypotheses.
Attack items, each with a verdict SOUND / REPAIRABLE (with a corrected proof) /
FAILED (with an exact counterexample):
1. The E-reduction `E' = max(0, e_H(w(delta)))`: does it preserve every
   hypothesis (eq:bounds1)-(eq:zonecond), for REAL (not necessarily rational)
   parameters? Is monotonicity in E used correctly in each one?
2. The bound `w(delta) < 109/100`, derived from `S <= ell_H`, `4S > V-1+E'` and
   `H > V/5`, with `g(109/100) > 0` computed exactly (your own `Fraction` code).
3. `E' < 81/20000 <= (5-V)/5 = 811/12500`, and the implication to
   `max(L_1', L_2) < min(U_1, U_2, (V-3S)/2)`.
4. `b > (V-3)/2`, using `a <= 1/w(delta) <= 1`.
5. Does the conclusion hold at the edges: `delta = 0`, `beta = pi/4`, `E = 0`,
   and `W'` empty while `W` is nonempty (the author's own example
   `delta = 0`, `beta = 1 deg`, `E = 1/5`)?
6. Coverage claim: on all twelve C rows `W' = W` and (O1-extra) never binds.
   Replay with your own kernel.
7. Dependencies: the result is CONDITIONAL on lem:chain/lem:chord (RP3/RP4,
   Team-A-audited SOUND, not master-accepted) and on O1. Check that the claim
   says so, and that E1 (seven tilts of about 39.8 deg) is outside the domain.
Deliverables in this directory: `REPORT.md` (or `REPORT.txt` if a `.md`
write is refused), your own exact checker plus its JSON, and verdicts.
