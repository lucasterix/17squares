"""fd2-check: exact controls with the checker's OWN code (fdc_exact.py), Fractions only.

Replay (repository root):  python -B teams/team-b/runs/20260924-05/fd2-check/fdc_controls.py
Expected last line:        FD2-CHECK CONTROLS PASS
Any failed expectation raises CheckError.
"""
import math
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fdc_exact import (V, HALF, CheckError, fr, load_export, load_squares, check_config,  # noqa: E402
                       fd_verdict, sat_gap, width, dist2_point_square, tan_le_tw, sq_from_t, sq_from_cs)
import json  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', '..'))
FD2 = os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260924-05', 'fd2')
H16W = os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260923-01', 'h16w', 'controls')
WS = [F(21, 20), F(127, 125), F(5479, 5000)]


def expect(cond, msg):
    if not cond:
        raise CheckError('EXPECTATION FAILED: ' + msg)
    print('  ok: ' + msg)


def e1v_control():
    print('[C-E1V] pinned inputs/e1v.json')
    d = json.load(open(os.path.join(FD2, 'inputs', 'e1v.json'), encoding='utf-8'))
    sqs = load_squares(d['squares'])
    L = fr(d['L'])
    expect(L == V and len(sqs) == 17, 'E1V has 17 squares at L = V')
    info = check_config(L, sqs, [])
    expect(not info['reasons'], 'E1V is an exact 17-square packing in [0,V]^2 (min axis gap %.3e)' % float(info['min_gap']))
    tilted = [i for i, q in enumerate(sqs) if width(q) > 1]
    axis = [i for i, q in enumerate(sqs) if q[3] == 0 and abs(q[2]) == 1]
    expect(len(tilted) == 7 and len(axis) == 10, 'E1V: 7 tilted + 10 axis-parallel squares')
    expect(min(width(sqs[i]) for i in tilted) > max(WS), 'every tilted E1V square is wider than 5479/5000 (min width %.6f)' % min(float(width(sqs[i])) for i in tilted))
    for i in tilted:
        rest = sqs[:i] + sqs[i + 1:]
        disk = [(sqs[i][0], sqs[i][1], HALF)]
        for w in WS:
            ok6, why6, inf6 = fd_verdict(L, rest, disk, 6, w)
            if not ok6:
                raise CheckError('E1V minus %d not accepted as FD_6(%s): %s' % (i, w, why6))
            ok5, why5, inf5 = fd_verdict(L, rest, disk, 5, w)
            if ok5 or why5 != ['narrow count 10 < 11']:
                raise CheckError('E1V minus %d FD_5(%s) verdict wrong: %s' % (i, w, why5))
    print('  ok: all 7 x 3 (tilted square, w) pairs: FD_6 witness accepted; FD_5 rejected only by narrow count 10 < 11')
    return sqs


def ctrl_export():
    print('[C-FD6 export] exact/ctrl_fd6_e1v0_exact.json')
    d, sqs, roles, disks, h = load_export(os.path.join(FD2, 'exact', 'ctrl_fd6_e1v0_exact.json'))
    ok, why, info = fd_verdict(fr(d['L']), sqs, disks, 6, F(21, 20), roles)
    expect(ok, 'ctrl is an exact FD_6(21/20) witness (min gap %.4e, min disk d2 %.6f)' % (float(info['min_gap']), float(info['min_d2'])))
    expect(info['min_d2'] == fr(d['exact_verdict']['min_disk_square_dist2']), 'min disk-square dist^2 equals the producer value exactly')
    ok5, why5, _ = fd_verdict(fr(d['L']), sqs, disks, 5, F(21, 20), roles)
    expect((not ok5) and why5 == ['narrow count 10 < 11'], 'ctrl rejected as FD_5 only by narrow count')
    return d, sqs, roles, disks


def chord(q, y0):
    """exact horizontal chord length of closed square q on the line y = y0 (0 if missed)."""
    vs = [(q[0] + a * q[2] - b * q[3], q[1] + a * q[3] + b * q[2]) for (a, b) in ((HALF, HALF), (-HALF, HALF), (-HALF, -HALF), (HALF, -HALF))]
    xs = []
    for k in range(4):
        (x1, y1), (x2, y2) = vs[k], vs[(k + 1) % 4]
        if (y1 - y0) * (y2 - y0) <= 0 and y1 != y2:
            xs.append(x1 + (x2 - x1) * (y0 - y1) / (y2 - y1))
        elif y1 == y2 == y0:
            xs += [x1, x2]
    return (min(xs), max(xs)) if xs else None


def gdef_endpoint():
    print('[C-GDEF-ENDPOINT-01] tan(t/2) = 1/100')
    t = F(1, 100)
    q0 = sq_from_t(0, 0, t)
    c, s = q0[2], q0[3]
    expect(c == F(9999, 10001) and s == F(200, 10001), 'c = 9999/10001, s = 200/10001')
    v = (c + s) / 2 - s * c
    expect(v == F(98000599, 200040002), 'ell/2 := (c+s)/2 - s c = 98000599/200040002')
    expect(v - (c - s) / 2 == s * (1 - c) and s * (1 - c) > 0, 'v - (c-s)/2 = s(1-c) > 0')
    lo, hi = chord(q0, -v)
    expect(hi - lo == 1, 'open chord at offset v is exactly 1')
    for off in (F(0), (c - s) / 2, F(1, 3)):
        a, b = chord(q0, -off)
        expect(b - a == 1 / c, 'chord at |offset| = %s is 1/c > 1' % off)
    for eps in (F(1, 10 ** 9), F(1, 10 ** 4)):
        a, b = chord(q0, -(v - eps)); expect(b - a > 1, 'chord > 1 at |offset| = ell/2 - %s' % eps)
        a, b = chord(q0, -(v + eps)); expect(b - a < 1, 'chord < 1 at |offset| = ell/2 + %s' % eps)
        a, b = chord(q0, v - eps); expect(b - a > 1, 'chord > 1 at offset +(ell/2 - %s) (other side)' % eps)
    # place: chord at y = 1 is [1, 2]; axis squares [0,1]x[0,1] and [2,3]x[0,1]; T centre at height 1 + v
    x0 = 1 - lo
    T = sq_from_t(x0, 1 + v, t)
    A1 = sq_from_cs(HALF, HALF, 1, 0)
    A2 = sq_from_cs(F(5, 2), HALF, 1, 0)
    L4 = F(4)
    info = check_config(L4, [A1, A2, T], [])
    expect(not info['reasons'] and sat_gap(T, A1) == 0 and sat_gap(T, A2) == 0, 'tilted square in a window of width exactly 1: accepted, both gaps exactly 0 (contact)')
    e = F(1, 10 ** 9)
    bad1 = check_config(L4, [A1, sq_from_cs(F(5, 2) - e, HALF, 1, 0), T], [])['reasons']
    expect(bool(bad1), 'window narrowed by 1e-9: rejected (%s)' % bad1[0])
    bad2 = check_config(L4, [A1, A2, sq_from_t(x0, 1 + v - e, t)], [])['reasons']
    expect(bool(bad2), 'tilted square lowered by 1e-9: rejected (%s)' % bad2[0])
    bad3 = check_config(L4, [A1, A2, sq_from_t(x0, 1 + v + e, t)], [])['reasons']
    expect(not bad3, 'tilted square raised by 1e-9: accepted (no contact)')


def h16w_witnesses():
    print('[C-witnesses] H16W A, B, C')
    for name, nsq, nd, L in (('witness_A_15sq_2disks_L467_100.json', 15, 2, F(467, 100)),
                             ('witness_B_15sq_2disks_L467_100.json', 15, 2, F(467, 100)),
                             ('witness_C_14sq_3disks_L23_5.json', 14, 3, F(23, 5))):
        d, sqs, roles, disks, h = load_export(os.path.join(H16W, name))
        expect(fr(d['L']) == L and len(sqs) == nsq and len(disks) == nd, '%s: %d squares, %d disks, L = %s' % (name[:9], nsq, nd, L))
        info = check_config(L, sqs, disks)
        expect(not info['reasons'], '%s valid square+disk configuration (min gap %s, all r = %s)' % (name[:9], float(info['min_gap']), sorted(set(str(x[2]) for x in disks))))
        for m in range(0, 7):
            ok, why, _ = fd_verdict(L, sqs, disks, m, F(21, 20))
            if ok or not any('count' in x for x in why):
                raise CheckError('%s wrongly treated as FD_%d instance: %s' % (name, m, why))
        print('  ok: %s rejected as FD_m for m = 0..6 (body counts)' % name[:9])


def mutations(ctrl):
    print('[C-mutation]')
    d, sqs, roles, disks = ctrl
    L = fr(d['L'])
    ok, why, _ = fd_verdict(L + F(1, 10 ** 9), sqs, disks, 6, F(21, 20), roles)
    expect((not ok) and 'L > V' in why, 'ctrl with L = V + 1e-9: rejected by L > V (containment still holds)')
    # closest axis-parallel pair: shift to exact contact (accept) and 1e-9 beyond (reject)
    ax = [i for i, q in enumerate(sqs) if q[3] == 0]
    best = None
    for a in ax:
        for b in ax:
            if a < b:
                g = sat_gap(sqs[a], sqs[b])
                if best is None or g < best[0]:
                    best = (g, a, b)
    g, a, b = best
    qa, qb = sqs[a], sqs[b]
    dx, dy = qb[0] - qa[0], qb[1] - qa[1]
    if abs(dx) >= abs(dy):
        sh = (g if dx > 0 else -g, F(0))
    else:
        sh = (F(0), g if dy > 0 else -g)
    def moved(extra):
        k = (g + extra) / g
        nq = (qa[0] + sh[0] * k, qa[1] + sh[1] * k, qa[2], qa[3], qa[4])
        return sqs[:a] + [nq] + sqs[a + 1:]
    r0 = check_config(L, moved(F(0)), disks)['reasons']
    r1 = check_config(L, moved(F(1, 10 ** 9)), disks)['reasons']
    expect(not any('overlap' in x for x in r0), 'ctrl pair (%d,%d) closed to exact contact: no overlap reported' % (a, b))
    expect(any('overlap' in x for x in r1), 'ctrl pair (%d,%d) pushed 1e-9 past contact: overlap rejected' % (a, b))
    # disk tangency / intrusion, axis and tilted squares, edge and corner
    Q = sq_from_cs(1, 1, 1, 0)
    expect(dist2_point_square(F(2), F(1), Q) == F(1, 4), 'disk tangent to axis square edge: d2 = 1/4 exactly')
    expect(dist2_point_square(F(2) - F(1, 10 ** 9), F(1), Q) < F(1, 4), 'disk moved 1e-9 into axis square: d2 < 1/4')
    T = sq_from_t(2, 2, F(1, 3))  # c = 4/5, s = 3/5
    c, s = T[2], T[3]
    expect((c, s) == (F(4, 5), F(3, 5)), 't = 1/3 gives (4/5, 3/5)')
    la, lb = HALF + F(3, 10), HALF + F(4, 10)  # corner region, distance exactly 1/2
    px, py = 2 + la * c - lb * s, 2 + la * s + lb * c
    expect(dist2_point_square(px, py, T) == F(1, 4), 'disk tangent at a tilted corner: d2 = 1/4 exactly')
    k = 1 - F(1, 10 ** 9)
    px2, py2 = 2 + (HALF + F(3, 10) * k) * c - (HALF + F(4, 10) * k) * s, 2 + (HALF + F(3, 10) * k) * s + (HALF + F(4, 10) * k) * c
    expect(dist2_point_square(px2, py2, T) < F(1, 4), 'corner disk pushed 1e-9 inward: rejected')
    # narrow-width threshold at w = 21/20 and 127/125: rational t just below / above t_w
    for w in (F(21, 20), F(127, 125)):
        tw = (1 - math.sqrt(float(2 - w * w))) / float(1 + w)
        n = 10 ** 12
        tlo = F(int(tw * n) - 1, n)
        thi = F(int(tw * n) + 2, n)
        qlo, qhi = sq_from_t(2, 2, tlo), sq_from_t(2, 2, thi)
        expect(width(qlo) <= w and tan_le_tw(tlo, w), 'w = %s: t = %s narrow by width and tan bound' % (w, tlo))
        expect(width(qhi) > w and not tan_le_tw(thi, w), 'w = %s: t = %s NOT narrow (width - w = %.3e > 0)' % (w, thi, float(width(qhi) - w)))


def nm_tilts():
    print('[near-miss tilts / provenance]')
    man = json.load(open(os.path.join(FD2, 'exact', 'MANIFEST.json'), encoding='utf-8'))
    for ent in man['files']:
        path = os.path.join(FD2, ent['file'].replace('\\', '/'))
        d, sqs, roles, disks, h = load_export(path)
        raw = open(path, 'rb').read()
        import hashlib
        hb = hashlib.sha256(raw).hexdigest()
        free = [q for q, rl in zip(sqs, roles) if rl == 'free']
        deg = [round(math.degrees(2 * math.atan(float(q[4]))), 4) for q in free]
        expect(hb == ent['sha256'], '%s raw-byte sha256 matches manifest' % os.path.basename(path))
        expect(all(abs(a - b) < 1e-3 for a, b in zip(deg, ent['free_tilts_deg'])), '%s free tilts %s deg as stated' % (os.path.basename(path), deg))
        expect(fr(ent['r_x']) == disks[0][2], '%s r_x = %s as stated' % (os.path.basename(path), ent['r_x']))


def main():
    e1v_control()
    ctrl = ctrl_export()
    gdef_endpoint()
    h16w_witnesses()
    mutations(ctrl)
    nm_tilts()
    print('FD2-CHECK CONTROLS PASS')


if __name__ == '__main__':
    main()
