# Brief: interaction (queue A-20260924-014 revision 1, part 2: one concrete missing shared-square interaction)

Master (proof-strategy-20260924/REPORT.md): before another broad C14/C13 campaign, name the new constraint that
would distinguish an actual seventeen-square packing from the SURVIVING RELAXATIONS. That means extracting one
concrete missing interaction between squares that the current models drop, with either a necessary-constraint
derivation or an exact obstruction, and saying whether it extends to larger k. Do not treat the whole global bridge
as an unexplained lemma, and do not start a higher-dimensional cover.

Surviving relaxation witnesses (exact, committed):
- **C14 (R14 ^ X14 and the coupled rows):** the 23 relaxation witnesses (see the c14r2-merge witness controls and
  `teams/team-a/runs/20260924-06/c14-residual-ledger/LEDGER.txt`, "Next concrete obstacles"). These include the si 12
  witnesses (coupled pair 0102-0102 mm; decoupled 0001-0002-0102 pmp), the si 111 / si 120 decoupled triple witnesses,
  and the si 20 same-cell pair witnesses. The SI20 S2 route used the extra geometry "T square versus full A square".
- **C13 (R2M):** `teams/team-a/runs/20260923-03/c13-residual-2/` (C13_RESIDUAL2.txt s.7: the HOME class, level W+,
  and the float searches with residual >= 2e-2). Also `teams/team-a/runs/20260924-06/c13-t14/`, which is running.
- **Controls:** E1 (k = 7), and the nine actual 16-square cross-pair packings. These are points of the pair
  relaxation and block any exclusion that uses only those sixteen objects.

Task:
1. For 2-3 representative witnesses, identify EXACTLY which geometric facts of an actual packing they violate that
   the relaxation does not encode. Examples: two cores or tokens sharing one physical square; a square counted in
   two probe lines; the actual footprint of a tilted square against its neighbours' cores; container-boundary
   contacts. Use exact arithmetic. The goal is the missing interaction, not a fix for one point.
2. Formulate ONE necessary inequality or interaction lemma. It must be valid for every admissible packing at
   L <= V in the stated class, with quantifiers and closed boundaries. Prove it. Show exactly that it cuts at least
   the chosen witnesses, and that it holds for E1 and the cross-pair controls where applicable.
   OR: deliver an exact obstruction, i.e. a proof that no constraint of the considered type can cut those witnesses.
3. State its parent proof obligation (which residual it would serve: the C14 si 12 / si 4 / si 138 residuals, C13),
   and whether and how it extends to k >= 5 (in particular k = 7). If it does not extend, say why.
4. Experiment gate (templates/EXPERIMENT_GATE.md at d17ef22): this is a pure proof attempt, so no numerical pilot is
   needed. Any computation stays small and exact. Do not scale anything up. Only propose a follow-up pilot, with
   target, added information, controls, work limit and stop condition, for the spawner to decide on.
Bounds: 461300/99853 < s_17 <= U. At most 2 compute processes.
