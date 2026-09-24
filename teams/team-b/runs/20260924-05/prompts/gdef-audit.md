# Worker prompt: gdef-audit — non-author analytic audit of the master's DEFICIT_SATURATION draft

Queue task B-20260924-008 revision 1 (master `e62f6ff`, queue revision 11; brief
`research/master/h16w-admission-20260924/TEAM_B_NEXT.md`). Launched by the Team B
spawner on 2026-09-24. To resume, relaunch with this text plus the RESUME NOTE.

---

You are Team B auditor `gdef-audit`. You did NOT author the draft (the master did) and you are not the author of H16W. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-05\gdef-audit\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md, teams/team-b/runs/20260923-02/WORKER_RULES_ADDENDUM.md and teams/team-b/runs/20260924-02/WORKER_RULES_ADDENDUM_rev7.md. No git mutations; stdlib Python exact arithmetic (Fractions) with explicit raises for any computational check; newline='\n'; checkpoint.json; <= 2 processes. Write AUDIT.md if allowed, otherwise put the full audit text in your final reply.

Object: research/master/h16w-admission-20260924/DEFICIT_SATURATION.tex (also REPORT.md, MASTER_ANALYSIS.md, TEAM_B_NEXT.md there). Background (accepted, do not re-audit): H16.tex of H16-R3 (teams/team-b/runs/20260923-01/h16/H16.tex / H16_v2.tex) and H16W (teams/team-b/runs/20260923-01/h16w/H16W*.tex; r = 1 case).

The draft proves a grid deficit budget for 16 - r narrow squares and a saturation implication (r jointly compatible points in free open objects force the other compatible regions into individual narrow squares), plus a weighted line-deficit statement; r = 1 is H16W, r = 2 is proposed for fourteen narrow squares + two arbitrary squares + a free disk.

Attack the actual statements, lemma by lemma (this is an ANALYTIC audit; no certificate campaign):
1. Joint completion: when do r labelled points (from different grids / labels) extend to ONE common admissible tight x loose grid? Two independently compatible anchors are not automatically one jointly extendable set — test with exact examples.
2. Equal-coordinate labels (two points sharing an x- or y-coordinate or label index) and the offset-order description.
3. Connectedness arguments used to transfer square identities across families of grids; closure points (boundary of the open rectangles, closed squares) and the direction of every closure step.
4. Line counts and the exact deficit saturation (the counting that forces the remaining compatible regions into individual narrow squares): check every inequality and the case with deficits exactly saturated.
5. The true-angle quantifier: statements must hold at the actual orientation of each narrow square, while only a range is known (compare the RS+(E) repair in H16W).
6. The weighted line-deficit statement: hypotheses, weights, and whether it follows.
7. Consistency with the accepted r = 1 case (H16W) and with the known method-limit witnesses (15 axis squares + 2 disks at 467/100; 14 + 3 disks at 23/5, teams/team-b/runs/20260923-01/h16w/): the r = 2 statements must not be contradicted by those relaxation witnesses in the way stated.
For each item: SOUND / SOUND-WITH-REPAIR (give the exact repaired statement and proof) / FALSE (give a concrete counterexample to the sublemma, exactly checked) / INCOMPLETE (name the missing premise precisely; if it is theorem-strength, say so — it is then a blocked route, not near-completion). Do not vote; every objection needs a proof, a repair or an exact counterexample.
Final reply under ~800 words plus the full audit text; end with a clear statement whether the r = 2 pilot may proceed and exactly which lemmas it may rely on.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, continue from next_steps.
