# 17squares-solo: persistent workspace (sole mathematician, from 25 Sep 2026)

Survives reboots. /private/tmp does not; see the note on 25 Sep below.

| Path | Contents |
|---|---|
| `BERICHT_2026-09-25.md` | Gesamtbericht: Bewertung und Beweisprogramm |
| `assess/` | Wave 1 (critical assessment of lucasterix/17squares): `verdicts.txt`, `ideas.txt`, `full_reports.md`, `results.json` |
| `design/results/` | Results of every finished agent (waves 1 and 2), as `.json` and readable `.md` |
| `design/wave2_partial.json` | Wave-2 state before the reboot |
| `work/<agent>/` | Agent scratch (scripts, logs, data), plus `PROGRESS.md` (latest attempt) and `PROGRESS-<agentId>.md` (each attempt) |
| `checkpoints/<agent>/` | Copies of the raw agent transcripts (`<agentId>.jsonl`) |
| `checkpoints/STATUS.tsv` | Status of all agents at the last checkpoint |
| `tools/checkpoint.py` | Writes a checkpoint; run it by hand at any time |
| `tools/checkpoint_loop.sh` | Runs a checkpoint every 5 min until the design workflow finishes |

Workflow journals (the source of truth for results) are in
`~/.claude/projects/-Users-lucas-Documents-famora-QPR/2738d2bd-fe5d-4145-8fbd-47cb8c86561e/subagents/workflows/`:

- `wf_4144cd60-5c6`: assessment
- `wf_af3edcc5-3d9`: proof design

To resume after an interruption, start the Workflow tool again with the unchanged script and `resumeFromRunId`. Finished agents are served from the cache; interrupted agents rerun. Their work files stay in `work/<agent>/`, and `PROGRESS*.md` shows how far they got.

Note, 25 Sep 2026: the reboot at about 18:00 wiped the /tmp scratch of the first wave-2 attempts. What survives of those attempts is only the transcripts and their `PROGRESS-<id>.md` digests (tool calls and results).
