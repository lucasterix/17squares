"""xa_map.py -- auditor's independent replay of AS-MAP (area-scope).  Own code; uses only xa_kernel.py.
Reads DATA only: the pinned ZB orthant list (spec_ZB.json, sha256 8030db1b...) and E1's archived coordinates
(archive/legacy_workspace/candidate_data.json, 60-digit decimals read as exact rationals).

Rule encodings, re-derived by the auditor from the statements (control/claims.json at origin/main 8425ba2 and
the cited sources), all at L <= V = 11689/2500, sorted unsigned tilts tau_1 >= ... >= tau_17, w = cos + sin:
  CM9   (accepted): some width > 2289/2000            -> excluded iff w(tau_1) <= 2289/2000
  F15   (accepted): >= 3 tilts strictly > 1/64 rad     -> excluded iff #{tau <= 1/64 rad} >= 15
  H16R3 (accepted): >= 2 widths > 5479/5000            -> excluded iff w(tau_2) <= 5479/5000
  FC1b  (inherited-audited FIVE_CHAIN thm:main): a 5-tuple costs sum b + mu(end1) + mu(end2) with
        b = 1/w, b + mu = (w + 1/w)/2 >= 1 (AM-GM), so every 5-tuple costs >= 2 + (sum of 3 distinct b)
        >= 2 + b(tau_1) + b(tau_2) + b(tau_3); if that is > V >= L no packing exists
                                                        -> excluded iff 1/w(tau_1)+1/w(tau_2)+1/w(tau_3) > V - 2
  ZB60  (candidate): closed down-closed orthants of spec_ZB.json (claim_zb_v2: tau_m <= y_m, tail exact)
  H16W  (candidate): >= 3 widths > 21/20              -> excluded iff w(tau_3) <= 21/20
  T12RC (candidate): no packing with exactly four tilts > 1/64 rad, all four <= 12 deg
                                                        -> excluded iff exactly 4 tilts > 1/64 rad and tau_1 <= 12
Each rule returns True (certainly excluded), False (certainly not) or None (undecided; never counted)."""
import json, os, sys
from fractions import Fraction as Fr
from xa_kernel import V, PI_LO, PI_HI, w_deg, w_rad, tan_deg, sin_b, cos_b

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
SPEC = os.path.join(ROOT, 'teams/team-a/runs/20260923-03/rd-zone-2/r04/spec_ZB.json')
E1F = os.path.join(ROOT, 'archive/legacy_workspace/candidate_data.json')
T64 = Fr(1, 64)


class Tilt:
    """unsigned tilt: kind in {'deg','rad','gen'}; exact value for deg/rad; rad bracket; w bracket."""
    __slots__ = ('kind', 'val', 'rlo', 'rhi', 'wlo', 'whi')

    def __init__(self, kind, val=None, rlo=None, rhi=None, wlo=None, whi=None):
        self.kind, self.val = kind, val
        if kind == 'deg':
            self.rlo, self.rhi = val * PI_LO / 180, val * PI_HI / 180
            self.wlo, self.whi = w_deg(val)
        elif kind == 'rad':
            self.rlo = self.rhi = val
            self.wlo, self.whi = w_rad(val)
        else:
            self.rlo, self.rhi, self.wlo, self.whi = rlo, rhi, wlo, whi


_cache = {}
def D(x):
    x = Fr(x)
    if ('d', x) not in _cache:
        _cache[('d', x)] = Tilt('deg', x)
    return _cache[('d', x)]
R64 = Tilt('rad', T64)


def le(a, b):
    """certainly a <= b ? (True/False/None)"""
    if a.kind == b.kind and a.kind in ('deg', 'rad'):
        return a.val <= b.val
    if a.rhi <= b.rlo:
        return True
    if a.rlo > b.rhi:
        return False
    return None


def gt64(a):
    if a.kind == 'rad':
        return a.val > T64
    if a.rlo > T64:
        return True
    if a.rhi <= T64:
        return False
    return None


def w_le(a, c):
    if a.whi <= c:
        return True
    if a.wlo > c:
        return False
    return None


def r_cm9(P): return w_le(P[0], Fr(2289, 2000))
def r_h16(P): return w_le(P[1], Fr(5479, 5000))
def r_h16w(P): return w_le(P[2], Fr(21, 20))


def r_f15(P):
    g = [gt64(t) for t in P]
    if any(x is None for x in g):
        return None
    return sum(1 for x in g if x is False) >= 15


def r_fc1b(P):
    lo = sum(1 / t.whi for t in P[:3]); hi = sum(1 / t.wlo for t in P[:3])
    if lo > V - 2:
        return True
    if hi <= V - 2:
        return False
    return None


def r_t12(P):
    g = [gt64(t) for t in P]
    if any(x is None for x in g):
        return None
    if sum(1 for x in g if x) != 4:
        return False
    return le(P[0], D(12))


def load_zb():
    d = json.load(open(SPEC))
    out = []
    for o in d['orthants']:
        conv = lambda x: R64 if x == '1/64rad' else D(Fr(x))
        g = [conv(x) for x in o['gen']]
        g += [conv(o['tail'])] * (17 - len(g))
        out.append(g)
    assert len(out) == 60
    return out
ZB = load_zb()


def r_zb(P):
    und = False
    for g in ZB:
        res = [le(P[m], g[m]) for m in range(17)]
        if all(r is True for r in res):
            return True
        if not any(r is False for r in res):
            und = True
    return None if und else False


RULES_ACC = [('CM9', r_cm9), ('F15', r_f15), ('H16R3', r_h16), ('FC1b', r_fc1b)]
RULES_CAND = [('ZB60', r_zb), ('H16W', r_h16w), ('T12RC', r_t12)]
RULES_ALL = RULES_ACC + RULES_CAND


def classify(P, rules):
    hit, und = [], []
    for n, f in rules:
        r = f(P)
        if r is True:
            hit.append(n)
        elif r is None:
            und.append(n)
    return hit, und


def prof(head, x, m, tail):
    P = [D(h) for h in head] + [D(x)] * m
    P += [R64 if tail == 't' else D(tail)] * (17 - len(P))
    # sortedness check (exact for deg/deg, enclosure otherwise)
    for a, b in zip(P, P[1:]):
        assert le(b, a) is True
    return P


def atan_br(r, terms=600):
    """bracket of atan r for rational 0 <= r < 0.9 (alternating decreasing series)."""
    assert 0 <= r < Fr(9, 10)
    s, prev = Fr(0), Fr(0)
    for k in range(terms):
        prev = s
        s += Fr((-1) ** k) * r ** (2 * k + 1) / (2 * k + 1)
    lo, hi = min(prev, s), max(prev, s)
    P = 10 ** 50
    return Fr((lo.numerator * P) // lo.denominator, P), Fr(-((-hi.numerator * P) // hi.denominator), P)


def e1_tilts():
    d = json.load(open(E1F))
    out = []
    for sq in d['squares']:
        c, s = abs(Fr(sq['cos'])), abs(Fr(sq['sin']))
        n2 = c * c + s * s
        assert abs(n2 - 1) < Fr(1, 10 ** 55)
        lo, hi = min(c, s), max(c, s)
        r = lo / hi                              # tan of the unsigned tilt (exact for these data)
        if r == 0:
            out.append(Tilt('gen', None, Fr(0), Fr(0), Fr(1), Fr(1)))
            continue
        a = atan_br(r)
        w = (c + s)                              # width; data normalisation error < 1e-55
        out.append(Tilt('gen', None, a[0], a[1], w - Fr(1, 10 ** 50), w + Fr(1, 10 ** 50)))
    out.sort(key=lambda t: -t.rlo)
    return out, Fr(d['L'])


def main():
    ok = True
    # --- worker's table (REPORT.txt section 1), first uncovered y with ALL rules; re-derived here
    xs = [6, 7, 8, 9, Fr(19, 2), 10, 11, 12]
    worker_all = {
        'A': [10.75, 10.75, 10.75, 10.75, 10.0, 10.0, 11, 12],
        'B': [10.0, 10.0, 10.0, 10.0, 9.75, 10, 11, 12],
        'C2': [21.25, 21.25, 21.25, 21.25, 20.25, 18.25, 16.25, 12.75],
        'C3': [19.25, 19.25, 19.25, 19.25, 18.25, 16.25, 12.25, 12.25],
        'C4': [17.25, 17.25, 17.25, 17.25, 16.25, 12.25, 11, 12],
        'C6': [14.25, 14.25, 14.25, 14.25, 12.25, 10, 11, 12],
        'C8': [10.75, 10.75, 10.75, 10.75, 10.0, 10, 11, 12]}
    # ACC frontier as printed in as_map.out: 10.75 at x = 6 except family B (9.25); 9.25 for x in {7,8,9}; y = x for x >= 9.5
    acc_exp = lambda name, x: (Fr(43, 4) if name != 'B' else Fr(37, 4)) if x == 6 else (Fr(37, 4) if x <= 9 else Fr(x))
    fams = {'A': lambda y, x: prof([y], x, 16, x), 'B': lambda y, x: prof([y, y], x, 15, x)}
    for m in (2, 3, 4, 6, 8):
        fams['C%d' % m] = (lambda mm: (lambda y, x: prof([y], x, mm, 't')))(m)
    ys = [Fr(k, 4) for k in range(0, 181)]
    n_eval = 0; mism = []; undec = 0; nonmono = 0
    for name, mk in fams.items():
        for ix, x in enumerate(xs):
            for lvl, rules in (('ACC', RULES_ACC), ('ALL', RULES_ALL)):
                first_un = None; mono = True
                for y in ys:
                    if y < x:
                        continue
                    P = mk(y, x); n_eval += 1
                    hit, und = classify(P, rules)
                    if und:
                        undec += 1
                    if hit:
                        if first_un is not None:
                            mono = False
                    elif first_un is None:
                        first_un = y
                if not mono:
                    nonmono += 1
                exp = worker_all[name][ix] if lvl == 'ALL' else acc_exp(name, x)
                if first_un is None or Fr(exp).limit_denominator(8) != first_un:
                    mism.append((name, float(x), lvl, exp, None if first_un is None else float(first_un)))
    print(f'(T) grid profiles evaluated: {n_eval}; undecided rule calls: {undec}; non-monotone rows: {nonmono}; '
          f'table mismatches vs worker: {mism}')
    ok &= undec == 0 and nonmono == 0 and not mism
    # --- orthant-level reading of the only non-down-closed rule (T12RC): rows C3 at x in {11, 12} are excluded up to
    #     y = 12 at their CORNER by T12RC; the whole orthant (y; x^3; t^13) splits by k = #tilts > 1/64 rad into
    #     k <= 2 (F15), k = 4 (T12RC: all four <= y <= 12) and k = 3, contained in the down-closed orthant (y, x, x; t^14)
    ol_ok = True
    for x in (11, 12):
        for y in [Fr(k, 4) for k in range(4 * x, 49)]:
            P3 = prof([y, x, x], 0, 0, 't')
            ol_ok &= r_zb(P3) is True
    print(f'(O) C3 rows x = 11, 12, y <= 12: the k = 3 part (y, x, x; t^14) is ZB60-excluded (orthant-level cover holds): {ol_ok}')
    ok &= ol_ok
    # --- named profiles
    named = {'U1 (45;9^16)': prof([45], 9, 16, 9), 'U1b (45;6^16)': prof([45], 6, 16, 6),
             'TP0 (45,6,6;t^14)': prof([45, 6, 6], 0, 0, 't'), 'TP1 (45;6^4;t^12)': prof([45], 6, 4, 't')}
    for nm, P in named.items():
        hit, und = classify(P, RULES_ALL)
        print(f'(N) {nm}: excluded by {hit}, undecided {und}')
        ok &= hit == [] and und == []
    P0 = prof([45], 0, 16, 0)
    hit0, _ = classify(P0, RULES_ALL)
    print(f'(N) (45;0^16) excluded by {hit0} (expected F15,H16R3,FC1b,H16W)')
    ok &= hit0 == ['F15', 'H16R3', 'FC1b', 'H16W']
    # full five-chain (thm:main, strongest 5-tuple bound) on the named corner points: min cost < V ?
    def fc1_full_min(P):
        # upper bound on the cost of ONE explicit 5-tuple: interior = the 3 smallest upper bounds of b = 1/w,
        # ends = 2 further squares with the smallest upper bounds of (w + 1/w)/2.  If < V, thm:main's
        # hypothesis fails at L = V, so even the full five-chain theorem does not exclude the point.
        b = sorted(((1 / t.wlo), k) for k, t in enumerate(P))
        inter = [k for _, k in b[:3]]
        rest = [k for k in range(17) if k not in inter]
        ends = sorted(((P[k].whi + 1 / P[k].wlo) / 2, k) for k in rest)[:2]
        return sum(v for v, _ in b[:3]) + sum(v for v, _ in ends)
    for nm, P in named.items():
        c = fc1_full_min(P)
        print(f'(N) {nm}: an explicit 5-tuple costs <= {float(c):.6f} < V: {c < V}  (so even full FC1 thm:main does not exclude the point)')
        ok &= c < V
    # --- E1 control from the archived exact decimals
    E1, LE1 = e1_tilts()
    degs = sorted([float(t.rlo) * 180 / 3.141592653589793 for t in E1], reverse=True)
    hit, und = classify(E1, RULES_ALL)
    n_big = sum(1 for t in E1 if gt64(t))
    print(f'(E1) L_E1 = {float(LE1):.14f} < V: {LE1 < V}; sorted tilts (deg, float display) {[round(x, 5) for x in degs[:8]]} ...; '
          f'#tilts > 1/64 rad = {n_big}; excluded by {hit}, undecided {und}')
    ok &= LE1 < V and hit == [] and und == []
    print('XA MAP CHECK PASS' if ok else 'XA MAP CHECK FAIL')
    return ok


if __name__ == '__main__':
    sys.exit(0 if main() else 1)
