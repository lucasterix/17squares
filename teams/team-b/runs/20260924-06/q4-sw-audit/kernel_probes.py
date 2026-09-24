"""q4-sw-audit: targeted probes of the master's exact kernel rational_poly.py (item 4).

Software test of the master's code (imports rational_poly.py from the byte copy in
run/).  Every expected value is computed by the auditor's own code (own_exact.py:
exact rationals and Q(sqrt d)), never by rational_poly itself.
Probes: multiplicities, endpoint roots, Sturm with root endpoints (guard must raise),
coincident representations (different polynomials, rational vs non-dyadic Root),
shared factors outside the isolating interval, zero/constant polynomials, close
roots and between(), large-height (E1V) polynomials, gcd, and randomized
roots/count/sign_at against own exact answers.  Deterministic seed.

Replay: python kernel_probes.py   (writes KERNEL_PROBES.json; prints KERNEL PROBES PASS)
"""
from fractions import Fraction as F
from functools import cmp_to_key
import json, pathlib, random, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'run'))
import rational_poly as RP                         # master code under audit (byte copy)
from own_exact import Ext, E, pev, need, AuditError

rng = random.Random(4417)
log = []


def mulpoly(*fs):
    out = [F(1)]
    for f in fs:
        r = [F(0)] * (len(out) + len(f) - 1)
        for i, x in enumerate(out):
            for j, y in enumerate(f):
                r[i + j] += x * y
        out = r
    return tuple(out)


def lin(r):
    return (-F(r), F(1))


def match_roots(out, expected, tag):
    """out: list from RP.roots; expected: sorted list of Ext (distinct).  Checks the
    returned objects represent exactly the expected values, in order."""
    need(len(out) == len(expected), '%s: count %d vs %d' % (tag, len(out), len(expected)))
    for o, e in zip(out, expected):
        v = RP.value(o)
        if isinstance(v, F):
            need(E(v).cmp(e) == 0, '%s: rational %s != %s' % (tag, v, e))
        else:
            need(e.cmp(E(v.lo)) > 0 and e.cmp(E(v.hi)) < 0, '%s: expected root not in interval' % tag)
            need(pev(v.p, e).sign() == 0, '%s: Root.p does not vanish at expected root' % tag)
            # exactly one root of v.p in (lo,hi) is asserted by Root itself
    log.append({'probe': tag, 'roots': len(out), 'ok': True})


def sqrt2(a, b):
    return Ext(F(a), F(b), 2)


def main():
    Q7 = (F(1), F(-6), F(7))                       # 7q^2-6q+1, roots (3 -+ sqrt2)/7
    r_minus, r_plus = sqrt2(F(3, 7), F(-1, 7)), sqrt2(F(3, 7), F(1, 7))
    # K1 multiplicities and endpoint roots on [0,1]
    p = mulpoly(lin(F(1, 3)), lin(F(1, 3)), lin(F(1, 2)), lin(0), lin(1), Q7)
    exp = sorted([E(F(1, 3)), E(F(1, 2)), r_minus, r_plus], key=cmp_to_key(lambda a, b: a.cmp(b)))
    match_roots(RP.roots(p, F(0), F(1)), exp, 'K1 multiplicity+endpoints [0,1]')
    # K2 sub-interval whose endpoints are roots
    p2 = mulpoly(lin(F(1, 3)), lin(F(1, 2)), lin(F(2, 5)), Q7)
    match_roots(RP.roots(p2, F(1, 3), F(1, 2)), [E(F(2, 5))], 'K2 endpoints are roots')
    # K3 Sturm count guard at a root endpoint must raise, not return a wrong count
    raised = False
    try:
        RP.count(p2, F(1, 3), F(1, 2))
    except AssertionError:
        raised = True
    need(raised, 'K3 count() accepted a root endpoint')
    log.append({'probe': 'K3 count() raises on root endpoint', 'ok': True})
    # K4 coincident representations
    a = RP.roots(Q7, F(0), F(1))
    b = RP.roots(mulpoly(Q7, lin(F(1, 3)), lin(-2)), F(0), F(1))
    b_irr = [x for x in b if not isinstance(RP.value(x), F) or RP.value(x) != F(1, 3)]
    need(len(a) == 2 and len(b) == 3, 'K4 counts')
    third = [x for x in b if RP.cmp(x, F(1, 3)) == 0]
    need(len(third) == 1, 'K4 rational 1/3 represented once')
    need(RP.cmp(a[0], b[0]) == 0 and RP.cmp(a[1], b[2]) == 0 and RP.cmp(a[0], a[1]) < 0, 'K4 coincident cmp')
    ev = sorted(a + b, key=cmp_to_key(RP.cmp))
    uniq = []
    for q in ev:
        if not uniq or RP.cmp(q, uniq[-1]) != 0:
            uniq.append(q)
    need(len(uniq) == 3, 'K4 dedup')
    # non-dyadic rational as Root, never made exact by bisection
    r13 = RP.roots(mulpoly(lin(F(1, 3)), lin(F(3, 4))), F(0), F(1))
    x13 = [x for x in r13 if RP.cmp(x, F(1, 2)) < 0][0]
    need(RP.cmp(x13, F(1, 3)) == 0 and RP.sign_at((F(-1), F(3)), x13) == 0, 'K4 rational vs Root')
    need(RP.sign_at(lin(F(3, 4)), x13) == -1, 'K4 shared factor outside interval')
    log.append({'probe': 'K4 coincident representations / non-dyadic rational Root', 'ok': True})
    # K5 shared factor whose common root lies outside the isolating interval
    r = RP.roots(mulpoly(lin(F(1, 5)), lin(F(4, 5))), F(0), F(1))
    need(len(r) == 2, 'K5 count')
    need(RP.sign_at(lin(F(4, 5)), r[0]) == -1 and RP.sign_at(lin(F(1, 5)), r[1]) == 1, 'K5 signs')
    need(RP.sign_at(lin(F(1, 5)), r[0]) == 0 and RP.sign_at(lin(F(4, 5)), r[1]) == 0, 'K5 zeros')
    log.append({'probe': 'K5 shared factor outside interval', 'ok': True})
    # K6 zero and constant polynomials
    need(RP.roots((F(0),), F(0), F(1)) == [] and RP.roots((F(5),), F(0), F(1)) == [], 'K6 roots')
    need(RP.sign_at((F(0),), a[0]) == 0 and RP.sign_at((F(-2),), a[0]) == -1, 'K6 sign_at')
    g = RP.gcdp((F(0),), mulpoly(lin(2), lin(3)))
    need(g == RP.P(mulpoly(lin(2), lin(3))), 'K6 gcd(0,p) = monic p')
    log.append({'probe': 'K6 zero/constant polynomials', 'ok': True})
    # K7 close roots and between()
    eps = F(1, 10 ** 15)
    rr = RP.roots(mulpoly(lin(F(1, 3)), lin(F(1, 3) + eps), (F(-1), F(0), F(3))), F(0), F(1))
    need(len(rr) == 3, 'K7 count')
    mid = RP.between(rr[0], rr[1])
    need(isinstance(mid, F) and F(1, 3) < mid < F(1, 3) + eps, 'K7 between strict')
    need(RP.cmp(rr[2], F(1, 2)) > 0 and RP.cmp(rr[2], F(3, 5)) < 0, 'K7 sqrt(1/3)')
    log.append({'probe': 'K7 close roots / between', 'ok': True})
    # K8 large height (E1V frame) quadratic n_x(1-q^2)+2 n_y q
    c, s = F(320868544865, 501219115393), F(385050618168, 501219115393)
    for n in ((c, s), (-s, c)):
        poly = (n[0], 2 * n[1], -n[0])
        exp = sorted([E(x) for x in ((n[1] + 1) / n[0], (n[1] - 1) / n[0]) if 0 < x < 1],
                     key=cmp_to_key(lambda u, v: u.cmp(v)))
        match_roots(RP.roots(poly, F(0), F(1)), exp, 'K8 E1V-height quadratic')
    # K9 gcd
    need(RP.gcdp(RP.P(mulpoly(lin(F(1, 3)), lin(F(1, 3)), lin(2))), RP.P(mulpoly(lin(F(1, 3)), lin(-5))))
         == RP.P(lin(F(1, 3))), 'K9 gcd')
    log.append({'probe': 'K9 gcd', 'ok': True})
    # K10-K12 randomized: roots / count / sign_at against own exact values
    nrand = 0
    for _ in range(400):
        facs, vals = [], []
        for _ in range(rng.randint(0, 3)):
            x = F(rng.randint(0, 24), rng.choice([6, 7, 8, 12, 24]))
            facs.append(lin(x)); vals.append(E(x))
            if rng.random() < 0.3:
                facs.append(lin(x))                     # repeated root
        if rng.random() < 0.6:                          # quadratic with irrational roots in (0,1)?
            cq = F(rng.randint(1, 9), rng.randint(1, 9))
            d = rng.choice([2, 3, 5, 6, 7, 10])
            rad = F(rng.randint(1, 5), rng.randint(6, 30))
            # (q - cq)^2 - rad^2 d
            facs.append((cq * cq - rad * rad * d, -2 * cq, F(1)))
            vals += [Ext(cq, rad, d), Ext(cq, -rad, d)]
        if not facs:
            continue
        p = mulpoly(*facs)
        lo = F(rng.randint(0, 12), 12); hi = lo + F(rng.randint(1, 12), 12)
        inside = []
        for v in vals:
            if v.cmp(E(lo)) > 0 and v.cmp(E(hi)) < 0 and all(v.cmp(w) != 0 for w in inside):
                inside.append(v)
        inside.sort(key=cmp_to_key(lambda u, v: u.cmp(v)))
        out = RP.roots(p, lo, hi)
        match_roots(out, inside, 'K10 random')
        log.pop()
        # count() on the squarefree part at non-root endpoints
        if all(v.cmp(E(lo)) != 0 and v.cmp(E(hi)) != 0 for v in vals):
            sqf = RP.divrem(RP.P(p), RP.gcdp(RP.P(p), RP.derivative(RP.P(p))))[0]
            need(RP.count(sqf, lo, hi) == len(inside), 'K11 Sturm count')
        # sign_at of random low-degree test polynomials at each returned root
        for o, v in zip(out, inside):
            for _ in range(3):
                t = tuple(F(rng.randint(-6, 6), rng.randint(1, 5)) for _ in range(rng.randint(1, 4)))
                if rng.random() < 0.3 and len(facs) > 0:
                    t = mulpoly(t, facs[rng.randrange(len(facs))])
                need(RP.sign_at(RP.P(t), o) == pev(t, v).sign(), 'K12 sign_at')
        nrand += 1
    log.append({'probe': 'K10-K12 randomized roots/count/sign_at', 'instances': nrand, 'ok': True})
    with open(HERE / 'KERNEL_PROBES.json', 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(json.dumps({'probes': log}, indent=2) + '\n')
    for x in log:
        print(x)
    print('KERNEL PROBES PASS')


if __name__ == '__main__':
    main()
