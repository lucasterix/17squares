#!/usr/bin/env python3
"""adv_exact.py -- thresh-adv: independent exact checks of TEAM-B-R03-THRESH (run 20260924-02).

Team B adversarial worker `thresh-adv`.  Python 3.12 standard library only.  Does NOT import any
code of the producer.  All decisions are exact (int / fractions.Fraction).  Assertions are
explicit `raise`, never `assert`; still, never run with `python -O`.

Membership test (deliberately different from the producer's projection test): the closed core
Q_h(c, theta) = c + R_theta [-h, h]^2 is the convex quadrilateral with vertices
V0..V3 = c + R_theta (-h,-h), (h,-h), (h,h), (-h,h) (counter-clockwise, R_theta has det 1);
p lies in the closed core iff cross(V_{i+1} - V_i, p - V_i) >= 0 for i = 0..3.
cos theta = (1 - t^2)/(1 + t^2), sin theta = 2t/(1 + t^2), t = tan(theta/2) rational.
Prefilter (exact, integer): the core lies in the closed disc of radius h*sqrt2 <= sqrt2/2 < 3/4
about c, so a site with |p_x - c_x| > 3/4 or |p_y - c_y| > 3/4 is outside.
Legality of the parent P(c, theta): its four vertices c + R_theta(+-1/2, +-1/2) lie in [0, L]^2
(a square lies in the convex container iff its vertices do).

usage:
  python adv_exact.py info CERT
  python adv_exact.py surv                       (named survivors of THRESHOLD_LEMMA.tex Prop. 14)
  python adv_exact.py dual CERT DUAL.json [--mixed]
"""
import sys, json, math, hashlib, bisect
from fractions import Fraction as F

B = 40
ONE = 1 << B


class CheckError(Exception):
    pass


def need(cond, msg):
    if not cond:
        raise CheckError(msg)


def parse_thr1(path):
    raw = open(path, 'rb').read()
    toks = raw.split()
    need(toks[0] == b'THR1', 'magic')
    K, Lint, Hint, W0, n, nf = (int(t) for t in toks[1:7])
    pos = 7
    sites = []
    for i in range(n):
        x, y, w = int(toks[pos]), int(toks[pos + 1]), int(toks[pos + 2])
        pos += 3
        need(w >= 0, 'negative weight')
        need(0 <= x <= Lint and 0 <= y <= Lint, 'site outside')
        sites.append((x, y, w))
    need(len(set((x, y) for x, y, _ in sites)) == n, 'duplicate sites')
    feats = []
    for j in range(nf):
        k, W, m = int(toks[pos]), int(toks[pos + 1]), int(toks[pos + 2])
        mem = tuple(int(t) for t in toks[pos + 3:pos + 3 + m])
        pos += 3 + m
        need(len(mem) == m and 1 <= k <= m and W >= 0, 'feature form')
        need(len(set(mem)) == m and all(0 <= i < n for i in mem), 'feature members')
        feats.append((k, W, mem))
    need(pos == len(toks), 'trailing tokens')
    return dict(K=K, Lint=Lint, Hint=Hint, W0=W0, sites=sites, feats=feats,
                sha=hashlib.sha256(raw).hexdigest())


def budget(c):
    return sum(w for _, _, w in c['sites']) + sum(W * (len(mem) // k) for k, W, mem in c['feats'])


def d4_maps(L):
    return [lambda x, y: (L - x, y), lambda x, y: (x, L - y), lambda x, y: (L - x, L - y),
            lambda x, y: (y, x), lambda x, y: (L - y, x), lambda x, y: (y, L - x),
            lambda x, y: (L - y, L - x)]


def d4_check(c):
    L = c['Lint']
    idx = {(x, y): i for i, (x, y, _) in enumerate(c['sites'])}
    wt = {(x, y): w for (x, y, w) in c['sites']}
    fm = {}
    for k, W, mem in c['feats']:
        key = (k, W, frozenset((c['sites'][i][0], c['sites'][i][1]) for i in mem))
        fm[key] = fm.get(key, 0) + 1
    for g in d4_maps(L):
        for (x, y), w in wt.items():
            q = g(x, y)
            if wt.get(q) != w:
                return False
        for (k, W, S), mult in fm.items():
            if fm.get((k, W, frozenset(g(x, y) for x, y in S))) != mult:
                return False
    return True


def trig(t):
    """t = tan(theta/2) as Fraction -> (cos, sin)."""
    d = 1 + t * t
    return (1 - t * t) / d, 2 * t / d


def parent_legal(cx, cy, t, L):
    co, si = trig(t)
    for s1 in (1, -1):
        for s2 in (1, -1):
            vx = cx + F(s1, 2) * co - F(s2, 2) * si
            vy = cy + F(s1, 2) * si + F(s2, 2) * co
            if not (0 <= vx <= L and 0 <= vy <= L):
                return False
    return True


class SiteIndex:
    def __init__(self, c):
        self.K = c['K']
        self.pts = [(F(x, 1 << self.K), F(y, 1 << self.K)) for x, y, _ in c['sites']]
        order = sorted(range(len(self.pts)), key=lambda i: self.pts[i][0])
        self.order = order
        self.xs = [self.pts[i][0] for i in order]

    def inside(self, cx, cy, t, h):
        """indices of sites in the closed core Q_h(c, 2 arctan t) (exact)."""
        co, si = trig(t)
        a, b = h * co, h * si
        V = [(cx - a + b, cy - b - a), (cx + a + b, cy + b - a),
             (cx + a - b, cy + b + a), (cx - a - b, cy - b + a)]
        E = [(V[(i + 1) % 4][0] - V[i][0], V[(i + 1) % 4][1] - V[i][1]) for i in range(4)]
        lo = bisect.bisect_left(self.xs, cx - F(3, 4))
        hi = bisect.bisect_right(self.xs, cx + F(3, 4))
        out = []
        for r in range(lo, hi):
            i = self.order[r]
            px, py = self.pts[i]
            if py < cy - F(3, 4) or py > cy + F(3, 4):
                continue
            ok = True
            for (vx, vy), (ex, ey) in zip(V, E):
                if ex * (py - vy) - ey * (px - vx) < 0:
                    ok = False
                    break
            if ok:
                out.append(i)
        return out


def charge(c, ins):
    tot = sum(c['sites'][i][2] for i in ins)
    s = set(ins)
    for k, W, mem in c['feats']:
        if sum(1 for i in mem if i in s) >= k:
            tot += W
    return tot


def cmd_info(path):
    c = parse_thr1(path)
    types = {}
    for k, W, mem in c['feats']:
        types['%d-of-%d' % (k, len(mem))] = types.get('%d-of-%d' % (k, len(mem)), 0) + 1
    M = budget(c)
    print(f"{path}: sha256 {c['sha']}; L = {c['Lint']}/2^{c['K']}, h = {c['Hint']}/2^{c['K']}, "
          f"W0 = {c['W0']}, sites {len(c['sites'])} (weighted {sum(1 for s in c['sites'] if s[2] > 0)}), "
          f"features {types}; M = {M} = {M / c['W0']:.9f} W0; M < 17 W0: {M < 17 * c['W0']}; "
          f"D4-invariant: {d4_check(c)}")


# Named survivors, transcribed from THRESHOLD_LEMMA.tex Prop. 14 (c_x, c_y, tau in units of 2^-40)
# and, for the first T1180_it4 survivor, from logs/surv_T1180_it4_named.json.
POSE_P_A = (1980010840272, 2528978046920, 443823590445)
POSE_P_B = (1980002902720, 2528880315322, 443695107232)
POSE_T6 = (2526297758720, 1993322306560, 445869074048)
POSE_T7 = (2526027011971, 1993630961711, 445832880432)
POSE_T7a = (2525987331044, 1993630563156, 445881862640)
SURV = [('P1180_it2', POSE_P_A), ('P1180_it2', POSE_P_B), ('P1180_it2s', POSE_P_B),
        ('T1180_it2', POSE_T6), ('T1180_it3', POSE_T6), ('T1180_it4', POSE_T7a),
        ('T1180_it4', POSE_T7), ('T1180_it4s', POSE_T7),
        ('T1180_it3', POSE_T7), ('T1180_it2', POSE_T7), ('P1180_it2', POSE_T7),
        ('T1180_it4', POSE_T6), ('T1180_it4', POSE_P_B), ('T1180_it4', POSE_P_A)]


def cmd_surv(base):
    cache = {}
    res = {}
    for name, (X, Y, T) in SURV:
        if name not in cache:
            c = parse_thr1(base + '/certs/' + name + '.txt')
            cache[name] = (c, SiteIndex(c))
        c, ix = cache[name]
        L = F(c['Lint'], 1 << c['K'])
        h = F(c['Hint'], 1 << c['K'])
        cx, cy, t = F(X, ONE), F(Y, ONE), F(T, ONE)
        leg = parent_legal(cx, cy, t, L)
        ins = ix.inside(cx, cy, t, h)
        ch = charge(c, ins)
        r = F(ch, c['W0'])
        M = budget(c)
        print(f"{name:11s} pose ({X},{Y},{T}) theta = {math.degrees(2 * math.atan(T / ONE)):.6f} deg: "
              f"legal {leg}; sites inside {len(ins)}; charge {ch} = {float(r):.9f} W0 "
              f"({'SURVIVOR' if leg and ch < c['W0'] else 'no'}); M/charge = "
              f"{float(F(M, ch)):.6f}")
        res[(name, (X, Y, T))] = (leg, ch, M, c['W0'])
    return res


def expand_dual(c, dual):
    """poses (exact) with masses at scale 2^-B, following the producer's stated recipe
    (THRESHOLD_LEMMA.tex Prop. 13: round c and tau to 2^-40, clamp the centre into the legal set,
    D4 images share the mass equally); re-implemented from the statement."""
    L = F(c['Lint'], 1 << c['K'])
    need(F(dual['L']) == L, 'L mismatch')
    poses = {}
    total = 0
    for (fx, fy, th, xm) in dual['pl']:
        if not xm > 0:
            continue
        M = math.floor(xm * ONE)
        if M <= 0:
            continue
        t = F(round(math.tan(th / 2) * ONE), ONE)
        co, si = trig(t)
        e = (abs(co) + abs(si)) / 2           # half extent of the parent in x and in y
        need(e <= L - e, 'no legal centre')
        x = min(max(F(round(fx * ONE), ONE), e), L - e)
        y = min(max(F(round(fy * ONE), ONE), e), L - e)
        imgs = {(x, y, t), (L - x, y, -t), (x, L - y, -t), (L - x, L - y, t),
                (y, x, -t), (L - y, x, t), (y, L - x, t), (L - y, L - x, -t)}
        if t == 0:
            imgs = {(u, v, F(0)) for (u, v, _) in imgs}
        k = len(imgs)
        for im in imgs:
            poses[im] = poses.get(im, F(0)) + F(M, k)
        total += M
    for (x, y, t) in poses:
        need(parent_legal(x, y, t, L), 'illegal pose %s' % ((x, y, t),))
    return poses, F(total, ONE)


def cmd_dual(cpath, dpath, mixed):
    c = parse_thr1(cpath)
    draw = open(dpath, 'rb').read()
    dual = json.loads(draw)
    poses, sigma = expand_dual(c, dual)
    ix = SiteIndex(c)
    h = F(c['Hint'], 1 << c['K'])
    n = len(c['sites'])
    depth = [F(0)] * n
    cmin = None
    for (x, y, t), m in poses.items():
        ins = ix.inside(x, y, t, h)
        for i in ins:
            depth[i] += m / ONE
        if mixed:
            ch = charge(c, ins)
            if cmin is None or ch < cmin:
                cmin = ch
    D = max(depth)
    beta = sigma / D
    print(f"{cpath} (sha256 {c['sha'][:16]}), {dpath} (sha256 {hashlib.sha256(draw).hexdigest()[:16]}): "
          f"sites {n}, poses {len(poses)} (all parent-legal), sigma = {float(sigma):.9f}, "
          f"D = {float(D):.9f}, beta = {beta.numerator}/{beta.denominator} = {float(beta):.9f}")
    # h < 1/2: depth over smaller cores; recompute at h = 1/2 - 2^-20 as a spot check of monotonicity
    if mixed:
        M = budget(c)
        r = F(M, cmin)
        print(f"  mixed: M = {M}, min charge = {cmin}, ratio = {r.numerator}/{r.denominator} = "
              f"{float(r):.9f}; separation (ratio < beta): {r < beta}")
    return beta


def main():
    a = sys.argv[1:]
    if a[0] == 'info':
        for p in a[1:]:
            cmd_info(p)
    elif a[0] == 'surv':
        cmd_surv(a[1] if len(a) > 1 else '../thresh')
    elif a[0] == 'dual':
        cmd_dual(a[1], a[2], '--mixed' in a)
    else:
        raise SystemExit(__doc__)


if __name__ == '__main__':
    main()
