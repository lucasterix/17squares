"""a4-lemmas SAT-BRANCH-VALIDITY, interval check #1 (python-flint arb, naive interval evaluation).
For every E1 contact pair (i,j) among the chosen squares and every edge line (o,m) of i or j that is NOT
E1-tight, find a vertex k of the other square q with  sup_{box} [ n_{o,m}.(v_{q,k}-a_o) - 1/2 ] < 0,
where box = { |a_i - a_i^E1|_inf <= r, |theta_i - theta_i^E1| <= r } for both squares (per-square boxes
may be widened for non-core squares, see SLOTBOX).  Exit code 0 iff every non-tight line is excluded.
Usage: python sat_validity_arb.py r_num r_den [core|all]"""
import sys, json
import mpmath as mp
from flint import arb, ctx
ctx.prec = 200
mp.mp.dps = 80
sys.path.insert(0, '.')
from e1 import SQ
C = json.load(open('contacts.json'))
CORE = {0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16}
EK = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
def A(x): return arb(mp.nstr(x, 70))
E = [(A(x), A(y), A(t)) for (x, y, t) in SQ]
def boxed(i, r):
    x, y, t = E[i]
    return (x + arb(0, r), y + arb(0, r), t + arb(0, r))
def g_line(P, o, m, q, k):
    xo, yo, to = P[o]; xq, yq, tq = P[q]
    a = to + m*arb.pi()/2; nx, ny = a.cos(), a.sin()
    e1, e2 = EK[k]; c, s = tq.cos(), tq.sin()
    vx = xq + (e1*c - e2*s)/2; vy = yq + (e1*s + e2*c)/2
    return nx*(vx - xo) + ny*(vy - yo) - arb(1)/2
def run(r, which='core', verbose=True):
    P = {i: boxed(i, r) for i in range(17)}
    P0 = {i: E[i] for i in range(17)}
    nlines = 0; nexcl = 0; worst = None; fails = []
    for c in C['contacts']:
        i, j = c['pair']
        if which == 'core' and not ({i, j} <= CORE): continue
        tight = {(b['owner'], b['edge']) for b in c['branches']}
        for (o, q) in ((i, j), (j, i)):
            for m in range(4):
                if (o, m) in tight: continue
                nlines += 1
                # choose vertex with most negative value at E1
                vals0 = [g_line(P0, o, m, q, k) for k in range(4)]
                kbest = min(range(4), key=lambda k: float(vals0[k].mid()))
                ub = min(float((g_line(P, o, m, q, k)).upper()) for k in range(4))
                if ub < 0:
                    nexcl += 1
                    if worst is None or ub > worst[0]: worst = (ub, (i, j), (o, m), float(vals0[kbest].mid()))
                else:
                    fails.append(((i, j), (o, m), ub, float(vals0[kbest].mid())))
    if verbose:
        print("r=%s pairs=%s nontight lines=%d excluded=%d ; weakest excluded: ub=%.6f pair %s line %s (E1 value %.6f)" % (
            r, which, nlines, nexcl, *(worst if worst else (0, None, None, 0))))
        for f in fails[:10]: print("   NOT excluded:", f)
    return nlines, nexcl, fails
if __name__ == "__main__":
    from fractions import Fraction
    rn, rd = int(sys.argv[1]), int(sys.argv[2]); which = sys.argv[3] if len(sys.argv) > 3 else 'core'
    r = arb(rn)/rd
    n, e, fails = run(r, which)
    # NEGATIVE CONTROL: the checker must refuse to exclude E1-tight lines (their E1 value is 0)
    P = {i: boxed(i, r) for i in range(17)}
    neg_ok = 0; neg_tot = 0
    for c in C['contacts']:
        for b in c['branches']:
            o = b['owner']; q = c['pair'][1] if c['pair'][0] == o else c['pair'][0]
            neg_tot += 1
            ub = min(float(g_line(P, o, b['edge'], q, k).upper()) for k in range(4))
            if ub >= 0: neg_ok += 1
    print("negative control: tight lines NOT excluded %d/%d (must be all)" % (neg_ok, neg_tot))
    ok = (e == n) and (neg_ok == neg_tot)
    print("RESULT", "PASS" if ok else "FAIL", "exit", 0 if ok else 1)
    sys.exit(0 if ok else 1)
