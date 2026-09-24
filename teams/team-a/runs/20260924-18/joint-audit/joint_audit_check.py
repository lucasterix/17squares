#!/usr/bin/env python3
"""joint-audit: independent exact checker (Team A run 20260924-18, NON-AUTHOR).

Audits research/master/joint-model-20260924/ at origin/main 7acccd2:
  Part A  JOINT_CEILING witness (320 bar, 21 T-pair, 45 S1, 70 S2, containment,
          width/rank screens, 136 orientation-distance inequalities, overlaps,
          perturbation margins, L<U, LP-row provenance, old-witness rejections,
          stronger all-chord countercheck and full strip-hit enumeration).
  Part B  ADAPTIVE_CORE (beta, kappa, exact SAT margin, algebraic identity,
          sampled controls of the analytic lemma, E1V negative controls, and
          the discriminator on every ordered pair of the witness at L=4.674,
          9351/2000 and V).

Own Fraction code only.  Inputs are read with `git show <commit>:<path>`.
The author's check*.py / discover.py were READ, never imported or executed.
Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-18/joint-audit/joint_audit_check.py
Never run with python -O: the assertions are the certificate.
"""
import hashlib
import json
import re
import subprocess
import sys
from fractions import Fraction as Fr
from itertools import combinations
from pathlib import Path

if not __debug__:  # an assert would be stripped by -O; this block is not
    raise SystemExit('refusing to run under python -O: the assertions are the certificate')

GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
MAIN = '7acccd2'
PRODUCER = '1a66aa9b'
TEAMB = '49d4f23'
JP = 'research/master/joint-model-20260924/'
CP = 'research/master/coreline-ceiling-20260924/'
E1V_PATH = 'research/master/spatial-structure-20260924/inputs/e1v.json'
E1V_B = 'teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json'
REFU = 'research/master/open-search-20260923/reference_U.json'

OUT = {}


def show(commit, path, binary=False):
    r = subprocess.run([GIT, '-C', str(ROOT), 'show', f'{commit}:{path}'],
                       capture_output=True, check=True)
    return r.stdout if binary else r.stdout.decode()


def jshow(commit, path):
    return json.loads(show(commit, path))


# ---------------------------------------------------------------- geometry
def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def J(v):
    return (-v[1], v[0])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


class Rect:
    """Closed rectangle: centre c, unit frame e, half sizes hx (along e), hy (along Je)."""

    def __init__(self, c, e, hx, hy):
        assert dot(e, e) == 1
        self.c, self.e, self.f, self.hx, self.hy = c, e, J(e), hx, hy

    def h(self, n):  # support function (n need not be unit)
        return self.hx * abs(dot(n, self.e)) + self.hy * abs(dot(n, self.f))

    def verts(self):
        return [(self.c[0] + sx * self.hx * self.e[0] + sy * self.hy * self.f[0],
                 self.c[1] + sx * self.hx * self.e[1] + sy * self.hy * self.f[1])
                for sx in (-1, 1) for sy in (-1, 1)]

    def normals(self):
        return [self.e, self.f]


def gap_support(R, S):
    """Largest SAT margin over the 4 edge normals (both signs), support form."""
    d = sub(S.c, R.c)
    return max(abs(dot(n, d)) - R.h(n) - S.h(n) for n in R.normals() + S.normals())


def gap_vertex(R, S):
    """Same quantity by explicit vertices (second, independent formula)."""
    best = None
    for n in R.normals() + S.normals():
        a = [dot(n, v) for v in R.verts()]
        b = [dot(n, v) for v in S.verts()]
        for m in (min(b) - max(a), min(a) - max(b)):
            best = m if best is None or m > best else best
    return best


def gap(R, S):
    g1, g2 = gap_support(R, S), gap_vertex(R, S)
    assert g1 == g2, 'support and vertex SAT formulas disagree'
    return g1


def unit_square(p, u):
    return Rect(p, u, Fr(1, 2), Fr(1, 2))


def strictly_inside(z, p, u):
    return all(abs(dot(n, sub(z, p))) < Fr(1, 2) for n in (u, J(u)))


def clip(poly, n, r):
    """Keep {z : n.z <= r} of a convex polygon (exact Sutherland-Hodgman)."""
    out = []
    m = len(poly)
    for k in range(m):
        v, w = poly[k], poly[(k + 1) % m]
        a, b = dot(n, v) - r, dot(n, w) - r
        if a <= 0:
            out.append(v)
        if (a < 0 < b) or (b < 0 < a):
            t = a / (a - b)
            out.append((v[0] + t * (w[0] - v[0]), v[1] + t * (w[1] - v[1])))
    return out


def square_poly(p, u):
    f = J(u)
    h = Fr(1, 2)
    return [(p[0] + sx * h * u[0] + sy * h * f[0], p[1] + sx * h * u[1] + sy * h * f[1])
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def intersect_squares(p, u, q, v):
    poly = square_poly(p, u)
    for n in (v, J(v), (-v[0], -v[1]), (v[1], -v[0])):
        poly = clip(poly, n, dot(n, q) + Fr(1, 2))
    return poly


# ---------------------------------------------------------------- polynomial
def peval(c, x):
    r = Fr(0)
    for a in c:
        r = r * x + a
    return r


def prem(a, b):
    a = list(a)
    while len(a) >= len(b) and any(a):
        if a[0] == 0:
            a.pop(0)
            continue
        q = a[0] / b[0]
        for k in range(len(b)):
            a[k] -= q * b[k]
        a.pop(0)
    while a and a[0] == 0:
        a.pop(0)
    return a


def sturm_count(c, lo, hi):
    n = len(c) - 1
    d = [c[k] * (n - k) for k in range(n)]
    seq = [c, d]
    while True:
        r = prem(seq[-2], seq[-1])
        if not r:
            break
        seq.append([-x for x in r])

    def var(x):
        s = [peval(p, x) for p in seq]
        s = [v for v in s if v != 0]
        return sum(1 for a, b in zip(s, s[1:]) if (a > 0) != (b > 0))
    assert peval(c, lo) != 0 and peval(c, hi) != 0
    return var(lo) - var(hi), len(seq)


# ================================================================ inputs
def load_witness(d):
    p = [(Fr(o['x']), Fr(o['y'])) for o in d['squares']]
    u = [(Fr(o['cos']), Fr(o['sin'])) for o in d['squares']]
    return Fr(d['L']), p, u, sorted(d['near_indices']), Fr(d['sigma'])


def model_check(L, p, u, A, sig=Fr(3937, 4000)):
    """Minimum slack of each model family M1-M7 (negative = violated)."""
    N = len(p)
    T = [i for i in range(N) if i not in A]
    eps, cstar = Fr(1, 64), Fr(8191, 8192)
    Av = (Fr(1), Fr(0))
    Q = [unit_square(p[i], u[i]) for i in range(N)]
    res = {}
    res['M1_wall'] = min(min(x, y, L - x, L - y) for q in Q for (x, y) in q.verts())
    res['M2_bar'] = min(gap(Rect(p[i], Av, hx, hy), Q[j]) for i in A
                        for (hx, hy) in ((sig / 2, Fr(1, 2)), (Fr(1, 2), sig / 2))
                        for j in range(N) if j != i)
    res['M3_TT'] = min(gap(Q[i], Q[j]) for i, j in combinations(T, 2))
    s1 = []
    for i, j in combinations(A, 2):
        dx, dy = (abs(t) for t in sub(p[j], p[i]))
        s1.append(max(dx + eps * dy, dy + eps * dx) - 1)
    res['M4_S1'] = min(s1)
    s2 = []
    for i in A:
        for j in T:
            d = sub(p[j], p[i])
            c, s = u[j]
            K = (1 + (abs(c) + abs(s)) * cstar - abs(abs(c) - abs(s)) * eps) / 2
            s2.append(max(abs(dot(u[j], d)), abs(dot(J(u[j]), d)),
                          abs(d[0]) + eps * abs(d[1]), abs(d[1]) + eps * abs(d[0])) - K)
    res['M5_S2'] = min(s2)
    ws = sorted((abs(c) + abs(s) for c, s in u), reverse=True)
    res['M6_rank'] = min(L - 2 - sum(1 / w for w in ws[:3]), ws[0] - Fr(2289, 2000),
                         ws[1] - Fr(5479, 5000), ws[2] - Fr(21, 20))
    res['M7_dist'] = min(dot(sub(p[i], p[j]), sub(p[i], p[j]))
                         - ((1 + abs(dot(u[i], u[j])) + abs(dot(J(u[i]), u[j]))) / 2) ** 2
                         for i, j in combinations(range(N), 2))
    return res


def main():
    # ---------------------------------------------- 0. integrity
    manifest = jshow(MAIN, JP + 'MANIFEST.json')
    nfiles = 0
    for f in manifest['files']:
        blob = show(MAIN, f['path'], binary=True)
        assert hashlib.sha256(blob).hexdigest() == f['sha256'], f['path']
        assert blob == show(PRODUCER, f['path'], binary=True), f['path']
        nfiles += 1
    OUT['0_integrity'] = f'{nfiles} manifest files match sha256; identical at {PRODUCER} and {MAIN}'

    W = jshow(MAIN, JP + 'WITNESS_SIMPLE.json')
    L, p, u, A, sig = load_witness(W)
    N = 17
    T = [i for i in range(N) if i not in A]
    eps, cstar, rho8 = Fr(1, 64), Fr(8191, 8192), Fr(1, 10**8)
    assert L == Fr(2337, 500) and sig == Fr(3937, 4000) and len(A) == 10 and len(T) == 7
    assert cstar == 1 - eps**2 / 2

    # ---------------------------------------------- A1.1 table and frames
    tex = show(MAIN, JP + 'JOINT_CEILING.tex')
    Fv = (Fr(320868544865, 501219115393), Fr(385050618168, 501219115393))
    Hv = (Fr(376373021103, 468959811665), Fr(279761780704, 468959811665))
    Av = (Fr(1), Fr(0))
    for s in ('320868544865}{501219115393', '385050618168}{501219115393',
              '376373021103}{468959811665', '279761780704}{468959811665'):
        assert s in tex
    for v in (Fv, Hv, Av):
        assert dot(v, v) == 1
    lab = {'A': Av, 'F': Fv, 'H': Hv}
    rows = re.findall(r'^(\d+) & (\d+) & (\d+) & ([AFH]) \\\\', tex, flags=re.M)
    assert len(rows) == 17
    for idx, xs, ys, fl in rows:
        i = int(idx)
        assert p[i] == (Fr(int(xs), 10**9), Fr(int(ys), 10**9)), i
        assert u[i] == lab[fl], i
        assert (fl == 'A') == (i in A)
    OUT['A1.1_table'] = 'TeX table == WITNESS_SIMPLE (17 centres, frames A/F/H exact unit); A=' + str(A) + ' T=' + str(T)

    e1v = jshow(MAIN, E1V_PATH)
    e1b = jshow(TEAMB, E1V_B)
    assert e1v['L'] == e1b['L'] and e1v['squares'] == e1b['squares']
    assert all((Fr(o['cos']), Fr(o['sin'])) == u[i] for i, o in enumerate(e1v['squares']))
    OUT['A1.1_frames_equal_E1V'] = True

    Q = [unit_square(p[i], u[i]) for i in range(N)]
    # ---------------------------------------------- A1.2 containment
    wall = []
    for i in range(N):
        for (x, y) in Q[i].verts():
            wall.append(min(x, y, L - x, L - y))
        hw = (abs(u[i][0]) + abs(u[i][1])) / 2
        m2 = min(p[i][0], p[i][1], L - p[i][0], L - p[i][1]) - hw
        m1 = min(min(x, y, L - x, L - y) for (x, y) in Q[i].verts())
        assert m1 == m2
    assert len(wall) == 68
    minwall = min(wall)
    assert minwall == Fr(337, 250000000) and minwall > Fr(1, 10**6)

    # ---------------------------------------------- A1.3 bars
    bars = []
    for i in A:
        for (hx, hy) in ((sig / 2, Fr(1, 2)), (Fr(1, 2), sig / 2)):
            B = Rect(p[i], Av, hx, hy)
            for j in range(N):
                if j != i:
                    bars.append(gap(B, Q[j]))
    assert len(bars) == 320
    minbar = min(bars)
    assert minbar == Fr(337, 125000000) and minbar > Fr(2, 10**6)

    # ---------------------------------------------- A1.4 T pairs
    tt = [gap(Q[i], Q[j]) for i, j in combinations(T, 2)]
    assert len(tt) == 21
    mintt = min(tt)
    assert mintt == Fr(135100872222447, 50121911539300000000) and mintt > Fr(2, 10**6)

    # ---------------------------------------------- A1.5 S1, S2
    s1 = []
    for i, j in combinations(A, 2):
        dx, dy = (abs(t) for t in sub(p[j], p[i]))
        s1.append(max(dx + eps * dy, dy + eps * dx) - 1)
    s2 = []
    s2arg = None
    for i in A:
        for j in T:
            d = sub(p[j], p[i])
            c, s = u[j]
            w = abs(c) + abs(s)
            K = (1 + w * cstar - abs(abs(c) - abs(s)) * eps) / 2
            # registry S2 form: W = w_lo(1-eps^2/2) - b eps, b=|cos t - sin t|, K=(1+W)/2
            assert K == (1 + (w * (1 - eps**2 / 2) - abs(abs(c) - abs(s)) * eps)) / 2
            # 12 signed options: 4 signed normals of j and 8 signed near-axis surrogates
            opts = [sg * dot(n, d) for n in (u[j], J(u[j])) for sg in (1, -1)]
            opts += [a * d[0] + b * eps * d[1] for a in (1, -1) for b in (1, -1)]
            opts += [a * eps * d[0] + b * d[1] for a in (1, -1) for b in (1, -1)]
            m = max(opts) - K
            m4 = max(abs(dot(u[j], d)), abs(dot(J(u[j]), d)),
                     abs(d[0]) + eps * abs(d[1]), abs(d[1]) + eps * abs(d[0])) - K
            assert m == m4
            if s2arg is None or m < s2arg[0]:
                s2arg = (m, i, j)
            s2.append(m)
    assert len(s1) == 45 and len(s2) == 70
    assert min(s1) == Fr(337, 125000000) and min(s1) > Fr(2, 10**6)
    assert min(s2) == Fr(48448594047063051, 15006713973280000000000) and min(s2) > Fr(3, 10**6)

    # ---------------------------------------------- A1.6 widths and rank
    widths = [abs(c) + abs(s) for c, s in u]
    ws = sorted(widths, reverse=True)
    assert ws[0] > Fr(2289, 2000) and ws[1] > Fr(5479, 5000) and ws[2] > Fr(21, 20)
    rank3 = 2 + sum(1 / w for w in ws[:3])
    assert rank3 == Fr(2915495672245, 705919163033) and L >= rank3 and L > rank3
    # ORIENTATION-PATH Theorem rank: k=5 (N>16) is the same inequality; k=4, k=3 weaker
    assert L >= 2 + 1 / ws[0] + 1 / ws[1] and L >= 2 + 1 / ws[0]
    ntilt = sum(1 for c, s in u if min(abs(c), abs(s)) > Fr(1, 64))
    assert ntilt == 7 and all(min(abs(c), abs(s)) == 0 for c, s in (u[i] for i in A))

    # ---------------------------------------------- A1.7 136 orientation-distance
    dist = {}
    rmax2, bmax = Fr(0), Fr(0)
    for i, j in combinations(range(N), 2):
        b = (1 + abs(dot(u[i], u[j])) + abs(dot(J(u[i]), u[j]))) / 2
        r2 = dot(sub(p[i], p[j]), sub(p[i], p[j]))
        dist[(i, j)] = r2 - b * b
        rmax2, bmax = max(rmax2, r2), max(bmax, b)
    assert len(dist) == 136 and min(dist.values()) >= 0
    mind = min(dist.values())
    argd = min(dist, key=dist.get)
    assert mind == Fr(84250113569, 15625000000000000)
    assert rmax2 < 36 and bmax < 2

    # ---------------------------------------------- A1.8 overlaps
    overl = {}
    for i, j in combinations(range(N), 2):
        g = gap(Q[i], Q[j])
        if g < 0:
            overl[(i, j)] = g
    ec = jshow(MAIN, JP + 'EXACT_CHECK.json')
    stated = {tuple(o['pair']): Fr(o['largest_separation_margin'])
              for o in ec['core_checks']['full_square_overlaps']}
    assert stated == overl
    assert overl[(0, 10)] == Fr(-18260789087272867, 125304778848250000000) < Fr(-1, 10000)
    assert all((i in A) != (j in A) for (i, j) in overl), 'every overlap is near-tilted'
    # EXACT_CHECK minima equal to mine
    cc = ec['core_checks']
    assert Fr(cc['minimum_wall_margin']) == minwall and Fr(cc['minimum_bar_margin']) == minbar
    assert Fr(cc['minimum_T_pair_margin']) == mintt and Fr(cc['minimum_S1_margin']) == min(s1)
    assert Fr(cc['minimum_S2_margin']) == min(s2) and Fr(cc['FC1_rank_rhs']) == rank3
    assert Fr(ec['minimum_squared_distance_margin']) == mind
    assert {tuple(r['pair']): Fr(r['squared_margin']) for r in ec['rows']} == dist
    for s in ('337/250000000', '337/125000000', '135100872222447/50121911539300000000',
              '48448594047063051/15006713973280000000000', '2915495672245/705919163033',
              '84250113569/15625000000000000', '18260789087272867}{125304778848250000000'):
        assert s in tex, s
    OUT['A1_recompute'] = {
        'containment_vertices': 68, 'min_wall': str(minwall),
        'bar_checks': 320, 'min_bar': str(minbar),
        'T_pair_checks': 21, 'min_T_pair': str(mintt),
        'S1_checks': 45, 'min_S1': str(min(s1)),
        'S2_checks': 70, 'min_S2': str(min(s2)), 'min_S2_pair': [s2arg[1], s2arg[2]],
        'widths_top3': [str(w) for w in ws[:3]], 'FC1_rhs': str(rank3), 'L_minus_FC1_rhs': str(L - rank3),
        'tilts_gt_1_64': ntilt,
        'distance_checks': 136, 'min_sq_distance_margin': str(mind), 'min_sq_pair': list(argd),
        'max_r2': str(rmax2), 'max_threshold': str(bmax),
        'overlaps': {f'{i}-{j}': str(g) for (i, j), g in sorted(overl.items())},
    }

    # ---------------------------------------------- A1.9 L < U exactly
    ref = jshow(MAIN, REFU)
    coef = [Fr(c) for c in ref['coefficients_descending']]
    lo, hi = (Fr(x) for x in ref['isolating_interval'])
    assert lo == Fr(9351, 2000) and hi == Fr(11689, 2500)
    cnt, nseq = sturm_count(coef, lo, hi)
    assert cnt == 1 and (peval(coef, lo) > 0) != (peval(coef, hi) > 0)
    assert L < lo and Fr(461300, 99853) < L
    OUT['A1.9_L_below_U'] = (f'2337/500 < 9351/2000 < U; Sturm ({nseq} polys): exactly one root of '
                             'the reference polynomial in (9351/2000, 11689/2500], sign change; '
                             '461300/99853 < 2337/500')

    # ---------------------------------------------- A2 perturbation margins
    three_rho = 3 * rho8
    assert Fr(8) < Fr(9)                       # 2*sqrt2 < 3
    assert minwall > rho8 and minbar > three_rho and mintt > three_rho
    assert min(s1) > three_rho and min(s2) > three_rho
    assert 2 * (1 + eps) < 3                   # S1/S2 surrogate l1 norm loss
    assert mind / 8 > three_rho                # r-b >= (r^2-b^2)/(r+b), r+b<8
    assert all(g < -three_rho for g in overl.values())
    # sampled exact control (NOT proof): 16 deterministic corner patterns
    worst = Fr(0)
    for m in range(16):
        pp = []
        for i in range(N):
            sx = 1 if (m >> (i % 4)) & 1 else -1
            sy = 1 if (m >> ((i + 1) % 4)) & 1 else -1
            pp.append((p[i][0] + sx * rho8, p[i][1] + sy * rho8))
        QQ = [unit_square(pp[i], u[i]) for i in range(N)]
        mw = min(min(x, y, L - x, L - y) for q in QQ for (x, y) in q.verts())
        mb = min(gap(Rect(pp[i], Av, hx, hy), QQ[j]) for i in A
                 for (hx, hy) in ((sig / 2, Fr(1, 2)), (Fr(1, 2), sig / 2)) for j in range(N) if j != i)
        mt = min(gap(QQ[i], QQ[j]) for i, j in combinations(T, 2))
        md = min(dot(sub(pp[i], pp[j]), sub(pp[i], pp[j]))
                 - ((1 + abs(dot(u[i], u[j])) + abs(dot(J(u[i]), u[j]))) / 2) ** 2
                 for i, j in combinations(range(N), 2))
        assert mw >= 0 and mb >= 0 and mt >= 0 and md >= 0
        assert all(gap(QQ[i], QQ[j]) < 0 for (i, j) in overl)
        worst = max(worst, abs(mw - minwall), abs(mb - minbar), abs(mt - mintt))
    assert worst <= three_rho
    OUT['A2_perturbation'] = ('rho=1e-8: wall>rho, gaps/S1/S2>3rho, distance slack/8>3rho with r^2<36,b<2, '
                              'all overlaps<-3rho; 16 exact corner patterns (control only) max shift ' + str(worst))

    # ---------------------------------------------- A2 model rows: old vs new
    newrows = jshow(MAIN, JP + 'SELECTED_ROWS.json')
    oldrows = jshow(MAIN, CP + 'SELECTED_ROWS.json')
    tags = [t[0] for t in newrows['tags']]
    assert len(tags) == 660 and tags.count('orientation_distance') == 136
    keep = [k for k, t in enumerate(tags) if t != 'orientation_distance']
    assert len(keep) == 524 == len(oldrows['rows'])
    for a, k in enumerate(keep):
        assert newrows['rows'][k] == oldrows['rows'][a]
        assert newrows['rhs'][k] == oldrows['rhs'][a]
        assert newrows['tags'][k] == oldrows['tags'][a]
    vec = [c for q in p for c in q] + [L]
    nsat = 0
    for r, b, t in zip(newrows['rows'], newrows['rhs'], newrows['tags']):
        r = [Fr(x) for x in r]
        b = Fr(b)
        assert sum(x * y for x, y in zip(r, vec)) >= b, t
        nsat += 1
        if t[0] == 'orientation_distance':
            i, j = t[1], t[2]
            n = (r[2 * j], r[2 * j + 1])
            assert dot(n, n) == 1 and (r[2 * i], r[2 * i + 1]) == (-n[0], -n[1])
            assert all(x == 0 for k, x in enumerate(r) if k not in (2 * i, 2 * i + 1, 2 * j, 2 * j + 1))
            assert b == (1 + abs(dot(u[i], u[j])) + abs(dot(J(u[i]), u[j]))) / 2
    # provenance of the simplification (rule of coreline-ceiling simplify.py, reimplemented)
    raw = jshow(MAIN, JP + 'WITNESS.json')
    fac = Fr(2337, 500) / Fr(raw['L'])
    for o, q in zip(raw['squares'], p):
        rx = Fr(round(Fr(o['x']) * fac * 10**9), 10**9)
        ry = Fr(round(Fr(o['y']) * fac * 10**9), 10**9)
        assert (rx, ry) == q
    OUT['A2_rows'] = ('660 LP rows = the 524 c73df17a rows (identical rows/rhs/tags, same order) + 136 new '
                      'orientation_distance rows (+n at j, -n at i, n exact rational unit, rhs=(1+|ui.uj|+|Jui.uj|)/2); '
                      f'witness satisfies all {nsat} rows exactly; WITNESS_SIMPLE = WITNESS.json scaled by '
                      '2337/500 / L_raw and rounded to 1e-9 (coreline simplify rule)')

    # ---------------------------------------------- A2 old witness vs (7)
    Lo, po, uo, Ao, _ = load_witness(jshow(MAIN, CP + 'WITNESS_SIMPLE.json'))
    assert Lo == L and uo == u and Ao == A
    fails = {}
    for i, j in combinations(range(N), 2):
        b = (1 + abs(dot(uo[i], uo[j])) + abs(dot(J(uo[i]), uo[j]))) / 2
        m = dot(sub(po[i], po[j]), sub(po[i], po[j])) - b * b
        if m < 0:
            fails[(i, j)] = m
    rej = {tuple(o['pair']): Fr(o['squared_margin']) for o in jshow(MAIN, JP + 'OLD_WITNESS_REJECTIONS.json')}
    assert rej == fails
    changed = [i for i in range(N) if po[i] != p[i]]
    OUT['A2_old_witness'] = {'failing_pairs_of_(7)': [list(k) for k in sorted(fails)],
                             'matches_OLD_WITNESS_REJECTIONS': True, 'centres_changed': changed}

    # ---------------------------------------------- A3 stronger all-chord countercheck
    sc = jshow(MAIN, JP + 'STRONGER_MODEL_COUNTERCHECK.json')
    P = tuple(Fr(x) for x in sc['interior_overlap_point'])
    i0, j0 = sc['full_square_pair']
    a0, k0 = sc['core_strip_square'], sc['axis']
    assert (i0, j0, a0, k0) == (0, 10, 12, 0) and a0 in A
    assert strictly_inside(P, p[0], u[0]) and strictly_inside(P, p[10], u[10])
    assert abs(P[0] - p[12][0]) < sig / 2
    hits = []
    selfhits = []
    for (i, j) in sorted(overl):
        poly = intersect_squares(p[i], u[i], p[j], u[j])
        assert len(poly) >= 3
        for a in A:
            for k in (0, 1):
                lo_k = min(z[k] for z in poly)
                hi_k = max(z[k] for z in poly)
                if max(lo_k, p[a][k] - sig / 2) < min(hi_k, p[a][k] + sig / 2):
                    (selfhits if a in (i, j) else hits).append((i, j, a, 'vertical' if k == 0 else 'horizontal'))
    assert not selfhits
    assert (0, 10, 12, 'vertical') in hits
    # own second point: weighted vertex average of Q0 ∩ Q10 ∩ closed strip of 12
    poly = intersect_squares(p[0], u[0], p[10], u[10])
    poly = clip(poly, (1, 0), p[12][0] + sig / 2)
    poly = clip(poly, (-1, 0), -(p[12][0] - sig / 2))
    wts = list(range(1, len(poly) + 1))
    z = (sum(w * v[0] for w, v in zip(wts, poly)) / sum(wts), sum(w * v[1] for w, v in zip(wts, poly)) / sum(wts))
    assert strictly_inside(z, p[0], u[0]) and strictly_inside(z, p[10], u[10]) and abs(z[0] - p[12][0]) < sig / 2
    OUT['A3_stronger'] = {'author_point_strict_in_Q0_Q10_and_strip12': True,
                          'own_point': [str(z[0]), str(z[1])],
                          'strip_hits': [f'({i},{j})->{a} {ax}' for i, j, a, ax in hits]}

    # ================================================================ Part B
    atex = show(MAIN, JP + 'ADAPTIVE_CORE.tex')
    rho = Fr(1, 10**6)
    a = (Fr('2.324483308'), Fr('4.173998652'))
    bb = (Fr('3.237243807'), Fr('3.388514672'))
    for s in ('2.324483308', '4.173998652', '3.237243807', '3.388514672',
              '320868544865}{501219115393', '385050618168}{501219115393',
              '125000000}{125000587', '999991}{1000000',
              '1080164133655021138260277}', '{7831585454968216961375000000}'):
        assert s in atex, s
    assert a == p[10] and bb == p[0] and u[0] == Fv and dot(Fv, Fv) == 1
    H = L - a[1] + rho
    beta = 1 / (2 * H)
    kappa = 1 - 9 * rho
    assert H >= Fr(1, 2) and 0 < rho < Fr(1, 9)
    assert beta == Fr(125000000, 125000587) and kappa == Fr(999991, 1000000)
    RA = Rect(a, Av, beta / 2, beta / 2)
    RB = Rect(bb, Fv, kappa / 2, kappa / 2)
    g = gap(RA, RB)
    stated = Fr(-1080164133655021138260277, 7831585454968216961375000000)
    assert g == stated and g < 0
    ace = jshow(MAIN, JP + 'ADAPTIVE_CORE_EXCLUSION.json')
    assert Fr(ace['largest_separation_margin']) == g and Fr(ace['axis_core_side']) == beta
    assert Fr(ace['fixed_inner_side']) == kappa and Fr(ace['rho']) == rho and Fr(ace['L']) == L
    # algebraic identity used in the proof, checked at 3 distinct values (degree 2)
    for r in (Fr(1, 10**6), Fr(1, 7), Fr(1, 100), Fr(1, 10)):
        assert 3 * r + (1 - 9 * r) * (1 + 3 * r) / 2 == Fr(1, 2) - 27 * r * r / 2
    OUT['B5_SAT'] = {'H': str(H), 'beta': str(beta), 'kappa': str(kappa), 'margin': str(g),
                     'formulas_agree': True}

    # ---- B2/B3 sampled exact controls of the analytic lemma (NOT proof)
    def pyth(q):
        return ((1 - q * q) / (1 + q * q), 2 * q / (1 + q * q))
    qF = Fv[1] / (1 + Fv[0])
    assert pyth(qF) == Fv
    ctrl_inner = 0
    # B2: moving square, any angle, centre in the closed rho box, contained -> contains a'+beta Q
    for tnum in list(range(0, 41)) + [Fr(k, 10**7) for k in range(-30, 31)]:
        v = pyth(Fr(tnum, 40)) if isinstance(tnum, int) else pyth(tnum)
        wv = abs(v[0]) + abs(v[1])
        for sx in (-1, 1):
            for sy in (-1, 1):
                ap = (a[0] + sx * rho, a[1] + sy * rho)
                if ap[1] + wv / 2 > L:
                    continue            # not contained: hypothesis fails
                inner = Rect(ap, Av, beta / 2, beta / 2)
                assert all(inner.h(n) <= Fr(1, 2) for n in (v, J(v)))
                ctrl_inner += 1
    # B3: obstacle frame u' within rho of u (exact Pythagorean frames), centres at box corners
    ctrl_obst = 0
    for dq in (Fr(0), Fr(1, 2 * 10**6), Fr(-1, 2 * 10**6), Fr(1, 4 * 10**6), Fr(-1, 4 * 10**6)):
        up = pyth(qF + dq)
        if max(abs(up[0] - Fv[0]), abs(up[1] - Fv[1])) > rho:
            continue
        for m in range(16):
            s = [1 if (m >> t) & 1 else -1 for t in range(4)]
            ap = (a[0] + s[0] * rho, a[1] + s[1] * rho)
            bp = (bb[0] + s[2] * rho, bb[1] + s[3] * rho)
            ctr = (bp[0] + a[0] - ap[0], bp[1] + a[1] - ap[1])
            for zz in RB.verts():
                assert strictly_inside(zz, ctr, up)
            ctrl_obst += 1
    assert ctrl_inner > 0 and ctrl_obst > 0
    OUT['B2_B3_sampled_controls'] = f'{ctrl_inner} inner-core and {ctrl_obst} obstacle-inclusion exact samples pass (control only)'

    # ---- E1V negative controls
    LV = Fr(e1v['L'])
    pe = [(Fr(o['x']), Fr(o['y'])) for o in e1v['squares']]
    ue = [(Fr(o['cos']), Fr(o['sin'])) for o in e1v['squares']]
    assert LV == Fr(11689, 2500) and all(dot(v, v) == 1 for v in ue)
    QE = [unit_square(pe[i], ue[i]) for i in range(N)]
    assert min(min(x, y, LV - x, LV - y) for q in QE for (x, y) in q.verts()) >= 0
    e1gaps = [gap(QE[i], QE[j]) for i, j in combinations(range(N), 2)]
    assert min(e1gaps) >= 0
    # author's 160 controls reproduced
    rep = []
    for i in A:
        Hh = min(pe[i][0], pe[i][1], LV - pe[i][0], LV - pe[i][1]) + rho
        C = Rect(pe[i], Av, 1 / (4 * Hh), 1 / (4 * Hh))
        for j in range(N):
            if j != i:
                rep.append(gap(C, Rect(pe[j], ue[j], kappa / 2, kappa / 2)))
    assert len(rep) == 160 and min(rep) >= 0
    assert min(rep) == Fr(ace['E1V_minimum_gap']) and ace['E1V_positive_pair_checks'] == 160
    # stronger control: every square as the free-angle moving square, nearest wall, two rho values
    e1all = {}
    for rr in (Fr(1, 10**6), Fr(1, 10**12)):
        kk = 1 - 9 * rr
        vals = []
        for i in range(N):
            Hh = min(pe[i][0], pe[i][1], LV - pe[i][0], LV - pe[i][1]) + rr
            assert Hh >= Fr(1, 2)
            C = Rect(pe[i], Av, 1 / (4 * Hh), 1 / (4 * Hh))
            for j in range(N):
                if j != i:
                    vals.append(gap(C, Rect(pe[j], ue[j], kk / 2, kk / 2)))
        assert len(vals) == 272 and min(vals) >= 0, 'lemma would exclude an actual packing'
        e1all[str(rr)] = {'checks': 272, 'min_gap': str(min(vals))}
    OUT['B_E1V_controls'] = {'E1V_is_packing': True, 'min_E1V_pair_gap': str(min(e1gaps)),
                             'author_160_reproduced_min': str(min(rep)), 'all_272_ordered_pairs': e1all}

    # ---- E1 at U control (legacy 60-digit centres; E1V exact unit frames as references,
    #      within 3.3e-13 < rho of the legacy frames; L_ref = legacy L + 1e-50 >= U)
    leg = jshow(MAIN, 'archive/legacy_workspace/candidate_data.json')
    LU = Fr(leg['L']) + Fr(1, 10**50)
    assert Fr(9351, 2000) < LU < Fr(11689, 2500)
    pl = [(Fr(o['x']), Fr(o['y'])) for o in leg['squares']]
    fd = max(abs(Fr(o[k]) - ue[i][0 if k == 'cos' else 1]) for i, o in enumerate(leg['squares']) for k in ('cos', 'sin'))
    assert fd < Fr(1, 10**12)
    e1u = []
    for i in range(N):
        Hh = min(pl[i][0], pl[i][1], LU - pl[i][0], LU - pl[i][1]) + rho
        C = Rect(pl[i], Av, 1 / (4 * Hh), 1 / (4 * Hh))
        for j in range(N):
            if j != i:
                e1u.append(gap(C, Rect(pl[j], ue[j], kappa / 2, kappa / 2)))
    assert len(e1u) == 272 and min(e1u) >= 0, 'lemma would exclude E1 at U'
    OUT['B_E1U_control'] = {'checks': 272, 'min_gap': str(min(e1u)), 'max_frame_ref_diff': float(fd)}

    # ---- discriminator on the witness at three container sides (all ordered pairs)
    disc = {}
    for Lp in (Fr(2337, 500), Fr(9351, 2000), Fr(11689, 2500)):
        fired = []
        for i in range(N):
            Hh = min(p[i][0], p[i][1], Lp - p[i][0], Lp - p[i][1]) + rho
            C = Rect(p[i], Av, 1 / (4 * Hh), 1 / (4 * Hh))
            for j in range(N):
                if j != i:
                    gg = gap(C, Rect(p[j], u[j], kappa / 2, kappa / 2))
                    if gg < 0:
                        fired.append(f'{i}<-{j}:{float(gg):.3e}')
        disc[str(Lp)] = fired
    assert any(x.startswith('10<-0:') for x in disc['2337/500'])
    OUT['B_discriminator_on_witness'] = disc

    # ---- model controls: witness passes, E1V (actual packing) passes, mutations fail
    mw_ = model_check(L, p, u, A)
    assert all(v >= 0 for v in mw_.values())
    me_ = model_check(LV, pe, ue, A)
    assert all(v >= 0 for v in me_.values()), 'a model row rejects an actual packing'
    muts = {}
    pm = list(p); pm[10] = (p[10][0], p[10][1] + Fr(2, 10**6)); muts['M1 y10+2e-6'] = model_check(L, pm, u, A)
    muts['M2 L-1e-5'] = model_check(L - Fr(1, 10**5), p, u, A)
    muts['M3 square 10 typed tilted'] = model_check(L, p, u, [i for i in A if i != 10])
    muts['M4 sigma=1'] = model_check(L, p, u, A, sig=Fr(1))
    pm = list(p); pm[7] = (p[7][0] - Fr(1, 100), p[7][1]); muts['M5 x7-1e-2'] = model_check(L, pm, u, A)
    det = {}
    for k, r in muts.items():
        bad = sorted(n for n, v in r.items() if v < 0)
        assert bad, k
        det[k] = bad
    kbad = Fr(1, 10**6)
    assert 3 * kbad + (1 - 8 * kbad) * (1 + 3 * kbad) / 2 > Fr(1, 2)
    OUT['controls_model'] = {'witness_min': {k: str(v) for k, v in mw_.items()},
                             'E1V_passes_all_rows_min': {k: str(v) for k, v in me_.items()},
                             'mutations_detected': det}
    OUT['verdict'] = 'AUDIT PASS'
    (HERE / 'AUDIT_RESULT.json').write_text(json.dumps(OUT, indent=1, sort_keys=True) + '\n')
    print(json.dumps({k: OUT[k] for k in ('A1.9_L_below_U', 'A2_rows', 'B5_SAT')}, indent=1)[:3000])
    print('A3 strip hits:', OUT['A3_stronger']['strip_hits'])
    print('discriminator:', json.dumps(disc))
    print('AUDIT PASS: package integrity, 17 centres, 68 vertices, 320 bar, 21 T-pair, 45 S1, 70 S2, rank, '
          '136 distance, 10 overlaps, perturbation, L<U, 660 rows, old-witness rejections, all-chord failure, '
          'adaptive-core SAT, E1V controls')


if __name__ == '__main__':
    main()
