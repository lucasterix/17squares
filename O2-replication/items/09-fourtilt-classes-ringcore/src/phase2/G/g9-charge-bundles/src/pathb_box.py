# pathb_box.py -- g9: PATH B check of per-cell minima.  Uses S8's independent path B (s8copy/pathb.py,
# unmodified: own parser, FLINT fmpq geometry, direct rule evaluation, event sweep, no Moebius, no range
# structure) and generalises its envelope description to an axis box intersected with the envelope:
#   centre region  {c : Xlo <= c_x - T/2 <= Xhi,  Ylo <= c_y - T/2 <= Yhi}
# in rotated coordinates (u,v) = Rot(-theta)(c - centre):  X = co u - si v,  Y = si u + co v.
#   v >= vlo(u) = max((co u - Xhi)/si, (Ylo - si u)/co),   v <= vhi(u) = min((co u - Xlo)/si, (Yhi - si u)/co)
#   u in [co Xlo + si Ylo, co Xhi + si Yhi];  kinks at u = co Xhi + si Ylo (lower), u = co Xlo + si Yhi (upper).
# Usage: python pathb_box.py --bundle B.json --n 6 --cells "I:i,j;I:i,j;..." --out file.jsonl
import sys, os, json, time, bisect, argparse, hashlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 's8copy'))
import numpy as np
from flint import fmpq
from pathb import parse, DirectChecker, direct_min, Q, chk, Bad   # noqa: E402


def box_min(dc, t, B, Xlo, Xhi, Ylo, Yhi):
    t = Q(t) if not isinstance(t, fmpq) else t
    B = Q(B) if not isinstance(B, fmpq) else B
    co = (1 - t * t) / (1 + t * t)
    si = 2 * t / (1 + t * t)
    chk(co > 0 and si > 0 and co * co + si * si == 1, 'trig')
    chk(Xlo < Xhi and Ylo < Yhi, 'empty box')
    hb = B / 2
    us = [co * a + si * b for a, b in zip(dc.dxq, dc.dyq)]
    vs = [-si * a + co * b for a, b in zip(dc.dxq, dc.dyq)]
    X = sorted(set([u - hb for u in us] + [u + hb for u in us]))
    Y = sorted(set([v - hb for v in vs] + [v + hb for v in vs]))
    xi = {v: i for i, v in enumerate(X)}
    yi = {v: i for i, v in enumerate(Y)}
    xl = np.array([xi[u - hb] for u in us], np.int64)
    xr = np.array([xi[u + hb] for u in us], np.int64)
    yl = np.array([yi[v - hb] for v in vs], np.int64)
    yr = np.array([yi[v + hb] for v in vs], np.int64)
    umin = co * Xlo + si * Ylo
    umax = co * Xhi + si * Yhi
    kl = co * Xhi + si * Ylo
    ku = co * Xlo + si * Yhi

    def vlo(u):
        a = (co * u - Xhi) / si
        b = (Ylo - si * u) / co
        return a if a > b else b

    def vhi(u):
        a = (co * u - Xlo) / si
        b = (Yhi - si * u) / co
        return a if a < b else b
    nx, ny = len(X), len(Y)
    zero_region = (umin < X[0]) or (umax > X[-1])
    s_first = np.zeros(max(nx - 1, 1), np.int64)
    s_last = np.zeros(max(nx - 1, 1), np.int64)
    s_ok = np.zeros(max(nx - 1, 1), np.bool_)
    for i in range(nx - 1):
        a, b = X[i], X[i + 1]
        if not (b > umin and a < umax):
            continue
        a2 = a if a > umin else umin
        b2 = b if b < umax else umax
        cand_lo = [vlo(a2), vlo(b2)]
        if a2 < kl < b2:
            cand_lo.append(vlo(kl))
        cand_hi = [vhi(a2), vhi(b2)]
        if a2 < ku < b2:
            cand_hi.append(vhi(ku))
        lo = min(cand_lo)
        hi = max(cand_hi)
        f0 = bisect.bisect_right(Y, lo) - 1
        l0 = bisect.bisect_left(Y, hi)
        if f0 == -1 or l0 == ny:
            zero_region = True
        s_first[i] = f0
        s_last[i] = l0
        s_ok[i] = True
    ord_in = np.argsort(yl, kind='mergesort').astype(np.int64)
    ord_out = np.argsort(yr, kind='mergesort').astype(np.int64)
    best, bslab, bcell, runs = direct_min(nx, ny, xl, xr, yl, yr, s_first, s_last, s_ok, ord_in, ord_out,
                                          dc.simg_ptr, dc.simg_img, dc.simg_bit, dc.tab_ptr,
                                          dc.tables, dc.wimg, dc.nimg)
    chk(best > -(1 << 60), 'state leak in direct kernel')
    if zero_region:
        best = 0
    return int(best), dict(runs=int(runs), zero_region=bool(zero_region))


def trig(u):
    return (1 - u * u) / (1 + u * u), 2 * u / (1 + u * u)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--bundle', required=True)
    ap.add_argument('--n', type=int, required=True)
    ap.add_argument('--cells', required=True, help='I:i,j;I:i,j;...')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    raw = open(a.bundle, 'rb').read()
    cert = json.loads(raw)
    P = parse(cert)
    chk(P['budget'] == cert['budget_units'], 'budget mismatch')
    chk(Q(cert['A']) == 1, 'unit parents expected')
    T = Q(cert['L'])
    ent = cert['entries']
    cur = fmpq(0)
    for e in ent:
        chk(Q(e[0]) == cur, 'gap'); cur = Q(e[1])
    chk(cur * cur + 2 * cur > 1, 'coverage')
    dc = DirectChecker(P)
    n = a.n
    E = [fmpq(1, 2) + (T - 1) * fmpq(k, n) for k in range(n + 1)]
    out = open(a.out, 'w')
    out.write(json.dumps(dict(kind='header', sha=hashlib.sha256(raw).hexdigest(), budget=P['budget'], n=n)) + '\n')
    for item in a.cells.split(';'):
        I, ij = item.split(':')
        I = int(I); i, j = [int(v) for v in ij.split(',')]
        av, bv, tv, Bv = map(Q, ent[I])
        ca, sa = trig(av); cb, sb = trig(bv)
        r = min(ca + sa, cb + sb) / 2      # unit parents: envelope inset
        half = T / 2
        x0 = E[i] if E[i] > r else r
        x1 = E[i + 1] if E[i + 1] < T - r else T - r
        y0 = E[j] if E[j] > r else r
        y1 = E[j + 1] if E[j + 1] < T - r else T - r
        ts = time.time()
        if not (x0 < x1 and y0 < y1):
            m, info = None, dict(empty=True)
        else:
            m, info = box_min(dc, tv, Bv, x0 - half, x1 - half, y0 - half, y1 - half)
        info.update(kind='cell', I=I, i=i, j=j, min=m, sec=round(time.time() - ts, 2))
        out.write(json.dumps(info) + '\n'); out.flush()
    out.close()


if __name__ == '__main__':
    main()
