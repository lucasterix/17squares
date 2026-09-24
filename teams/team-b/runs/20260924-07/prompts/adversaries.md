# Adversary prompts for wave 14 (Team B spawner, 2026-09-24)

Rules for every adversary:
- Non-author; read teams/team-b/runs/20260923-01/WORKER_RULES.md.
- No git mutations.
- Exact own code (stdlib, Fractions / exact algebraic), explicit raises, never -O, newline='\n', checkpoint.json.
- Write AUDIT.md if allowed, else put the full text in the final reply.
- For each item give one of: SOUND / SOUND-WITH-REPAIR (exact repair) / FALSE (exact counterexample, exactly checked) / INCOMPLETE (the precise missing step).
- Every objection needs a proof, repair or exact counterexample, not a vote.

## iface-adv  (dir teams/team-b/runs/20260924-07/iface-adv/)

You did NOT author the object. Audit the stage-1 interface lemma of the Team B worker `iface`: teams/team-b/runs/20260924-07/iface/ (MECHANISM.md, INTERFACE.tex, the control script, REPORT.md).

1. Quantifiers, domain and boundary conventions. Closed squares, contacts allowed, disjoint interiors, the container.
2. Every step of the proof. Check especially:
   - disjunctions;
   - enclosure directions;
   - open versus closed sets;
   - whether any hidden assumption of E1's topology or partition is used;
   - whether the result is noncircular, i.e. not a renamed full SAT or a global missing lemma.
3. Controls:
   - independently re-verify the joint-witness verdict (research/master/joint-model-20260924/WITNESS.json) with YOUR OWN code;
   - independently re-verify that E1V is retained;
   - add one contact or degeneracy control of your own.
4. The claimed new information versus the accepted shared-angle / wall-core / all-chord / distance-angle tests and component-only geometry.
   - Is the witness rejection genuinely due to cross-component coupling?
5. Is the named consumer's input actually available? Check the k = 7 assessment.

Do not read or audit the NOTCH material (research/master/centre-stars-*); Team A owns that audit.

Final reply: under ~600 words plus the full audit text, ending with 'FILES:' and sha256.

## iface-notch-adv  (dir teams/team-b/runs/20260924-07/iface-notch-adv/)

You did NOT author the object. Audit stage 2 of `iface`: teams/team-b/runs/20260924-07/iface/ (AVAILABILITY.tex, REPORT_STAGE2.md, the stage-2 control script and any *_v2 repairs of stage 1).

1. The availability/aggregation statement, or the obstruction. Check:
   - quantifiers;
   - whether the forced rectangles are genuinely available in the stated unresolved class (size AND alignment; see the notch-input guard in control/STATUS.md);
   - the k = 7 assessment.
2. Any exact counterexample:
   - is it inside the hypotheses and legal where it claims legality?
   - check it exactly with your own code.
3. The comparison with NOTCH / centre-star / joint witness is accurate.
   - NOTCH itself is audited by Team A; take its statement as a candidate and do not audit it.
4. Were any stage-1 repairs from iface-adv applied correctly, without overwriting originals?

Final reply: under ~600 words plus the full audit text, ending with 'FILES:' and sha256.

## bit-audit-check  (dir teams/team-b/runs/20260924-07/bit-audit-check/)

You did NOT author BIT_COMPLEXITY.tex or the bit-audit.
- For every non-SOUND finding in teams/team-b/runs/20260924-07/bit-audit/, independently verify: is the counterexample genuine, is the step really missing, and is the repair correct?
- Spot-check one SOUND item, preferably the reduction hypothesis bit sizes.

Verdict per finding: CONFIRMED / REJECTED / NEEDS-REPAIR.

Final reply: under ~400 words plus the full text, ending with 'FILES:' and sha256.
