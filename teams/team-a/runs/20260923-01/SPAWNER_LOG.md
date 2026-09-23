# Spawner log — Team A run 20260923-01

- 2026-09-23: run prepared at the planning boundary after round 01 closed at
  the usage limit. Intake receipt recorded (`INTAKE.json`, queue revision 1 at
  `e2db457`). Nine worker briefs written; `launch_workflow.js` ready. NOT
  launched (user instruction after the usage limit).
- 2026-09-23: branch pushed; draft PR opened: https://github.com/lucasterix/17squares/pull/2
- 2026-09-23: a new spawner session (Claude Code, same Mac worktree) took over Team A.
  Launch checklist: `origin/main` = `e2db457` (queue revision 1, unchanged, so the
  receipt stays valid); `origin/codex/team-b` = `49d4f23` (unchanged; `codex/team-b-wip`
  `736f467` is WIP, not claims); `run_checks.py` PASS; tree clean. Added the tenth worker
  `joint-x-decide` (family A-JX; see the `PLAN.md` takeover amendment) and launched all
  ten via `launch_workflow.js` (eight concurrent, two queued).
- 2026-09-23: all seven wave-1 audits and five resolvers finished. Their outputs were saved from
  structured output (the harness refused some report writes) and committed at `8a8f82d`. At the
  user's request, launched wave 2 (`launch_wave2.js`, twelve workers, see `WAVE2.md`) while wave 1's
  three research workers continue.
- 2026-09-23: wave 2 finished (19 agents, 0 errors). Its outputs were saved and committed at
  `f505750`. Launched wave 3 (`launch_wave3.js`, see `WAVE3.md`: three resolvers, two adversaries,
  three research workers). Wave 1's `core-plus-x`, `joint-lp-decide` and `joint-x-decide` are still
  running.
- 2026-09-23: wave 1 finished (18 agents). Three independent fifteen-core closures, each adversary-SOUND,
  committed at `c6f8e6f`; large certificate sets kept local (`LARGE_CERT_MANIFEST.json`). HANDOFF.md updated
  to notify Team B. Launched wave 4 (`launch_wave4.js`, see `WAVE4.md`).
- 2026-09-23: waves 3-4 committed at `7bac6d4` (manifest note corrected per CERT-PROVENANCE). Launched wave 5 (`launch_wave5.js`, see `WAVE5.md`).
- 2026-09-23: `c14-struct-decide` committed at `08b11ad` (certs local, manifest). Launched wave 6 (`launch_wave6.js`, see `WAVE6.md`): seven C14 shards plus a non-author merge.
- 2026-09-23: queue revision 2 read at `a9e5d06` (CM9, WP147); run `20260923-02` opened with a receipt; waves 5 and 6 continue.
