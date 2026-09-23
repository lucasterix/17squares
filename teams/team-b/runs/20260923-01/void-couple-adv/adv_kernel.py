"""adv_kernel.py -- independent exact TI kernel for the audit of TEAM-B-R02-TRANSINT
(adversary void-couple-adv, Team B run 20260923-01).  Written without importing or copying the
producer's kernel (void-couple/ti_kernel.py); only the input files are shared.

Replay (repository root, Python 3.12 standard library, never with -O):
    python teams/team-b/runs/20260923-01/void-couple-adv/adv_audit.py   (this file is its kernel)
Last line: ADV VERDICT: ALL CHECKS PASS  (or a list of failed checks)

Exactness: every decision uses fractions.Fraction.  Floats appear only in printed summaries.

Method (own design).  For a family F with exact common orientation and an exact rational unit edge
direction d, n = (-d_y, d_x), map z -> (t, w) = (d.z, n.z) (a rotation, so dA = dt dw).  The
obstacles are the container complement, the squares not in F and the cut half-plane H.  All chord
end points on l_w are affine in w between consecutive vertex levels.  Inside each such slab every
pairwise crossing level of the end-point functions (obstacles, container, cut, and the F-chords) is
added as a further break point.  On an open sub-slab no two distinct end-point functions cross, so
the order of all end points, hence the component structure, is constant (ties only between
identical functions).  The structure is read at the midpoint; each component's length g(w) is
affine; the certificate  int {g}  is split exactly at integer crossings of g; the ACTUAL uncovered
length is computed independently of Theorem 1 as |sigma| - |sigma cap union of F-chords|, which is
affine on the sub-slab and continuous, so the trapezoid rule is exact.
"""
import hashlib
import json
import os
import sys
import time
from fractions import Fraction as Fr
from math import floor, ceil

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
RUN1 = os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260922-01')
V = Fr(11689, 2500)
SHA_E1V = 'e6198777246fc43de9e1fbb1d89cb5536de7e23279a77eb88545ec89e81ee6bb'
SHA_E1R = '80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70'
FAILS = []


def ok(cond, msg):
    if not cond:
        FAILS.append(msg)
        print('   FAILED:', msg)
    return cond


def f(x, k=6):
    return f'{float(x):.{k}f}'


# ------------------------------------------------------------------ inputs
def _read(rel, sha):
    raw = open(os.path.join(RUN1, rel), 'rb').read()
    h = hashlib.sha256(raw).hexdigest()
    ok(h == sha, f'input {rel} sha256 {h[:12]} equals committed {sha[:12]}')
    return json.loads(raw.decode('utf-8'))


def load_e1v():
    D = _read('struct-extremal/e1v_certificate.json', SHA_E1V)
    ok(Fr(D['V']) == V, 'E1V file has V = 11689/2500')
    rows = sorted(D['squares_E1V'], key=lambda q: q['i'])
    ok([q['i'] for q in rows] == list(range(17)), 'E1V indices 0..16')
    sq = []
    for q in rows:
        tau = Fr(q['half_angle_tangent'])
        sq.append((Fr(q['cx']), Fr(q['cy']), (1 - tau * tau) / (1 + tau * tau), 2 * tau / (1 + tau * tau)))
    return sq


def load_e1r():
    D = _read('lp-branch/e1_rational_at_V.json', SHA_E1R)
    ok(Fr(D['L']) == V, 'E1R file has L = V')
    ok(len(D['squares']) == 17, 'E1R has 17 squares')
    sq = [(Fr(q['x']), Fr(q['y']), Fr(q['cos']), Fr(q['sin'])) for q in D['squares']]
    ok(all(c * c + s * s == 1 for _, _, c, s in sq), 'E1R exact unit (cos, sin)')
    return sq


# ------------------------------------------------------------------ plane geometry
H2 = Fr(1, 2)


def verts(q):
    cx, cy, c, s = q
    return [(cx + c * a - s * b, cy + s * a + c * b) for a, b in ((-H2, -H2), (H2, -H2), (H2, H2), (-H2, H2))]


def axes(q):
    return [(q[2], q[3]), (-q[3], q[2])]


def dot(a, p):
    return a[0] * p[0] + a[1] * p[1]


def proj(P, a):
    v = [dot(a, p) for p in P]
    return min(v), max(v)


def int_disjoint(qa, qb):
    PA, PB = verts(qa), verts(qb)
    for a in axes(qa) + axes(qb):
        a0, a1 = proj(PA, a)
        b0, b1 = proj(PB, a)
        if a1 <= b0 or b1 <= a0:
            return True
    return False


def admissible(sq, L):
    for q in sq:
        if any(not (0 <= x <= L and 0 <= y <= L) for x, y in verts(q)):
            return False
    for i in range(len(sq)):
        for j in range(i + 1, len(sq)):
            if not int_disjoint(sq[i], sq[j]):
                return False
    return True


def same_or(q, c, s):
    return (q[2], q[3]) in ((c, s), (-s, c), (-c, -s), (s, -c))


def classes(sq):
    out, seen = [], set()
    for i, q in enumerate(sq):
        if i in seen:
            continue
        idx = [j for j in range(len(sq)) if same_or(sq[j], q[2], q[3])]
        seen.update(idx)
        out.append(idx)
    return out


def translate(q, t, u):
    return (q[0] + t * u[0], q[1] + t * u[1], q[2], q[3])


# ------------------------------------------------------------------ TI kernel (own)
def _line(p, q):
    """edge p->q in (t,w) with p.w != q.w: t = al + be*w."""
    be = (q[0] - p[0]) / (q[1] - p[1])
    return (p[0] - be * p[1], be)


def _ev(fn, w):
    return fn[0] + fn[1] * w


def _chord_funcs(P, wa, wb):
    """the two edges of convex polygon P (in (t,w)) spanning [wa,wb]; returns (left, right)."""
    es = []
    for k in range(len(P)):
        p, q = P[k], P[(k + 1) % len(P)]
        if p[1] != q[1] and min(p[1], q[1]) <= wa and max(p[1], q[1]) >= wb:
            es.append(_line(p, q))
    assert len(es) == 2, 'convex polygon must have exactly two spanning edges'
    wm = (wa + wb) / 2
    a, b = es
    return (a, b) if _ev(a, wm) <= _ev(b, wm) else (b, a)


def int_frac(a, b, ga, gb):
    """exact integral over [a,b] of {g}, g affine with g(a)=ga, g(b)=gb."""
    if ga == gb:
        return (b - a) * (ga - floor(ga))
    lo, hi = min(ga, gb), max(ga, gb)
    gs = [ga] + ([Fr(k) for k in range(floor(lo) + 1, ceil(hi))] if ga < gb else
                 [Fr(k) for k in range(ceil(hi) - 1, floor(lo), -1)]) + [gb]
    tot = Fr(0)
    for g0, g1 in zip(gs, gs[1:]):
        w0 = a + (g0 - ga) * (b - a) / (gb - ga)
        w1 = a + (g1 - ga) * (b - a) / (gb - ga)
        m = (g0 + g1) / 2
        tot += abs(w1 - w0) * (m - floor(m))
    return tot


def union_in(lo, hi, ivs):
    """measure of (lo,hi) cap union of closed intervals ivs."""
    cl = sorted((max(a, lo), min(b, hi)) for a, b in ivs if min(b, hi) > max(a, lo))
    tot, cur = Fr(0), None
    for a, b in cl:
        if cur is None or a > cur[1]:
            if cur is not None:
                tot += cur[1] - cur[0]
            cur = [a, b]
        else:
            cur[1] = max(cur[1], b)
    if cur is not None:
        tot += cur[1] - cur[0]
    return tot


def ti(sq, L, fam, d, cut=None, wrange=None):
    """Theorem-1 computation.  fam: indices of F; d exact unit edge direction of F.
    cut: None or (h, 'le') for H = {d.z <= h} or (h, 'ge') for H = {d.z >= h}.
    wrange: None or (w1, w2) (w = n.z, n = (-d_y, d_x)).
    Returns dict: cert, freearea (= int sum |sigma|), actual, count (F-mass in region), pieces, viol."""
    assert d[0] * d[0] + d[1] * d[1] == 1
    n = (-d[1], d[0])
    tw = lambda p: (dot(d, p), dot(n, p))
    C = [tw(p) for p in ((0, 0), (L, 0), (L, L), (0, L))]
    obs = [(k, [tw(p) for p in verts(sq[k])]) for k in range(len(sq)) if k not in fam]
    boxes = []
    for k in fam:
        P = [tw(p) for p in verts(sq[k])]
        ts = sorted(set(p[0] for p in P))
        ws = sorted(set(p[1] for p in P))
        assert len(ts) == 2 and len(ws) == 2 and ts[1] - ts[0] == 1 and ws[1] - ws[0] == 1, 'F square not a unit box'
        boxes.append((k, ts[0], ts[1], ws[0], ws[1]))
    Wlo, Whi = min(p[1] for p in C), max(p[1] for p in C)
    if wrange is not None:
        Wlo, Whi = max(Wlo, wrange[0]), min(Whi, wrange[1])
    bps = {Wlo, Whi}
    for _, P in obs:
        bps.update(p[1] for p in P)
    bps.update(p[1] for p in C)
    for b in boxes:
        bps.update((b[3], b[4]))
    bps = sorted(w for w in bps if Wlo <= w <= Whi)
    pieces, viol = [], []
    cert = act = free = Fr(0)
    for wa, wb in zip(bps, bps[1:]):
        cl, cr = _chord_funcs(C, wa, wb)
        funcs = [(('C', 'L'), cl), (('C', 'R'), cr)]
        oact = []
        for k, P in obs:
            if min(p[1] for p in P) <= wa and max(p[1] for p in P) >= wb:
                lf, rf = _chord_funcs(P, wa, wb)
                oact.append((k, lf, rf))
                funcs += [(('O', k, 'L'), lf), (('O', k, 'R'), rf)]
        bact = [b for b in boxes if b[3] <= wa and b[4] >= wb]
        for b in bact:
            funcs += [(('F', b[0], 'L'), (b[1], Fr(0))), (('F', b[0], 'R'), (b[2], Fr(0)))]
        if cut is not None:
            funcs.append((('H',), (cut[0], Fr(0))))
        cuts = {wa, wb}
        for i in range(len(funcs)):
            a1, b1 = funcs[i][1]
            for j in range(i + 1, len(funcs)):
                a2, b2 = funcs[j][1]
                if b1 != b2:
                    x = (a2 - a1) / (b1 - b2)
                    if wa < x < wb:
                        cuts.add(x)
        cuts = sorted(cuts)
        for a, b in zip(cuts, cuts[1:]):
            wm = (a + b) / 2
            cLv, cRv = _ev(cl, wm), _ev(cr, wm)
            blocks = [(_ev(lf, wm), _ev(rf, wm), ('O', k, 'L'), ('O', k, 'R'), lf, rf) for k, lf, rf in oact]
            if cut is not None:
                h = cut[0]
                hf = (h, Fr(0))
                if cut[1] == 'le':
                    blocks.append((None, h, None, ('H',), None, hf))
                else:
                    blocks.append((h, None, ('H',), None, hf, None))
            blocks.sort(key=lambda z: (z[0] is not None, z[0] if z[0] is not None else 0))
            comps = []
            cur, curf, curid = cLv, cl, ('C', 'L')
            done = False
            for bl, br, blid, brid, blf, brf in blocks:
                if cur >= cRv:
                    break
                if bl is not None and bl > cur:
                    if bl >= cRv:
                        break
                    comps.append((curid, curf, blid, blf))
                if br is None:
                    done = True
                    break
                if br > cur:
                    cur, curf, curid = br, brf, brid
            if not done and cur < cRv:
                comps.append((curid, curf, ('C', 'R'), cr))
            # F chords at the midpoint
            nF = [0] * len(comps)
            members = [[] for _ in comps]
            for (k, t0, t1, m0, m1) in bact:
                if cut is not None and ((cut[1] == 'le' and t1 <= cut[0]) or (cut[1] == 'ge' and t0 >= cut[0])):
                    continue
                hit = [i for i, (_, lf, _, rf) in enumerate(comps) if _ev(lf, wm) <= t0 and t1 <= _ev(rf, wm)]
                if len(hit) != 1:
                    viol.append(('chord not inside one component', k, a, b))
                    continue
                nF[hit[0]] += 1
                members[hit[0]].append(k)
            ivs = [(t0, t1) for (_, t0, t1, _, _) in bact]
            for i, (lid, lf, rid, rf) in enumerate(comps):
                ga, gb = _ev(rf, a) - _ev(lf, a), _ev(rf, b) - _ev(lf, b)
                c = int_frac(a, b, ga, gb)
                fr = (b - a) * (ga + gb) / 2
                cova = union_in(_ev(lf, a), _ev(rf, a), ivs)
                covb = union_in(_ev(lf, b), _ev(rf, b), ivs)
                ac = (b - a) * ((ga - cova) + (gb - covb)) / 2
                if not (nF[i] <= ga and nF[i] <= gb):
                    viol.append(('n_F > floor|sigma|', i, a, b))
                if ac != fr - nF[i] * (b - a):
                    viol.append(('uncovered length != |sigma| - n_F', i, a, b))
                if c > ac:
                    viol.append(('cert > actual', i, a, b))
                cert += c
                act += ac
                free += fr
                pieces.append(dict(wa=a, wb=b, lid=lid, rid=rid, nf=nF[i], mem=tuple(sorted(members[i])),
                                   ga=ga, gb=gb, cert=c, act=ac))
    count = Fr(0)
    for (k, t0, t1, m0, m1) in boxes:
        if cut is not None and ((cut[1] == 'le' and t1 <= cut[0]) or (cut[1] == 'ge' and t0 >= cut[0])):
            continue
        count += max(Fr(0), min(m1, Whi) - max(m0, Wlo))
    return dict(cert=cert, act=act, free=free, cap=free - cert, count=count, pieces=pieces, viol=viol)


def merge(pieces):
    """merge w-adjacent pieces of the same component identity (bounding objects, F members)."""
    out = []
    key = lambda p: (p['lid'], p['rid'], p['mem'])
    for p in sorted(pieces, key=lambda p: (repr(key(p)), p['wa'])):
        if out and key(out[-1]) == key(p) and out[-1]['wb'] == p['wa']:
            q = out[-1]
            q['wb'] = p['wb']
            q['gb'] = p['gb']
            q['cert'] += p['cert']
            q['act'] += p['act']
            q['minlen'] = min(q['minlen'], p['ga'], p['gb'])
            q['maxlen'] = max(q['maxlen'], p['ga'], p['gb'])
        else:
            out.append(dict(p, minlen=min(p['ga'], p['gb']), maxlen=max(p['ga'], p['gb'])))
    return out
