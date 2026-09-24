"""linecount.py -- whole-container directional line counts for the same obstacles (worker rti-flow).

Replay (from this directory; Python 3.12 stdlib; never -O):
    python linecount.py          -> last line  LINECOUNT: DONE
Writes logs/linecount.json.

For obstacles O_j (closed squares, side a) in [0, L]^2 and a core side b, the vertical line count is
    LC_v = b^-1 * integral_0^L  sum_{J} floor(|J| / b)  dx ,
J the components of the open vertical segment {x} x (0, L) minus the closed obstacles (the master's
comparison quantity, NEW_ROUTES.tex after Theorem 'Computed restricted exclusions'); LC_h is its
transpose.  For b = 1 and a = 1 these are TI's 'vert' and 'horiz' capacities.  Own code: it does not
use the octagons of flowgeo.py (chords of the obstacles themselves), only its number helpers.
Exact at a point tau (K or rational numbers): slabs between vertex abscissae, sub-slabs between
crossings of chord end-point functions, and on each sub-slab the exact measure of {g >= k b} for the
affine component length g.
Computed at tau = TAU0 for every family and mode (S0: b = 1, a = 1; S1: b = 1 - 2 tau, a = 1;
S2: b = 1 - tau, a = 1 - 2 tau) and at tau = 0 (E1, b = 1); compared with RTI's certified values of
vert/horiz (logs/b2_family.json of the rti run, p + q*TAU0) where they apply (S0).
"""
import json
import os
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from families import config, TAU0  # noqa: E402
from flowgeo import Obstacle, sgn, lt, le, half, inv, msort  # noqa: E402

FAMS = ('H4', 'H3', 'H2', 'H1', 'A@E1', 'A@E1p')
MODES = {'S0': (Fr(0), Fr(0)), 'S1': (Fr(2), Fr(0)), 'S2': (Fr(1), Fr(1, 4))}


def edge_fns(P, x):
    """the two affine functions y = alpha + beta*x of the chord of convex polygon P (vertex list) on
    the vertical line at abscissa x (x strictly inside P's x-range, not a vertex abscissa)."""
    fns = []
    m = len(P)
    for k in range(m):
        (x1, y1), (x2, y2) = P[k], P[(k + 1) % m]
        if sgn(x2 - x1) == 0:
            continue
        lo, hi = (x1, x2) if lt(x1, x2) else (x2, x1)
        if lt(lo, x) and lt(x, hi):
            beta = (y2 - y1) * inv(x2 - x1)
            fns.append((y1 - beta * x1, beta))
    assert len(fns) == 2
    (a1, b1), (a2, b2) = fns
    return (fns[0], fns[1]) if lt(a1 + b1 * x, a2 + b2 * x) else (fns[1], fns[0])


def measure_ge(alpha, beta, u0, u1, level):
    """exact measure of {x in (u0, u1): alpha + beta*x >= level}."""
    if sgn(beta) == 0:
        return (u1 - u0) if le(level, alpha) else 0
    xc = (level - alpha) * inv(beta)
    if sgn(beta) > 0:
        if le(xc, u0):
            return u1 - u0
        return (u1 - xc) if lt(xc, u1) else 0
    if le(u1, xc):
        return u1 - u0
    return (xc - u0) if lt(u0, xc) else 0


def line_count(obs, L, b):
    polys = [o.verts() for o in obs]
    xs = [Fr(0), L]
    for P in polys:
        for (x, y) in P:
            if lt(0, x) and lt(x, L):
                xs.append(x)
    xs = msort(xs)
    total = 0
    for i in range(len(xs) - 1):
        a, e = xs[i], xs[i + 1]
        xm = half(a + e)
        act = []
        for P in polys:
            px = [v[0] for v in P]
            if any(lt(u, xm) for u in px) and any(lt(xm, u) for u in px):
                act.append(edge_fns(P, xm))
        fns = [(Fr(0), Fr(0)), (L, Fr(0))] + [f for pr in act for f in pr]
        brk = [a, e]
        for p in range(len(fns)):
            for q in range(p + 1, len(fns)):
                (a1, b1), (a2, b2) = fns[p], fns[q]
                db = b1 - b2
                if sgn(db) == 0:
                    continue
                xc = (a2 - a1) * inv(db)
                if lt(a, xc) and lt(xc, e):
                    brk.append(xc)
        brk = msort(brk)
        for j in range(len(brk) - 1):
            u0, u1 = brk[j], brk[j + 1]
            um = half(u0 + u1)

            def ev(f):
                return f[0] + f[1] * um
            # exact insertion sort of the chord intervals by lower end
            srt = []
            for pr in act:
                k = 0
                while k < len(srt) and le(ev(srt[k][0]), ev(pr[0])):
                    k += 1
                srt.insert(k, pr)
            cur = (Fr(0), Fr(0))
            for (flo, fhi) in srt:
                if lt(ev(cur), ev(flo)):
                    al, be = flo[0] - cur[0], flo[1] - cur[1]
                    k = 1
                    while True:
                        m = measure_ge(al, be, u0, u1, k * b)
                        if sgn(m) == 0:
                            break
                        total = total + m
                        k += 1
                if lt(ev(cur), ev(fhi)):
                    cur = fhi
            top = (L, Fr(0))
            if lt(ev(cur), ev(top)):
                al, be = top[0] - cur[0], top[1] - cur[1]
                k = 1
                while True:
                    m = measure_ge(al, be, u0, u1, k * b)
                    if sgn(m) == 0:
                        break
                    total = total + m
                    k += 1
    return total * inv(b) if not isinstance(b, int) else total


def counts(obs, L, b):
    v = line_count(obs, L, b)
    h = line_count([o.transposed() for o in obs], L, b)
    return v, h


def rti_values():
    path = os.path.join(HERE, '..', '..', '20260923-01', 'rti', 'logs', 'b2_family.json')
    try:
        d = json.load(open(path, encoding='utf-8'))
    except OSError:
        return {}
    key = {'A@E1': 'E1', 'A@E1p': 'E1p'}
    out = {}
    for fam in FAMS:
        k = key.get(fam)
        if k is None:
            ks = [x for x in d if x.startswith('ray: ' + {'H1': 'H1 single', 'H2': 'H2 frame (',
                                                           'H3': 'H3 frame +', 'H4': 'H4 all'}[fam])]
            if len(ks) != 1:
                continue
            k = ks[0]
        caps = d[k]['caps']
        out[fam] = {w: (caps[w]['p'], caps[w]['q']) for w in ('vert', 'horiz') if w in caps}
    return out


def main():
    t0 = time.time()
    res = {}
    rti = rti_values()
    L, obs, _ = config('H4', 'at', tau=Fr(0))
    v, h = counts(obs, L, Fr(1))
    res['tau=0 (E1)'] = {'S0': [float(v), float(h)]}
    print(f'tau = 0 (E1), b = 1: LC_v = {float(v):.9f}, LC_h = {float(h):.9f}', flush=True)
    for fam in FAMS:
        t = TAU0[fam]
        L, obs, _ = config(fam, 'at', tau=t)
        res[fam] = {'tau': str(t)}
        for mode, (k, r) in MODES.items():
            b = 1 - k * t
            a = 1 - 8 * r * t
            ob2 = [Obstacle(o.zx, o.zy, o.c, o.s, o.label, a) for o in obs]
            v, h = counts(ob2, L, b)
            res[fam][mode] = [float(v), float(h)]
            line = f'{fam:6s} tau = {t}  {mode}: LC_v = {float(v):.9f}, LC_h = {float(h):.9f}'
            if mode == 'S0' and fam in rti:
                pv, qv = rti[fam]['vert']
                ph, qh = rti[fam]['horiz']
                rv, rh = pv + qv * float(t), ph + qh * float(t)
                res[fam]['RTI_vert_horiz_at_tau0'] = [rv, rh]
                line += f'   (RTI certified p+q*tau0: {rv:.9f}, {rh:.9f}; |diff| {abs(rv - float(v)):.1e}, {abs(rh - float(h)):.1e})'
            print(line, flush=True)
    with open(os.path.join(HERE, 'logs', 'linecount.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'results': res, 'seconds': round(time.time() - t0, 1)}, f, indent=1)
    print(f'time {time.time() - t0:.1f} s')
    print('LINECOUNT: DONE')


if __name__ == '__main__':
    main()
