# Brief — mp-audit-analytic (family A-MP, adversary; queue task A-20260922-002)

Role: independent analytic auditor of master's midpoint-probe theorem. You did
not author it. Default stance: wrong until re-derived. Do not solve G.

## Target (immutable input commit 4973931e85c626729cc079e8a824467787753a26)

`research/master/adjacent-chord-budgets-20260922/ADJACENT_CHORD_THEOREM.tex`,
`AUDIT_PROMPT.md`, `REPORT.md`, `certificate.json` (read `certify.py` and
`replay.py` as data only; do not run them as evidence). These files are in the
worktree (merged `origin/main`); confirm their sha256 against `MANIFEST.json`.
Accepted upstream: FC1 (five-chain), see run-01 references in
`../../20260922-01/rp4-audit-analytic/BRIEF.md`. Useful comparison: RP3/RP4 at
`c91f22d4` (Team-A-audited SOUND, not master-accepted); the MP proof claims
independence from RP4's reflection and unique-extra-square step.

## Items (verdict each: SOUND / REPAIRABLE with corrected proof text / FAILED with exact gap or counterexample)

1. `lem:chain` for arbitrary signed rotations; pins (eq:pins) from end
   contributions `>= 1` and interior box sides `>= b`; endpoints need not be A.
2. `lem:window`: chord profile; window `K_h`; strictness for `h < 1` on both
   plateau and slope; `t = 0`; BOTH wall bounds `alpha <= V-1+e_h(w)` and
   `omega >= 1-e_h(w)`; monotonicity of `ell_h` for `h > 1/2`; convexity of
   `e_H` with `e_H(1) = 0` so `E = max(0, e_H(w(delta)))` bounds all A widths.
3. `lem:cover` (four NONUNIFORM probes): the proof claims no genericity is
   needed; check windows of length exactly `S`, windows with an endpoint on a
   probe, `q_0 < 1-E` and `q_3 > V-1+E` strict, gaps strictly `< S`. Show why
   "missing all probes implies fitting between two consecutive probes" is
   exhaustive (an interval ending at or before `q_0`, starting at or after
   `q_3`, or straddling a probe).
4. Probes `q_1 = (u_1+u_2)/2`, `q_2 = (u_2+u_3)/2` depend on actual centres:
   verify `q_1 - q_0 <= G+E+eps`, `q_2 - q_1 <= M`, `q_3 - q_2 <= G+E+eps`
   uniformly from (eq:pins) alone, and that the same pins are used for every
   inequality (no inconsistent centre choices, no symmetry reduction).
5. Gap bounds (eq:gapbounds): `g_1, g_2 <= G = V-2-2b`, `g_1+g_2 <= 2M = V-2-b`;
   hence `min(g_1, g_2) <= M`. Derive from the pins; check the `b` used is a
   lower bound of the interior box sides only.
6. T chords: first pinned T within `L_R/2` of `q_0` (using
   `u_1 - q_0 <= V-2-5b/2+E+eps`) and third of `q_3`; on `q_1` both T_1 and
   T_2 at distance `g_1/2 <= G/2 < L_R/2` have chords `> R`; if `g_1 < L_J`
   both have chords `> J`. Check the offset is measured along the chain axis
   and that `Z`-type bounds use `ell_R(w(beta))`, `ell_J(w(beta))` with
   `1/2 < R < J < H <= 1` (prove these inequalities from `5H > V`).
7. Capacities: one T chord `> R` plus four A chords `>= H` exceed `V`
   (`n_j <= 3`); two T chords `> J` plus three A chords `>= H` exceed
   `2J + 3H = V` (`n_j <= 2`). Multiple hits counted upward; the T squares on
   a line are distinct from each other and from the A squares.
8. Conclusions: `N_A <= 11` when `M < L_J`, `N_A <= 10` when `G < L_J`; hence
   `>= 6` / `>= 7` squares with tilt `> delta`. Check the corollary's strictness
   and that the four rows' guaranteed counts match the table.
9. (added) Hypothesis hygiene as in run 01: list every hypothesis actually
   used against the displayed list (eq:chain, eq:A, eq:T, eq:gaps, eq:weak,
   `M < L_J`, `G < L_J`); `a >= b`? `S <= ell_H(w(delta))` used where?
10. (added) `0 < eps < 1 - E` and `q_0, q_3 in (0, V)`: needed or implied?
11. (added) E1 control: seven tilts near 40 deg, outside both domains.
12. (added) LaTeX structural check (no TeX engine).

Deliverables (this directory only): `REPORT.md`, `VERDICTS.md`,
`DERIVATION.md`, exact checks `.py` + `.json`, counterexamples if any. Final
reply: the structured object requested by the spawner.
