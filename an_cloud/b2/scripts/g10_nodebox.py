"""g10 NODE TEST for bnb2 nodes (all classes n = 1): the node itself (scaled back to side L in [L_min, T]) is enclosed in
a g10 CHAIN box (identity labelling, g = id) and g10's chain_certify tries to show that no packing with L <= U_hi has its
squares in that box.  Enclosure (rigorous by construction, re-checked by g10_contain_exact.py):
  positions: [X - rx, X + rx] ⊇ [x0 * L_min / T, x1]  (exact Fractions, rx rounded up to 1e-9),
  angles:    phi0 + [elo, ehi] ⊇ class angle set (python-flint arb enclosures, rounded outward to 1e-8 rad).
Usage (module): node_box(classes) -> (sq, rx, ry, elo, ehi);  certify(classes, tag) -> dict"""
import os, sys, json, math, time, resource
from fractions import Fraction as F
B2 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover'
sys.path.insert(0, B2 + '/g10src')
import assemble, tighten
from flint import arb, ctx
ctx.prec = 200
assemble.Node.PARVER = 2
T = F(4675530093604551, 10**15); LMIN = F(466001, 100000); THI = F(20711, 50000)
U_hi = F(6516737830346070288263373431971037812025159, 1393796574908163946345982392040522594123776)
Q = 10**8


def tang(k):
    return THI if k >= 2486 else F(k, 6000)


def class_angle_pieces(c):
    """list of (sign, a, b) with angles sign*[2atan(a), 2atan(b)] (a, b rational tangents)"""
    a, b = tang(c['k0']), tang(c['k1'])
    return [(s, a, b) for s in c['signs']]


def arb_atan2x(t):
    return 2 * arb(t.numerator).__truediv__(arb(t.denominator)).atan()


def node_box(classes):
    sq = []; bxs = []
    for c in classes:
        x0, x1, y0, y1 = (F(v) for v in c['box'])
        lx, ly = x0 * LMIN / T, y0 * LMIN / T
        pcs = class_angle_pieces(c)
        wrap45 = len(c['signs']) == 2 and c['k1'] >= 2486 and c['k0'] > 0   # |theta| in [a, 45] both signs: contiguous mod 90
        fl = []
        for s, a, b in pcs:
            lo_, hi_ = (float(2 * math.atan(a)), float(2 * math.atan(b))) if s > 0 else (-float(2 * math.atan(b)), -float(2 * math.atan(a)))
            if wrap45 and s < 0:
                lo_, hi_ = lo_ + math.pi / 2, hi_ + math.pi / 2
            fl.append((lo_, hi_))
        lo = min(v[0] for v in fl); hi = max(v[1] for v in fl)
        sq.append((float(lx + x1) / 2, float(ly + y1) / 2, (lo + hi) / 2))
        bxs.append((lx, x1, ly, y1, pcs))
    cfg = assemble.Config('node', sq, float(T))
    rx, ry, elo, ehi = [], [], [], []
    for i, (lx, x1, ly, y1, pcs) in enumerate(bxs):
        X, Y = cfg.X[i], cfg.Y[i]
        r1 = max(X - lx, x1 - X); r2 = max(Y - ly, y1 - Y)
        rx.append(F(math.ceil(r1 * 10**9), 10**9)); ry.append(F(math.ceil(r2 * 10**9), 10**9))
        phi0 = 2 * (arb(cfg.t[i].numerator) / arb(cfg.t[i].denominator)).atan()
        halfpi = arb.pi() / 2
        emin = None; emax = None
        for s, a, b in pcs:
            ta = 2 * (arb(a.numerator) / arb(a.denominator)).atan(); tb = 2 * (arb(b.numerator) / arb(b.denominator)).atan()
            lo_, hi_ = (ta, tb) if s > 0 else (-tb, -ta)
            m = round((float(lo_.mid()) + float(hi_.mid())) / 2 / (math.pi / 2) - float(phi0.mid()) / (math.pi / 2))
            e_lo = lo_ - m * halfpi - phi0; e_hi = hi_ - m * halfpi - phi0
            l = F(math.floor(float(e_lo.lower()) * Q) - 1, Q); u = F(math.ceil(float(e_hi.upper()) * Q) + 1, Q)
            emin = l if emin is None else min(emin, l); emax = u if emax is None else max(emax, u)
        elo.append(emin); ehi.append(emax)
    return cfg, rx, ry, elo, ehi


def certify(classes, tag, rounds=10, max_nodes=150):
    cfg, rx, ry, elo, ehi = node_box(classes)
    c0 = resource.getrusage(resource.RUSAGE_SELF).ru_utime; t0 = time.time()
    w = [max(abs(a), abs(b)) for a, b in zip(elo, ehi)]
    res = tighten.chain_certify(cfg, rx, w, U_hi, rounds=rounds, max_nodes=max_nodes, log=False, elo=elo, ehi=ehi, rx=rx, ry=ry)
    out = dict(tag=tag, ok=res['ok'], rounds=res['rounds'], cpu=round(resource.getrusage(resource.RUSAGE_SELF).ru_utime - c0, 2),
               wall=round(time.time() - t0, 2), rmax=float(max(rx + ry)), wmax_deg=math.degrees(float(max(w))),
               last_bound=(res['hist'] or [{}])[-1].get('bound') if res.get('hist') else None)
    if res['ok']:
        d = B2 + '/g10work/certs/nodes'; os.makedirs(d, exist_ok=True)
        fn = d + '/chain_%s.json' % tag
        json.dump(res['cert'], open(fn, 'w')); out['cert'] = fn
    return out
