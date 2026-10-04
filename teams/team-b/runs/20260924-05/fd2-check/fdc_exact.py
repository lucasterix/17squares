"""fd2-check: independent EXACT checker for the fd2 (FD_m free-disk) exports.

Written by the non-author checker fd2-check (run 20260924-05). No producer code is
imported; only the producer's JSON data files are read.  Fractions only; every
failed condition is collected and a hard failure raises CheckError.  Never run with
python -O (assertions are not used for certification, but keep the convention).

Model (same statement as the fd2 gate): closed unit squares Q_i (centre (x, y),
rotation (c, s) with c^2 + s^2 = 1 checked exactly), pairwise disjoint interiors,
Q_i in [0, L]^2; open disks B(p, r) with p in [r, L - r]^2 and B(p, r) disjoint from
every int Q_i, i.e. dist(p, Q_i) >= r.  FD_m(w) witness: 16 squares, one disk with
r >= 1/2, L <= V = 11689/2500 and at least 16 - m squares of width |c| + |s| <= w.

Disjointness: separating-axis test on the four edge normals of the pair.  The
normals (c, s), (-s, c) are unit vectors, so the reported gap is the separation
along that axis.  gap >= 0 on some axis => a weakly separating line exists =>
interiors disjoint (sound).  Conversely for two convex polygons some edge normal
separates whenever the interiors are disjoint (complete), so gap < 0 on all four
axes => interiors overlap (used for the mutation rejections).
"""
from fractions import Fraction as F
import hashlib
import json
import sys

V = F(11689, 2500)
HALF = F(1, 2)


class CheckError(Exception):
    pass


def fr(v):
    if isinstance(v, bool) or isinstance(v, float):
        raise CheckError('non-exact numeric input %r' % (v,))
    if isinstance(v, (int, F)):
        return F(v)
    if isinstance(v, str):
        return F(v)
    raise CheckError('bad numeric input %r' % (v,))


def sq_from_t(x, y, t):
    t = fr(t)
    d = 1 + t * t
    return (fr(x), fr(y), (1 - t * t) / d, 2 * t / d, t)


def sq_from_cs(x, y, c, s):
    c, s = fr(c), fr(s)
    if c * c + s * s != 1:
        raise CheckError('cos^2 + sin^2 != 1 exactly')
    return (fr(x), fr(y), c, s, None)


def load_squares(lst):
    out = []
    for q in lst:
        if 't' in q:
            sq = sq_from_t(q['x'], q['y'], q['t'])
        elif 'cos' in q:
            sq = sq_from_cs(q['x'], q['y'], q['cos'], q['sin'])
        else:
            raise CheckError('square without t or cos/sin')
        if sq[2] * sq[2] + sq[3] * sq[3] != 1:
            raise CheckError('rotation not exact')
        out.append(sq)
    return out


def verts(q):
    x, y, c, s = q[0], q[1], q[2], q[3]
    res = []
    for a in (HALF, -HALF):
        for b in (HALF, -HALF):
            res.append((x + a * c - b * s, y + a * s + b * c))
    return res


def axes(q):
    return [(q[2], q[3]), (-q[3], q[2])]


def sat_gap(p, q):
    vp, vq = verts(p), verts(q)
    best = None
    for (ax, ay) in axes(p) + axes(q):
        pp = [ax * u + ay * v for (u, v) in vp]
        pq = [ax * u + ay * v for (u, v) in vq]
        g = max(min(pq) - max(pp), min(pp) - max(pq))
        if best is None or g > best:
            best = g
    return best


def width(q):
    return abs(q[2]) + abs(q[3])


def dist2_point_square(px, py, q):
    dx, dy = px - q[0], py - q[1]
    a = dx * q[2] + dy * q[3]
    b = -dx * q[3] + dy * q[2]
    ea = max(abs(a) - HALF, F(0))
    eb = max(abs(b) - HALF, F(0))
    return ea * ea + eb * eb


def tan_le_tw(t, w):
    """Independent narrowness test: |t| <= t_w = (1 - sqrt(2 - w^2)) / (1 + w),
    decided without square roots.  Valid characterisation of width <= w only for
    |t| < T_w (the other root); caller compares with the direct width test."""
    a = abs(t)
    lhs = 1 - (1 + w) * a
    if lhs < 0:
        return False
    return lhs * lhs >= 2 - w * w


def check_config(L, squares, disks):
    """Return dict with exact validity data; reasons list is empty iff valid."""
    reasons = []
    L = fr(L) if not isinstance(L, F) else L
    for i, q in enumerate(squares):
        for (u, v) in verts(q):
            if not (0 <= u <= L and 0 <= v <= L):
                reasons.append('square %d not in [0,L]^2' % i)
                break
    min_gap = None
    for i in range(len(squares)):
        for j in range(i + 1, len(squares)):
            g = sat_gap(squares[i], squares[j])
            if g < 0:
                reasons.append('squares %d,%d interiors overlap (best axis gap %s)' % (i, j, float(g)))
            if min_gap is None or g < min_gap:
                min_gap = g
    min_d2 = None
    wall = None
    for k, (px, py, r) in enumerate(disks):
        if r <= 0:
            reasons.append('disk %d radius <= 0' % k)
        if not (r <= px <= L - r and r <= py <= L - r):
            reasons.append('disk %d not inside [0,L]^2' % k)
        wk = min(px, py, L - px, L - py)
        wall = wk if wall is None else min(wall, wk)
        for i, q in enumerate(squares):
            d2 = dist2_point_square(px, py, q)
            if d2 < r * r:
                reasons.append('disk %d meets int of square %d (d2=%s < r2=%s)' % (k, i, float(d2), float(r * r)))
            if min_d2 is None or d2 < min_d2:
                min_d2 = d2
        for k2 in range(k + 1, len(disks)):
            qx, qy, r2 = disks[k2]
            if (px - qx) ** 2 + (py - qy) ** 2 < (r + r2) ** 2:
                reasons.append('disks %d,%d overlap' % (k, k2))
    return {'reasons': reasons, 'min_gap': min_gap, 'min_d2': min_d2, 'min_wall': wall}


def fd_verdict(L, squares, disks, m, w, roles=None):
    """Exact FD_m(w) witness decision.  Returns (is_witness, list_of_reasons, info)."""
    L, w = fr(L) if not isinstance(L, F) else L, fr(w) if not isinstance(w, F) else w
    info = check_config(L, squares, disks)
    why = list(info['reasons'])
    if len(squares) != 16:
        why.append('square count %d != 16' % len(squares))
    if len(disks) != 1:
        why.append('disk count %d != 1' % len(disks))
    elif disks[0][2] < HALF:
        why.append('disk radius %s < 1/2' % disks[0][2])
    if L > V:
        why.append('L > V')
    widths = sorted(width(q) for q in squares)
    ncount = sum(1 for x in widths if x <= w)
    info['narrow_count'] = ncount
    need = len(squares) - m
    if ncount < need:
        why.append('narrow count %d < %d' % (ncount, need))
    else:
        info['largest_narrow_width'] = widths[need - 1] if need > 0 else None
    # designated roles (if given) must be consistent
    if roles is not None:
        nar = [q for q, rl in zip(squares, roles) if rl == 'narrow']
        bad = [i for i, (q, rl) in enumerate(zip(squares, roles)) if rl == 'narrow' and width(q) > w]
        if bad:
            why.append('designated narrow squares %s have width > w' % bad)
        info['designated_narrow'] = len(nar)
        # independent tan test for designated narrow squares with t given
        tw_mismatch = []
        for i, (q, rl) in enumerate(zip(squares, roles)):
            if rl == 'narrow' and q[4] is not None:
                if tan_le_tw(q[4], w) != (width(q) <= w):
                    tw_mismatch.append(i)
        if tw_mismatch:
            why.append('tan-bound and width test disagree for %s' % tw_mismatch)
        info['max_designated_narrow_width'] = max(width(q) for q in nar) if nar else None
    return (len(why) == 0, why, info)


def load_export(path):
    with open(path, 'r', encoding='utf-8') as fh:
        raw = fh.read()
    d = json.loads(raw)
    sqs = load_squares(d['squares'])
    roles = [q.get('role') for q in d['squares']]
    disks = []
    if 'disk' in d:
        dk = d['disk']
        disks.append((fr(dk['x']), fr(dk['y']), fr(dk['r'])))
    for dk in d.get('disks', []):
        disks.append((fr(dk['x']), fr(dk['y']), fr(dk['r'])))
    return d, sqs, roles, disks, hashlib.sha256(raw.encode('utf-8')).hexdigest()


def fmt(x):
    return 'None' if x is None else '%.12g' % float(x)


def main(argv):
    if len(argv) >= 2 and argv[0] == 'check':
        for path in argv[1:]:
            d, sqs, roles, disks, h = load_export(path)
            m, w = int(d['m']), fr(d['w'])
            ok, why, info = fd_verdict(fr(d['L']), sqs, disks, m, w, roles)
            print('%s sha256=%s' % (path.replace('\\', '/').split('/')[-1], h[:16]))
            print('  L==V:%s m=%d w=%s valid_config:%s FD_witness:%s' % (fr(d['L']) == V, m, d['w'], not info['reasons'], ok))
            print('  r=%s min_gap=%s min_disk_d2=%s (r2=%s) min_wall=%s narrow_count=%d designated_narrow=%s max_designated_narrow_width=%s' % (
                disks[0][2], fmt(info['min_gap']), fmt(info['min_d2']), fmt(disks[0][2] ** 2), fmt(info['min_wall']),
                info['narrow_count'], info.get('designated_narrow'), fmt(info.get('max_designated_narrow_width'))))
            if why:
                print('  reasons: ' + '; '.join(why))
        return 0
    print('usage: python -B fdc_exact.py check <export.json> ...')
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
