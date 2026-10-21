"""c2d_prod.py -- exact certificate for the two-dimensional relaxation R2D(P; [a,b]^4) of a constant
hole pattern P (Theorem C2D of C13_RESIDUAL.md), built on the one-dimensional certificates.

Step 1 (rs_collect): the RS row branch-and-bound for the row profile of P, with the four squares
labelled by increasing height, yields finitely many leaf cells Y = (Y_1..Y_4) such that every
RS-feasible sorted height vector lies in some leaf; likewise leaves X for the column profile with
abscissae sorted increasingly.  (The collection is recomputed here, exactly, at resolution 2^-res.)
Step 2: every configuration of R2D(P) has sorted heights in some Y-leaf, sorted abscissae in some
X-leaf, a permutation pi (the square of height rank j has abscissa rank pi(j)) and signs sigma.
For each (Y, X, pi, sigma) the square j has centre in X_{pi(j)} x Y_j and a signed tilt in
sigma_j [a,b]; the tuple is REFUTED if an inner body (Lemma INNER) meets an occupied band box or
two inner bodies meet (positive area, exact clipping), searched square by square with pruning.
Step 3: unrefuted tuples are refined by exact bisection of the widest of the eight intervals; a
refined tuple is also refuted when its y-cells violate RS rows or its x-cells violate RS columns
(exact, rslp_cert lower bounds) or its y-order is vacuous.  Below the minimal width: FAIL.
usage: python3 c2d_prod.py 'holes-json' a:b res_exp [min_exp]
"""
from fractions import Fraction as Fr
import sys, json, time
from itertools import permutations, product
from c13r_kernel import V, s, d, h, gamma
from rslp_cert import RSInstance
from rs_collect import collect
from c2d_dfs import Solver

def main():
    holes = [tuple(x) for x in json.loads(sys.argv[1])]
    a, b = (Fr(x) for x in sys.argv[2].split(':'))
    res = int(sys.argv[3]); me = int(sys.argv[4]) if len(sys.argv) > 4 else 11
    t0 = time.time()
    S = Solver(holes, a, b, 3, me)
    rowm = tuple(sum(1 for (k, l) in holes if l == r) for r in range(4))
    colm = tuple(sum(1 for (k, l) in holes if k == c) for c in range(4))
    Yl, ny = collect(RSInstance(rowm, [(a, b)] * 4, 48), Fr(1, 2 ** res))
    Xl, nx = collect(RSInstance(colm, [(a, b)] * 4, 48), Fr(1, 2 ** res))
    # x-leaves are sorted increasingly by construction of the collection (vacuous order removed)
    print('leaves Y %d X %d (1D nodes %d %d) %.1fs' % (len(Yl), len(Xl), ny, nx, time.time() - t0), flush=True)
    single = {}
    def ok1(xc, yc, sg):
        key = (xc, yc, sg)
        if key not in single:
            single[key] = not S.hits_box(S.K(xc, yc, sg))
        return single[key]
    unref = []
    checked = 0
    perms = list(permutations(range(4)))
    for Y in Yl:
        for X in Xl:
            # DFS over squares j = 0..3 choosing x-rank and sign
            def dfs(j, used, placed):
                nonlocal checked
                if j == 4:
                    unref.append(tuple(placed)); return
                for r in range(4):
                    if used >> r & 1: continue
                    for sg in (1, -1):
                        cand = (X[r], Y[j], sg)
                        checked += 1
                        if not ok1(*cand): continue
                        if any(S.pair_overlap(p, cand) for p in placed): continue
                        placed.append(cand); dfs(j + 1, used | (1 << r), placed); placed.pop()
            dfs(0, 0, [])
    print('stage2: checked %d, unrefuted tuples %d, %.1fs' % (checked, len(unref), time.time() - t0), flush=True)
    fails = 0
    for i, T in enumerate(unref):
        ok, bad = S.refine(T)
        if not ok:
            print('C2D_PROD FAIL: unrefuted at min width', [(tuple(map(float, x)), tuple(map(float, y)), g) for x, y, g in bad])
            return
        if i % 200 == 199:
            print('  refined %d/%d refine-nodes %d %.1fs' % (i + 1, len(unref), S.stats['refine'], time.time() - t0), flush=True)
    print('C2D_PROD', sys.argv[1], sys.argv[2], 'res 2^-%d' % res, 'PASS', 'Yleaves', len(Yl), 'Xleaves', len(Xl),
          'stage2 checks', checked, 'refined tuples', len(unref), 'refine nodes', S.stats['refine'],
          'secs %.1f' % (time.time() - t0))

if __name__ == '__main__':
    main()
