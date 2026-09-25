# iface stage 2b — versioned erratum (D1, M2, M5) and queue-27 scope note

The Team B spawner added this file on 2026-09-25 without a new worker. The finding
comes from the non-author check `../iface-2b-check/CHECK.md`. All stage-2b files
stay byte-identical to what the check bound by sha256:
- AVAILABILITY_v2.tex `71a4c636…`
- INTERFACE_v3.tex `7d3bfbd5…`
- CONSOLIDATION_v2.md `462f9826…`
- check_2b.py `38c4726b…`
- CHECKS_2b.json `3cbe310a…`
- claim_2b.json `c192f252…`

This file supersedes only the sentences quoted below.

## D1 — false sampled statement about E1V's capacity slack

**False wording.** "Σκ − 10 equals exactly 1 at every sampled phase", "one capacity
unit away from violating (cap)", and "slack exactly 1 at all 84 sampled phases". It
appears in:
- AVAILABILITY_v2.tex Example 7.4(ii), lines 511–516;
- CONSOLIDATION_v2.md §3, line 138;
- REPORT_STAGE2B.md §2;
- claim_2b.json;
- checkpoint.json.

**Correct statement.** On E1V, the minimum of Σκ_k − 10 over the 84 sampled phases
is 1:
- **Rows:** the slack is 1 at all 42 phases.
- **Columns:** the slack is 1 at 33 of the 42 phases. At 9 phases, 669521/820000,
  337217/410000, 679347/820000, 34213/41000, 689173/820000, 347043/410000,
  698999/820000, 87989/102500 and 28353/32800, the slack is 2 with κ = (4,3,2,3).

Source: the producer's own `CHECKS_2b.json` (`prop61_E1V.x.phases`). The spawner
recounted it (33 × slack 1, 9 × slack 2; y: 42 × slack 1), and the checker
confirmed it independently. `check_2b.py` asserts only the minimum, which is
correct.

**Consequence.** Replace "one capacity unit away from violating (cap)" by "at
least one capacity unit away at the sampled phases, and two units at nine column
phases". No theorem, proof or other control depends on this sentence. Prop 7.1,
Prop 7.3 and Example 7.4(i)/(iii) are unaffected.

## M2 — attribution timing

CONSOLIDATION_v2.md line 88 says Cor 4.2 was derived "before UCF appeared at
`5c3aff0e`". This cannot be verified from file times: 5c3aff0e reached the local
origin/main at 01:12, and AVAILABILITY.tex was last written at 01:18. Keep only
"derived independently from inputs at `7228c84b`". Cor 4.2 is the same result as
UNIT-CHORD-FENCE Lemmas 2–3 and is attributed to UCF.

## M5 — blocked premise wording

"i.e. a fourth owner" is a loose paraphrase. The precise blocked premise is that
the total owner chord on the line is at least L − 2(√2 − 1). A fourth owner
suffices for this; it has not been proved necessary.

## Scope note requested by queue revision 27 (B-20260924-011 rev 7)

Source: `research/master/chord-admission-20260925/TEAM_B_NEXT.md` at `2617da7` /
`7250a76`. Stage 2b had already finished, so the note is attached here, as the
brief instructs, and stage 2b was not relaunched.

- **Status of the related results.** The master has admitted THREE-CORE-BUDGET,
  the analytic chain of stage 2, in an isolated English theorem. It gives actual
  available lines for A = 10 / k = 7, but no new exclusion. UNIT-CHORD-FENCE is
  admitted too; our four-owner corollary recovers it independently. Master
  admission of our computational controls and of ISC remains separate.
- **CHORD_BUDGET_SCOPE.tex is a master CANDIDATE under Team A's audit.**
  - The old admitted COREBAR witness appears to satisfy every core-owner /
    exceptional full-chord hybrid budget on every line, with slack greater than
    1/100 in both directions.
  - The same witness fails the scalar FULL seventeen-chord sums at x = 1 and
    y = 1837/500.
  - So no blanket stop of all chord approaches is justified. This distinction
    marks where a future mechanism must add information.
  - It is not a new unresolved-domain consumer.
  - Team B does not audit this candidate. Its pending status supports none of our
    claims, including Prop 7.1.
- **Scope limits.**
  - Four owners suffice; they have not been proved necessary.
  - A universal line counterexample at V (Prop 5.1) does not refute existential
    line selection, or a claim for L < U.
  - Three-core stacks do not satisfy the four-core gap-height assumptions.
- **Not authorized.** No torque LP, no centre-box expansion, no repeated C13 run
  and no renewed generic fourth-owner availability assertion.
