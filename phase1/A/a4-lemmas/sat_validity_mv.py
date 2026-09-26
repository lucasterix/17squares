"""a4-lemmas SAT-BRANCH-VALIDITY, interval check #2 (python-flint arb, MEAN-VALUE form).
g(z) in g(z0) + sum_c  dg/dz_c(BOX) * [-r_c, r_c]   (exact enclosure by the mean value theorem).
g = n(th_o+m pi/2).(a_q + R(th_q) w_k - a_o) - 1/2 ;
dg/da_q = n, dg/da_o = -n, dg/dth_q = n.J R(th_q) w_k, dg/dth_o = Jn.(v - a_o).
Per-square box radii: r for core squares; optional wider boxes for slot squares via SLOTBOX json.
Exit 0 iff every non-tight line of every selected contact pair is excluded AND every tight line is NOT
excluded (negative control).  Usage: python sat_validity_mv.py r_num r_den [core|all] [slotbox.json]"""
import sys, json
import mpmath as mp
from flint import arb, ctx
ctx.prec = 200; mp.mp.dps = 80
from e1 import SQ
C = json.load(open('contacts.json'))
CORE = {0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16}
EK = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
def A(x): return arb(mp.nstr(x, 70))
import e1_arb
E0 = [[x, y, t] for (x, y, t) in e1_arb.SQ]   # rigorous arb enclosures (e1_arb.py)
def g_and_grad(P, o, m, q, k):
    xo, yo, to = P[o]; xq, yq, tq = P[q]
    a = to + m*arb.pi()/2; nx, ny = a.cos(), a.sin()
    e1, e2 = EK[k]; c, s = tq.cos(), tq.sin()
    rx, ry = (e1*c - e2*s)/2, (e1*s + e2*c)/2          # R(th_q) w_k
    vx, vy = xq + rx, yq + ry
    g = nx*(vx - xo) + ny*(vy - yo) - arb(1)/2
    # J(x,y) = (-y, x)
    dthq = nx*(-ry) + ny*(rx)                            # n . J r
    dtho = (-ny)*(vx - xo) + (nx)*(vy - yo)              # Jn . (v - a_o)
    return g, dict(xq=nx, yq=ny, xo=-nx, yo=-ny, tq=dthq, to=dtho)
def enclose(center, box, rad, o, m, q, k):
    g0, _ = g_and_grad(center, o, m, q, k)
    _, G = g_and_grad(box, o, m, q, k)
    tot = g0
    for key, sq in (('xq', q), ('yq', q), ('tq', q), ('xo', o), ('yo', o), ('to', o)):
        comp = {'x': 0, 'y': 1, 't': 2}[key[0]]
        tot = tot + G[key] * arb(0, 1) * rad[sq][comp]
    return tot
def build(r, slotbox=None):
    rad = {i: [r, r, r] for i in range(17)}
    center = {i: list(E0[i]) for i in range(17)}
    if slotbox:
        for i, b in slotbox.items():   # b = {"x":[lo,hi],"y":[lo,hi],"t":[lo,hi]} absolute
            i = int(i)
            for comp, key in enumerate("xyt"):
                lo, hi = arb(str(b[key][0])), arb(str(b[key][1]))
                center[i][comp] = (lo + hi)/2; rad[i][comp] = (hi - lo)/2
    box = {i: [center[i][c] + arb(0, 1)*rad[i][c] for c in range(3)] for i in range(17)}
    return center, box, rad
def run(r, which='core', slotbox=None, verbose=True):
    center, box, rad = build(r, slotbox)
    nl = ne = 0; worst = None; fails = []; negfail = []; ntight = 0
    for c in C['contacts']:
        i, j = c['pair']
        if which == 'core' and not ({i, j} <= CORE): continue
        if which.startswith('pairs:'):
            allowed = [tuple(map(int, p.split('-'))) for p in which[6:].split(',')]
            if (i, j) not in allowed: continue
        tight = {(b['owner'], b['edge']) for b in c['branches']}
        for (o, q) in ((i, j), (j, i)):
            for m in range(4):
                ubs = [float(enclose(center, box, rad, o, m, q, k).upper()) for k in range(4)]
                ub = min(ubs)
                if (o, m) in tight:
                    ntight += 1
                    if ub < 0: negfail.append(((i, j), (o, m), ub))
                    continue
                nl += 1
                if ub < 0:
                    ne += 1
                    if worst is None or ub > worst[0]: worst = (ub, (i, j), (o, m))
                else: fails.append(((i, j), (o, m), ub))
    if verbose:
        print("r=%s set=%s nontight=%d excluded=%d weakest=%s ; tight lines %d, wrongly excluded %d" % (
            mp.nstr(float(r.mid()) if hasattr(r, 'mid') else r, 8), which, nl, ne, worst, ntight, len(negfail)))
        for f in fails[:10]: print("   NOT excluded:", f)
    return nl, ne, fails, negfail
if __name__ == "__main__":
    rn, rd = int(sys.argv[1]), int(sys.argv[2]); which = sys.argv[3] if len(sys.argv) > 3 else 'core'
    sb = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else None
    r = arb(rn)/rd
    nl, ne, fails, negfail = run(r, which, sb)
    ok = (nl == ne) and not negfail
    print("RESULT", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
