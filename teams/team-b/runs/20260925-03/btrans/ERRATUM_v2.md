# btrans — versioned wording errata v2 (from btrans-adv)

The Team B spawner added this file on 2026-09-25 without a new worker. Its source
is the non-author audit `../btrans-adv/AUDIT.md`. REPORT.md, DERIVATION.md,
STEP2.md, btrans_controls.py and BTRANS_CONTROLS.json at `87a2db0a` are unchanged.
This file supersedes only the sentences below. None of these changes alters a
proof or a verdict.

1. **S2-i domain.** The edge-length range for S is strict: √2 < ℓ_e < 2√2, not
   ≤ 2√2.
2. **Control C2.** "S2-ii holds with equality" is wrong. Only the per-edge bound
   is attained (net cost = f_q = 1/4); the global inequality is not attained. The
   apex term is 0 in C2, so C2 does not exercise the new S2-ii term. C3, and
   btrans-adv's R3, do exercise it.
3. **"Absorbed exactly".** The statement that the hull-count jump, when a centre
   crosses the hull boundary, is absorbed exactly by S2-i holds only in the limit
   h → 0 with the triangulation fixed. It is a heuristic remark, not a theorem.
4. **Scope of the new information.** Only the apex square's orientation enters
   S2-ii. The orientations of the two squares at the ends of the hull gap, named
   in the task, are unused. The new information is that the interior apex square
   must protrude past the hull into C∖K.
5. **Remaining gap, item 2.** An interior apex shared by two long edges can still
   be used for one of them (S′ needs distinct apices); the gap claim is narrowed
   accordingly.
6. **P\* obstruction.** The counterexample C3 is exact. P\* was proposed by btrans
   itself and fails for any apex square away from the wall, so the obstruction is
   of limited information value.
