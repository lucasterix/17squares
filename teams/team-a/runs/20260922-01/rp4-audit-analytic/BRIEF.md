# Brief — rp4-audit-analytic (family A-RP, adversary)

Role: independent analytic auditor of the master's two theorems. You did not
author them. Default stance: the proof is wrong until you have re-derived every
step yourself. Do not solve G here.

## Target (immutable producer commit c91f22d4)

`research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex`, with
`AUDIT_PROMPT.md` and `REPORT.md` in the same directory. You may read the
producer's scripts but must not import or run them as evidence.

Accepted upstream you may use (read them; cite): FC1 five-chain
`archive/packing17_proof_7pc6f5x7/responses/r2_20260922/family-D/FIVE_CHAIN.tex`
and its cross-audit `.../xaudit-family-D/REPORT.md` (note repair D1:
`w(t) = |cos t| + |sin t|`). Predecessor FF1:
`.../r3_20260922/family-F/F1_THEOREM.md` and `.../xaudit-family-F/REPORT.md`
(note the used-but-unlisted hypothesis `sigma >= bmin` found there; look for
the same kind of gap in RP3/RP4).

## Items to audit (verdict each: SOUND / REPAIRABLE with corrected proof text / FAILED with exact gap or counterexample)

1. `lem:chain` for arbitrary signed rotations; why at most four T's forces all
   three interior members to be T; the fourth T may be a chain endpoint; the
   pinned centre intervals (eq:pins) must not silently assume A endpoints.
2. `lem:chord`: chord profile (plateau `1/cos t`, tail `(w/2-u)/(sin t cos t)`),
   superlevel interval lengths `w - H(w^2-1)` and `w - R(w^2-1)`, `R = V - 4H`,
   the endpoint bound `V - 1 + max(0, e_H(w(delta)), e_R(w(beta)))` for A and T
   squares, tilt zero, both orientation signs, open chords only.
3. Four-probe coverage of ALL A long-chord intervals and ALL T fat-chord
   intervals with spacing `S` shorter than the A-core: generic phases, strict
   and open endpoints, both lattices `c + SZ` and `V - c + SZ`.
4. Pinning: chords `>= H` on lines 1, 2 and `> R` on line 3 for every allowed
   pinned position; the full rational window `W` (eq:phase4), not only its
   width; every strict inequality and enclosure direction.
5. Capacities `(4,3,3,3)` with thirteen A's and the unique extra T `Q*`: does an
   extra `> R` chord on line 1 or 2 reduce that line's A-capacity to 2? Multiple
   hits of one A square must not be silently assumed absent; write the count
   out with multiplicities.
6. Reflection and reversal of the SAME chain: same `Q*`, same pinning bounds,
   a common generic phase, two chords of `Q*` at `q_3` and `V - q_3` separated
   by more than `sqrt2`.
7. (added) Monotonicity: `ell_H` and `ell_R` decreasing on `[1, sqrt2]` needs
   `H, R > 1/2`; `e_H`, `e_R` convex; `Z_H <= ell_H(w)/2` for every T tilt.
8. (added) `e_R(w) <= E` for all `w in [w(delta), w(beta)]`; is
   `e_R(w(delta)) <= e_H(w(delta))`? Prove or refute.
9. (added) Are `q_0 > 0` and `q_3 < V` needed and implied? Is `c > 0` implied?
10. (added) The exactly-three-T case inside `thm:four`: does it need any RP3
    condition (`S >= b`, `S > 1/2`) that `thm:four` does not list?
11. (added) The reflected packing satisfies all hypotheses; the reflected
    lattice in original coordinates; the final width contradiction with exact
    rationals for rows F1 and F13 using `c_min`.
12. (added) Explicit coordinates for a chain `A T T T T` (`Q*` at position 5)
    at row F1 parameters: run the argument in both grids by hand.
13. (added) List every hypothesis actually used in the proof of `thm:four` and
    compare with the displayed hypotheses; any used-but-unlisted one is
    REPAIRABLE with an exact repair.
14. (added) LaTeX structural sanity (balanced environments, labels, refs) by a
    small script; record that no TeX engine is available.

Also state: exactly which orientation domains are excluded if SOUND, and why
the unrestricted bound 4.5625 is unchanged.

## Deliverables (in this directory only)

`REPORT.md` (template; verdict table per item), `VERDICTS.md`, your own
derivations (`DERIVATION.md`), any exact counterexample as `.json` with a
Fraction checker `.py`, `tex_structure_check.py`. Final reply: the structured
object requested by the spawner.
