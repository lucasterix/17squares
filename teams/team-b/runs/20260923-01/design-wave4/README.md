# Next-wave design record (workflow `wf_53b86e7f-0d5`, 2026-09-23)

Read-only design workflow run by the Team B spawner: four independent proposal
agents (lenses: structure beyond R3, domain certificates, construction,
leverage / proof architecture) and two judges (rigor/novelty; leverage/feasibility).
`DESIGN_RESULT.json` holds all eight proposals, the proposers' context notes and
both judges' scores, required changes and portfolio recommendations, verbatim.

These are planning documents, not claims. Exact facts quoted in them (e.g. the
two-disk witnesses at 467/100 and the 14+3 disk witness at 23/5) were checked by
the judges in memory only; the h16w worker re-verifies them exactly.

Decision (spawner, following both judges' portfolios):
- launch `h16w` (domain-1 merged with structure-1 and domain-2's exact witnesses),
- launch `cons-class` (construction-1 merged with the search parts of leverage-1,
  structure-2, domain-2),
- launch `cons-lpx` (construction-2),
- launch `rti` (leverage-2; lowest priority for the rigor judge, launch for the
  leverage judge; four slots are available),
- not launched separately: structure-1, structure-2, domain-2, leverage-1 (merged).
Plus the h16 v2 follow-up (O1-O4, N1-N3) as new versioned files.
