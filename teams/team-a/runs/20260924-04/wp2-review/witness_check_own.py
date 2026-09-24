#!/usr/bin/env python3
"""witness_check_own.py -- Team A's own exact check of the four fresh-negative-control witnesses
(N1-N4) produced by the wp2-review rerun of Team B's test_fresh_controls_v2.py (--procs 2),
saved in fresh_controls_witnesses_rerun.json.  Written by the non-author; imports no Team B code.

Convention (problem statement): Q(c, theta) = c + R_theta [-1/2,1/2]^2, closed; theta = 2 atan(t),
so cos = (1-t^2)/(1+t^2), sin = 2t/(1+t^2), exactly rational.  A certificate "K Lint W0 n" with
points (X, Y, w) means L' = Lint/2^K, p = (X, Y)/2^K.  For each witness we check exactly:
 (a) containment: the four corners c + R_theta(+-1/2, +-1/2) lie in [0, L']^2;
 (b) weight: sum of w over points p with |<p-c, u>| <= 1/2 and |<p-c, v>| <= 1/2
     (u = (cos, sin), v = (-sin, cos); closed square, boundary points counted) is < W0.
Then the square is a closed unit square contained in [0,L']^2 with weight < W0, so the claim (C)
of the checker is false for that certificate and a fresh run must not verify it.
Run from the worktree root:
  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-04/wp2-review/witness_check_own.py
"""
import json
import os
import subprocess
import sys
from fractions import Fraction as Fr

GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
REV = '12d1f9586f0992017f9b041754e110b9e385676e'
CDIR = 'teams/team-b/runs/20260923-01/wp147-adv/controls/'
HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    if not __debug__:
        raise RuntimeError('do not run with -O')
    wit = json.load(open(os.path.join(HERE, 'fresh_controls_witnesses_rerun.json')))
    allok = True
    for name, w in wit.items():
        raw = subprocess.run([GIT, 'show', f'{REV}:{CDIR}{name}.txt'], capture_output=True, check=True).stdout
        lines = raw.decode('ascii').split('\n')
        K, Lint, W0, n = map(int, lines[0].split())
        pts = [tuple(map(int, lines[1 + i].split())) for i in range(n)]
        L = Fr(Lint, 1 << K)
        cx, cy = (Fr(s) for s in w['centre'])
        t = Fr(w['t'])
        c, s = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
        corners = [(cx + (a * c - b * s) / 2, cy + (a * s + b * c) / 2) for a in (-1, 1) for b in (-1, 1)]
        contained = all(0 <= x <= L and 0 <= y <= L for x, y in corners)
        weight = 0
        for X, Y, wt in pts:
            dx, dy = Fr(X, 1 << K) - cx, Fr(Y, 1 << K) - cy
            if abs(dx * c + dy * s) <= Fr(1, 2) and abs(-dx * s + dy * c) <= Fr(1, 2):
                weight += wt
        ok = contained and weight < W0 and str(weight) == str(w["claimed_weight"]) and str(W0) == str(w["W0"])
        allok = allok and ok
        print(f'{name}: contained {contained}, weight {weight} < W0 {W0}: {weight < W0}, '
              f'equals rerun claim: {str(weight) == str(w["claimed_weight"])} -> {"OK" if ok else "FAIL"}')
    print('OWN WITNESS CHECK:', 'ALL FOUR EXACT WITNESSES VALID' if allok else 'FAILED')
    return 0 if allok else 1


if __name__ == '__main__':
    sys.exit(main())
