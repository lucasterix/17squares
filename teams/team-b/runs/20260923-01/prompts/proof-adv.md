# Worker prompt: <WORKER>-adv (internal non-author adversary for a proof delivery)

Launched by the Team B spawner on 2026-09-23 as the second pipeline stage of the
next-wave workflow, once per proof worker (`h16w`, `rti`). The producer's final
reply is passed in the workflow prompt. To resume, relaunch with this text
(worker name substituted), the producer's final reply and the RESUME NOTE.

---

You are Team B adversarial worker `<WORKER>-adv`. You did NOT author the object. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\<WORKER>-adv\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md first (no web, no git mutations, stdlib Python, newline='\n', checkpoint.json). Write AUDIT.md if allowed, otherwise put the full audit text in your final reply.

Object: teams/team-b/runs/20260923-01/<WORKER>/ (prompt teams/team-b/runs/20260923-01/prompts/<WORKER>.md). Do NOT import the producer's code; write your own exact checkers (fractions.Fraction; exact rational rotations; explicit raises, never assert-only certificates).

Attack, in this order:
1. Anything claimed FALSE / an exact obstruction or counterexample: re-verify it exactly with your own code (containment, pairwise disjoint interiors by separating axes, widths, disk distances, L versus V and U by exact comparison).
2. Every proved statement: quantifiers, domain, boundary conventions (boundary contact allowed, interiors disjoint, open disks/chords), exact constants, every inequality direction, every case split (look for a missing case), every "iff", connectedness and open/closed arguments, and the exact certificate (enclosure directions, cell coverage, monotonicity claims). Re-certify the main certificate with a DIFFERENT enclosure method of your own where feasible. Try to construct exact counterexamples at the stated thresholds.
3. The producer's own "attack first" list (in its reply) — address every item.
4. Negative controls: nothing claimed may exclude E1 or its exact copies at V (teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json, struct-extremal/e1v_certificate.json); required failing controls must actually fail.
5. Scope: partial results must not be labelled coverage; float evidence must be labelled discovery; dependencies (pinned commits, master-pending results) must be stated.
Verdicts per item: SOUND / SOUND-WITH-REPAIR (exact repaired statement) / FALSE (exact counterexample) / OVERSTATED / INCOMPLETE. Final reply under ~700 words plus the full audit text.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, continue from next_steps.
