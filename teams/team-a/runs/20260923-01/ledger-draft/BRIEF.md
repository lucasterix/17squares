# Brief — ledger-draft (close-out bookkeeping draft for the spawner)

Compile, from every `RESULT.md`, `RESULT.json`, `RESOLUTION.md` and `claim.json`
under `teams/team-a/runs/20260923-01/` at `7bac6d4` (and the uncommitted
`c14-struct-decide/` if present, marked in progress):
1. `OBJECTION_LEDGER_DRAFT.md`: one row per FAILED / REPAIRABLE / GAP finding
   of any auditor or adversary in this run. Columns: # | object | raised by
   (directory) | objection (one line) | resolution type (proof-step-valid /
   repair / counterexample / unresolved / pending) | resolution location
   (resolve/... directory or file) | status. Every finding must link to its
   actual resolution file; if none exists, mark it `pending` or `unresolved`.
   Never infer a resolution from a vote or from a summary alone: open the
   resolution file.
2. `CLAIMS_TABLE_DRAFT.md`: every claim id produced or audited in this run,
   with statement (one line), status label, producer directory, adversary
   directory and verdict, dependencies (and which of them are not
   master-accepted), and replay command.
3. `FAMILIES_DRAFT.md`: the family registry rows (A-RP, A-RP-O1, A-MP, A-CORE,
   A-JOINT, A-JX, A-STRUCT, A-14, A-13, A-SANITY, the cross-audits and the
   fresh chain audits), in the format of `FAMILIES.md`.
This is bookkeeping only; add no mathematical judgement. Keep the files in this
directory; the spawner reviews them before copying anything.
