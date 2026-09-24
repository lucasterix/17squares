"""as_map.py -- exact scoping map of mixed-angle profiles against accepted rules and Team A/B candidates.
Own code; reads only the ZB orthant list (data) from teams/team-a/runs/20260923-03/rd-zone-2/r04/spec_ZB.json.
Tilts are handled as radian enclosures (lo,hi) of Fractions; each rule returns True (certainly excluded),
False (certainly not excluded) or None (undecided -> reported, never counted as excluded).
Rules (all at L <= V = 11689/2500; sorted unsigned tilts tau_1 >= ... >= tau_17):
  ACC  CM9     : excluded iff w(tau_1) <= 2289/2000                       (master-accepted)
  ACC  F15     : excluded iff #{tau <= 1/64 rad} >= 15                     (master-accepted)
  ACC  H16R3   : excluded iff w(tau_2) <= 5479/5000                        (master-accepted)
  INH  FC1b    : excluded iff 1/w(tau_1)+1/w(tau_2)+1/w(tau_3) > V-2       (inherited-audited FC1 thm:main corollary)
  CAND ZB60    : excluded iff profile lies in one of the 60 ZB orthants    (candidate, master integration pending)
  CAND H16W    : excluded iff w(tau_3) <= 21/20                            (Team B candidate, integration pending)
  CAND T12RC   : excluded iff exactly four tilts > 1/64 rad and tau_1 <= 12 deg (Team A candidate)
"""
import json, os, sys, math
from fractions import Fraction as Fr
from as_kernel import V, PI, _sin_series, _cos_series

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = os.path.join(HERE, '..', '..', '20260923-03', 'rd-zone-2', 'r04', 'spec_ZB.json')
ONE64 = (Fr(1, 64), Fr(1, 64))


def deg(d):
    d = Fr(d)
    lo, hi = d * PI[0] / 180, d * PI[1] / 180
    e = (Fr(math.floor(lo * 10 ** 30), 10 ** 30), Fr(math.ceil(hi * 10 ** 30), 10 ** 30))
    EXACT[e] = ('deg', d)
    return e

import math
from functools import lru_cache
DEN = 10 ** 30
def _out(lo, hi):   # outward rounding to denominator DEN (keeps numbers small; enclosure stays valid)
    return Fr(math.floor(lo * DEN), DEN), Fr(math.ceil(hi * DEN), DEN)
@lru_cache(maxsize=None)
def w_encl(r):
    lo, hi = _out(*r)
    sl, el = _sin_series(lo); cl, fl = _cos_series(lo)
    sh, eh = _sin_series(hi); ch, fh = _cos_series(hi)
    return _out(sl - el + cl - fl, sh + eh + ch + fh)   # w increasing on [0, pi/4]; outward-rounded

EXACT = {}   # id(enclosure tuple) -> ('deg'|'rad', exact Fraction) for exact comparisons of equal kinds
def le(a, b):   # enclosures: certainly a <= b ?
    ka, kb = EXACT.get(a), EXACT.get(b)
    if ka is not None and kb is not None and ka[0] == kb[0]:
        return ka[1] <= kb[1]
    if a[1] <= b[0]: return True
    if a[0] > b[1]: return False
    return None

def cmp_const(enc, c):  # enc <= c ?
    if enc[1] <= c: return True
    if enc[0] > c: return False
    return None

def tv(x):
    if isinstance(x, tuple): return x
    if x == '1/64rad':
        EXACT[ONE64] = ('rad', Fr(1, 64)); return ONE64
    return deg(x)

def r_cm9(P): return cmp_const(w_encl(P[0]), Fr(2289, 2000))
def r_h16(P): return cmp_const(w_encl(P[1]), Fr(5479, 5000))
def r_h16w(P): return cmp_const(w_encl(P[2]), Fr(21, 20))
def r_f15(P):
    sure = sum(1 for t in P if t[1] <= Fr(1, 64)); maybe = sum(1 for t in P if t[0] <= Fr(1, 64))
    if sure >= 15: return True
    if maybe < 15: return False
    return None
def r_fc1b(P):
    lo = sum(1 / w_encl(t)[1] for t in P[:3]); hi = sum(1 / w_encl(t)[0] for t in P[:3])
    if lo > V - 2: return True
    if hi <= V - 2: return False
    return None
def r_t12(P):
    ks = sum(1 for t in P if t[0] > Fr(1, 64)); km = sum(1 for t in P if t[1] > Fr(1, 64))
    if ks != km: return None
    if ks != 4: return False
    return le(P[0], deg(12))

def load_zb():
    d = json.load(open(SPEC)); out = []
    for o in d['orthants']:
        g = [tv(x) for x in o['gen']]; g += [tv(o['tail'])] * (17 - len(g)); out.append(g)
    return out
ZB = load_zb()
def r_zb(P):
    und = False
    for g in ZB:
        res = [le(P[m], g[m]) for m in range(17)]
        if all(r is True for r in res): return True
        if not any(r is False for r in res): und = True
    return None if und else False

RULES_ACC = [('CM9', r_cm9), ('F15', r_f15), ('H16R3', r_h16), ('FC1b', r_fc1b)]
RULES_CAND = [('ZB60', r_zb), ('H16W', r_h16w), ('T12RC', r_t12)]

def classify(P, rules):
    hit = []; und = []
    for n, f in rules:
        r = f(P)
        if r is True: hit.append(n)
        elif r is None: und.append(n)
    return hit, und

def profile(head, x, m, tail):
    """head list of degrees, then m copies of x, then tail ('1/64rad' or 0 or degrees) to 17."""
    P = [tv(h) for h in head] + [tv(x)] * m
    P += [tv(tail)] * (17 - len(P))
    return P

if __name__ == '__main__':
    xs = [6, 7, 8, 9, Fr(19, 2), 10, 11, 12]
    fams = [('A (y; x^16)', lambda y, x: profile([y], x, 16, x)),
            ('B (y,y; x^15)', lambda y, x: profile([y, y], x, 15, x))]
    for m in [2, 3, 4, 6, 8]:
        fams.append((f'C{m} (y; x^{m}; t^{16-m}), t=1/64rad', (lambda mm: (lambda y, x: profile([y], x, mm, '1/64rad')))(m)))
    ys = [Fr(k, 4) for k in range(0, 181)]
    rows = []
    for name, mk in fams:
        for x in xs:
            res = {}
            for lvl, rules in [('ACC', RULES_ACC), ('ALL', RULES_ACC + RULES_CAND)]:
                last_ex = None; first_un = None; mono = True; undec = []
                for y in ys:
                    if y < x: continue
                    P = mk(y, x); hit, und = classify(P, rules)
                    if und and not hit: undec.append(float(y))
                    if hit:
                        if first_un is not None: mono = False
                        last_ex = (y, hit)
                    elif first_un is None: first_un = y
                res[lvl] = (last_ex, first_un, mono, undec)
            a = res['ACC']; b = res['ALL']
            def fmt(r):
                le_, fu, mono, und = r
                s = 'none excl' if le_ is None else f'excl up to y={float(le_[0])} by {"+".join(le_[1])}'
                s += '; uncovered from y=' + ('-' if fu is None else str(float(fu)))
                if not mono: s += ' [NON-MONOTONE]'
                if und: s += f' [undecided {und[:3]}]'
                return s
            rows.append(f'{name:36s} x={float(x):5.2f} | ACC: {fmt(a)} | ALL: {fmt(b)}')
    for r in rows: print(r)
    # E1 control: sorted tilts 39.8049589 x6, 36.6237863, 0 x10 (enclosures from coverage-map-v3 section 5)
    E1 = [deg(Fr('39.8049589'))] * 6 + [deg(Fr('36.6237863'))] + [(Fr(0), Fr(0))] * 10
    h, u = classify(E1, RULES_ACC + RULES_CAND)
    print('E1 control: excluded by', h, 'undecided', u, '->', 'PASS' if not h and not u else 'FAIL')
    # named targets
    for nm, P in [('TP0 (45,6,6;1/64rad^14)', profile([45, 6, 6], 0, 0, '1/64rad')),
                  ('TP1 (45;6^4;1/64rad^12)', profile([45], 6, 4, '1/64rad')),
                  ('U1 (45;9^16)', profile([45], 9, 16, 9)),
                  ('U1b (45;6^16)', profile([45], 6, 16, 6)),
                  ('R45-type (45;0^16)', profile([45], 0, 16, 0))]:
        print(nm, 'excluded by', classify(P, RULES_ACC + RULES_CAND))
