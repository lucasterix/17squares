# Worker prompt: h16-adv (internal non-author adversary for the h16 delivery)

Launched by the Team B spawner on 2026-09-23 as the second stage of the
resumption workflow (after `h16` returns). The producer's final reply is passed in
the workflow prompt. To resume after an interruption, relaunch with this text,
the producer's final reply and the RESUME NOTE.

---

You are Team B adversarial worker `h16-adv`. You did NOT author the object. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\h16-adv\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md first and follow it (no web, no git mutations, stdlib Python, newline='\n', checkpoint.json). Write AUDIT.md if allowed, otherwise put the full audit text in your final reply.

Object: teams/team-b/runs/20260923-01/h16/ (producer `h16`; prompt teams/team-b/runs/20260923-01/prompts/h16.md; background: conjecture H16 and Lemma AX in teams/team-b/runs/20260923-01/cm9-evade/CM9X_EVADE.tex). Do NOT import the producer's code; write your own exact checkers (fractions.Fraction; exact rational rotations).

Attack, in this order:
1. Anything claimed FALSE or refuted (an H16 counterexample): re-verify it exactly with your own code — containment of all 16 squares and of the disk, pairwise disjoint interiors (separating axes), every width <= W = 2289/2000 (w = |cos t| + |sin t|), squared distance from the disk centre to every square >= 1/4 (exact point-to-convex-polygon distance), L <= V = 11689/2500.
2. Any FROZEN actual 17-square configuration with L < U: exact verification with your own checker AND `python inputs/verify_rational_packing.py <file> --require-improvement` (copy it with `git show ba22bc4:research/master/open-search-20260923/verify_rational_packing.py`, read-only git, into your directory).
3. Every proved statement (e.g. a robust Lemma AX for tilts <= delta, targets T1/T2, wall/corner statements): quantifiers, domain, boundary conventions (boundary contact allowed, interiors disjoint), the exact threshold constants, every inequality direction, the use of inscribed boxes/chords, conditional dependencies on CM9 (the pinned lower profile must never be applied to unpinned squares), and the exact replay. Try to construct exact counterexamples at the stated thresholds.
4. Negative controls: nothing claimed may exclude E1 or the exact E1 packings at V (teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json, struct-extremal/e1v_certificate.json); the cross packing at 4 + 985/1393 must satisfy every necessary condition used.
5. Search records: check that the float search claims are labelled as discovery, that the penalty is zero exactly for admissible configurations, and that "best L found" statements are not presented as bounds.
Verdicts per item: SOUND / SOUND-WITH-REPAIR (exact repaired statement) / FALSE (exact counterexample) / OVERSTATED / INCOMPLETE. Final reply under ~600 words plus the full audit text.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, continue from next_steps.
