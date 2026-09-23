# Team B run 20260924-01 — wave 6 (queue revision 6, task B-20260924-006)

Receipt: `../20260924-intake-v6/INTAKE.json`. Wave 5 (`../20260923-02/PLAN.md`)
continues in parallel and is not interrupted.

Pipeline (one resumable workflow): `er6-audit` (non-author audit of the master's
ER6; prompt `prompts/er6-audit.md`) -> `rti` continued as `rti-flow` (bipartite
strip/cell flow coupling on the exact (B2) survivors of RTI levels H1-H4 and
family A; `prompts/rti-flow.md`) -> `rti-flow-adv` (non-author adversary;
`prompts/rti-flow-adv.md`). Stop rule: an exact survivor ends this tier unless a
new mechanism is identified.

CPU: er6-audit <= 2, rti-flow <= 2, rti-flow-adv <= 2 processes (sequential).

Launched as workflow run `wf_fbc796da-70a` (resume with `resumeFromRunId`).
