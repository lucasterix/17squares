"""adv_audit.py -- exact audit checks for TEAM-B-R02-TRANSINT (adversary void-couple-adv).

Replay (repository root, Python 3.12 standard library, never with -O):
    python teams/team-b/runs/20260923-01/void-couple-adv/adv_audit.py
Last line: ADV VERDICT: ALL CHECKS PASS  (or the list of failed checks)

Uses only adv_kernel.py (own code, same directory); does not import the producer's code.
A1 per class/direction on E1V and E1R; A2 empty family; A3 exact flex; A4 fault line; A6 probe.
"""
import os
import sys
import time
from fractions import Fraction as Fr

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from adv_kernel import (V, FAILS, ok, f, load_e1v, load_e1r, verts, axes, dot, proj, int_disjoint,
                        admissible, same_or, classes, translate, ti, merge)


def dirs(rep):
    c, s = rep
    return {'d1': (c, s), 'd2': (-s, c)}


def run_class(name, sq, L, fam, d, label, **kw):
    r = ti(sq, L, fam, d, **kw)
    ok(not r['viol'], f'{name} {label}: no violation of Theorem 1 (a)/(b) on any piece {r["viol"][:2]}')
    ok(all(p['cert'] <= p['act'] for p in r['pieces']), f'{name} {label}: certified <= actual on every piece')
    return r


def A1(name, sq):
    print(f'A1  {name}: admissibility, classes, Theorem 1 per class and direction (H empty)')
    tot = V * V - 17
    ok(admissible(sq, V), f'{name} exactly admissible at L = V')
    cls = classes(sq)
    print('    classes:', cls)
    res = {}
    for idx in cls:
        rep = (sq[idx[0]][2], sq[idx[0]][3])
        for lab, d in dirs(rep).items():
            r = run_class(name, sq, V, idx, d, f'class {idx} {lab}')
            ok(r['act'] == tot, f'{name} {idx} {lab}: sum of actual = V^2-17 exactly')
            ok(r['free'] == V * V - (17 - len(idx)), f'{name} {idx} {lab}: int sum|sigma| = V^2 - #nonF')
            slack = r['cap'] - r['count']
            ok(r['count'] == len(idx) and slack == tot - r['cert'] and slack >= 0,
               f'{name} {idx} {lab}: slack identity, >= 0')
            m = merge(r['pieces'])
            uns = [p for p in m if p['act'] > p['cert']]
            res[(tuple(idx), lab)] = r
            print(f'    {str(idx):28s} {lab} d=({f(d[0], 4)},{f(d[1], 4)}): cert {f(r["cert"], 5)} = '
                  f'{f(100 * r["cert"] / tot, 2)}%  slack {f(slack, 6)}  raw pieces {len(r["pieces"])}, '
                  f'merged {len(m)}, unsaturated merged {len(uns)}')
    return res


def A2(name, sq):
    print(f'A2  {name}: empty family (pure measurement)')
    tot = V * V - 17
    out = {}
    for idx in classes(sq):
        rep = (sq[idx[0]][2], sq[idx[0]][3])
        for lab, d in dirs(rep).items():
            r = run_class(name, sq, V, [], d, f'empty family, dirs of {idx} {lab}')
            ok(r['act'] == tot, 'baseline identity')
            out[(tuple(idx), lab)] = r['cert']
            print(f'    lines || {lab} of class {idx}: cert {f(r["cert"], 5)} = {f(100 * r["cert"] / tot, 2)}%')
    return out


def slide_range(sq, k, u, L):
    """maximal interval [lo,hi] containing 0 of t with sq[k] + t*u admissible (others fixed); blockers."""
    A = sq[k]
    PA = verts(A)
    lo = hi = None
    lob = hib = 'wall'
    for (x, y) in PA:
        for coord, uc in ((x, u[0]), (y, u[1])):
            if uc != 0:
                t1, t2 = (0 - coord) / uc, (L - coord) / uc
                t1, t2 = min(t1, t2), max(t1, t2)
                if lo is None or t1 > lo:
                    lo, lob = t1, 'wall'
                if hi is None or t2 < hi:
                    hi, hib = t2, 'wall'
    for j, B in enumerate(sq):
        if j == k:
            continue
        PB = verts(B)
        I0 = I1 = None                  # open interval of t with overlapping interiors
        empty = False
        for a in axes(A) + axes(B):
            a0, a1 = proj(PA, a)
            b0, b1 = proj(PB, a)
            au = dot(a, u)
            if au == 0:
                if not (a0 < b1 and b0 < a1):
                    empty = True
                continue
            p, q = (b0 - a1) / au, (b1 - a0) / au
            p, q = min(p, q), max(p, q)
            I0 = p if I0 is None else max(I0, p)
            I1 = q if I1 is None else min(I1, q)
        if empty or I0 is None or I0 >= I1:
            continue
        ok(not (I0 < 0 < I1), f'square {k} overlaps {j} at t=0')
        if 0 <= I0 < hi:
            hi, hib = I0, j
        if lo < I1 <= 0:
            lo, lob = I1, j
    return lo, hi, lob, hib


def A3(sq):
    print('A3  exact flex of E1V (squares 13 and 4 along u = edge direction of square 0)')
    tot = V * V - 17
    phi = [k for k in range(17) if same_or(sq[k], sq[0][2], sq[0][3])]
    axis = [k for k in range(17) if same_or(sq[k], sq[1][2], sq[1][3])]
    ok(phi == [0, 3, 4, 5, 8, 13], f'phi class {phi}')
    ok(len(axis) == 10, f'axis class {axis}')
    u = (sq[0][2], sq[0][3])
    v = (-u[1], u[0])
    for k in (13, 4):
        a, b, ab, bb = slide_range(sq, k, u, V)
        a2, b2, ab2, bb2 = slide_range(sq, k, v, V)
        print(f'    square {k}: along u [{f(a, 7)} (blocked by {ab}), {f(b, 7)} (blocked by {bb})]; '
              f'along u-perp [{f(a2, 8)} ({ab2}), {f(b2, 8)} ({bb2})]')
        for t in (a, b):
            S = list(sq)
            S[k] = translate(sq[k], t, u)
            ok(admissible(S, V), f'square {k} slid by end point {f(t)} admissible')
            eps = Fr(1, 10 ** 12) * (1 if t > 0 else -1)
            S[k] = translate(sq[k], t + eps, u)
            ok(not admissible(S, V), f'square {k} slid 1e-12 past end point is inadmissible')
        ok(max(abs(a2), abs(b2)) <= Fr(2, 10 ** 5), f'square {k} blocked to 2e-5 along u-perp')
    a13, _, blk, _ = slide_range(sq, 13, u, V)
    S1 = list(sq)
    S1[13] = translate(sq[13], a13, u)
    a4, _, blk4, _ = slide_range(S1, 4, u, V)
    S2 = list(S1)
    S2[4] = translate(S1[4], a4, u)
    print(f"    E1V': 13 slid by {f(a13, 7)} (blocker {blk}); E1V'': 4 then slid by {f(a4, 7)} (blocker {blk4})")
    out = {}
    base = None
    for nm, S in (('E1V', sq), ("E1V'", S1), ("E1V''", S2)):
        ok(admissible(S, V), f'{nm} admissible')
        vals = [ti(S, V, phi, d)['cert'] for d in (u, v)]
        if base is None:
            base = vals
        ok(vals == base, f'{nm}: phi certificates exactly equal to E1V')
        ax = dirs((sq[1][2], sq[1][3]))
        rv = run_class(nm, S, V, axis, ax['d2'], 'axis vertical')
        ok(rv['act'] == tot, f'{nm} identity')
        slack = rv['cap'] - 10
        m = merge(rv['pieces'])
        uns = [p for p in m if p['act'] > p['cert']]
        uns.sort(key=lambda p: -(p['act'] - p['cert']))
        out[nm] = (S, rv, uns)
        print(f'    {nm}: phi certs {f(vals[0], 6)} / {f(vals[1], 6)}; axis vertical cert {f(rv["cert"], 6)} '
              f'({f(100 * rv["cert"] / tot, 4)}%), slack {f(slack, 6)}; merged unsaturated pieces {len(uns)}, '
              f'raw unsaturated {sum(1 for p in rv["pieces"] if p["act"] > p["cert"])}')
        for p in uns[:6]:
            print(f'        loss {f(p["act"] - p["cert"], 7)}  w in ({f(p["wa"], 6)},{f(p["wb"], 6)}) width '
                  f'{f(p["wb"] - p["wa"], 7)} |sigma| in [{f(p["minlen"], 6)},{f(p["maxlen"], 6)}] n_F={p["nf"]} '
                  f'bounds {p["lid"]}-{p["rid"]}')
        raw_uns = [p for p in rv['pieces'] if p['act'] > p['cert']]
        if nm == 'E1V':
            # TI.tex Sec. 2: only unsaturated piece with loss > 1e-4 is the floor slot under 13, x in (2.00002, 2.13004)
            big = [p for p in raw_uns if p['act'] - p['cert'] > Fr(1, 10 ** 4)]
            ok(len(big) == 1, f'E1V axis vertical: exactly one raw unsaturated piece with loss > 1e-4 ({len(big)})')
            for p in big:
                x0, x1 = -p['wb'], -p['wa']
                ok(p['lid'] == ('C', 'L') and p['rid'] == ('O', 13, 'L') and p['nf'] == 0, 'floor slot bounded by floor and 13')
                # x where the floor-to-13 length equals 1 (length affine in w on the piece)
                wone = p['wa'] + (1 - p['ga']) * (p['wb'] - p['wa']) / (p['gb'] - p['ga'])
                print(f'        floor slot: x in ({f(x0, 5)},{f(x1, 5)}), length 1 at x = {f(-wone, 5)}, '
                      f'loss {f(p["act"] - p["cert"], 6)}, n_F {p["nf"]}')
        if nm == "E1V'":
            ok(len(raw_uns) == 31, f"E1V': 31 raw unsaturated pieces ({len(raw_uns)})")
            bad = []
            for p in raw_uns:
                width = p['wb'] - p['wa']
                near = min(abs(p['ga'] - round(p['ga'])), abs(p['gb'] - round(p['gb'])))
                if not (width <= Fr(2, 10 ** 5) or near <= Fr(5, 10 ** 5)):
                    bad.append(p)
            ok(not bad, f"E1V': every unsaturated piece has width <= 2e-5 or an end length within 5e-5 of an integer")
            thin = sum(1 for p in raw_uns if p['wb'] - p['wa'] <= Fr(2, 10 ** 5))
            maxloss = max(p['act'] - p['cert'] for p in raw_uns)
            print(f"        sliver criterion: {len(raw_uns)} raw unsaturated pieces, {thin} of width <= 2e-5, "
                  f"{len(raw_uns) - thin} near-integer at an end; max loss per piece {f(maxloss, 7)}; failures {len(bad)}")
    return out


def A7(sq):
    """descriptive breakdowns of TI.tex Sec. 2 ('Region-by-region'), phi class."""
    print('A7  phi-class breakdowns (TI.tex Sec. 2 descriptive numbers)')
    phi = [0, 3, 4, 5, 8, 13]
    u = (sq[0][2], sq[0][3])
    v = (-u[1], u[0])
    r = ti(sq, V, phi, v)       # lines || u-perp
    slabs = {}
    for p in r['pieces']:
        slabs.setdefault((p['wa'], p['wb']), []).append(p)
    m2 = m2s = a2s = c2s = Fr(0)
    for (wa, wb), ps in slabs.items():
        if sum(p['nf'] for p in ps) == 2:
            m2 += wb - wa
            fam = [p for p in ps if p['nf'] > 0]
            if all(p['act'] == p['cert'] for p in fam):      # the components holding the chords are saturated
                m2s += wb - wa
                a2s += sum(p['act'] for p in fam)
                c2s += sum(p['cert'] for p in fam)
    z_act = sum(p['act'] for p in r['pieces'] if p['nf'] == 0 and max(p['ga'], p['gb']) >= 1)
    z_cert = sum(p['cert'] for p in r['pieces'] if p['nf'] == 0 and max(p['ga'], p['gb']) >= 1)
    o_act = sum(p['act'] for p in r['pieces'] if p['nf'] == 1 and p['act'] > p['cert'])
    o_cert = sum(p['cert'] for p in r['pieces'] if p['nf'] == 1 and p['act'] > p['cert'])
    print(f'    lines || u-perp: w-measure with two phi chords {f(m2, 4)}, chord components saturated on {f(m2s, 4)} '
          f'(their actual {f(a2s, 5)} = cert {f(c2s, 5)}); n_F=0 components reaching length >= 1: actual {f(z_act, 5)}, '
          f'cert {f(z_cert, 5)}; unsaturated n_F=1: actual {f(o_act, 5)}, cert {f(o_cert, 5)}')
    r = ti(sq, V, phi, u)       # lines || u
    sat = sum(p['act'] for p in r['pieces'] if p['nf'] >= 2 and p['act'] == p['cert'])
    out = {}
    for k in (2, 3):
        out[k] = (sum(p['act'] for p in r['pieces'] if p['nf'] == k and p['act'] > p['cert']),
                  sum(p['cert'] for p in r['pieces'] if p['nf'] == k and p['act'] > p['cert']))
    mx = max((max(p['ga'], p['gb']) for p in r['pieces'] if p['nf'] == 3), default=0)
    print(f'    lines || u: saturated pieces with n_F >= 2 actual {f(sat, 5)}; unsaturated n_F=2 actual {f(out[2][0], 5)} '
          f'cert {f(out[2][1], 5)}; n_F=3 actual {f(out[3][0], 5)} cert {f(out[3][1], 5)}; max |sigma| with n_F=3 {f(mx, 4)}')


def fault_setup(sq):
    axis = [k for k in range(17) if same_or(sq[k], sq[1][2], sq[1][3])]
    ax = dirs((sq[1][2], sq[1][3]))
    e2 = ax['d2']
    bottom = [2, 9, 12, 11]
    tb = max(proj(verts(sq[k]), e2)[1] for k in bottom)
    rb = min(proj(verts(sq[k]), e2)[0] for k in axis if k not in bottom)
    return axis, ax, tb, rb


def A4(name, sq):
    tot = V * V - 17
    axis, ax, tb, rb = fault_setup(sq)
    ok(tb < rb, f'{name}: gap between bottom-row tops and other axis bottoms')
    h = (tb + rb) / 2
    ok(all(not (proj(verts(sq[k]), ax['d2'])[0] < h < proj(verts(sq[k]), ax['d2'])[1]) for k in axis),
       f'{name}: fault line meets no axis interior')
    ok((-ax['d1'][1], ax['d1'][0]) == ax['d2'], 'n(d1) = d2, so the w-range (-inf, h) is the band below the line')
    r1 = run_class(name, sq, V, axis, ax['d1'], 'band', wrange=(Fr(-100), h))
    r2 = run_class(name, sq, V, axis, ax['d2'], 'above', cut=(h, 'le'))
    ok(r1['act'] + r2['act'] == tot, f'{name}: band + above partition the void')
    ok(r1['count'] == 4 and r2['count'] == 6, f'{name}: counts 4 below, 6 above ({r1["count"]}, {r2["count"]})')
    cert = r1['cert'] + r2['cert']
    slack = r1['cap'] + r2['cap'] - 10
    ok(slack == tot - cert and slack >= 0, f'{name}: fault slack identity and >= 0')
    ok(r1['cap'] >= 4 and r2['cap'] >= 6, f'{name}: separate capacities >= counts')
    # Prop. 9 says the uncertified 0.000332 consists of inflation slivers: apply the same criterion as Prop. 7(ii)
    uns = [p for r in (r1, r2) for p in r['pieces'] if p['act'] > p['cert']]
    bad = [p for p in uns if not (p['wb'] - p['wa'] <= Fr(2, 10 ** 5) or
                                  min(abs(p['ga'] - round(p['ga'])), abs(p['gb'] - round(p['gb']))) <= Fr(5, 10 ** 5))]
    ok(not bad, f'{name}: fault-line unsaturated pieces all satisfy the sliver criterion ({len(bad)} do not)')
    print(f'    {name}: fault-line unsaturated raw pieces {len(uns)}, sliver criterion failures {len(bad)}, '
          f'max loss per piece {f(max(p["act"] - p["cert"] for p in uns), 7)}')
    print(f'    {name}: h = {f(h, 9)} (bottom tops {f(tb, 9)}, next bottoms {f(rb, 9)}); band cert {f(r1["cert"], 6)} '
          f'(slack {f(r1["cap"] - 4, 6)}), above cert {f(r2["cert"], 6)} (slack {f(r2["cap"] - 6, 6)}); total '
          f'{f(cert, 6)} = {f(100 * cert / tot, 4)}%, uncertified {f(tot - cert, 6)}')
    return h, cert, r1, r2


def A6(sq0, h):
    print('A6  exact probe: 7 tilted squares translated, container L = V - eps, axis capacity')
    axis = [k for k in range(17) if same_or(sq0[k], sq0[1][2], sq0[1][3])]
    tilted = [k for k in range(17) if k not in axis]
    ax = dirs((sq0[1][2], sq0[1][3]))
    res = []
    for eps in (Fr(1, 10000), Fr(1, 1000)):
        for (dx, dy) in ((-eps, -eps), (-eps, Fr(0))):
            L = V - eps
            obs = [(q[0] + dx, q[1] + dy, q[2], q[3]) for q in (sq0[k] for k in tilted)]
            inside = all(0 <= x <= L and 0 <= y <= L for q in obs for x, y in verts(q))
            disj = all(int_disjoint(obs[i], obs[j]) for i in range(7) for j in range(i + 1, 7))
            if not inside:
                print(f'    eps {f(eps, 4)} shift ({f(dx, 4)},{f(dy, 4)}): tilted squares NOT inside -> probe void')
                res.append((eps, dx, dy, None, None))
                continue
            hh = h + dy
            band = ti(obs, L, [], ax['d1'], wrange=(Fr(-100), hh))
            above = ti(obs, L, [], ax['d2'], cut=(hh, 'le'))
            vert = ti(obs, L, [], ax['d2'])
            cf, cv = band['cap'] + above['cap'] - 10, vert['cap'] - 10
            # can ANY square of the axis orientation lie in [0,L]^2 below the line {d2.z = hh}?  Its d2-range
            # [m, m+1] needs m >= min of d2.z over the container, so this is possible only if hh - 1 >= that min.
            e2 = ax['d2']
            cmin = min(dot(e2, p) for p in ((0, 0), (L, 0), (0, L), (L, L)))
            room = hh - 1 >= cmin
            # the same probe with the fault line left at the unshifted h (bottom row on the floor still possible)
            band0 = ti(obs, L, [], ax['d1'], wrange=(Fr(-100), h))
            above0 = ti(obs, L, [], ax['d2'], cut=(h, 'le'))
            cf0 = band0['cap'] + above0['cap'] - 10
            print(f'    eps {f(eps, 4)} shift ({f(dx, 4)},{f(dy, 4)}), inside {inside}, disjoint {disj}: '
                  f'fault capacity - 10 = {f(cf, 6)} (band {f(band["cap"], 6)}, above {f(above["cap"], 6)}); '
                  f'vertical-only capacity - 10 = {f(cv, 6)}')
            print(f'        fault line at {f(hh, 7)}: an axis square fits below it: {room}; '
                  f'with the line kept at h = {f(h, 7)}: fault capacity - 10 = {f(cf0, 6)}')
            res.append((eps, dx, dy, cf, cv, room, cf0))
    return res


def main():
    t0 = time.time()
    e1v, e1r = load_e1v(), load_e1r()
    r1v = A1('E1V', e1v)
    r1r = A1('E1R', e1r)
    for key, r in r1v.items():
        rr = r1r.get(key)
        ok(rr is not None and abs(r['cert'] - rr['cert']) < Fr(1, 10 ** 5), f'E1V/E1R agree to 1e-5 for {key}')
    A2('E1V', e1v)
    A3(e1v)
    print('A4  fault line')
    hv = A4('E1V', e1v)[0]
    A4('E1R', e1r)
    A6(e1v, hv)
    A7(e1v)
    print(f'time {time.time() - t0:.1f} s')
    print('ADV VERDICT:', 'ALL CHECKS PASS' if not FAILS else f'{len(FAILS)} FAILED: {FAILS[:5]}')


if __name__ == '__main__':
    main()
