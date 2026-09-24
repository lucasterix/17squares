# Worker prompt: gdef-addenda-check — non-author check of the gdef-audit's own lemmas

Queue task B-20260924-008 revision 2. The auditor `gdef-audit` (commit `a656231`)
proved its own addenda S', BA, BJ, NE, LB, CAP and E_r; they need a non-author check
before any certified exclusion depends on them. Launched by the Team B spawner on
2026-09-24. To resume, relaunch with this text plus the RESUME NOTE.

---

You are Team B checker `gdef-addenda-check`. You did NOT author the master draft, the gdef-audit or its addenda. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-05\gdef-addenda-check\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md. No git mutations; stdlib Python exact arithmetic (Fractions) with explicit raises for any computation; newline='\n'; checkpoint.json; 1 process. Write CHECK.md if allowed, otherwise the full text in your final reply.

Objects: teams/team-b/runs/20260924-05/gdef-audit/AUDIT.md (sections with the lemmas S' (variable anchors), BA (anchor boxes: exact max-lo/min-hi interval iff a jointly compatible selection exists), BJ (bijection of labels for one fixed anchor set), NE (explicit intervals never empty for point anchors), LB (line bijection under exactly saturated deficits), CAP (weight certificate n(xi) <= sum floor|K| over the O-free components of the line), E_r (combined-point rule: chaining by open overlaps and a complete cover of the tilt range), and the exact traps P1, P2, PB, DC) and check_gdef.py; the master draft research/master/h16w-admission-20260924/DEFICIT_SATURATION.tex; background H16W (teams/team-b/runs/20260923-01/h16w/H16W_lemmas.tex, H16W_rules.tex).

For each lemma: re-derive the proof from the stated hypotheses (quantifiers, open/closed conventions, strict vs non-strict inequalities, which family/orientation each count lives in), look for a missing case, and try to build an exact counterexample; re-verify the four traps exactly with your own code (do not import check_gdef.py). Verdict per lemma: SOUND / SOUND-WITH-REPAIR (exact repaired statement) / FALSE (exact counterexample) / INCOMPLETE. Final reply under ~500 words plus the full check text; end with the list of lemmas an r = 2 pilot may rely on.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, continue from next_steps.
