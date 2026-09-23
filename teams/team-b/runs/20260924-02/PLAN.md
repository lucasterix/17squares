# Team B run 20260924-02 — wave 7 (queue revision 7, task B-20260924-007)

Receipt: `../20260924-intake-v7/INTAKE.json` (user confirmed public web research
in the spawner chat; downloads/external code still need a per-file approval).
Rules: `WORKER_RULES_ADDENDUM_rev7.md`.

Pipeline (one resumable workflow):
- `thresh` (threshold-feature charging: lemma, source map, identical-domain pilot
  against point weights; prompt `prompts/thresh.md`) -> `thresh-adv`
  (`prompts/thresh-adv.md`).
- `cons-infl` (own implementation of the Gensane-Ryckelynck inflation comparator,
  benchmarked against cons-free's runner; `prompts/cons-infl.md`) ->
  `cons-check-cons-infl` (`../20260923-02/prompts/cons-check-v2.md`).
Deferred: the safe outer conflict-graph pilot (needs the survivor named by wave 6).
Waves 5 and 6 continue (h16w copy A; rti-flow and its adversary).

## Construction track record

Actual work: four completed formulations + cons-class, cons-lpx, cons-pt
(wave 5, checks done or finishing). Next experiment: cons-infl benchmark on
identical budgets. No blocker.

Launched as workflow run `wf_0ed1b643-78f` (resume with `resumeFromRunId`).
