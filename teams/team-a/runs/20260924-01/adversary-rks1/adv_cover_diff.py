"""adv_cover_diff.py -- adversary-rks1: differential test of the OBJECT's exact_cover (c14_rankcut_s1red.py,
loaded read-only) against my own elementary-cell cover test, on random closed boxes in dimensions 2 and 3
with breakpoints on a small rational grid (including degenerate cover boxes, touching boxes, the rank-cut
constants MMIN, r, M).  My test: all breakpoints of domain and cover boxes define open elementary cells;
the (closed) domain is covered iff every open elementary cell inside it has its midpoint in some closed
cover box (aligned boxes; a finite union of closed sets is closed).
Prints 'ADV COVER DIFF PASS' with the number of cases and how many were covered.
"""
import importlib.util
import itertools
import os
import random
import sys
from fractions import Fraction as F

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
spec = importlib.util.spec_from_file_location("rks1_obj_cover", os.path.join(ROOT, "teams/team-a/runs/20260924-01/c14-rev5-lemmas/c14_rankcut_s1red.py"))
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)


def mine(dom, covs, n):
    for d in dom:
        bps = []
        for i in range(n):
            pts = {d[i][0], d[i][1]} | {c[i][j] for c in covs for j in (0, 1) if d[i][0] < c[i][j] < d[i][1]}
            bps.append(sorted(pts))
        for cell in itertools.product(*[list(zip(b, b[1:])) for b in bps]):
            mid = [(a + b) / 2 for a, b in cell]
            if not any(all(c[i][0] <= mid[i] <= c[i][1] for i in range(n)) for c in covs):
                return False
    return True


def main():
    rng = random.Random(4242)
    grid = sorted([F(0), F(1, 7), F(1, 4), M.R, F(1, 3), F(1, 2), F(2, 3), F(1)])
    cases, cov = 0, 0
    for n in (2, 3):
        for _ in range(1500 if n == 2 else 600):
            def box(nondeg):
                b = []
                for _i in range(n):
                    a, c = sorted((rng.choice(grid), rng.choice(grid)))
                    if nondeg and a == c:
                        k = grid.index(a)
                        a, c = (grid[k - 1], a) if k > 0 else (a, grid[k + 1])
                    b.append((a, c))
                return tuple(b)
            dom = [box(True)]
            covs = [box(False) for _ in range(rng.randint(1, 7))]
            if rng.random() < 0.3:          # add pieces that tile the domain exactly (to get covered cases)
                d = dom[0]
                i = rng.randrange(n)
                midp = rng.choice(grid)
                if d[i][0] < midp < d[i][1]:
                    covs.append(tuple((d[j][0], midp) if j == i else d[j] for j in range(n)))
                    covs.append(tuple((midp, d[j][1]) if j == i else d[j] for j in range(n)))
                else:
                    covs.append(d)
            a = M.exact_cover(dom, covs)
            b = mine(dom, covs, n)
            if a != b:
                raise SystemExit("ADV COVER DIFF FAIL: object %s, mine %s on %s / %s" % (a, b, dom, covs))
            cases += 1
            cov += a
    print("cases", cases, "covered", cov, "not covered", cases - cov)
    print("ADV COVER DIFF PASS")


if __name__ == "__main__":
    main()
