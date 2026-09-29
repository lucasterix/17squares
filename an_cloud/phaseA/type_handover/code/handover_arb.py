"""handover_arb.py -- INDEPENDENT checker of the node-in-type handover test (python-flint arb, 200 bits, ball arithmetic).

Written separately from handover.py/xr.py: angles are carried as radian balls theta = sign*2*atan(t) (arb atan of the
exact chain end points), representatives phi = theta + m*pi/2 by a fixed role rule (frame: m=0; tilted: m=1 iff
theta<0), windows/domains compared in radians against arb(deg)*pi/180, cells evaluated with arb cos/sin of the whole
angle balls, rho from the ball of phi_A - phi_B, positions as balls of the exact rational box ends; the S1.6 W*
coverage is re-done by recursive bisection (instead of the primary's sweep).  Only the type tables (types_def.py,
transcribed data) are shared with the primary.  A condition counts as satisfied only if arb certifies it."""
import sys, os, json
from fractions import Fraction as Fr
from flint import arb, fmpq, ctx
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ctx.prec = 200
PI = arb.pi()
TSIDE = Fr(4675530093604551, 10 ** 15)
THI = Fr(20711, 50000)


def Q(q):
    q = Fr(q)
    return arb(fmpq(q.numerator, q.denominator))


def hull(a, b):
    return arb.union(a, b)


def deg(q):
    return Q(q) * PI / 180


def piece_balls(c, g):
    k0, k1 = c['k0'], c['k1']
    ta = Fr(k0, 6000); tb = min(Fr(k1, 6000), THI)
    A = 2 * Q(ta).atan(); B = 2 * Q(tb).atan()
    refl = (g[0] + g[1] + g[2]) % 2 == 1
    sg = set(-s for s in c['signs']) if refl else set(c['signs'])
    if sg == {1, -1} and ta == 0:
        return [hull(-B, B)]
    out = []
    for s in sorted(sg):
        out.append(hull(A, B) if s > 0 else hull(-B, -A))
    return out


def box_balls(box, g):
    x0, x1, y0, y1 = (Fr(v) for v in box)
    s, fx, fy = g
    if s:
        x0, x1, y0, y1 = y0, y1, x0, x1
    if fx:
        x0, x1 = TSIDE - x1, TSIDE - x0
    if fy:
        y0, y1 = TSIDE - y1, TSIDE - y0
    return hull(Q(x0), Q(x1)), hull(Q(y0), Q(y1)), (x0, x1, y0, y1)


def rep(theta, role):
    if role == 'frm':
        return theta
    if theta < 0:                  # certainly negative
        return theta + PI / 2
    if theta > 0:
        return theta
    return None                    # tilted square with a ball containing 0: no representative


def axis(phi, k, s=1):
    c, sn = phi.cos(), phi.sin()
    v = (c, sn) if k == 0 else (-sn, c)
    return (s * v[0], s * v[1])


def covered_bisect(R, cells, depth=0):
    """R=((x0,x1),(y0,y1)) rational; cells: list of ((a0,a1),(b0,b1)); recursive splitting of R at a cell boundary
    inside R (else at the midpoint of the longer side); R is covered iff every final piece lies in one closed cell."""
    (x0, x1), (y0, y1) = R
    rel = [(a, b) for (a, b) in cells if a[0] <= x1 and a[1] >= x0 and b[0] <= y1 and b[1] >= y0]
    for (a, b) in rel:
        if a[0] <= x0 and x1 <= a[1] and b[0] <= y0 and y1 <= b[1]:
            return True
    if depth > 60 or not rel:
        return False
    xs = [v for (a, b) in rel for v in a if x0 < v < x1]
    ys = [v for (a, b) in rel for v in b if y0 < v < y1]
    if xs:
        m = xs[0]
        return covered_bisect(((x0, m), (y0, y1)), rel, depth + 1) and covered_bisect(((m, x1), (y0, y1)), rel, depth + 1)
    if ys:
        m = ys[0]
        return covered_bisect(((x0, x1), (y0, m)), rel, depth + 1) and covered_bisect(((x0, x1), (m, y1)), rel, depth + 1)
    return False            # no boundary inside and no single cell contains R: some point of R is uncovered


def rat_deg_bounds(ball):
    """outward rational degree bounds of a radian ball"""
    d = ball * 180 / PI
    lo = d.lower(); hi = d.upper()
    return Fr(str(lo.mid().str(40, radius=False))) - Fr(1, 10 ** 30), Fr(str(hi.mid().str(40, radius=False))) + Fr(1, 10 ** 30)


def check(types, cert, classes, s_hi=Fr(1), s_lo=None):
    """returns (ok, fails list). s in [s_lo, s_hi]; by convexity of the cells only s_hi matters (s_lo kept for NC)."""
    typ = types[cert['type']]
    dom = typ['domains'][cert['domain']]
    g = tuple(cert['g'])
    fails = []
    cnt = {}
    for q in typ['squares']:
        k = cert['labels'][q]
        cnt[k] = cnt.get(k, 0) + 1
    for k, v in cnt.items():
        if v > classes[k]['n']:
            return False, [('mult', k)]
    P = {}; Z = {}
    for q in typ['squares']:
        c = classes[cert['labels'][q]]
        ps = []
        for th in piece_balls(c, g):
            ph = rep(th, 'frm' if typ['role'][q] == 'frm' else 'tilt')
            if ph is None:
                return False, [('rep', q)]
            ps.append(ph)
        P[q] = ps
        Z[q] = box_balls(c['box'], g)
    S = Q(s_hi) if s_lo is None else hull(Q(s_lo), Q(s_hi))
    return _evaluate(typ, dom, P, Z, S)


def check_labels(types, tname, dname, lab, s_hi=Fr(1)):
    """lab: label -> dict(box=[[x0,x1],[y0,y1]], pieces=[[tau_lo, tau_hi]]) (strings); tau = tan(phi/2) of the representative."""
    typ = types[tname]; dom = typ['domains'][dname]
    P = {}; Z = {}
    for q in typ['squares']:
        d = lab[str(q)]
        P[q] = [hull(2 * Q(Fr(a)).atan(), 2 * Q(Fr(b)).atan()) for a, b in d['pieces']]
        (x0, x1), (y0, y1) = [[Fr(v) for v in iv] for iv in d['box']]
        Z[q] = (hull(Q(x0), Q(x1)), hull(Q(y0), Q(y1)), (x0, x1, y0, y1))
    return _evaluate(typ, dom, P, Z, Q(s_hi))


def _evaluate(typ, dom, P, Z, S):
    fails = []
    # T1
    def ok_cond(cond):
        kind = cond[0]
        if kind in ('in', 'in90m'):
            _, q, lo, hi = cond
            for ph in P[q]:
                v = PI / 2 - ph if kind == 'in90m' else ph
                if not (v >= deg(lo) and v <= deg(hi)):
                    return False
            return True
        if kind == 'gap':
            _, a, b, d = cond
            return all((pa - pb) >= deg(d) for pa in P[a] for pb in P[b])
        if kind == 'any':
            return any(all(ok_cond(c) for c in alt) for alt in cond[1])
        if kind == 'cells2':
            _, (qa, fa), (qb, fb), cells, srt = cond
            for pa in P[qa]:
                for pb in P[qb]:
                    va = PI / 2 - pa if fa == 'in90m' else pa
                    vb = PI / 2 - pb if fb == 'in90m' else pb
                    da = rat_deg_bounds(va); db = rat_deg_bounds(vb)
                    if srt:
                        if da[1] <= db[0]:
                            pass
                        elif db[1] <= da[0]:
                            da, db = db, da
                        else:
                            return False
                    if not covered_bisect((da, db), cells):
                        return False
            return True
        raise ValueError(kind)
    for cond in dom['t1']:
        if not ok_cond(cond):
            fails.append(('T1',) + tuple(str(x) for x in cond[:2]))
    # T2/T3
    devs = []
    for (A, B) in typ['edges']:
        for pa in P[A]:
            for pb in P[B]:
                devs.append((abs(pb - pa), ('T2', A, B)))
    for q in typ['frame']:
        for p in P[q]:
            devs.append((abs(p), ('T3', q)))
    win = dom['window']
    if win[0] == 'const':
        wr = deg(win[1])
        for d, tag in devs:
            if not (d <= wr):
                fails.append(tag)
    else:
        dmax_r = max(Fr(str(d.upper().mid().str(40, radius=False))) + Fr(1, 10 ** 30) for d, _ in devs)
        usable = [(c[0], c[1]) for c in typ['s16cells'] if deg(c[2]) >= Q(dmax_r)]
        for pt in P[8]:
            for p7 in P[7]:
                if not covered_bisect((rat_deg_bounds(pt), rat_deg_bounds(p7)), usable):
                    fails.append(('W*',))
    # cells: Delta ball = s * (zB - zA), s in S
    def link_ok(A, B, N, TT, DX, DY, pa, pb):
        dl = pa - pb
        rho = (1 + abs(dl.cos()) + abs(dl.sin())) / 2
        if not (rho >= 1):                 # |cos|+|sin| >= 1 always: only a lower bound of rho is used
            rho = arb(1)
        ph = {A: pa, B: pb}
        for (q, k) in TT:
            m = axis(ph[q], k)
            if not (abs(m[0] * DX + m[1] * DY) < rho):
                return False
        for (q, k, s) in N:
            n = axis(ph[q], k, s)
            if not (n[0] * DX + n[1] * DY > -rho):
                return False
        return True

    def subballs(b, K):
        lo, hi = b.lower(), b.upper()
        return [hull(lo + (hi - lo) * i / K, lo + (hi - lo) * (i + 1) / K) for i in range(K)]

    for nm, (A, B, N, TT) in typ['links'].items():
        DX = S * (Z[B][0] - Z[A][0]); DY = S * (Z[B][1] - Z[A][1])
        for pa in P[A]:
            for pb in P[B]:
                if link_ok(A, B, N, TT, DX, DY, pa, pb):
                    continue
                if all(link_ok(A, B, N, TT, DX, DY, a, b) for a in subballs(pa, 8) for b in subballs(pb, 8)):
                    continue
                fails.append(('T4', nm))
    return len(fails) == 0, fails

