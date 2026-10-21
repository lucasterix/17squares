#!/usr/bin/env python3
"""closure-v2-check: every (path, commit) citation of v2's audit record exists at the cited commit and was
first added exactly there. Read-only git (ls-tree, log). Run from the worktree root."""
import subprocess
G = '/Library/Developer/CommandLineTools/usr/bin/git'
R = 'teams/team-a/runs/20260923-01/'
CITES = [('audit-shared-deps', '7bac6d4'), ('xaudit-closure-writeup', '7bac6d4'), ('resolve/xaudit-joint-lp-decide-f0', '7bac6d4'),
         ('mp-audit-analytic', '8a8f82d'), ('resolve/xaudit-closure-writeup-fw5f0', '061367e'), ('closeout/pin-route2', '061367e'),
         ('closeout/pin-route3', '061367e'), ('adversary-struct', '8a8f82d'), ('resolve/adversary-struct-f0', '8a8f82d'),
         ('verify-x5-repair', 'f505750'), ('chain-audit-tkpg-ta1', 'f505750'), ('sc1-audit', 'f505750'),
         ('xaudit-joint-x-decide', 'c6f8e6f'), ('xaudit-joint-lp-decide', 'c6f8e6f'), ('xaudit-core-plus-x', 'c6f8e6f'),
         ('fifteen-core-sanity', '7bac6d4')]
def run(*a): return subprocess.run([G, *a], capture_output=True, text=True).stdout
ok = True
for p, c in CITES:
    n = len(run('ls-tree', '-r', '--name-only', c, R + p + '/').split())
    # the directory may be created earlier by a BRIEF; the cited commit is where the worker's RESULT first appears
    first = run('log', '--diff-filter=A', '--format=%h', '--', R + p + '/RESULT.md', R + p + '/RESULT.json').split()
    first = first[-1] if first else None
    good = n > 0 and first is not None and c.startswith(first[:7])
    ok &= good
    print(f'{p:40s} @{c}: files {n:4d}, first added {first}  {"OK" if good else "CHECK"}')
print('COMMIT CITES OK' if ok else 'COMMIT CITES: SEE CHECK LINES')
