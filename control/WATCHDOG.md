# User-authorized team-push watchdog

Configured on 24 September 2026 as a local heartbeat in the existing master
thread. Automation ID: `17squares-team-push-watchdog`. Interval: five minutes.
This is polling, not an instantaneous GitHub webhook. Execution requires the
local Codex automation environment to be available; the repository itself
does not operate an independent always-on server.

The native automation prompt is authoritative for scheduling. It asks master
to compare team remote refs, read new deliveries through immutable commits,
classify substantive results under `RESULT_REVIEW.md`, perform a bounded
review and persist unresolved follow-up work. Read-only status comparisons
need no commit. Planning receipts are not mathematical results.

Local state lives at the path returned by:

```
git rev-parse --git-path master-watchdog-17squares.json
```

That untracked state stores separate last-triaged commits and pending reviews.
Advance a cursor only after saving the assessment and pending work. A failed
fetch or incomplete inspection must not skip new evidence. Backups named
`-wip` are not releases. Deduplicate identical evidence on later round branches.

For substantive decisions, publish the review and actionable queue revisions
with immutable inputs, according to the ordinary master protocol. No automatic
PR merges, team worktree edits, force pushes, extra spawners or repeated full
replays of unchanged accepted evidence. Waiting for an already assigned audit
does not justify another worker or repeated review of unchanged bytes.

The first review is `research/master/watchdog-review-20260924-01/REPORT.md`.
Pause/update the existing automation through the app when the user requests
it; do not create a duplicate watcher. This file records configuration and
workflow, not a guarantee of uninterrupted background availability.
