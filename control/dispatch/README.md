# Next-run dispatch: the durable master-to-team inbox

The authoritative queues are `team-a.json` and `team-b.json` in this directory
on the latest `origin/main`. Master maintains them. Team output and receipts
stay on the corresponding team branch. `MASTER_HANDOFF.md` gives context; it is
not a substitute for an actionable queue entry.

## Mandatory run-start and planning-wave gate

Before planning or spawning new workers, each spawner must:

1. Fetch `origin/main` without switching, resetting or merging an active checkout.
2. Read its queue, the latest spawner prompt and protocol at that fetched commit.
3. Compare task IDs/revisions with its previous run receipts and actual reports.
4. Record receipt in `teams/<team>/runs/<run>/INTAKE.json` and state whether each
   task is newly assigned, already running, already delivered, blocked or deferred
   with a concrete reason. Map continued work to the existing worker directory.
5. Commit the intake and plan on its own branch. Master verifies delivery from
   this receipt rather than assuming that a push was read.

With the new helper available locally:

```sh
python3 scripts/next_run.py --team team-a --run YOUR_NEW_RUN
# Team B uses --team team-b.
```

The helper fetches and reads the remote queue, displays every open task, and
records **received**, not started/completed. It does not launch workers, merge,
change branches or interrupt ongoing work. Complete the plan decisions yourself.
`--local` without `--run` is an offline preview and cannot acknowledge delivery.

## Bootstrapping an older checkout

The already running teams may not have the helper yet. At their next planning
boundary they can use their existing Git executable:

```sh
git fetch origin
git show origin/main:control/dispatch/team-a.json
git show origin/main:prompts/SPAWNER_TEAM_A.md
git show origin/main:control/PROTOCOL.md
```

Team B substitutes `team-b` and `SPAWNER_TEAM_B.md`. Record the fetched main SHA
with `git rev-parse origin/main`. A manual receipt with the same fields is valid.
Read-only `git show` works without merging master changes while workers write.
Merge updates only at a clean, safe boundary, as required by the protocol.

For a new planning wave inside an existing long run, fetch/read again. If the
queue changed, create a fresh intake receipt, for example with
`--run 20260923-intake-v3`. This is an intake-only directory: its plan points to
the ongoing workers in their original paths. Do not overwrite old receipts,
rename worker directories or wait for the whole long run to end. With an
unchanged queue, record the checked main SHA in the wave plan and retain the
existing receipt. A fresh receipt does not require a fresh assignment when the
work is already running or delivered; record that continuation explicitly.

## Task lifetime and delivery semantics

Every item has a stable ID, revision, priority, trigger, immutable input commit,
input paths, concrete action and expected deliverables. Smaller priority numbers
come first. Priorities order intake; they do not require fixed worker counts or
interrupt useful existing work. No fixed allocation by strategy is prescribed.

Master leaves an item queued until its result is reviewed, or explicitly marks
it superseded/cancelled/closed. Receipts prevent repeated assignments: a queued
task already running continues; a delivered task points to its evidence and
awaits review instead of being recomputed. A revision change must be read and
reconciled with the old assignment. Do not acknowledge a new revision by reusing
an older receipt.

For every substantive new master result or changed research direction, update
the relevant queue in the **same publishing checkpoint**, not just a chat reply.
Reference the actual producer commit and audit scope. Do not declare results
accepted merely to unblock a task. Master tracks missing receipts explicitly.

Input paths refer to `input_commit`, which may belong to a team's branch and
may not exist in the main checkout. Fetch that team branch when needed and read
`git show <input_commit>:<path>`. Do not silently substitute a newer mutable file.
Queue validation checks reference syntax, not mathematical content or receipt.

This is a Git-based next-run contract. It does not wake an idle process or
guarantee that a spawner ignoring its startup instructions reads a new push.
Running work continues; the next planning wave must pass this gate. No receipt means
delivery is unconfirmed.
