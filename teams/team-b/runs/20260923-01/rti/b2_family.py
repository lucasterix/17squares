"""b2_family.py -- exact (B2) families C(tau) near E1 (worker rti).

Replay (repository root; Python 3.12 stdlib; never -O):
    python teams/team-b/runs/20260923-01/rti/b2_family.py
Last line: B2 CERTIFICATE: PASS

A (B2) family is  C(tau) = BASE + tau*v,  L(tau) = U + tau*v_L  (v_L < 0),  tau in (0, TAU0],
where BASE is the exact E1 (or its exact flex E1p) in K and v translates the seven tilted squares
(rational rates; no rotation).  Along a translation family every quantity computed by the kernel
is EXACTLY affine in tau once the combinatorial structure is fixed; the lin-mode Jet arithmetic
(cap_kernel.Jet) asserts that every comparison has the same sign at tau -> 0+ and at tau = TAU0,
which proves the structure constant on (0, TAU0].  The certificate checks, for all tau in (0, TAU0]:
  (a) the seven tilted squares are closed unit squares inside [0, L(tau)]^2 with pairwise disjoint
      interiors (for every pair a separating edge line of one square with all four vertex margins
      >= 0 on the whole interval; walls: every vertex coordinate in [0, L(tau)]);
  (b) vert(tau) >= 10 and horiz(tau) >= 10 (TI / RTI with the ten axis squares as the family,
      no hypothesis);
  (c) the fault-line inequality at the unshifted height h = 1 in its integer form with the E1 split
      (band(1) >= 4, above(1) >= 6), and, by monotonicity of band (non-decreasing in h) and above
      (non-increasing in h), on the whole height interval [1, 1 + A_H*tau];
  (d) L(tau) < U.
Every capacity is printed as the exact affine function p + q*tau (p, q in K, printed as decimals;
'p exact' means p is the stated integer exactly).
"""
import json
import os
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from e1_local import T, bases, moved, suite, REQ  # noqa: E402
from cap_kernel import Jet, verts, dot, sgn, StructureBreak  # noqa: E402
from kfield import K  # noqa: E402

FAIL = []


def ok(c, m):
    if not c:
        FAIL.append(m)
        print('  FAILED:', m)
    return c


def cluster_ok(L, sq):
    """(a): exact separation of the seven tilted squares along the family and containment."""
    for ia in range(len(T)):
        for ib in range(ia + 1, len(T)):
            i, j = T[ia], T[ib]
            found = False
            for a, b in ((i, j), (j, i)):
                cx, cy, c, s = sq[a]
                for nx, ny in ((c, s), (-s, c), (-c, -s), (s, -c)):
                    try:
                        good = all(sgn(nx * (px - cx) + ny * (py - cy) - Fr(1, 2)) >= 0
                                   for (px, py) in verts(sq[b]))
                    except StructureBreak:
                        good = False
                    if good:
                        found = True
                        break
                if found:
                    break
            if not ok(found, f'pair {i}-{j} separated on the whole interval'):
                return False
    for i in T:
        for (x, y) in verts(sq[i]):
            for g in (x, y, L - x, L - y):
                if not ok(sgn(g) >= 0, f'square {i} inside the container'):
                    return False
    return True


def certify(base, v, tau0, a_h):
    L, sq, h = moved(base, v, 'lin', tau0)
    print(f' base {base}, TAU0 = {tau0} ({float(tau0):.3g}), L(tau) = U {float(v[21]):+g}*tau')
    ok(v[21] < 0, 'L decreases')
    ok(cluster_ok(L, sq), '(a) seven-square cluster admissible')
    res = suite(L, sq, h)
    hi = Jet(Fr(1), a_h, 'lin', tau0)
    res['above_hi'] = suite(L, sq, hi, which=('above',))['above']
    req = dict(REQ, above_hi=6)
    out = {}
    for w, x in res.items():
        p, q = x.p, x.q
        pz = (p - req[w]).is_zero() if isinstance(p, K) else p == req[w]
        good = sgn(x - req[w]) >= 0
        ok(good, f'{w} >= {req[w]} on (0, TAU0]')
        out[w] = {'p': float(p), 'p_minus_req_exact_zero': bool(pz), 'q': float(q),
                  'at_tau0_minus_req': float(x.at(tau0) - req[w])}
        print(f'   {w:9s}: {float(p):.12f} {"(exact " + str(req[w]) + ")" if pz else ""}'
              f' {float(q):+.6f}*tau   value - req at TAU0: {float(x.at(tau0) - req[w]):.3e}')
    return out


def extra_faults(L, sq):
    """E1's other single fault lines (report): horizontal heights [2, y15bot] (split 6|4) and
    [y15top, L-1] (7|3), vertical lines x = 1 (4|6) and x = L-1 (7|3); positions of 15 frozen at E1.
    Returns dict name -> (capacity value, requirement)."""
    from cap_kernel import capacity
    L0, sq0 = bases()['E1']
    y15 = sq0[15][1]
    y15b, y15t = y15 - Fr(1, 2), y15 + Fr(1, 2)
    obs = [verts(sq[i]) for i in T]
    Hd, Hn = (1, 0), (0, -1)
    Vd, Vn = (0, 1), (1, 0)
    out = {}
    out['h[2,y15b] band(2)>=6'] = (capacity(L, obs, Hd, Hn, w_range=(-2, 0)), 6)
    out['h[2,y15b] above(y15b)>=4'] = (capacity(L, obs, Vd, Vn, cut_lo=y15b), 4)
    out['h[y15t,L-1] band(y15t)>=7'] = (capacity(L, obs, Hd, Hn, w_range=(-y15t, 0)), 7)
    out['h[y15t,L-1] above(L-1)>=3'] = (capacity(L, obs, Vd, Vn, cut_lo=L - 1), 3)
    out['x=1 left band>=4'] = (capacity(L, obs, Vd, Vn, w_range=(0, 1)), 4)
    out['x=1 right (cut x<=1)>=6'] = (capacity(L, obs, Hd, Hn, cut_lo=1), 6)
    out['x=L-1 left (cut x>=L-1)>=7'] = (capacity(L, obs, Hd, Hn, cut_hi=L - 1), 7)
    out['x=L-1 right band>=3'] = (capacity(L, obs, Vd, Vn, w_range=(L - 1, L)), 3)
    return out


def report_extra(base, v, tau0):
    while True:
        try:
            L, sq, h = moved(base, v, 'lin', tau0)
            ex = extra_faults(L, sq)
            break
        except StructureBreak as e:
            ts = e.tau_star
            ts = ts.approx(100) if isinstance(ts, K) else Fr(ts)
            tau0 = min(tau0 / 2, Fr(ts) * Fr(9, 10))
            print(f'   (extra) structure break at {float(ts):.3g}; tau0 -> {float(tau0):.3g}')
    res = {}
    for k, (x, rq) in ex.items():
        good = sgn(x - rq) >= 0
        res[k] = {'p': float(x.p), 'q': float(x.q), 'holds_on_(0,tau0]': bool(good), 'tau0': float(tau0)}
        print(f'   [extra] {k:28s}: {float(x.p):.9f} {float(x.q):+.5f}*tau  holds: {good}')
    return res


def find_tau0(base, v, a_h, start):
    tau0 = start
    while True:
        try:
            L, sq, h = moved(base, v, 'lin', tau0)
            suite(L, sq, h)
            suite(L, sq, Jet(Fr(1), a_h, 'lin', tau0), which=('above',))
            return tau0
        except StructureBreak as e:
            ts = e.tau_star
            ts = ts.approx(100) if isinstance(ts, K) else Fr(ts)
            new = min(tau0 / 2, Fr(ts) * Fr(9, 10))
            new = Fr(1, 10 ** 12) if new <= 0 else new
            # round down to a simple rational
            k = 1
            while Fr(1, 2 ** k) > new:
                k += 1
            tau0 = Fr(1, 2 ** k)
            print(f'   structure break at tau ~ {float(ts):.3g}; TAU0 -> {float(tau0):.3g}')


def direction(m):
    """the (B2) translation direction (rates per unit decrease of L; exact, entries in K):
    13 and 3 slide along their common edge by s*(-s, c); 7 moves down at rate m; 8 and 4 move by
    m*c*(s, -c) (8 slides along 3's edge, 4 stays flush with 8); 0 moves by s*(-s, c) (sliding along
    8 and along 5); 5 moves by (-1, 0) (stays on the right wall); L decreases at unit rate; h fixed.
    (c, s) = unit edge direction of the 50.195-degree family.  Every active contact of E1 among the
    seven tilted squares is kept exactly (sliding), which (a) re-verifies."""
    E = bases()
    import kfield
    c, s = kfield.e1_exact()['c'], kfield.e1_exact()['s']
    v = {}
    def put(i, dx, dy):
        k = 3 * T.index(i)
        v[k], v[k + 1] = dx, dy
    put(13, -s * s, s * c)
    put(3, -s * s, s * c)
    put(7, K.const(0), K.const(-m))
    put(8, m * c * s, -m * c * c)
    put(4, m * c * s, -m * c * c)
    put(0, -s * s, s * c)
    put(5, K.const(-1), K.const(0))
    v[21] = Fr(-1)
    v[22] = Fr(0)
    return v


def load_rays():
    """exact translation-only first-order rays written by fo_hier.py (logs/fo_rays.json)."""
    path = os.path.join(HERE, 'logs', 'fo_rays.json')
    if not os.path.exists(path):
        return {}
    raw = json.load(open(path, encoding='utf-8'))
    out = {}
    for key, lst in raw.items():
        v = {}
        for k, x in enumerate(lst):
            if 'q' in x:
                val = Fr(x['q'])
                if val != 0:
                    v[k] = val
            else:
                val = K([int(a) for a in x['n']], int(x['d']))
                if not val.is_zero():
                    v[k] = val
        out[key] = v
    return out


def certify_family(base, v, names, start, label):
    """exact affine certificate on (0, TAU0] for the listed fo_hier capacities (+ vert, horiz)."""
    import fo_hier
    tau0 = start
    while True:
        try:
            L, sq, h = moved(base, v, 'lin', tau0)
            allc = fo_hier.caps(L, sq)
            break
        except StructureBreak as e:
            ts = e.tau_star
            ts = ts.approx(100) if isinstance(ts, K) else Fr(ts)
            new = min(tau0 / 2, Fr(ts) * Fr(9, 10))
            k = 1
            while Fr(1, 2 ** k) > new:
                k += 1
            tau0 = Fr(1, 2 ** k)
    print(f'== family {label}: base {base}, TAU0 = {tau0} ({float(tau0):.3g}); L(tau) = U - tau')
    L, sq, h = moved(base, v, 'lin', tau0)
    ok(v.get(21) == -1, 'dL = -1')
    ok(cluster_ok(L, sq), f'{label}: seven-square cluster admissible on (0, TAU0]')
    out = {}
    need = list(names) + ['vert', 'horiz']
    for k, (x, rq) in allc.items():
        good = sgn(x - rq) >= 0
        if k in need:
            ok(good, f'{label}: {k} >= {rq} on (0, TAU0]')
        out[k] = {'p': float(x.p), 'q': float(x.q), 'req': rq, 'holds': bool(good), 'required': k in need}
        print(f'   {"*" if k in need else " "} {k:11s} {float(x.p):.9f} {float(x.q):+10.4f}*tau  '
              f'{"holds" if good else "FAILS"}')
    return {'tau0': str(tau0), 'caps': out}


def main():
    t0 = time.time()
    records = {}
    for base, m, a_h, start in (('E1', Fr(10), Fr(1, 4), Fr(1, 2 ** 10)),
                                ('E1p', Fr(10), Fr(1, 4), Fr(1, 2 ** 10))):
        v = direction(m)
        tau0 = find_tau0(base, v, a_h, start)
        print(f'== base {base}: m = {m}, height interval [1, 1 + {a_h}*tau]')
        records[base] = {'m': str(m), 'a_h': str(a_h), 'tau0': str(tau0),
                         'caps': certify(base, v, tau0, a_h)}
        records[base]['extra_fault_lines_report'] = report_extra(base, v, tau0)
    import fo_hier
    rays = load_rays()
    for key, v in sorted(rays.items()):
        hname = key.split(' | ')[0]
        names = [n for n in fo_hier.HYP.get(hname, []) if n in fo_hier.MODELS]
        if not names:
            continue
        records['ray: ' + key] = certify_family('E1', v, names, Fr(1, 2 ** 12), key)
    path = os.path.join(HERE, 'logs', 'b2_family.json')
    with open(path, 'w', encoding='utf-8', newline=chr(10)) as f:
        json.dump(records, f, indent=1)
    print(f'time {time.time() - t0:.1f} s')
    if FAIL:
        print('B2 CERTIFICATE: FAIL', FAIL)
        sys.exit(1)
    print('B2 CERTIFICATE: PASS')


if __name__ == '__main__':
    main()
