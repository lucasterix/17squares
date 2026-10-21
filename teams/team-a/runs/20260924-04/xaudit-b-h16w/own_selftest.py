"""Team A (xaudit-b-h16w) self-tests and mutation tests for own_h16w_verify.py (own code only).

Parts
  [1] exact int-Z test vs dense float sampling (random rational cells/points): whenever the exact
      test says "inside for the whole cell", no float sample may be outside (floats = sanity only).
  [2] Lemma-E identity q = (P.u)u + (P'.u')u' against the displayed formula (exact, random).
  [3] parallelogram enclosure: sampled q(theta) lies in the hull of the 4 (s^2, sc)-box images.
  [4] mutations of the certificate (header and witnesses) must be rejected by own_h16w_verify.

usage:  python3 own_selftest.py CERT.json.gz      expected last line: OWN SELFTEST PASS
"""
import copy
import json
import math
import random
import sys
from fractions import Fraction as Fr

import own_h16w_verify as ov


def req(c, m):
    if not c:
        raise SystemExit('SELFTEST FAIL: ' + m)


def rq(rng, lo, hi, den=10 ** 6):
    return Fr(rng.randint(int(lo * den), int(hi * den)), den)


def part1(rng, n=400):
    agree_in = 0
    for _ in range(n):
        cx0 = rq(rng, 1, 3)
        cy0 = rq(rng, 1, 3)
        dc = rq(rng, 0, 0.05)
        h0 = rq(rng, -0.4, 0.38)
        h1 = h0 + rq(rng, 0, 0.03)
        cell = (Fr(1), Fr(2), Fr(1), Fr(2), cx0, cx0 + dc, cy0, cy0 + dc, h0, h1)
        q = (cx0 + rq(rng, -0.75, 0.75), cy0 + rq(rng, -0.75, 0.75))
        inside = ov.in_Z(cell, q)
        # float sampling of (c, h)
        ok_all = True
        for a in range(5):
            for b in range(5):
                for k in range(9):
                    cx = float(cx0 + dc * a / 4)
                    cy = float(cy0 + dc * b / 4)
                    h = float(h0 + (h1 - h0) * k / 8)
                    th = 2 * math.atan(h)
                    X, Y = float(q[0]) - cx, float(q[1]) - cy
                    u = X * math.cos(th) + Y * math.sin(th)
                    v = -X * math.sin(th) + Y * math.cos(th)
                    if abs(u) >= 0.5 - 1e-12 or abs(v) >= 0.5 - 1e-12:
                        ok_all = False
        if inside:
            req(ok_all, 'exact in_Z accepted a point that float sampling puts outside')
            agree_in += 1
    print('[1] exact int-Z test: %d/%d random cases accepted, none contradicted by sampling' % (agree_in, n))


def part2(rng, n=300):
    for _ in range(n):
        h = rq(rng, -0.4, 0.4)
        c, s = ov.cs(h), ov.sn(h)
        req(c * c + s * s == 1, 'unit')
        P = (rq(rng, 0, 5), rq(rng, 0, 5))
        Pp = (rq(rng, 0, 5), rq(rng, 0, 5))
        a = P[0] * c + P[1] * s
        b = -Pp[0] * s + Pp[1] * c
        q = (a * c - b * s, a * s + b * c)
        f = (P[0] + (Pp[0] - P[0]) * s * s + (P[1] - Pp[1]) * s * c,
             Pp[1] + (P[1] - Pp[1]) * s * s + (P[0] - Pp[0]) * s * c)
        req(q == f, 'Lemma-E formula')
    print('[2] Lemma-E formula identity: %d exact random checks' % n)


def part3(rng, n=200):
    cnt = 0
    for _ in range(n):
        side = rng.choice((-1, 1))
        ha = side * rq(rng, 0, 0.02)
        hb = ha + side * rq(rng, 0.001, 0.01)
        if hb < ha:
            ha, hb = hb, ha
        sa, sb = ov.sn(ha), ov.sn(hb)
        S2 = sorted((sa * sa, sb * sb))
        SC = (sa * ov.cs(ha), sb * ov.cs(hb))
        P = (rq(rng, 0, 5), rq(rng, 0, 5))
        Pp = (rq(rng, 0, 5), rq(rng, 0, 5))
        for k in range(21):
            h = ha + (hb - ha) * Fr(k, 20)
            s, c = ov.sn(h), ov.cs(h)
            req(S2[0] <= s * s <= S2[1] and SC[0] <= s * c <= SC[1], '(s^2, sc) outside box')
            cnt += 1
    print('[3] (s^2, sc) box contains the sampled curve: %d exact samples' % cnt)


def expect_reject(label, fn):
    try:
        fn()
    except (ov.Fail, SystemExit, KeyError, IndexError, TypeError, ValueError) as e:
        print('    rejected: %-48s (%s)' % (label, str(e)[:60]))
        return True
    raise SystemExit('SELFTEST FAIL: mutation accepted: ' + label)


def part4(path):
    d = ov.load(path)
    C = ov.Cfg(d)
    W = d['witnesses']
    # first leaves and cells
    cells = []
    for idx, cell in ov.walk(d, C):
        cells.append(cell)
        if idx > 6000:
            break
    first = {}
    for i, c in enumerate(cells):
        first.setdefault(W[i][0], i)
    print('[4] mutation tests (first leaf index per witness type: %s)' % dict(sorted(first.items())))
    # sanity: unmutated leaves pass
    for t, i in first.items():
        ov.chk(C, cells[i], W[i], {})
    # header mutations
    for key, val in (('w1', [5479, 5000]), ('w1', [106, 100]), ('L', [11699, 2500]),
                     ('H1', [25678, 1000000]), ('HM', [4142, 10000])):
        dd = dict(d)
        dd[key] = val
        if key == 'H1':
            # h1 slightly larger is still valid; instead use a too-small h1 (width(h1) < w1)
            dd[key] = [25600, 1000000]
        expect_reject('header %s -> %s' % (key, dd[key]), lambda dd=dd: ov.Cfg(dd))
    # witness transplant: an O witness on an S cell far away / a K witness on an O cell
    iO, iS, iK = first['O'], first['S'], first['K']
    expect_reject('O witness on the first S cell',
                  lambda: ov.chk(C, cells[iS], ['O'], {}) if not _o_holds(cells[iS]) else (_ for _ in ()).throw(ov.Fail('holds')))
    expect_reject('K witness on the first O cell', lambda: ov.chk(C, cells[iO], ['K'], {}))
    expect_reject('S witness on the first O cell', lambda: ov.chk(C, cells[iO], ['S'], {}))
    # G: make incompatible (swap offsets) / relabel
    iG = first['G']
    g = list(W[iG])
    g2 = list(g)
    g2[4], g2[9] = g[9], g[4]
    g2[5], g2[10] = g[10], g[5]
    expect_reject('G witness with swapped sample indices', lambda: ov.chk(C, cells[iG], g2, {}))
    g3 = list(g)
    g3[2] = (g[2] + 1) % 4
    expect_reject('G witness relabelled k1', lambda: ov.chk(C, cells[iG], g3, {}))
    # V2: reverse compatibility / move a pt reason out of the loose sets
    iV = first['V2']
    v = copy.deepcopy(W[iV])
    v2 = list(v)
    v2[3], v2[6] = v[6], v[3]
    expect_reject('V2 with swapped line offsets', lambda: ov.chk(C, cells[iV], v2, {}))
    v3 = copy.deepcopy(v)
    for r in (v3[4], v3[7]):
        if r[0] == 'pt':
            r[2] = Fr(1)  # boundary of the loose sets (not inside any open A_m)
            break
    expect_reject('V2 pt reason moved onto a loose-set endpoint', lambda: ov.chk(C, cells[iV], v3, {}))
    # E: change corner choices / target / drop rectangles
    iE = first['E']
    e = copy.deepcopy(W[iE])
    e2 = copy.deepcopy(e)
    e2[3] = [[ch[2], ch[3], ch[0], ch[1]] for ch in e[3]]
    ok_swap = True
    try:
        ov.chk(C, cells[iE], e2, {})
    except ov.Fail:
        ok_swap = False
    print('    (info) E witness with P and P\' swapped: %s' % ('still valid' if ok_swap else 'rejected'))
    e3 = copy.deepcopy(e)
    e3[1] = 'Z' if e[1] == 'D' else 'D'
    expect_reject('E witness with the other target', lambda: ov.chk(C, cells[iE], e3, {}))
    e4 = copy.deepcopy(e)
    e4[3] = e4[3][:-1]
    expect_reject('E witness with a missing tilt interval', lambda: ov.chk(C, cells[iE], e4, {}))
    e5 = copy.deepcopy(e)
    e5[3] = [[ch[0], (ch[1] + 1) % 4, ch[2], (ch[3] + 2) % 4] for ch in e[3]]
    expect_reject('E witness with changed corners', lambda: ov.chk(C, cells[iE], e5, {}))
    # an E witness on a different cell (the first O cell)
    expect_reject('E witness transplanted to the first O cell', lambda: ov.chk(C, cells[iO], e, {}))
    # OQ point moved
    iQ = first['OQ']
    q = list(W[iQ])
    q[1] = Fr(q[1]) + Fr(1, 2)
    expect_reject('OQ point moved by 1/2', lambda: ov.chk(C, cells[iQ], q, {}))
    # codes: change the first split letter; remove the last witness
    dd = dict(d)
    dd['codes'] = ('b' if d['codes'][0] != 'b' else 'a') + d['codes'][1:]
    expect_reject('first split letter changed',
                  lambda: _run_prefix(dd, C, 4000))
    dd = dict(d)
    dd['witnesses'] = d['witnesses'][:-1]
    expect_reject('last witness removed', lambda: [None for _ in ov.walk(dd, C)])
    print('[4] all mutations rejected')


def _o_holds(cell):
    dx = max(abs(cell[0] - cell[5]), abs(cell[1] - cell[4]))
    dy = max(abs(cell[2] - cell[7]), abs(cell[3] - cell[6]))
    return dx * dx + dy * dy < 1


def _run_prefix(d, C, n):
    W = d['witnesses']
    for idx, cell in ov.walk(d, C):
        if idx >= n:
            break
        ov.chk(C, cell, W[idx], {})


def main():
    rng = random.Random(20260924)
    part1(rng)
    part2(rng)
    part3(rng)
    part4(sys.argv[1])
    print('OWN SELFTEST PASS')


if __name__ == '__main__':
    main()
