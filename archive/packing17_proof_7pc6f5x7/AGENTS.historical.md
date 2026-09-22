# Workspace instructions for the spawner and proof workers

This directory is the clean-room workspace for the exact packing problem in
`PROBLEM.tex`. The mathematical task is not yet solved. Read
`SPAWNER_PROMPT.md` if you are the spawner; if you are a worker, follow your
specific file in `jobs/` and `control/REPORT_TEMPLATE.md`.

Do not search the public web, connected sources, previous conversations,
other project contexts, or pre-existing local mathematical files. The user
supplied only the statement. Use your own reasoning, computation, and the
new artifacts shared with you in this workspace. Do not inspect parent
directories for ideas or prior work.

The spawner alone owns the registry and shared run state. Workers write
concrete mathematical reports and supporting files in their assigned
`responses/Jxxxx/` directories. Do not overwrite another worker's work.
Numerical findings are provisional; exact constructions and universal
exclusion arguments require proofs and independent adversarial checks.

The planner has deliberately not launched any agents. The executing spawner
must launch and dynamically manage them, using the family registry and
blocking/reopening protocol. No fixed allocation by strategy is prescribed.

Do not create or mark `final/solution.tex` as accepted until the entire
problem, including its universal lower bound, candidate comparison, and
formal verification objective, satisfies `control/COMPLETION.md`.
