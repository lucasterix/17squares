# Brief — adversary-rp4o1 (non-author adversary of TEAM-A-R01-RP4O1)

Object: `teams/team-a/runs/20260922-01/rp4-audit-adversary/O1_reflected_wall_count.md`,
`reflected_wall_count_certificate.py` -> `.json`, `claim.json`,
`abstract_config_search.py`, at producer commit
`dc6dba0d6b6c5929398ae0808f5cb23f92909d7e`. Upstream: master's
`research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex` at
`c91f22d4` (`lem:chain`, `lem:chord`, `thm:main` with hypotheses
(eq:bounds1)-(eq:zonecond); Team-A-audited SOUND in run 01, not master-accepted:
your verdict on O1 is CONDITIONAL on `thm:main`'s hypotheses being valid
inputs, which you should also re-derive briefly). Do not import the author's
scripts; read them as data.

Claimed Theorem O1: under `thm:main`'s displayed hypotheses plus
`max(L_1, L_2) < (V - 3S)/2` (equivalently a phase `c` with `2c + 3S < V`), no
packing with `L <= V` has all tilts `<= beta` and at most FOUR tilts `> delta`;
certified on all twelve C rows. Mechanism: reflect the same packing in
`x = V/2`; the reflected chain's position-4 square is the original position-2
square at `V - p_2 in [P_3^-, P_3^+]`; `thm:main`'s window applied to the
reflected packing with the same `c` gives that square a chord `> R` on
`x = V - q_3`; every A window containing `q_0 = c` also contains `V - q_3`
(because `alpha < c < V - q_3 < 1 - E <= omega`); hence `n_0 <= 3` and
`13 <= 12`.

## Attack list

1. Step 1: with at most four T's, thirteen A's; the three interior chain
   members are T (cost `2 + a + 2b > V`); pins (eq:pins) with end contributions
   `>= 1` whatever the endpoint types.
2. Step 2: `W' = (max(L_1, L_2), min(U_1, U_2, (V - 3S)/2))` nonempty for the
   twelve rows: recompute exactly with your own enclosures of `a, b, S, E, Z`
   (or verify the author's use of the producer's nine-digit constants is in
   the safe direction); check that (eq:phase3) still implies (eq:pinnear3) in
   `W'` (this uses `S >= b`: verify it is among `thm:main`'s hypotheses).
3. Step 4: the reflected packing satisfies all hypotheses; the reflected chain
   is the same five squares reversed; the identity
   `V - [P_1^-, P_1^+] = [P_3^-, P_3^+]` exactly; (eq:pinnear3) for `k = 3` in the
   reflected packing with the SAME `c` gives `|q_3 - (V - p_2)| < Z`; the
   resulting chord is `> R` on `x = V - q_3` in the original (chord lengths are
   invariant under reflection); `Z` here is `thm:main`'s `Z <= ell_R(w(beta))/2`.
4. Step 5: right endpoint `omega = p + ell_H(w)/2 >= (w + ell_H(w))/2 = 1 - e_H(w)`
   from `p >= w/2`; `e_H(w) <= E` on `[1, w(delta)]` (convexity, `e_H(1) = 0`,
   (eq:bounds2)); `q_0 = c < V - c - 3S` from `2c + 3S < V`; `V - q_3 < 1 - E`
   from `c > L_1 = V - 1 + E - 3S`. Check every inequality is strict where the
   open window needs it (`V - q_3` must lie strictly inside `(alpha, omega)`).
5. Step 6: on `x = V - q_3` one T chord `> R` caps A chords `>= H` at three
   (`4H + R = V`); `n_0 <= n(V - q_3) <= 3`; sum `<= 12 < 13`. Multiple hits
   counted upward.
6. Is anything about the fourth T square used? (The author says no: O1 does not
   need visibility, `Z_H`, or the identity of `Q*`.) Then check the claim that
   inside every F row's window `2c_+ + 3S < V` holds, making RP4's `Q*` step
   redundant there — verify with exact rationals from `four_tilted_certificate.json`.
7. Certificate: replay `reflected_wall_count_certificate.py`'s conclusion for
   all twelve rows with your own code (`W'` endpoints, widths); confirm the
   coverage gain table (e.g. `(5 deg, 7.46 deg)` for four T's) and the strict
   corollaries; E1 control (seven tilts near 40 deg).
8. Counterexample attempts: an abstract configuration with thirteen A windows,
   pinned T's and one extra T satisfying every local constraint of O1 yet with
   `n_0 = 4`; or a row where `W'` is empty although `thm:main`'s `W` is not.
9. Statement hygiene: list every hypothesis used against the displayed ones.

Deliverables (this directory only): `AUDIT.md`, own checkers `.py` + `.json`,
`REPORT.md`. Final reply: the structured object requested.
