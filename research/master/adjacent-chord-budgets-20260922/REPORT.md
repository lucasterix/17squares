# Adaptive midpoint probes: six or seven larger tilts

- Producer: master; baseline `c91f22d4ed1227e7af2fe79fa63b3b7825bcfff6`.
- Family: adjacent actual chord budgets with two-wall interval coverage.
- Status: written standalone proof, exact constants replayed with two kernels;
  **independent analytic audit pending**. No global lower bound is changed.
- Files: `ADJACENT_CHORD_THEOREM.tex`, `certify.py`, `certificate.json`,
  `replay.py`, `replay.json`, `AUDIT_PROMPT.md`.

## Exact new claims

Let V=11689/2500. For any admissible seventeen-square packing in side L<=V:

1. If all unsigned tilts are <=8.17 degrees, at least SIX exceed 4.8 degrees.
2. If all unsigned tilts are <=7.82 degrees, at least SEVEN exceed 5.25 degrees.

The corresponding counts with threshold 1/64 rad are also certified. Strict
lower conclusions follow from excluding the non-strict small-tilt class.
These statements need no assumption about how many large tilts were present.
They are pending independent proof review, not accepted global theorems.

## New mechanism

For small-tilt (A) squares, their actual long-chord windows have both wall bounds:
left endpoint <=V-1+E and right endpoint >=1-E. Consequently four NONUNIFORM
probes cover all A windows provided the first is below 1-E, the last above
V-1+E, and all consecutive gaps are strictly less than the minimum window
length S. The old sufficient condition first probe <S is unnecessary.

The five-chain forces three interior T squares. Write their centre coordinates
u1<u2<u3 and b<=1/w(beta). Their adjacent gaps satisfy

    g1,g2 <= G=V-2-2b,       g1+g2 <= 2M=V-2-b.

Choose q0=1-E-epsilon, q1=(u1+u2)/2, q2=(u2+u3)/2,
q3=V-1+E+epsilon. The first and last lines have pinned T chords >R=V-4H.
Each middle line also has pinned T chords >R. This bounds A incidences by
(3,3,3,3). The stronger threshold J=(V-3H)/2 lets two adjacent T chords reduce
one middle capacity to 2. Since min(g1,g2)<=M, the condition M<ell_J(w(beta))
forces total A capacity <=11. If G<ell_J(w(beta)), both capacities fall and
total A capacity <=10. Thus there must be at least six or seven T squares.

This does not use RP4, reflection, an extra-square identity, endpoints of type
A, a sampling argument, or a discrete contact pattern. The analytic proof
rederives the five-chain and chord lemmas. The first probe in MP6a actually
exceeds S, so the new two-wall coverage lemma is essential.

## Verification performed

From the repository root:

    python3 research/master/adjacent-chord-budgets-20260922/certify.py
    python3 research/master/adjacent-chord-budgets-20260922/replay.py

Four positive domains PASS; three negative sufficient-criterion controls fail
for their stated reasons. The producer reuses the master's Machin/Taylor
arithmetic kernel. The replay imports only the earlier auditor's separate
Hutton/Lagrange kernel and independently checks inequalities and pin/gap algebra.
Master executed both; this is not a third-party analytic audit.

The failed controls are beta=8.18 for the six-T instance, beta=7.83 for the
seven-T instance, and delta=4.9/beta=8.17 for coverage. Failure of a sufficient
criterion does not construct a packing or prove an optimal method ceiling.

The full English LaTeX source includes all proof details and rational tables,
with no external input file. No TeX engine was found on the master's host;
compilation is pending rather than claimed.

## Scope and next research

Compared with RP4, the six-T criterion newly excludes exactly five large tilts
on its stated domains. The seven-T criterion also excludes exactly six. These
are additional count-restricted exclusions, not an exhaustive global covering.
They do not address large/mixed orientations near the target construction.

Team A should independently audit this after or alongside its existing RP4
review. Team B's m5-flow route can use the new result conditionally after reading
the proof, but should retain its independent global and large-angle routes.
Do not merely optimize the new decimal endpoints. The unexcluded domains with
six T's in the first regime, seven T's in the second, or larger maximum tilt
need additional information about actual square identities and transverse
geometry. G and final Lean formalization remain unresolved.
