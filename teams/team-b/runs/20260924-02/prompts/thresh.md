# Worker prompt: thresh — threshold-feature charging pilot (B-20260924-007)

Queue task B-20260924-007 revision 1 (master `c5e9ba0`, brief
`research/master/literature-review-20260924/TEAM_B_NEXT.md`, input `ed0775d`).
Launched by the Team B spawner on 2026-09-24. To resume, relaunch with this text
plus the RESUME NOTE.

---

You are Team B research worker `thresh`. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-02\thresh\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md, teams/team-b/runs/20260923-02/WORKER_RULES_ADDENDUM.md and teams/team-b/runs/20260924-02/WORKER_RULES_ADDENDUM_rev7.md (public sources allowed; no downloads or external code execution without spawner approval). No git mutations; stdlib Python (exact Fractions, explicit raises, never -O) + Node for discovery; newline='\n'; checkpoint.json; <= 3 processes. Report text in the final reply.

Read (git show origin/main:...): research/master/literature-review-20260924/{TEAM_B_NEXT.md, REPORT.md, METHODS.md (section 1: threshold charging), SOURCES.json}; the public Kleddamag n17 and n11 releases (K17, K11 in SOURCES.json; read README/proof/verification pages with WebFetch at the pinned commits) and the jlevy reviews (R17, R11). Team B's own weighted-point work: teams/team-b/runs/20260922-01/wpoint/ (WP147_PROOF_v2.tex, wp_verify_v2.py: accepted s_17 >= 147/32; its point-weight method and box reduction).

Tasks:
1. Source map (`SOURCES.md`, `THRESHOLD_LEMMA.tex`): re-derive the k-out-of-m threshold lemma with strict core disjointness (budget floor(m/k) per feature, e.g. 2-of-5 has capacity TWO), the requirement that EVERY admissible parent placement (all centres and ALL angles) has a selected strict core with charge >= gamma, and the rescaling/attainment step to a strict inequality. Map precisely which parts the Kleddamag releases implement and what their certificates check; credit them; say what you read and how deeply.
2. Pilot on an IDENTICAL domain, point weights vs mixed point/threshold weights: choose a concrete retained difficult target where Team B already has an exact point-weight baseline, e.g. (a) the unrestricted certificate family of WP147 (side 147/32 = 75264/2^14 with 1848 points; can threshold features certify a larger side with a comparable point budget?), or (b) a restricted retained domain (state it with quantifiers) where point weights provably stall. Do NOT target the published n17 value itself (Team A owns EXT461 admission) and do not claim discovery of the method.
   - Numerical feature discovery (LP/heuristics) is separate from exact certification.
   - Certification must check all legal centres and angles over the continuum (like wp_verify_v2's box tree), not sampled poses; exact rational arithmetic; complete strict-core charge coverage.
   - Allow 2-of-3; a richer family (e.g. 2-of-5) only if a concrete obstruction justifies it.
3. Deliver either a new exact uniform certificate (a lower bound or a domain exclusion, compared against the point-only baseline on the same domain) or an explicit named survivor (a legal pose whose best core charge is below gamma, or an exact LP obstruction) and the limitation it proves. An audited point-only ceiling (none is accepted) would not bound this larger family.
Deliverables: SOURCES.md, THRESHOLD_LEMMA.tex (+ pilot write-up; compile in %TEMP%), exact verifier(s) with PASS lines and negative controls (a certificate must fail when a feature's threshold is lowered or a point moved), campaign records for discovery, claim.json (id TEAM-B-R03-THRESH, status candidate) only for a proved statement, checkpoint.json; DOWNLOAD_REQUEST.md if you need external files. Final reply under ~700 words plus the full report text, with what an adversary should attack first.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, continue from next_steps.
