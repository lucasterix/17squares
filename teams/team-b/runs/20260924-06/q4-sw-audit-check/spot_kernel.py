"""q4-sw-audit-check: spot check of audit item 4, Sturm / endpoint-root handling in the
master's rational_poly.py (byte copy in inputs/, sha256 checked).  Software test.

Every expected value comes from the checker's OWN construction (polynomials built as
products of known linear, quadratic-irrational and one irreducible-quartic factor),
compared with exact Q(sqrt d) arithmetic (ck_exact.py) or, for the quartic root
r4 = (1/8)^(1/4), by the exact monotone test 8 x^4 <> 1 for rational x >= 0.
Nothing is computed by Sturm sequences on the checker's side.

Focus: roots at sector endpoints (dyadic and non-dyadic, multiplicity 1-3), roots at
bisection midpoints, near-coincident roots, squarefree reduction, isolating-interval
endpoints never roots, count() at a root endpoint (assert), sign_at at roots via gcd,
cmp of the same root from different polynomials, between(), sort+dedup as in solve().

Replay: python spot_kernel.py   (writes SPOT_KERNEL.json, prints SPOT KERNEL PASS)
"""
from fractions import Fraction as F
from functools import cmp_to_key
import hashlib, json, pathlib, random, sys

HERE = pathlib.Path(__file__).resolve().parent
INP = HERE / 'inputs'
if hashlib.sha256((INP / 'rational_poly.py').read_bytes()).hexdigest() != \
        '67f6bb1ec3272a313e47a956fcab59b7ab73ba4a7c8a89e6b85299cec1f2c3c2':
    raise RuntimeError('rational_poly copy changed')
sys.path.insert(0, str(INP))
import rational_poly as RP                         # master kernel under test
from ck_exact import Q2, Z, req, pmul, peval, CheckError       # checker code

rng = random.Random(1717)
S2 = lambda a, b, d: Q2(F(a), F(b), d)
QUAD = {  # quadratic factor (ascending) -> its two roots (Q2)
    'A': ([1, -6, 7], [S2(F(3, 7), F(-1, 7), 2), S2(F(3, 7), F(1, 7), 2)]),
    'B': ([9, -82, 91], [S2(F(41, 91), F(-1, 91), 862), S2(F(41, 91), F(1, 91), 862)]),
    'C': ([-1, 0, 2], [S2(0, F(-1, 2), 2), S2(0, F(1, 2), 2)]),
    'E': ([1, -20, 21], [S2(F(10, 21), F(-1, 21), 79), S2(F(10, 21), F(1, 21), 79)]),
}
QUARTIC = [-1, 0, 0, 0, 8]          # 8q^4 - 1, irreducible over Q; positive real root r4
RATS = [F(0), F(1), F(1, 2), F(1, 3), F(2, 7), F(215159, 650128), F(5, 8), F(3, 4), F(1, 4), F(1, 8), F(3, 8),
        F(1, 3) + F(1, 10 ** 12), F(3, 5), F(9, 10)]


class R4:
    """the positive root of 8q^4 - 1 (about 0.5946)"""


def kcmp_rat(e, x):
    """sign(e - x) for an expected root e and rational x >= 0"""
    if isinstance(e, R4):
        req(x >= 0, 'R4 compare needs x >= 0')
        v = 8 * x ** 4 - 1
        return (v < 0) - (v > 0)
    return (e - x).sgn()


def kcmp(e1, e2):
    """exact sign(e1 - e2) for expected roots in [0,1]"""
    if isinstance(e1, R4) and isinstance(e2, R4):
        return 0
    if not isinstance(e1, R4) and not isinstance(e2, R4):
        if e1.b == 0 or e2.b == 0 or e1.d == e2.d:
            return (e1 - e2).sgn()
    if isinstance(e2, R4) and e1.b == 0:
        return -kcmp_rat(e2, e1.a)
    if isinstance(e1, R4) and e2.b == 0:
        return kcmp_rat(e1, e2.a)
    # different algebraic fields (never equal): exact bisection for a separating rational
    lo, hi = F(0), F(1)
    for _ in range(400):
        m = (lo + hi) / 2
        s1, s2 = kcmp_rat(e1, m), kcmp_rat(e2, m)
        req(s1 != 0 and s2 != 0, 'bisection hit a root')
        if s1 != s2:
            return (s1 > s2) - (s1 < s2)
        if s1 > 0:
            lo = m
        else:
            hi = m
    raise CheckError('no separation found')


def build(spec):
    """spec: list of (kind, value, multiplicity); returns (poly, distinct expected roots)"""
    p = [F(rng.choice([1, -2, 3, F(5, 7)]))]
    exp = []
    for kind, val, mult in spec:
        for _ in range(mult):
            if kind == 'r':
                p = pmul(p, [-val, 1])
            elif kind == 'q':
                p = pmul(p, QUAD[val][0])
            else:
                p = pmul(p, QUARTIC)
        if kind == 'r':
            exp.append(Q2(val))
        elif kind == 'q':
            exp += QUAD[val][1]
        else:
            exp.append(R4())
    return tuple(p), exp


def expected_inside(exp, lo, hi):
    out = []
    for e in exp:
        req(lo >= 0, 'intervals lie in [0,1]')
        if kcmp_rat(e, lo) > 0 and kcmp_rat(e, hi) < 0 and not any(kcmp(e, f) == 0 for f in out):
            out.append(e)
    return out


def locate(x, exp_in, p, ends):
    """map a returned root to the unique expected root it represents"""
    x = RP.value(x)
    if isinstance(x, F):
        hits = [e for e in exp_in if kcmp_rat(e, x) == 0]
    else:
        # the Root's own (squarefree, endpoint-reduced) polynomial must not vanish at its interval ends;
        # an end may coincide with the CALLER's endpoint lo/hi, a root of the original p that roots()
        # divided out -- that is correct (the isolating interval is open).
        req(peval(list(x.p), x.lo) != 0 and peval(list(x.p), x.hi) != 0, 'isolating endpoint is a root of Root.p')
        # an end may also be a root of p that roots() returned separately as an exact midpoint root
        for end in (x.lo, x.hi):
            req(peval(list(p), end) != 0 or end in ends, 'interior isolating end is a root of p')
        hits = [e for e in exp_in if kcmp_rat(e, x.lo) > 0 and kcmp_rat(e, x.hi) < 0]
    req(len(hits) == 1, 'returned root does not isolate exactly one expected root (%d)' % len(hits))
    return hits[0]


def main():
    st = {'roots_calls': 0, 'roots_found': 0, 'endpoint_root_cases': 0, 'sign_at_checks': 0, 'sign_at_zero': 0,
          'cmp_checks': 0, 'cmp_equal_cross_poly': 0, 'between_checks': 0, 'count_root_endpoint_raises': 0,
          'dedup_checks': 0}
    intervals = [(F(0), F(1)), (F(0), F(1, 3)), (F(1, 3), F(1, 2)), (F(2, 7), F(5, 8)), (F(1, 4), F(3, 4)),
                 (F(215159, 650128), F(1)), (F(0), F(215159, 650128)), (F(1, 8), F(3, 8)), (F(1, 2), F(9, 10))]
    specs = []
    for _ in range(260):
        spec = []
        for _ in range(rng.randint(1, 3)):
            u = rng.random()
            if u < 0.6:
                spec.append(('r', rng.choice(RATS), rng.randint(1, 3)))
            elif u < 0.9:
                spec.append(('q', rng.choice(sorted(QUAD)), rng.randint(1, 2)))
            elif not any(s[0] == '4' for s in spec):
                spec.append(('4', None, 1))
        # R4 is compared only with rationals: drop quadratics when the quartic is present
        if any(s[0] == '4' for s in spec):
            spec = [s for s in spec if s[0] != 'q']
        specs.append(spec)
    # structured endpoint cases: roots of multiplicity 1-3 exactly at both ends, plus midpoints
    specs += [[('r', F(1, 3), 3), ('r', F(1, 2), 2), ('q', 'A', 1)], [('r', F(0), 2), ('r', F(1), 3), ('r', F(1, 2), 1)],
              [('r', F(2, 7), 1), ('r', F(5, 8), 2), ('r', F(7, 16), 1), ('4', None, 1)],
              [('r', F(1, 4), 1), ('r', F(1, 2), 1), ('r', F(3, 4), 1), ('r', F(3, 8), 2)],
              [('r', F(1, 3), 1), ('r', F(1, 3) + F(1, 10 ** 12), 1)], [('q', 'E', 2), ('r', F(215159, 650128), 2)]]
    pool = []
    for spec in specs:
        p, exp = build(spec)
        for lo, hi in intervals:
            out = RP.roots(p, lo, hi)
            st['roots_calls'] += 1
            ein = expected_inside(exp, lo, hi)
            if any((kcmp_rat(e, lo) == 0 or kcmp_rat(e, hi) == 0) for e in exp):
                st['endpoint_root_cases'] += 1
            req(len(out) == len(ein), 'root count %d vs expected %d for spec %s on (%s,%s)' % (len(out), len(ein), spec, lo, hi))
            mapped = [locate(x, ein, p, (lo, hi) + tuple(RP.value(y) for y in out if isinstance(RP.value(y), F))) for x in out]
            for e1, e2 in zip(mapped, mapped[1:]):
                req(kcmp(e1, e2) < 0, 'returned roots not strictly increasing')
            for x in out:
                v = RP.value(x)
                req(not (isinstance(v, F) and v in (lo, hi)), 'endpoint returned as interior root')
            st['roots_found'] += len(out)
            for x, e in zip(out, mapped):
                pool.append((x, e, p))
                # sign_at against test polynomials with known sign at e
                tests = [(p, 0), ((F(0),), 0)]
                for r in rng.sample(RATS, 4):
                    tests.append(((-r, F(1)), kcmp_rat(e, r)))
                for t, want in tests:
                    got = RP.sign_at(RP.P(t), x)
                    req(got == want, 'sign_at mismatch')
                    st['sign_at_checks'] += 1
                    st['sign_at_zero'] += (want == 0)
                if not isinstance(RP.value(x), F):
                    req(RP.value(x).lo != RP.value(x).hi, 'degenerate interval')
    # count() with a root endpoint must refuse (assert-based guard)
    for p, lo, hi in [(RP.P([-1, 3]), F(1, 3), F(1)), (RP.P([F(-1, 2), 1]), F(0), F(1, 2))]:
        try:
            RP.count(p, lo, hi)
            raise RuntimeError('count at a root endpoint did not raise')
        except AssertionError:
            st['count_root_endpoint_raises'] += 1
    # cmp across representations (same root from different polynomials), between()
    rng.shuffle(pool)
    sub = pool[:500]
    for i in range(len(sub)):
        for j in range(i + 1, min(len(sub), i + 12)):
            (x, e1, _), (y, e2, _) = sub[i], sub[j]
            want = kcmp(e1, e2)
            got = RP.cmp(x, y)
            req(got == want, 'cmp mismatch')
            st['cmp_checks'] += 1
            st['cmp_equal_cross_poly'] += (want == 0 and sub[i][2] != sub[j][2])
            if want != 0:
                a, b, ea, eb = (x, y, e1, e2) if want < 0 else (y, x, e2, e1)
                m = RP.between(a, b)
                req(isinstance(m, F) and kcmp_rat(ea, m) < 0 and kcmp_rat(eb, m) > 0, 'between not strictly between')
                st['between_checks'] += 1
    # sort + dedup exactly as solve() does
    for k in range(60):
        chunk = rng.sample(pool, 25)
        ev = [c[0] for c in chunk]
        ev.sort(key=cmp_to_key(RP.cmp))
        uniq = []
        for q in ev:
            if not uniq or RP.cmp(q, uniq[-1]) != 0:
                uniq.append(q)
        distinct = []
        for c in chunk:
            if not any(kcmp(c[1], d) == 0 for d in distinct):
                distinct.append(c[1])
        req(len(uniq) == len(distinct), 'dedup count')
        st['dedup_checks'] += 1
    with open(HERE / 'SPOT_KERNEL.json', 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(json.dumps(st, indent=1) + '\n')
    print(json.dumps(st))
    print('SPOT KERNEL PASS')


if __name__ == '__main__':
    main()
