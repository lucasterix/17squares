"""q4-sw-audit-check: spot check of audit item 3 (full 8-axis disjunction retained)
and of the sector rows it depends on.  Software test of the master's code.

Master code used (byte copies in inputs/, sha256 checked): solver.make_rows,
solver.geometry_predicate, and solver.solve with make_rows temporarily replaced by
a recorder returning NO rows (so solve() only computes its own sector breaks and
returns at once; nothing is decided).  Everything else is the checker's own code.

Per random rational instance (frames in all four quadrants, unequal sides, moving
side != 1, boxes incl. segments and points):
 (a) the solver's sector breaks (recovered from the recorded midpoints) equal the
     checker's own breaks (rational zeros of n.u(theta(q)) on [0,1]);
 (b) VALUE identity, not just sign: for EVERY row, at every sample (q, centre),
     slack_row == (1+q^2) * own_gap, where own_gap is the checker's vertex-projection
     gap for that wall / box side / directed obstacle axis in the solver's row order.
     Per sector, >= 3 interior q and 3 affinely independent centres are included; the
     slack is affine in the centre and (1+q^2)*gap is a polynomial of degree <= 2 in q
     on an open sector, so for these instances this proves the row identities on
     every closed sector (endpoints by continuity, and checked directly);
 (c) geometry_predicate == AND(walls, box) and, per obstacle, OR of its 8 rows,
     on random and structured slack patterns;
 (d) power: rows of a WRONG sector must disagree somewhere.

Replay: python spot_rows.py   (ONE process; run under a hard 60 s cap;
writes SPOT_ROWS.json, prints SPOT ROWS PASS)
"""
from fractions import Fraction as F
import hashlib, json, pathlib, random, sys, time

HERE = pathlib.Path(__file__).resolve().parent
INP = HERE / 'inputs'
for f, h in (('solver.py', '81d4ea3dca14aa62e2f37e825b20674caf8014648b042bfc1bf1f0db52139590'),
             ('rational_poly.py', '67f6bb1ec3272a313e47a956fcab59b7ab73ba4a7c8a89e6b85299cec1f2c3c2')):
    if hashlib.sha256((INP / f).read_bytes()).hexdigest() != h:
        raise RuntimeError('input copy changed: ' + f)
sys.path.insert(0, str(INP))
import solver                                   # master code under test (byte copy)
from ck_exact import req, real_roots, peval     # checker code

rng = random.Random(7_17_2026)


def rfrac(lo, hi, den):
    return lo + (hi - lo) * F(rng.randint(0, den), den)


def rframe():
    if rng.random() < 0.25:
        c, s = F(1), F(0)
    else:
        m, n = rng.randint(1, 9), rng.randint(2, 11)
        t = F(min(m, n), max(m, n)) if m != n else F(1, 3)
        c, s = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
    for _ in range(rng.randint(0, 3)):
        c, s = -s, c
    return c, s


def own_breaks(frames):
    out = {F(0), F(1)}
    for c, s in frames:
        for n in ((c, s), (-s, c)):
            for r in real_roots([n[0], 2 * n[1], -n[0]]):     # n.(D u(theta)) as a polynomial in q
                req(r.b == 0, 'irrational break')
                if 0 <= r.a <= 1:
                    out.add(r.a)
    return sorted(out)


def solver_breaks(obstacles, L, a, box):
    """Run solve() with make_rows replaced by a recorder returning no rows."""
    mids = []
    real = solver.make_rows
    solver.make_rows = lambda obs, L_, a_, mid, box_: (mids.append(mid), [])[1]
    try:
        data = {'L': str(L), 'moving_side': str(a), 'obstacles': obstacles}
        if box is not None:
            data['centre_box'] = [str(v) for v in box]
        res = solver.solve(data)
    finally:
        solver.make_rows = real
    req(res['status'] == 'infeasible' and res['stats']['sectors'] == len(mids), 'recorder run')
    b = [F(0)]
    for m in mids:
        b.append(2 * m - b[-1])
    req(b[-1] == 1, 'breaks do not end at 1')
    return b


def corners(c, u, k):
    h = k / 2
    return [(c[0] + i * h * u[0] - j * h * u[1], c[1] + i * h * u[1] + j * h * u[0]) for i in (-1, 1) for j in (-1, 1)]


def own_gaps(obs, L, a, box, q, z):
    """Gaps in the solver's row order (rational q, rational centre)."""
    D = 1 + q * q
    u = ((1 - q * q) / D, 2 * q / D)
    v = (-u[1], u[0])
    mv = corners(z, u, a)
    xs = [p[0] for p in mv]
    ys = [p[1] for p in mv]
    g = [min(xs), L - max(xs), min(ys), L - max(ys)]
    if box is not None:
        x0, x1, y0, y1 = box
        g += [z[0] - x0, x1 - z[0], z[1] - y0, y1 - z[1]]
    for (p, uo, k) in obs:
        vo = (-uo[1], uo[0])
        ob = corners(p, uo, k)
        for n in ((-uo[0], -uo[1]), uo, (-vo[0], -vo[1]), vo, u, v, (-u[0], -u[1]), (-v[0], -v[1])):
            g.append(min(n[0] * w[0] + n[1] * w[1] for w in ob) - max(n[0] * w[0] + n[1] * w[1] for w in mv))
    return g


def row_slacks(rows, q, z):
    return [peval(r[2], q) - peval(r[0], q) * z[0] - peval(r[1], q) * z[1] for r in rows]


def own_predicate(groups, bits, m):
    if not all(b for g, b in zip(groups, bits) if g < 0):
        return False
    return all(any(b for g, b in zip(groups, bits) if g == i) for i in range(m))


def main():
    t0 = time.monotonic()
    st = {'instances': 0, 'sectors': 0, 'samples': 0, 'endpoint_samples': 0, 'row_value_checks': 0,
          'zero_gap_rows': 0, 'contact_samples': 0, 'branch_bit_vectors': 0, 'predicate_patterns': 0,
          'wrong_sector_value_mismatches': 0, 'wrong_sector_checks': 0}
    for it in range(36):
        m = rng.randint(1, 3)
        L = F(rng.choice([3, 4, 5]))
        a = F(rng.choice([1, F(3, 4), F(5, 4), F(1, 2)]))
        objs, obs = [], []
        for _ in range(m):
            c, s = rframe()
            k = F(rng.choice([1, F(1, 2), F(2, 3), F(3, 2)]))
            p = (rfrac(0, L, 40), rfrac(0, L, 40))
            objs.append({'x': str(p[0]), 'y': str(p[1]), 'cos': str(c), 'sin': str(s), 'side': str(k)})
            obs.append((p, (c, s), k))
        box = None
        r = rng.random()
        if r < 0.5:
            x0, y0 = rfrac(0, L, 40), rfrac(0, L, 40)
            w = F(0) if r < 0.15 else rfrac(0, 1, 8)
            hgt = F(0) if r < 0.25 else rfrac(0, 1, 8)
            box = (x0, x0 + w, y0, y0 + hgt)
        own_b = own_breaks([o[1] for o in obs])
        sol_b = solver_breaks(objs, L, a, box)
        req(own_b == sol_b, 'breaks differ: own %s solver %s' % (own_b, sol_b))
        sectors = list(zip(sol_b, sol_b[1:]))
        sobs = [solver.parse_square(o) for o in objs]
        rows_by = [solver.make_rows(sobs, L, a, (lo + hi) / 2, box) for lo, hi in sectors]
        for rows in rows_by:
            tags = [(r[3], r[4]) for r in rows]
            want = [(-1, 'left'), (-1, 'right'), (-1, 'bottom'), (-1, 'top')]
            if box is not None:
                want += [(-1, 'box_left'), (-1, 'box_right'), (-1, 'box_bottom'), (-1, 'box_top')]
            for i in range(m):
                want += [(i, 'fixed')] * 4 + [(i, 'rotating')] * 4
            req(tags == want, 'row layout/grouping differs')
        for si, (lo, hi) in enumerate(sectors):
            st['sectors'] += 1
            qs = [lo, hi, (lo + hi) / 2, lo + (hi - lo) / 5, lo + (hi - lo) * F(4, 7), lo + (hi - lo) * F(11, 13)]
            for q in qs:
                D = 1 + q * q
                u = ((1 - q * q) / D, 2 * q / D)
                cz = [(F(0), F(0)), (F(1), F(0)), (F(0), F(1))] + [(rfrac(0, L, 60), rfrac(0, L, 60)) for _ in range(3)]
                # exact contact centres: gap 0 along a random directed branch of a random obstacle
                for _ in range(3):
                    j = rng.randrange(m)
                    p, uo, k = obs[j]
                    vo = (-uo[1], uo[0])
                    ns = [(-uo[0], -uo[1]), uo, (-vo[0], -vo[1]), vo, u, (-u[1], u[0]), (-u[0], -u[1]), (u[1], -u[0])]
                    n = ns[rng.randrange(8)]
                    hm = max(n[0] * w[0] + n[1] * w[1] for w in corners((F(0), F(0)), u, a))
                    ho = min(n[0] * w[0] + n[1] * w[1] for w in corners(p, uo, k))
                    tau = rfrac(-1, 1, 6)
                    s_ = ho - hm        # n.z = ho - hm  ->  directed gap exactly 0
                    cz.append((s_ * n[0] - tau * n[1], s_ * n[1] + tau * n[0]))
                    st['contact_samples'] += 1
                gaps_cache = {}
                for z in cz:
                    g = own_gaps(obs, L, a, box, q, z)
                    use = [si]
                    if q == lo and si > 0:
                        use.append(si - 1)
                    if q == hi and si + 1 < len(sectors):
                        use.append(si + 1)
                    if len(use) > 1:
                        st['endpoint_samples'] += 1
                    for rs in use:
                        sl = row_slacks(rows_by[rs], q, z)
                        req(len(sl) == len(g), 'row count')
                        for idx, (x, y) in enumerate(zip(sl, g)):
                            req(x == D * y, 'VALUE MISMATCH inst %d sector %d rows-of %d q=%s z=%s row %d: %s vs %s'
                                % (it, si, rs, q, z, idx, x, D * y))
                            st['row_value_checks'] += 1
                            st['zero_gap_rows'] += (y == 0)
                        bits = [x >= 0 for x in sl]
                        groups = [r[3] for r in rows_by[rs]]
                        req(solver.geometry_predicate(rows_by[rs], bits, m) == own_predicate(groups, bits, m),
                            'predicate differs')
                        st['branch_bit_vectors'] += m
                    st['samples'] += 1
                    # power: rows of a wrong sector at an interior q
                    if lo < q < hi and len(sectors) > 1:
                        wrong = (si + 1) % len(sectors)
                        sl = row_slacks(rows_by[wrong], q, z)
                        st['wrong_sector_checks'] += 1
                        st['wrong_sector_value_mismatches'] += any(x != D * y for x, y in zip(sl, g))
        # (c) predicate on random and structured patterns
        rows = rows_by[0]
        groups = [r[3] for r in rows]
        pats = [[True] * len(rows), [False] * len(rows)]
        for i in range(m):
            for keep in range(8):          # exactly one branch of obstacle i true, all else true
                pats.append([not (g == i) or (idx - groups.index(i) == keep) for idx, g in enumerate(groups)])
            pats.append([g != i for g in groups])  # obstacle i has no branch
        pats += [[rng.random() < 0.7 for _ in rows] for _ in range(200)]
        for bits in pats:
            req(solver.geometry_predicate(rows, bits, m) == own_predicate(groups, bits, m), 'predicate pattern')
            st['predicate_patterns'] += 1
        st['instances'] += 1
    req(st['wrong_sector_value_mismatches'] > 0, 'power check detected nothing')
    st['seconds_display_only'] = round(time.monotonic() - t0, 2)
    with open(HERE / 'SPOT_ROWS.json', 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(json.dumps(st, indent=1) + '\n')
    print(json.dumps(st))
    print('SPOT ROWS PASS')


if __name__ == '__main__':
    main()
