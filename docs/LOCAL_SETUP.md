# Local team workspaces

The prepared paths on the user's machine are:

| Role | Worktree | Branch |
|---|---|---|
| Master | `/Users/lucas/Documents/ChatGPT/maths/17squares` | `main` |
| Spawner A | `/Users/lucas/Documents/ChatGPT/maths/17squares-team-a` | `codex/team-a` |
| Spawner B | `/Users/lucas/Documents/ChatGPT/maths/17squares-team-b` | `codex/team-b` |

Open each spawner's task in its own worktree and supply its prompt file. Workers
share only their team's assigned directories. Git operations are serialized by
that spawner. Do not point both spawners at the original `maths` working folder.
The original live research folder is unchanged; later outputs there must be
imported in a dated checkpoint by master, not automatically synced over Git files.

The system `/usr/bin/git` currently triggers an unaccepted Xcode license. The
installed Command Line Tools Git works without that shim. On this Mac use:

```sh
export PATH="/Library/Developer/CommandLineTools/usr/bin:$PATH"
git status --short --branch
```

No license was accepted and no system configuration was changed. Other machines
with working Git can use their normal executable. The authenticated owner has
push access; a different GitHub identity needs its own private-repo access.

To create equivalent worktrees from a clean master checkout elsewhere:

```sh
git fetch origin
git worktree add ../17squares-team-a -b codex/team-a --track origin/codex/team-a
git worktree add ../17squares-team-b -b codex/team-b --track origin/codex/team-b
```

Run those creation commands only when the local branches and destination paths
do not already exist. Never force through an occupied worktree. Future round
branches use `codex/team-a-ROUND` / `codex/team-b-ROUND` rather than slash children
of existing `codex/team-a` / `codex/team-b` refs, which Git cannot store together.
