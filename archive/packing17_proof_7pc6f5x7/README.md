# Packing seventeen squares: clean-room proof workspace

Start the agent-spawner model with **SPAWNER_PROMPT.md**. That file is its
operating prompt, not a request for another plan. The planner has not launched
any agents and has not claimed a solution.

The only supplied mathematical source is `PROBLEM.tex`, transcribed from the
user-named statement. All other initial files were written for this handoff.
Do not search the web, connectors, previous conversations, project contexts,
or pre-existing local mathematical files.

## Files and ownership

| Path | Purpose | Writer |
| --- | --- | --- |
| `SPAWNER_PROMPT.md` | Instructions for the model that actually launches workers | Spawner, if revision is needed |
| `PROBLEM.tex` | Exact supplied problem statement | Read-only |
| `control/registry.json` | Mathematical approach families and their real gaps | Spawner only |
| `control/state.json` | Current assignments, candidates, and completion status | Spawner only |
| `control/events.jsonl` | Append-only decisions and evidence | Spawner only |
| `control/PROTOCOL.md` | Scheduling, independence, blocking, and synthesis rules | Read-only reference |
| `control/JOB_TEMPLATE.md` | Template for each concrete worker assignment | Read-only reference |
| `control/REPORT_TEMPLATE.md` | Required structure of worker responses | Read-only reference |
| `control/COMPLETION.md` | Proof, formalization, and delivery gates | Spawner maintains evidence |
| `jobs/Jxxxx.md` | One bounded assignment, including its permitted shared context | Spawner |
| `responses/Jxxxx/` | Worker proofs, computations, counterexamples, and report | Assigned worker only |
| `notes/SEED_DERIVATIONS.md` | Elementary bounds, compactness, and an exact geometric encoding | Spawner may share selectively |
| `candidates/Cxxxx/` | Immutable revisions of proposed constructions or proofs | Assigned authors |
| `audits/Axxxx/` | Independent adversarial reviews and exact objections | Assigned auditors |
| `certificates/` | Machine-readable witnesses and checked certificates | Assigned certificate workers |
| `tools/verify_rational_packing.py` | Exact rational witness verifier; no floating-point decisions | Spawner/tool worker |
| `tools/selftest.py` | Small regression tests of that verifier | Spawner/tool worker |
| `lean/FORMALIZATION.md` | Required geometric Lean interface and trust conditions | Formalization worker |
| `final/` | Accepted full-English LaTeX proof and verified Lean artifacts | Spawner, after all gates pass |

There is intentionally no `final/solution.tex` yet. Its absence must not be
mistaken for an accidental omission: an unaudited proof placeholder would be
misleading.

The rational verifier can be run with:

```sh
python3 tools/selftest.py
python3 tools/verify_rational_packing.py certificates/grid17.json
```

The grid is only an elementary seed witness at side length 5. It is not a
candidate optimum. The verifier does not support irrational coordinates;
exact algebraic extensions require their own rigorous arithmetic and audits.

The requested final LaTeX destination is `final/solution.tex` in this workspace.
The user's text left its output-directory phrase unfinished; this is a local,
reversible default and does not require stopping to ask for a directory.
