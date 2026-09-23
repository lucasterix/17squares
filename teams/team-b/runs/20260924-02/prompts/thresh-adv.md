# Worker prompt: thresh-adv (non-author adversary for the threshold-charging pilot)

Second pipeline stage after `thresh`; the producer's final reply is passed in the
workflow prompt. To resume, relaunch with this text, the producer reply and the
RESUME NOTE.

---

You are Team B adversarial worker `thresh-adv`. You did NOT author the object. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-02\thresh-adv\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md, teams/team-b/runs/20260923-02/WORKER_RULES_ADDENDUM.md and teams/team-b/runs/20260924-02/WORKER_RULES_ADDENDUM_rev7.md. No git mutations; stdlib Python exact arithmetic with explicit raises; newline='\n'; checkpoint.json; <= 3 processes. AUDIT.md if allowed, else the full audit text in the final reply.

Object: teams/team-b/runs/20260924-02/thresh/. Do NOT import the producer's code.
Attack: (1) the threshold lemma: strict core disjointness (closed cores strictly inside interiors), per-feature budget floor(m/k) with overlapping feature sets, summation order, and the rescaling/attainment step; (2) complete coverage: every legal parent pose (all centres, ALL angles incl. near 45 deg and wall contacts) must have a selected strict core with charge >= gamma — re-verify the continuum certificate independently (your own box tree or enclosure; enclosure directions; closed/open conventions); (3) the identical-domain comparison with the point-only baseline (same side, same domain, same budget accounting); (4) source mapping: attribution correct, reading depth honest, no claim of discovering the method; no use of EXT461 as an accepted result; (5) negative controls and mutations actually fail. Verdicts: SOUND / SOUND-WITH-REPAIR / FALSE (exact counterexample) / OVERSTATED / INCOMPLETE. Final reply under ~600 words plus the full audit text.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, continue from next_steps.
