# Phase 1 (from 25/26 Sep 2026): insight first, LOCAL-E1 in parallel

The mandate is the user's plan "Umgewichtung des 17-Quadrate-Plans". It has three strands:

- `A/`: LOCAL-E1, exact. This is the critical path.
- `B/`: chain forcing and the pocket theorem. This is the main strand for the structural insight.
- `C/`: E1-blind search in the background. It is the kill-switch for G.

Other paths:

| Path | Contents |
|---|---|
| `shared/` | Shared data: exact E1, catalogue excerpts |
| `venv/` | Python 3.14 with numpy, scipy, mpmath, sympy, python-flint, highspy, gmpy2, numba |
| `results/` | Results of the finished workflow agents (`.json` / `.md`), written by the checkpoint |
| `progress/<label>/` | Progress digests of running or aborted agents |
| `checkpoints/` | Raw transcripts and `STATUS.tsv` |
| `RUNS.txt` | Workflow run ids that the checkpoint loop watches |
| `tools/checkpoint_loop.sh` | Checkpoint every 5 min; stops when `checkpoints/STOP` exists |

Status labels:

- BEWIESEN (proved);
- VERIFIZIERT-EXAKT (exactly verified; independent checker, integer leaf counts, exit codes, negative controls);
- FLOAT (numerical evidence);
- VERMUTUNG (conjecture);
- WIDERLEGT (refuted).
