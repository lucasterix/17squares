"""rotarc-audit-check addendum v2 (B-20260924-010 rev 3, queue revision 19).

Compares Team B's item-7 finding (rotarc-audit/AUDIT.md at b4c1bb59) with the
master's versioned repair (research/master/quartic-complexity-20260924/ at
1a66aa9b / 7acccd2e).  Exact Fractions only, explicit raises (never run with
-O; no assert carries load).  Writes addendum_item7_v2_out.json with LF.

Replay:
    python addendum_item7_v2.py        expected last line: ADDENDUM_ITEM7_V2 PASS

Parts
  Q1  Explicit constants behind the master's and Team B's counts (exact
      integers, m = 0..200): event polynomials, sign queries as written,
      sorting comparisons, and the incremental-sweep total.
  Q2  Wording point W1 on BIT_COMPLEXITY.tex line 91 ("a gcd decides whether
      the value is zero"): exact counterexample to the literal rule
      "nontrivial gcd(p, r) => p(alpha) = 0", and the repaired rule (Sturm
      count of the gcd on alpha's isolating interval), with rational and
      irrational alpha.
  Q3  Team B's supplementary sweep claim (not adopted by the master):
      exact differential test of the incremental sweep against the
      procedure as written (predicate evaluated at every event and at one
      rational sample of every open cell), on seeded instances with double,
      triple and quadruple roots, roots shared by several rows, identically
      zero rows and isolated feasible events.  Two deliberately wrong sweeps
      (no multiplicity parity; vanishing rows not counted at the event) are
      negative controls and must disagree somewhere.
This is an abstract row model (rows = univariate polynomials with rational
roots, grouped into 4 wall rows and 8 rows per obstacle).  It tests the sweep
bookkeeping only; it does not re-derive the geometric reduction.
"""
from fractions import Fraction as F
from functools import cmp_to_key
from pathlib import Path
import json
import random
import sys

HERE = Path(__file__).resolve().parent
OUT = {'script': 'addendum_item7_v2.py', 'python': sys.version.split()[0]}


def need(cond, msg):
    if not cond:
        raise RuntimeError('ADDENDUM CHECK FAILED: ' + msg)


def clog2(n):
    """ceil(log2(n)) for integer n >= 1, exact."""
    if n < 1:
        raise RuntimeError('clog2 domain')
    return (n - 1).bit_length()


# ------------------------------------------------------------------ Q1
def q1_constants():
    rows = []
    for m in range(0, 201):
        N = 8 * m + 4                    # boundary lines = rows per pair
        S = m + 1                        # open sectors (<= m interior splits)
        P = N * (N - 1) // 2             # line pairs per sector
        polys = S * P * N                # event polynomials (upper bound)
        R = 4 * N                        # roots per pair (degree <= 4 each)
        pts = 2 * R + 1                  # events + open cells per pair
        signq = S * P * pts * N          # predicate at every point, as written
        cmpq = S * P * (R * max(1, clog2(R)))   # merge-sort comparisons
        sweep = S * P * (N + R + R * max(1, clog2(R)))  # init + incidences + sort
        M = m + 1
        L = max(1, clog2(m + 2))
        need(P <= 32 * M * M, 'pairs bound m=%d' % m)
        need(polys <= 256 * M ** 4, 'poly bound m=%d' % m)
        need(signq <= 16640 * M ** 5, 'sign-query bound m=%d' % m)
        need(cmpq <= 32 * 224 * M ** 4 * L, 'comparison bound m=%d' % m)
        need(sweep <= 32 * 264 * M ** 4 * L, 'sweep bound m=%d' % m)
        if m in (0, 1, 2, 5, 10, 16, 50, 100, 200):
            rows.append({'m': m, 'event_polys': polys, 'sign_queries_as_written': signq,
                         'sort_comparisons': cmpq, 'sweep_total': sweep,
                         'signq_over_M5': str(F(signq, M ** 5)),
                         'sweep_over_M4logM': str(F(sweep, M ** 4 * L))})
    OUT['Q1'] = {
        'explicit_bounds_checked_m_0_to_200': [
            'pairs <= 32(m+1)^2', 'event polynomials <= 256(m+1)^4',
            'sign queries as written <= 16640(m+1)^5',
            'sort comparisons <= 7168(m+1)^4 ceil(log2(m+2))',
            'sweep total <= 8448(m+1)^4 ceil(log2(m+2))'],
        'samples': rows}


# ------------------------------------------------------------------ polynomials
def trim(p):
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return p


def pmul(a, b):
    if not a or not b:
        return []
    out = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return trim(out)


def pdivmod(a, b):
    a, b = trim(a), trim(b)
    if not b:
        raise RuntimeError('division by zero polynomial')
    q = [F(0)] * max(0, len(a) - len(b) + 1)
    r = list(a)
    while len(r) >= len(b) and r:
        c = r[-1] / b[-1]
        k = len(r) - len(b)
        q[k] = c
        for i, y in enumerate(b):
            r[i + k] -= c * y
        r = trim(r)
    return trim(q), r


def pgcd(a, b):
    a, b = trim(a), trim(b)
    while b:
        _, r = pdivmod(a, b)
        a, b = b, r
    if not a:
        return []
    lc = a[-1]
    return [x / lc for x in a]


def pderiv(a):
    return trim([i * a[i] for i in range(1, len(a))])


def peval(a, t):
    v = F(0)
    for c in reversed(a):
        v = v * t + c
    return v


def sturm_seq(p):
    seq = [trim(p), pderiv(p)]
    while seq[-1]:
        _, r = pdivmod(seq[-2], seq[-1])
        seq.append([-x for x in r])
    return [s for s in seq if s]


def variations(seq, t):
    vals = [peval(s, t) for s in seq]
    vals = [v for v in vals if v != 0]
    return sum(1 for x, y in zip(vals, vals[1:]) if (x > 0) != (y > 0))


def count_roots_open(p, a, b):
    """Distinct real roots of p in (a, b); a, b must not be roots of p."""
    if peval(p, a) == 0 or peval(p, b) == 0:
        raise RuntimeError('Sturm endpoint is a root')
    s = sturm_seq(p)
    return variations(s, a) - variations(s, b)


# ------------------------------------------------------------------ Q2
def q2_gcd_wording():
    cases = []

    def run(name, r, p, a, b, truth_zero, alpha_note):
        need(count_roots_open(r, a, b) == 1, name + ': interval does not isolate alpha')
        g = pgcd(p, r)
        literal = len(g) >= 2           # literal rule: nontrivial gcd => zero
        repaired = len(g) >= 2 and count_roots_open(g, a, b) == 1
        need(repaired == truth_zero, name + ': repaired rule wrong')
        rec = {'case': name, 'alpha': alpha_note, 'interval': [str(a), str(b)],
               'gcd_degree': len(g) - 1, 'literal_rule_says_zero': literal,
               'repaired_rule_says_zero': repaired, 'truth_zero': truth_zero,
               'literal_rule_wrong': literal != truth_zero}
        cases.append(rec)
        return rec

    # r = (4q-1)(4q-3), p = 4q-3
    r1 = pmul([F(-1), F(4)], [F(-3), F(4)])
    p1 = [F(-3), F(4)]
    need(peval(p1, F(1, 4)) == -2, 'p1(1/4)')
    a = run('rational alpha=1/4', r1, p1, F(0), F(1, 2), False, '1/4')
    need(a['literal_rule_wrong'], 'counterexample 1 must defeat the literal rule')
    # sign by a rational point of a root-free interval of p1 inside (0, 1/2)
    need(count_roots_open(p1, F(0), F(1, 2)) == 0 and peval(p1, F(1, 8)) < 0, 'sign p1 at 1/4')
    run('rational alpha=3/4', r1, p1, F(1, 2), F(1), True, '3/4')
    need(peval(p1, F(3, 4)) == 0, 'p1(3/4)')
    # r = (9q^2-2)(4q-1), p = 9q^2-2; roots sqrt(2)/3 ~ 0.4714 and 1/4
    r2 = pmul([F(-2), F(0), F(9)], [F(-1), F(4)])
    p2 = [F(-2), F(0), F(9)]
    b = run('rational alpha=1/4, irrational common root', r2, p2, F(0), F(3, 8), False, '1/4')
    need(b['literal_rule_wrong'], 'counterexample 2 must defeat the literal rule')
    run('irrational alpha=sqrt(2)/3', r2, p2, F(7, 16), F(1, 2), True, 'sqrt(2)/3')
    OUT['Q2'] = {'cases': cases,
                 'conclusion': 'literal "gcd decides" is insufficient when gcd(p,r) has a root other '
                               'than alpha; the lemma-level rule (gcd plus Sturm count on alpha\'s '
                               'isolating interval) is correct on all four cases'}


# ------------------------------------------------------------------ Q3
GRID = [F(j, 12) for j in range(1, 12)]


def make_row(rng):
    """Return (coeffs, roots_in_sector{root: mult}) or (None, {}) for identically zero."""
    if rng.random() < 0.07:
        return None, {}
    deg_left = 4
    roots = {}
    for _ in range(rng.choice([0, 1, 1, 2, 2, 3])):
        if deg_left == 0:
            break
        rt = rng.choice(GRID)
        mult = rng.choice([1, 1, 2, 2, 3, 4])
        mult = min(mult, deg_left)
        roots[rt] = roots.get(rt, 0) + mult
        deg_left -= mult
    c = F(rng.choice([-3, -2, -1, 1, 2, 3]))
    poly = [c]
    for rt, mult in roots.items():
        for _ in range(mult):
            poly = pmul(poly, [-rt, F(1)])
    extra = rng.choice(['none', 'none', 'q2+1', 'q-2', 'q-1', 'q'])
    if extra == 'q2+1' and deg_left >= 2:
        poly = pmul(poly, [F(1), F(0), F(1)])
    elif extra == 'q-2' and deg_left >= 1:
        poly = pmul(poly, [F(-2), F(1)])
    elif extra == 'q-1' and deg_left >= 1:
        poly = pmul(poly, [F(-1), F(1)])       # root at the sector endpoint 1
    elif extra == 'q' and deg_left >= 1:
        poly = pmul(poly, [F(0), F(1)])        # root at the sector endpoint 0
    return poly, roots


def make_instance(rng, m):
    rows = [make_row(rng) for _ in range(4 + 8 * m)]
    owner = ['W'] * 4 + [j for j in range(m) for _ in range(8)]
    return rows, owner


def crafted_instances():
    """Isolated feasible event at a double root, shared by a wall and an obstacle row."""
    half = F(1, 2)
    dbl = pmul([-half, F(1)], [-half, F(1)])           # (q-1/2)^2 >= 0
    neg = [F(-1)]
    pos = [F(1)]
    rows = [(dbl, {half: 2}), (neg, {}), (neg, {}), (neg, {})]
    rows += [(dbl, {half: 2})] + [(pos, {})] * 7
    inst1 = (rows, ['W'] * 4 + [0] * 8)
    # triple root sign change shared by three rows, and an identically zero row
    trip = pmul(pmul([-half, F(1)], [-half, F(1)]), [-half, F(1)])   # (q-1/2)^3
    rows2 = [(trip, {half: 3}), (neg, {}), (neg, {}), (None, {})]
    rows2 += [([-x for x in trip], {half: 3})] + [(pos, {})] * 7
    rows2 += [(dbl, {half: 2})] + [(pos, {})] * 7
    inst2 = (rows2, ['W'] * 4 + [0] * 8 + [1] * 8)
    return [inst1, inst2]


class Counter:
    def __init__(self):
        self.cmp = 0


def as_written(rows, owner, m):
    """Evaluate the complete predicate at every event and one sample per open cell."""
    events = set()
    for poly, roots in rows:
        if poly is None:
            continue
        for rt in roots:
            if 0 < rt < 1:
                events.add(rt)
    ev = sorted(events)
    cuts = [F(0)] + ev + [F(1)]
    points = []
    for i in range(len(cuts) - 1):
        points.append(('cell', (cuts[i] + cuts[i + 1]) / 2))
        if i + 1 < len(cuts) - 1:
            points.append(('event', cuts[i + 1]))
    vals = []
    queries = 0
    for kind, t in points:
        wall_ok = True
        obst = [False] * m
        for (poly, _), who in zip(rows, owner):
            if poly is None:
                sat = True
            else:
                queries += 1
                sat = peval(poly, t) <= 0
            if who == 'W':
                wall_ok = wall_ok and sat
            else:
                obst[who] = obst[who] or sat
        vals.append((kind, t, wall_ok and all(obst)))
    return vals, queries, len(ev)


def sweep(rows, owner, m, variant='correct'):
    """Incremental sweep with per-obstacle satisfied counts and a zero counter."""
    ctr = Counter()
    occ = []
    for idx, (poly, roots) in enumerate(rows):
        if poly is None:
            continue
        for rt, mult in roots.items():
            if 0 < rt < 1:
                occ.append((rt, idx, mult))

    def cmp(x, y):
        ctr.cmp += 1
        return -1 if x[0] < y[0] else (1 if x[0] > y[0] else 0)

    occ.sort(key=cmp_to_key(cmp))
    groups = []
    for o in occ:
        if groups and groups[-1][0] == o[0]:       # equality known from the comparisons
            groups[-1][1].append((o[1], o[2]))
        else:
            groups.append((o[0], [(o[1], o[2])]))
    ev = [g[0] for g in groups]
    cuts = [F(0)] + ev + [F(1)]
    queries = 0
    sign = []
    first = (cuts[0] + cuts[1]) / 2
    for poly, _ in rows:
        if poly is None:
            sign.append(0)                           # identically zero: always satisfied
        else:
            queries += 1
            v = peval(poly, first)
            if v == 0:
                raise RuntimeError('cell sample is a root')
            sign.append(1 if v > 0 else -1)
    cnt = [0] * m
    wall_bad = 0
    for s, who in zip(sign, owner):
        sat = s <= 0
        if who == 'W':
            wall_bad += 0 if sat else 1
        elif sat:
            cnt[who] += 1
    zero = sum(1 for c in cnt if c == 0)
    vals = [('cell', first, wall_bad == 0 and zero == 0)]
    updates = 0
    for gi, (rt, inc) in enumerate(groups):
        # predicate at the event: vanishing rows are satisfied there (closed rows)
        d_wall = 0
        d_cnt = {}
        for idx, _ in inc:
            updates += 1
            if variant == 'no_event_credit':
                continue
            if sign[idx] > 0:
                who = owner[idx]
                if who == 'W':
                    d_wall -= 1
                else:
                    d_cnt[who] = d_cnt.get(who, 0) + 1
        z_ev = zero - sum(1 for j, d in d_cnt.items() if cnt[j] == 0 and d > 0)
        vals.append(('event', rt, wall_bad + d_wall == 0 and z_ev == 0))
        # next open cell: odd multiplicity flips the sign, even keeps it
        for idx, mult in inc:
            flip = (mult % 2 == 1) if variant != 'no_parity' else True
            if not flip:
                continue
            who = owner[idx]
            old_sat = sign[idx] <= 0
            sign[idx] = -sign[idx]
            new_sat = sign[idx] <= 0
            if who == 'W':
                wall_bad += (0 if new_sat else 1) - (0 if old_sat else 1)
            else:
                before = cnt[who]
                cnt[who] += (1 if new_sat else 0) - (1 if old_sat else 0)
                if before == 0 and cnt[who] > 0:
                    zero -= 1
                elif before > 0 and cnt[who] == 0:
                    zero += 1
        mid = (cuts[gi + 1] + cuts[gi + 2]) / 2
        vals.append(('cell', mid, wall_bad == 0 and zero == 0))
    return vals, {'initial_sign_queries': queries, 'incidences': updates,
                  'comparisons': ctr.cmp, 'rows': len(rows)}


def q3_sweep():
    rng = random.Random(20260924)
    insts = crafted_instances()
    ms = []
    for k in range(1500):
        m = k % 5
        insts.append(make_instance(rng, m))
    stats = {'instances': 0, 'points_compared': 0, 'feasible_points': 0,
             'isolated_feasible_events': 0, 'instances_with_mult_ge2_root': 0,
             'instances_with_shared_root': 0, 'instances_with_zero_row': 0,
             'neg_no_parity_disagreements': 0, 'neg_no_event_credit_disagreements': 0}
    for rows, owner in insts:
        m = sum(1 for w in owner if w != 'W') // 8
        ms.append(m)
        ref, q_aw, nev = as_written(rows, owner, m)
        got, ops = sweep(rows, owner, m)
        need(len(ref) == len(got), 'point count mismatch')
        for (k1, t1, v1), (k2, t2, v2) in zip(ref, got):
            need(k1 == k2 and t1 == t2, 'point order mismatch')
            need(v1 == v2, 'sweep disagrees with as-written at %s %s' % (k1, t1))
        stats['instances'] += 1
        stats['points_compared'] += len(ref)
        stats['feasible_points'] += sum(1 for r in ref if r[2])
        for i, (kind, t, v) in enumerate(ref):
            if kind == 'event' and v and not ref[i - 1][2] and not ref[i + 1][2]:
                stats['isolated_feasible_events'] += 1
        mults = [mu for _, roots in rows for rt, mu in roots.items() if 0 < rt < 1]
        if any(mu >= 2 for mu in mults):
            stats['instances_with_mult_ge2_root'] += 1
        allr = [rt for poly, roots in rows if poly is not None for rt in roots if 0 < rt < 1]
        if len(allr) != len(set(allr)):
            stats['instances_with_shared_root'] += 1
        if any(poly is None for poly, _ in rows):
            stats['instances_with_zero_row'] += 1
        N = len(rows)
        need(q_aw <= (2 * nev + 1) * N, 'as-written query bound')
        need(ops['incidences'] <= 4 * N, 'incidence bound')
        need(ops['initial_sign_queries'] <= N, 'initial query bound')
        R = ops['incidences']
        need(ops['comparisons'] <= max(1, R * max(1, clog2(max(R, 1)))), 'sort comparison bound')
        for variant, key in (('no_parity', 'neg_no_parity_disagreements'),
                             ('no_event_credit', 'neg_no_event_credit_disagreements')):
            bad, _ = sweep(rows, owner, m, variant)
            if any(a[2] != b[2] for a, b in zip(ref, bad)):
                stats[key] += 1
    need(stats['isolated_feasible_events'] >= 1, 'no isolated feasible event exercised')
    need(stats['instances_with_mult_ge2_root'] >= 100, 'too few multiple roots')
    need(stats['instances_with_shared_root'] >= 100, 'too few shared roots')
    need(stats['instances_with_zero_row'] >= 100, 'too few identically zero rows')
    need(stats['neg_no_parity_disagreements'] >= 1, 'negative control (parity) has no teeth')
    need(stats['neg_no_event_credit_disagreements'] >= 1, 'negative control (event credit) has no teeth')
    stats['m_histogram'] = {str(k): ms.count(k) for k in sorted(set(ms))}
    stats['seed'] = 20260924
    stats['note'] = ('roots are drawn from an 11-point grid, so these instances test sweep '
                     'correctness and the per-instance operation bounds only, not asymptotics; '
                     'the asymptotic counts are proved in the addendum text with Q1 constants')
    OUT['Q3'] = stats


def main():
    q1_constants()
    q2_gcd_wording()
    q3_sweep()
    OUT['result'] = 'PASS'
    with open(HERE / 'addendum_item7_v2_out.json', 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(OUT, fh, indent=1, sort_keys=True)
        fh.write('\n')
    print(json.dumps({'Q2_literal_rule_wrong_cases':
                      sum(1 for c in OUT['Q2']['cases'] if c['literal_rule_wrong']),
                      'Q3': {k: OUT['Q3'][k] for k in ('instances', 'points_compared',
                                                        'isolated_feasible_events',
                                                        'neg_no_parity_disagreements',
                                                        'neg_no_event_credit_disagreements')}}))
    print('ADDENDUM_ITEM7_V2 PASS')


if __name__ == '__main__':
    main()
