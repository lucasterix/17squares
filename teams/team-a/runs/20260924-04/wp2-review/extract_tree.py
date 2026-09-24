#!/usr/bin/env python3
"""extract_tree.py DEST -- rebuild, with read-only `git show`, a minimal replica of the
repository tree at Team B commit 12d1f95 needed to run Team B's WP-2 repair and tests, plus
the master's WP-2 objection directory.  Nothing is checked out; nothing in the worktree is
written.  Prints the number of files and a sha256 over (path, blob sha256) pairs.

Run from the worktree root:
  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-04/wp2-review/extract_tree.py <DEST>
"""
import hashlib
import os
import subprocess
import sys

GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
COMMIT = '12d1f9586f0992017f9b041754e110b9e385676e'
DIRS = ['teams/team-b/runs/20260923-01/wp147-adv/',
        'teams/team-b/runs/20260923-02/wp2-repair/',
        'research/master/wp-master-audit-20260923/']
FILES = ['research/master/wp-review-20260923/inputs/WP_L1176_256.txt',
         'teams/team-b/runs/20260922-01/wpoint/certs/WP_L1176_256.txt',
         'archive/legacy_workspace/certificates/lower_bound_4.5625.txt']


def git(*args):
    return subprocess.run([GIT, *args], check=True, capture_output=True).stdout


def main():
    if not __debug__:
        raise RuntimeError('do not run with -O')
    dest = sys.argv[1]
    paths = []
    for d in DIRS:
        paths += git('ls-tree', '-r', '--name-only', COMMIT, d).decode().split('\n')
    paths += FILES
    paths = sorted(p for p in set(paths) if p)
    h = hashlib.sha256()
    for p in paths:
        b = git('show', f'{COMMIT}:{p}')
        fp = os.path.join(dest, p)
        os.makedirs(os.path.dirname(fp), exist_ok=True)
        with open(fp, 'wb') as f:
            f.write(b)
        h.update(p.encode() + b'\0' + hashlib.sha256(b).hexdigest().encode() + b'\n')
    print(f'extracted {len(paths)} files from {COMMIT[:7]}; tree digest {h.hexdigest()}')


if __name__ == '__main__':
    main()
