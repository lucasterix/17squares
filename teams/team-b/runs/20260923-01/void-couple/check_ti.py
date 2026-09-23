"""Exact checker for TI.tex (TEAM-B-R02-TRANSINT, worker void-couple, run 20260923-01).

Replay (from the repository root; Python 3.12 standard library only; never with -O):
    python teams/team-b/runs/20260923-01/void-couple/check_ti.py
Expected last line: VERDICT: PASS   (runtime about one minute)

All decisions use fractions.Fraction; floats appear only in printed summaries.
Inputs (committed bytes, sha256): struct-extremal/e1v_certificate.json at 8788a6b (e6198777...),
lp-branch/e1_rational_at_V.json at 532630f (80517f41...), both under teams/team-b/runs/20260922-01/.

C1  Theorem 1 (TI) on E1V and E1R for every orientation class and both edge directions:
    certificate, exact identity  sum_pieces actual = V^2 - 17,  per piece certified <= actual,
    the lemma n_F(sigma) <= floor|sigma| on every piece (asserted inside ti()), capacity slack.
C2  baseline: the empty family (every square is an obstacle) -- a pure measurement of the void.
C3  exact flex of E1V: free slide intervals of squares 13 and 4 along their edge direction u,
    exact flexed packings (admissible), invariance of the same-orientation (phi) certificate,
    axis-class vertical slack before/after, and the list of remaining unsaturated pieces.
C4  fault-line combination (Theorem 1 with a cut): band below the line with horizontal lines,
    vertical lines above it; exact hypothesis check and value, E1V and E1R.
C5  seeded randomized exact TESTS of Theorem 1 on random admissible mixed-orientation packings
    (random and lattice-snapped placements, with and without cuts) -- tests, not proofs.
C6  exact probe (illustration, not coverage): the 7 non-axis squares of E1V translated with the
    container shrunk to L = V - eps; capacity of the axis orientation with the fault line.
"""
import os
import random
import sys
import time
from fractions import Fraction as F

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ti_kernel import (V, fl, load_e1v, load_e1r, verts, admissible, classes, same_orientation, proj,
                       orient_dirs, ti, slide, free_slide_range, dot)

FAIL = []


def check(cond, msg):
    if not cond:
        FAIL.append(msg)
        print('   FAIL:', msg)
    return cond


def cls_name(sq, idx):
    q = sq[idx[0]]
    return f'{{{",".join(str(k) for k in idx)}}} (c,s)=({fl(q["c"], 4)},{fl(q["s"], 4)})'


def piece_summary(r, top=6):
    uns = [p for p in r['pieces'] if p['actual'] > p['cert']]
    uns.sort(key=lambda p: -(p['actual'] - p['cert']))
    sat = [p for p in r['pieces'] if p['actual'] == p['cert']]
    return uns, sat


# ----------------------------------------------------------------------------- C1
def c1(name, sq):
    print(f'C1  Theorem 1 on {name} (exact)')
    tot = V * V - 17
    assert check(admissible(sq, V), f'{name} admissible')
    out = {}
    for rep, idx in classes(sq):
        for lab, d in zip(('d1', 'd2'), orient_dirs(rep)):
            r = ti(sq, V, idx, d, record=True)
            check(r['actual'] == tot, f'{name} identity actual == V^2-17 for {idx} {lab}')
            check(all(p['cert'] <= p['actual'] for p in r['pieces']), f'{name} per-piece cert <= actual')
            slack = r['area'] - r['cert'] - len(idx)
            check(slack == tot - r['cert'], f'{name} slack identity')
            check(slack >= 0, f'{name} Corollary 2 (capacity >= |F|)')
            uns, sat = piece_summary(r)
            out[(tuple(idx), lab)] = r
            print(f'    class {cls_name(sq, idx)} lines || {lab}=({fl(d[0], 4)},{fl(d[1], 4)}): '
                  f'certified {fl(r["cert"])} = {fl(100 * r["cert"] / tot, 3)}% ; slack {fl(slack, 6)} ; '
                  f'pieces {len(r["pieces"])}, saturated {len(sat)}, unsaturated {len(uns)}')
            big = [p for p in uns if p['actual'] - p['cert'] > F(1, 10000)]
            for p in big[:4]:
                print(f'        unsaturated piece: w in ({fl(p["wa"], 6)},{fl(p["wb"], 6)}), |sigma| {fl(p["la"], 5)}..{fl(p["lb"], 5)}, '
                      f'n_F={p["nf"]}, actual {fl(p["actual"], 6)}, certified {fl(p["cert"], 6)}')
            if len(big) > 4:
                print(f'        ... {len(big) - 4} more unsaturated pieces with loss > 1e-4')
    return out


# ----------------------------------------------------------------------------- C2
def c2(name, sq):
    print(f'C2  baseline: empty family on {name} (pure measurement: every square an obstacle)')
    tot = V * V - 17
    res = {}
    for rep, idx in classes(sq):
        for lab, d in zip(('d1', 'd2'), orient_dirs(rep)):
            r = ti(sq, V, [], d)
            check(r['actual'] == tot, 'baseline identity')
            res[(rep, lab)] = r['cert']
            print(f'    lines || edges of class {cls_name(sq, idx)} {lab}: certified {fl(r["cert"])} = {fl(100 * r["cert"] / tot, 3)}%')
    return res


# ----------------------------------------------------------------------------- C3
def c3(sq):
    print('C3  exact flex of E1V (squares 13 and 4 slide along their edge direction u)')
    phi = [k for k in range(17) if same_orientation(sq[k], sq[0]['c'], sq[0]['s'])]
    axis = [k for k in range(17) if same_orientation(sq[k], sq[1]['c'], sq[1]['s'])]
    check(phi == [0, 3, 4, 5, 8, 13] and len(axis) == 10, 'E1V orientation classes')
    u = (sq[0]['c'], sq[0]['s'])
    v = (-u[1], u[0])
    for k in (13, 4):
        a, b = free_slide_range(sq, k, u, V)
        a2, b2 = free_slide_range(sq, k, v, V)
        print(f'    square {k}: free slide along u in [{fl(a, 6)}, {fl(b, 6)}] (exact end points), along v in [{fl(a2, 7)}, {fl(b2, 7)}]')
        check(a < -F(2, 100) and b > F(2, 100), f'square {k} slides by more than 0.02 both ways')
        for t in (a, b):
            S = list(sq)
            S[k] = slide(sq[k], t, u)
            check(admissible(S, V), f'end of slide range admissible (square {k})')
    a13, _ = free_slide_range(sq, 13, u, V)
    S1 = list(sq)
    S1[13] = slide(sq[13], a13, u)
    a4, _ = free_slide_range(S1, 4, u, V)
    S2 = list(S1)
    S2[4] = slide(S1[4], a4, u)
    e1, e2 = orient_dirs((sq[1]['c'], sq[1]['s']))
    base = {}
    for nm, S in (('E1V', sq), ('E1V, 13 slid to touch 9', S1), ('E1V, 13 then 4 slid left', S2)):
        check(admissible(S, V), f'{nm} admissible')
        vals = []
        for d in orient_dirs(u):
            r = ti(S, V, phi, d)
            vals.append(r['cert'])
        if not base:
            base['phi'] = vals
        check(vals == base['phi'], f'phi-class certificate invariant under the flex ({nm})')
        rv = ti(S, V, axis, e2, record=True)
        slack = rv['area'] - rv['cert'] - 10
        print(f'    {nm}: phi-class certificates {fl(vals[0], 6)}, {fl(vals[1], 6)} (exactly equal to E1V: {vals == base["phi"]}); '
              f'axis-class vertical certified {fl(rv["cert"], 6)}, slack {fl(slack, 6)}')
        if nm.startswith('E1V, 13 slid'):
            uns, _ = piece_summary(rv)
            # every remaining unsaturated piece is a V-inflation sliver: width <= 2e-5, or its length stays within
            # 5e-5 of an integer at one end (a component that would have integer length after deflation to U)
            ok = True
            for p in uns:
                width = p['wb'] - p['wa']
                near = min(abs(p['la'] - round(p['la'])), abs(p['lb'] - round(p['lb'])))
                if not (width <= F(2, 100000) or near <= F(5, 100000)):
                    ok = False
                    print('        non-sliver unsaturated piece:', fl(p['wa'], 6), fl(p['wb'], 6), fl(p['la'], 6), fl(p['lb'], 6))
            check(ok, 'after the flex every unsaturated piece is a V-inflation sliver')
            print(f'        {len(uns)} unsaturated pieces, total loss {fl(sum(p["actual"] - p["cert"] for p in uns), 6)}, all slivers: {ok}')
    return S1


# ----------------------------------------------------------------------------- C4
def fault_line(name, sq):
    axis = [k for k in range(17) if same_orientation(sq[k], sq[1]['c'], sq[1]['s'])]
    e1, e2 = orient_dirs((sq[1]['c'], sq[1]['s']))
    Ps = [verts(q) for q in sq]
    bottom = [2, 9, 12, 11]
    top_b = max(proj(Ps[k], e2)[1] for k in bottom)
    rest = min(proj(Ps[k], e2)[0] for k in axis if k not in bottom)
    check(top_b < rest, f'{name}: a fault line exists between the bottom row and the other axis squares')
    h = (top_b + rest) / 2
    for k in axis:
        t0, t1 = proj(Ps[k], e2)
        check(not (t0 < h < t1), f'{name}: fault line meets no axis-square interior ({k})')
    r1 = ti(sq, V, axis, e1, wrange=(F(-10), h), record=True)
    r2 = ti(sq, V, axis, e2, cut=h, keep='above', record=True)
    cert = r1['cert'] + r2['cert']
    act = r1['actual'] + r2['actual']
    tot = V * V - 17
    check(act == tot, f'{name}: fault-line pieces partition the void (identity)')
    print(f'    {name}: fault line t = {fl(h, 8)} (bottom-row top {fl(top_b, 8)}, next axis bottom {fl(rest, 8)}); '
          f'band certified {fl(r1["cert"], 6)} (actual {fl(r1["actual"], 6)}), above certified {fl(r2["cert"], 6)} '
          f'(actual {fl(r2["actual"], 6)}); total {fl(cert, 6)} = {fl(100 * cert / tot, 4)}%, uncertified {fl(tot - cert, 6)}')
    return cert, h


def c4():
    print('C4  fault-line combination (Theorem 1 with a cut, Remark 3)')
    out = {}
    for name, loader in (('E1V', load_e1v), ('E1R', load_e1r)):
        out[name] = fault_line(name, loader())
    return out


# ----------------------------------------------------------------------------- C5
PYTH = [(F(1), F(0)), (F(4, 5), F(3, 5)), (F(3, 5), F(4, 5)), (F(12, 13), F(5, 13)), (F(15, 17), F(8, 17)),
        (F(24, 25), F(7, 25)), (F(21, 29), F(20, 29))]


def rand_packing(rng, mode):
    L = F(rng.choice([4, 5, 6]))
    reps = rng.sample(PYTH, rng.choice([2, 3]))
    sq = []
    Ps = []

    def try_add(q):
        P = verts(q)
        if any(not (0 <= x <= L and 0 <= y <= L) for x, y in P):
            return False
        from ti_kernel import interiors_disjoint
        if any(not interiors_disjoint(P, R) for R in Ps):
            return False
        sq.append(q)
        Ps.append(P)
        return True
    if mode == 'lattice':
        c, s = reps[0]
        u, v = (c, s), (-s, c)
        base = (F(rng.randint(0, 40), 16), F(rng.randint(0, 40), 16))
        for i in range(-6, 7):
            shift = F(rng.randint(0, 8), 8) if rng.random() < 0.5 else F(0)
            for j in range(-6, 7):
                t, tp = F(i) + shift, F(j)
                cx = base[0] + t * u[0] + tp * v[0]
                cy = base[1] + t * u[1] + tp * v[1]
                if rng.random() < 0.8:
                    try_add(dict(i=len(sq), cx=cx, cy=cy, c=c, s=s))
    target = len(sq) + rng.randint(4, 12)
    for _ in range(1500):
        if len(sq) >= target:
            break
        c, s = rng.choice(reps)
        cx = F(rng.randint(8, int(L * 64) - 8), 64)
        cy = F(rng.randint(8, int(L * 64) - 8), 64)
        try_add(dict(i=len(sq), cx=cx, cy=cy, c=c, s=s))
    for k, q in enumerate(sq):
        q['i'] = k
    return L, sq


def c5(n_rand=60, seed=20260923):
    print('C5  randomized exact tests of Theorem 1 (tests, not proofs)')
    rng = random.Random(seed)
    stats = dict(packings=0, runs=0, pieces=0, saturated=0, cut_runs=0, max_squares=0)
    for it in range(n_rand):
        mode = 'lattice' if it % 2 == 0 else 'random'
        L, sq = rand_packing(rng, mode)
        if not sq:
            continue
        assert admissible(sq, L)
        stats['packings'] += 1
        stats['max_squares'] = max(stats['max_squares'], len(sq))
        tot = L * L - len(sq)
        for rep, idx in classes(sq):
            for d in orient_dirs(rep):
                r = ti(sq, L, idx, d, record=True)       # asserts the lemma on every piece
                check(r['actual'] == tot, 'random: identity')
                check(r['area'] - r['cert'] >= len(idx), 'random: capacity >= |F|')
                stats['runs'] += 1
                stats['pieces'] += len(r['pieces'])
                stats['saturated'] += sum(1 for p in r['pieces'] if p['cert'] == p['actual'] and p['nf'] > 0)
                # a random cut through a vertex of a non-family square, if it misses the family interiors
                others = [k for k in range(len(sq)) if k not in idx]
                if others:
                    k = rng.choice(others)
                    h = dot(d, rng.choice(verts(sq[k])))
                    if all(not (proj(verts(sq[j]), d)[0] < h < proj(verts(sq[j]), d)[1]) for j in idx):
                        ra = ti(sq, L, idx, d, cut=h, keep='above')
                        rb = ti(sq, L, idx, d, cut=h, keep='below')
                        check(ra['actual'] + rb['actual'] == tot, 'random: cut halves partition the void')
                        stats['cut_runs'] += 1
    print('    ', stats)
    check(stats['runs'] > 100 and stats['saturated'] > 100, 'C5 exercised the lemma on saturated components')


# ----------------------------------------------------------------------------- C6
def c6(h):
    print('C6  exact probe: capacity of the axis orientation with the fault line after shrinking the container')
    sq0 = load_e1v()
    axis = [k for k in range(17) if same_orientation(sq0[k], sq0[1]['c'], sq0[1]['s'])]
    tilted = [k for k in range(17) if k not in axis]
    e1, e2 = orient_dirs((sq0[1]['c'], sq0[1]['s']))

    def cap(obs, L, d, **kw):
        r = ti(obs, L, [], d, **kw)
        return r['area'] - r['cert']
    for eps in (F(1, 10000), F(1, 1000)):
        for (dx, dy) in ((-eps, -eps), (-eps, F(0))):
            L = V - eps
            obs = [dict(sq0[k], cx=sq0[k]['cx'] + dx, cy=sq0[k]['cy'] + dy) for k in tilted]
            if any(not (0 <= x <= L and 0 <= y <= L) for q in obs for x, y in verts(q)):
                continue
            hh = h + dy
            c_fault = cap(obs, L, e1, wrange=(F(-10), hh)) + cap(obs, L, e2, cut=hh, keep='above')
            c_vert = cap(obs, L, e2)
            print(f'    L = V - {fl(eps, 4)}, tilted squares moved by ({fl(dx, 4)},{fl(dy, 4)}), fault line at {fl(hh, 7)}: '
                  f'capacity with fault line - 10 = {fl(c_fault - 10, 6)}; vertical-only capacity - 10 = {fl(c_vert - 10, 6)}')


def main():
    t0 = time.time()
    e1v, e1r = load_e1v(), load_e1r()
    r1v = c1('E1V', e1v)
    r1r = c1('E1R', e1r)
    for key in r1v:
        check(key in r1r and abs(r1v[key]['cert'] - r1r[key]['cert']) < F(1, 10 ** 5), f'E1V/E1R agree for {key}')
    c2('E1V', e1v)
    c3(e1v)
    out4 = c4()
    c5()
    c6(out4['E1V'][1])
    print(f'time {time.time() - t0:.1f} s')
    print('VERDICT:', 'PASS' if not FAIL else f'FAIL ({len(FAIL)})')


if __name__ == '__main__':
    main()
