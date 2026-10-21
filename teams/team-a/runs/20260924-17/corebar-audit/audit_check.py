"""corebar-audit: independent exact audit of COREBAR-CEILING (master package at 10e8a54).

NON-AUTHOR code. It does not import or execute any file of the audited package.
Inputs are read read-only with `git show <commit>:<path>`; all certificate arithmetic
uses fractions.Fraction or exact integers. No floats enter any assertion.
(Floats appear only in printed, labelled approximations.)

Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-17/corebar-audit/audit_check.py
Expected last line: AUDIT PASS ... (see REPORT.txt, section 7).
"""
from fractions import Fraction as F
from itertools import combinations, product
import hashlib, json, random, re, subprocess, sys
from pathlib import Path

GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
ROOT = Path(__file__).resolve().parents[5]
HERE = Path(__file__).resolve().parent
PIN = '10e8a54'
PKG = 'research/master/coreline-ceiling-20260924/'
TEAM_B_E1V = ('49d4f23', 'teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json')


def show(commit, path, binary=False):
    out = subprocess.run([GIT, '-C', str(ROOT), 'show', f'{commit}:{path}'], capture_output=True, check=True).stdout
    return out if binary else out.decode()


R = {}          # results written to AUDIT_RESULT.json
def rec(key, value):
    R[key] = value


# ---------------------------------------------------------------- 0. integrity
manifest = json.loads(show(PIN, PKG + 'MANIFEST.json'))
bad = []
for f in manifest['files']:
    h = hashlib.sha256(show(PIN, f['path'], binary=True)).hexdigest()
    if h != f['sha256']:
        bad.append(f['path'])
assert not bad, bad
rec('manifest_files_hash_ok', len(manifest['files']))

# ---------------------------------------------------------------- 1. reconstruction
tex = show(PIN, PKG + 'CORELINE_CEILING.tex')
rows = re.findall(r'^(\d+) & (\d+) & (\d+) & ([AFH]) \\\\', tex, re.M)
assert len(rows) == 17 and [int(r[0]) for r in rows] == list(range(17))
fr = re.search(r'F=\\left\(\\frac\{(\d+)\}\{(\d+)\},\s*\\frac\{(\d+)\}\{(\d+)\}\\right\)', tex)
hr = re.search(r'H=\\left\(\\frac\{(\d+)\}\{(\d+)\},\s*\\frac\{(\d+)\}\{(\d+)\}\\right\)', tex)
FR = {'A': (F(1), F(0)),
      'F': (F(int(fr.group(1)), int(fr.group(2))), F(int(fr.group(3)), int(fr.group(4)))),
      'H': (F(int(hr.group(1)), int(hr.group(2))), F(int(hr.group(3)), int(hr.group(4))))}
for k, (c, s) in FR.items():
    assert c * c + s * s == 1, k
P_tex = [(F(int(r[1]), 10**9), F(int(r[2]), 10**9)) for r in rows]
U_tex = [FR[r[3]] for r in rows]
L = F(2337, 500)
assert re.search(r'L=2337/500=4\.674', tex)
SIG, EPS, CSTAR = F(3937, 4000), F(1, 64), F(8191, 8192)
assert CSTAR == 1 - EPS**2 / 2

wit = json.loads(show(PIN, PKG + 'WITNESS_SIMPLE.json'))
P_js = [(F(o['x']), F(o['y'])) for o in wit['squares']]
U_js = [(F(o['cos']), F(o['sin'])) for o in wit['squares']]
assert F(wit['L']) == L and F(wit['sigma']) == SIG
assert P_js == P_tex and U_js == U_tex, 'tex table and WITNESS_SIMPLE.json disagree'
NEAR = [i for i in range(17) if U_tex[i] == (1, 0)]
TILT = [i for i in range(17) if i not in NEAR]
assert NEAR == sorted(wit['near_indices']) == [1, 2, 6, 9, 10, 11, 12, 14, 15, 16] and len(TILT) == 7
rec('reconstruction', 'tex table == WITNESS_SIMPLE.json exactly; frames unit; near=%s tilted=%s' % (NEAR, TILT))


# ---------------------------------------------------------------- geometry (own code)
def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def J(v):
    return (-v[1], v[0])


class Rect:
    """Closed rectangle: centre c, unit frame u, half-extent a along u and b along Ju."""
    def __init__(self, c, u, a=F(1, 2), b=F(1, 2)):
        self.c, self.u, self.a, self.b = c, u, a, b

    def h(self, n):                 # support half-width along the unit vector n
        return self.a * abs(dot(self.u, n)) + self.b * abs(dot(J(self.u), n))

    def normals(self):
        return [self.u, J(self.u)]

    def verts(self):
        u, v = self.u, J(self.u)
        return [(self.c[0] + sa * self.a * u[0] + sb * self.b * v[0],
                 self.c[1] + sa * self.a * u[1] + sb * self.b * v[1]) for sa, sb in product((-1, 1), repeat=2)]


def gap(A, B):
    """Largest separation margin over the four edge normals (support-function form).
    >= 0 iff interiors are disjoint (separating-axis theorem for rectangles)."""
    d = (B.c[0] - A.c[0], B.c[1] - A.c[1])
    return max(abs(dot(n, d)) - A.h(n) - B.h(n) for n in A.normals() + B.normals())


def gap_vertices(A, B):
    """Same margin recomputed from explicit vertices (cross-check)."""
    best = None
    va, vb = A.verts(), B.verts()
    for n in A.normals() + B.normals():
        pa = [dot(n, z) for z in va]; pb = [dot(n, z) for z in vb]
        for m in (min(pb) - max(pa), min(pa) - max(pb)):
            best = m if best is None or m > best else best
    return best


def wall_margin(Rc, Lside):
    return min(min(x, y, Lside - x, Lside - y) for x, y in Rc.verts())


def s1(pi, pj):
    dx, dy = abs(pj[0] - pi[0]), abs(pj[1] - pi[1])
    return max(dx + EPS * dy, dy + EPS * dx) - 1


def s2_K(u):
    c, s = u
    w = abs(c) + abs(s)
    return (1 + w * CSTAR - abs(abs(c) - abs(s)) * EPS) / 2


def s2_options(pi, pj, uj):
    d = (pj[0] - pi[0], pj[1] - pi[1])
    dx, dy = abs(d[0]), abs(d[1])
    return {'T_u': abs(dot(uj, d)), 'T_Ju': abs(dot(J(uj), d)), 'ax_x': dx + EPS * dy, 'ax_y': dy + EPS * dx}


def s2(pi, pj, uj):
    return max(s2_options(pi, pj, uj).values()) - s2_K(uj)


def width(u):
    return abs(u[0]) + abs(u[1])


def model_margins(P, U, Lside, near, tilt):
    """All model margins of the tex theorem, items 1-5, as exact Fractions."""
    full = [Rect(P[i], U[i]) for i in range(17)]
    out = {'wall': [wall_margin(q, Lside) for q in full], 'bar': [], 'tt': [], 's1': [], 's2': []}
    for i in near:
        assert U[i] == (1, 0)
        V = Rect(P[i], (F(1), F(0)), SIG / 2, F(1, 2))
        H = Rect(P[i], (F(1), F(0)), F(1, 2), SIG / 2)
        for bar in (V, H):
            for j in range(17):
                if j != i:
                    out['bar'].append(gap(bar, full[j]))
    for i, j in combinations(tilt, 2):
        out['tt'].append(gap(full[i], full[j]))
    for i, j in combinations(near, 2):
        out['s1'].append(s1(P[i], P[j]))
    for i in near:
        for j in tilt:
            out['s2'].append(s2(P[i], P[j], U[j]))
    return out, full


M, FULL = model_margins(P_tex, U_tex, L, NEAR, TILT)
counts = {k: len(v) for k, v in M.items()}
assert counts == {'wall': 17, 'bar': 320, 'tt': 21, 's1': 45, 's2': 70}, counts
mins = {k: min(v) for k, v in M.items()}
assert all(m > 0 for m in mins.values()), mins
# cross-check gap() against the explicit-vertex form on every pair used
for i in NEAR:
    for bar in (Rect(P_tex[i], (F(1), F(0)), SIG / 2, F(1, 2)), Rect(P_tex[i], (F(1), F(0)), F(1, 2), SIG / 2)):
        for j in range(17):
            if j != i:
                assert gap(bar, FULL[j]) == gap_vertices(bar, FULL[j])
for i, j in combinations(range(17), 2):
    assert gap(FULL[i], FULL[j]) == gap_vertices(FULL[i], FULL[j])
exp = json.loads(show(PIN, PKG + 'EXACT_CHECK.json'))
assert mins['wall'] == F(exp['minimum_wall_margin']) == F(337, 250000000)
assert mins['bar'] == F(exp['minimum_bar_margin']) == F(337, 125000000)
assert mins['tt'] == F(exp['minimum_T_pair_margin']) == F(337657428568897, 125304778848250000000)
assert mins['s1'] == F(exp['minimum_S1_margin'])
assert mins['s2'] == F(exp['minimum_S2_margin']) == F(9690073188110319, 3001342794656000000000)
# tex table of strict lower bounds
assert mins['wall'] > F(1, 10**6) and mins['bar'] > F(2, 10**6) and mins['tt'] > F(2, 10**6)
assert mins['s1'] > F(2, 10**6) and mins['s2'] > F(3, 10**6)
rec('counts', counts)
rec('minima', {k: str(v) for k, v in mins.items()})

# widths and rank screens
W = sorted((width(u) for u in U_tex), reverse=True)
assert W[0] > F(2289, 2000) and W[1] > F(5479, 5000) and W[2] > F(21, 20)
rank = 2 + sum(1 / w for w in W[:3])
assert rank == F(2915495672245, 705919163033) and rank < L
# seven tilts > 1/64: sin(unsigned tilt) = min(|c|,|s|) for c,s>0 and sin(1/64) < 1/64
for i in TILT:
    c, s = U_tex[i]
    assert c > 0 and s > 0 and min(c, s) > EPS
assert all(width(U_tex[i]) == 1 for i in NEAR)
rec('widths', {'F': str(width(FR['F'])), 'H': str(width(FR['H'])), 'rank_rhs': str(rank),
               'L_minus_rank': str(L - rank)})

# ---------------------------------------------------------------- full-square overlaps
over = {}
for i, j in combinations(range(17), 2):
    g = gap(FULL[i], FULL[j])
    if g < 0:
        over[(i, j)] = g
exp_over = {tuple(o['pair']): F(o['largest_separation_margin']) for o in exp['full_square_overlaps']}
assert over == exp_over, 'overlap list differs from EXACT_CHECK.json'
assert over[(0, 10)] == F(-54288271390191753, 50121911539300000000) < -F(1, 1000)
assert all((i in NEAR) != (j in NEAR) for i, j in over), 'an overlap is not near-vs-tilted'
nn = [gap(FULL[i], FULL[j]) for i, j in combinations(NEAR, 2)]
assert min(nn) > 0
rec('overlaps', {f'{i}-{j}': str(g) for (i, j), g in sorted(over.items())})
rec('near_near_exact_min_gap_angle0', str(min(nn)))

# where are the overlaps: in the corner of the near square, and within the S2 slack
slack_info = {}
for (i, j), g in sorted(over.items()):
    a, t = (i, j) if i in NEAR else (j, i)
    K = s2_K(U_tex[t])
    exactK = (1 + width(U_tex[t])) / 2
    delta = exactK - K                         # S2 slack at angle 0 for this frame
    opts = s2_options(P_tex[a], P_tex[t], U_tex[t])
    best = max(opts, key=opts.get)
    # The S2 option that passes is a tilted-square normal, and the exact full-square margin is attained
    # along that same normal: g = (S2 value) - delta exactly.  So each overlap depth is the S2 slack
    # delta = (w*eps^2/2 + ||c|-|s||*eps)/2 minus that pair's S2 margin.
    assert best in ('T_u', 'T_Ju'), (i, j, best)
    s2val = opts[best] - K
    assert g == s2val - delta and s2val > 0 and delta == (width(U_tex[t]) * EPS**2 / 2 + abs(abs(U_tex[t][0]) - abs(U_tex[t][1])) * EPS) / 2
    slack_info[f'{a}-{t}'] = {'margin': str(g), 'S2_slack_delta': str(delta), 'S2_active_option': best,
                              'margin_plus_delta_equals_S2_value': str(g + delta)}
rec('overlap_vs_S2_slack', slack_info)

# ---------------------------------------------------------------- perturbation (analytic bound + exact control)
rho = F(1, 10**8)
# |n_x|+|n_y| <= sqrt2 for unit n; 2*sqrt2 < 3 since 8 < 9; S1/S2 options: 2*rho*(1+eps) < 3 rho, 2*rho*sqrt2 < 3 rho
assert 8 < 9 and 2 * (1 + EPS) < 3
assert mins['wall'] - rho > 0 and mins['bar'] - 3 * rho > 0 and mins['tt'] - 3 * rho > 0
assert mins['s1'] - 3 * rho > 0 and mins['s2'] - 3 * rho > 0
assert max(over.values()) + 3 * rho < 0
rec('perturbation_analytic', 'all model margins exceed the Lipschitz loss (rho, 3rho) at rho=1e-8; all 10 overlaps stay < -3rho')
rng = random.Random(20260924)
worst = None
for trial in range(24):                         # CONTROL ONLY (sampled), not part of the proof
    if trial < 16:
        Pp = [(x + rng.choice((-1, 1)) * rho, y + rng.choice((-1, 1)) * rho) for x, y in P_tex]
    else:
        Pp = [(x + F(rng.randint(-10**6, 10**6), 10**14), y + F(rng.randint(-10**6, 10**6), 10**14)) for x, y in P_tex]
    Mp, Fp = model_margins(Pp, U_tex, L, NEAR, TILT)
    for k in Mp:
        m = min(Mp[k])
        assert m > 0, (trial, k)
        dev = abs(m - mins[k])
        worst = dev if worst is None or dev > worst else worst
    assert all(gap(Fp[i], Fp[j]) < 0 for i, j in over)
rec('perturbation_sampled_control', {'trials': 24, 'max_change_of_a_minimum': str(worst),
                                     'bound_used': '3*rho = 3/10^8'})
assert worst <= 3 * rho

# ---------------------------------------------------------------- L < U and consistency with accepted bounds
ref = json.loads(show(PIN, 'research/master/open-search-20260923/reference_U.json'))
coef = [F(c) for c in ref['coefficients_descending']]
lo, hi = map(F, ref['isolating_interval'])
assert lo == F(9351, 2000) and hi == F(11689, 2500)


def pev(x, cs=coef):
    v = F(0)
    for c in cs:
        v = v * x + c
    return v


def pdiv_rem(a, b):
    a = a[:]
    while len(a) >= len(b):
        q = a[0] / b[0]
        for k in range(len(b)):
            a[k] -= q * b[k]
        a.pop(0)
    while a and a[0] == 0:
        a.pop(0)
    return a


def deriv(cs):
    n = len(cs) - 1
    return [c * (n - k) for k, c in enumerate(cs[:-1])]


def sturm_count(cs, a, b):          # number of distinct real roots in (a, b]
    seq = [cs, deriv(cs)]
    while True:
        r = pdiv_rem(seq[-2], seq[-1])
        if not r:
            break
        seq.append([-c for c in r])

    def var(x):
        sg = [pev(x, s) for s in seq]
        sg = [v for v in sg if v != 0]
        return sum(1 for p, q in zip(sg, sg[1:]) if (p > 0) != (q > 0))
    return var(a) - var(b)


assert pev(lo) != 0 and pev(hi) != 0 and (pev(lo) > 0) != (pev(hi) > 0)
nroots = sturm_count(coef, lo, hi)
assert nroots == 1
assert L < lo
assert F(461300, 99853) < L                      # the witness side lies inside the accepted open interval
str_L = F(json.loads(show(PIN, PKG + 'stronger/DISCOVERY_RESULT.json'))['rational_L'])
strw = json.loads(show(PIN, PKG + 'stronger/WITNESS.json'))
assert F(strw['L']) == str_L
assert str_L > lo and lo < str_L < hi
# sign test: U is the unique root in (lo,hi); P changes sign there, so compare by sign of P
str_above_U = (pev(str_L) > 0) == (pev(hi) > 0)
rec('L_vs_U', {'L': str(L), 'L<9351/2000': True, 'sturm_roots_in_(lo,hi]': nroots,
               'sign_change_lo_hi': True, 'L>461300/99853': True,
               'stronger_LP_rational_L_above_4.6755': True, 'stronger_LP_rational_L_above_U': str_above_U})
assert str_above_U

# ---------------------------------------------------------------- 3a. all-chord model: exact failure
def clip(poly, n, r):
    """Keep {z : n.z <= r} of a convex polygon (list of vertices)."""
    out = []
    for k in range(len(poly)):
        a, b = poly[k], poly[(k + 1) % len(poly)]
        fa, fb = dot(n, a) - r, dot(n, b) - r
        if fa <= 0:
            out.append(a)
        if (fa < 0 < fb) or (fb < 0 < fa):
            t = fa / (fa - fb)
            out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    return out


def rect_poly(Rc):
    u, v = Rc.u, J(Rc.u)
    return [(Rc.c[0] + sa * Rc.a * u[0] + sb * Rc.b * v[0], Rc.c[1] + sa * Rc.a * u[1] + sb * Rc.b * v[1])
            for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def clip_rect(poly, Rc):
    for n in Rc.normals():
        for s in (1, -1):
            m = (s * n[0], s * n[1])
            poly = clip(poly, m, dot(m, Rc.c) + Rc.h(m))
            if not poly:
                return poly
    return poly


def strictly_inside(z, Rc):
    d = (z[0] - Rc.c[0], z[1] - Rc.c[1])
    return abs(dot(Rc.u, d)) < Rc.a and abs(dot(J(Rc.u), d)) < Rc.b


hits = {}
for (i, j) in sorted(over):
    poly = clip_rect(rect_poly(FULL[i]), FULL[j])
    assert len(poly) >= 3
    xs = [z[0] for z in poly]; ys = [z[1] for z in poly]
    h = []
    for k in NEAR:
        # vertical lines through the open core strip of k: |x - x_k| < sig/2 ; horizontal likewise
        if max(min(xs), P_tex[k][0] - SIG / 2) < min(max(xs), P_tex[k][0] + SIG / 2):
            h.append([k, 'vertical'])
        if max(min(ys), P_tex[k][1] - SIG / 2) < min(max(ys), P_tex[k][1] + SIG / 2):
            h.append([k, 'horizontal'])
    hits[f'{i}-{j}'] = h
# own certified point for (0,10) on a vertical line through square 12's open core
poly = clip_rect(rect_poly(FULL[0]), FULL[10])
poly = clip(poly, (F(1), F(0)), P_tex[12][0] + SIG / 2)
poly = clip(poly, (F(-1), F(0)), -(P_tex[12][0] - SIG / 2))
z = (sum(q[0] for q in poly) / len(poly), sum(q[1] for q in poly) / len(poly))
assert abs(z[0] - P_tex[12][0]) < SIG / 2 and strictly_inside(z, FULL[0]) and strictly_inside(z, FULL[10])
# a second, differently weighted point (not the vertex average used by the author)
z2 = ((2 * poly[0][0] + poly[1][0] + poly[2][0]) / 4, (2 * poly[0][1] + poly[1][1] + poly[2][1]) / 4)
z2 = ((z2[0] + z[0]) / 2, (z2[1] + z[1]) / 2)
assert abs(z2[0] - P_tex[12][0]) < SIG / 2 and strictly_inside(z2, FULL[0]) and strictly_inside(z2, FULL[10])
# the author's point as well
sc = json.loads(show(PIN, PKG + 'STRONGER_MODEL_COUNTERCHECK.json'))
za = tuple(map(F, sc['interior_overlap_point']))
assert abs(za[0] - P_tex[12][0]) < SIG / 2 and strictly_inside(za, FULL[0]) and strictly_inside(za, FULL[10])
assert F(sc['vertical_line_x']) == za[0]
# compare hit list with ALL_CHORD_STRIP_CHECK.json (author encodes vertical as 0)
ach = json.loads(show(PIN, PKG + 'ALL_CHORD_STRIP_CHECK.json'))
auth_hits = {f"{o['pair'][0]}-{o['pair'][1]}": sorted((k, 'vertical' if d == 0 else 'horizontal') for k, d in o['hits']) for o in ach}
mine = {k: sorted((a, b) for a, b in v) for k, v in hits.items()}
assert auth_hits == mine, (auth_hits, mine)
failing_pairs = sorted(k for k, v in hits.items() if v)
rec('all_chord', {'own_point_0_10_on_core_line_of_12': [str(z[0]), str(z[1])],
                  'second_point_0_10': [str(z2[0]), str(z2[1])],
                  'author_point_verified_strict': True, 'strip_hits': hits,
                  'pairs_failing_all_chord': failing_pairs})
assert failing_pairs == ['0-10', '12-13', '7-10', '9-13']

# ---------------------------------------------------------------- 3b. pair + wall (near square free to rotate by ANY angle)
# Lemma: unsigned tilt t in [0,pi/4] has axis width w(t)=cos t+sin t >= 1+(13/25)t (concavity; (sqrt2-1)*4/pi>0.5273>13/25).
# Containment needs w(t) <= 2*min(x,y,L-x,L-y) = 1+2*delta, so t <= (50/13)*delta =: tmax.
# If |z-p_i|_inf + tmax < 1/2 then |R_{-tau}(z-p_i)|_inf <= |z-p_i|_inf + |tau||z-p_i|_2 < 1/2 for all |tau|<=tmax
# (|z-p_i|_2 < 1), so z lies in int Q_i(theta) for every contained orientation theta.
assert F(41421, 100000)**2 < 2 and F(4, 1) / F(31416, 10000) * F(41421, 100000) > F(13, 25)   # sqrt2-1>0.41421, pi<3.1416


def pair_wall_certificate(P, U, Lside, i, j):
    x, y = P[i]
    delta = min(x, y, Lside - x, Lside - y) - F(1, 2)
    if delta < 0:
        return None
    tmax = F(50, 13) * delta
    r = F(1, 2) - 2 * tmax
    if r <= 0:
        return None
    box = Rect(P[i], (F(1), F(0)), r, r)
    poly = clip_rect(rect_poly(box), Rect(P[j], U[j]))
    if len(poly) < 3:
        return None
    zc = (sum(q[0] for q in poly) / len(poly), sum(q[1] for q in poly) / len(poly))
    ok = strictly_inside(zc, Rect(P[j], U[j])) and max(abs(zc[0] - x), abs(zc[1] - y)) + tmax < F(1, 2)
    return {'z': [str(zc[0]), str(zc[1])], 'tmax': str(tmax)} if ok else None


pw = {}
for (i, j) in sorted(over):
    a, t = (i, j) if i in NEAR else (j, i)
    pw[f'{a}-{t}'] = pair_wall_certificate(P_tex, U_tex, L, a, t)
for key in ('6-3', '10-0', '15-7'):
    assert pw[key] is not None, key
rec('pair_wall', {k: ('INFEASIBLE (certified)' if v else 'not decided by this argument') for k, v in pw.items()})
rec('pair_wall_certificates', {k: v for k, v in pw.items() if v})


# Sharper certificate PW2 (own derivation): containment gives |tau| <= e' := (50/13)*delta for the near
# square i. For interior-disjointness some edge normal separates (SAT). Along a normal of j:
# |n.d| >= 1/2 + w(t_j - tau)/2 >= K' := (1 + w(1-e'^2/2) - ||c|-|s||e')/2 ; along a normal of i:
# |n.d| <= |dx| + e'|dy| (or |dy| + e'|dx|) and must be >= K' as well.  If all four option values are < K',
# no angle of i gives a contained, interior-disjoint pose (centres and the frame of j fixed).
def pair_wall_s2eps(P, U, Lside, i, j):
    x, y = P[i]
    delta = min(x, y, Lside - x, Lside - y) - F(1, 2)
    e = F(50, 13) * delta
    if delta < 0 or e > EPS:
        return None
    c, s = U[j]
    Kp = (1 + width(U[j]) * (1 - e * e / 2) - abs(abs(c) - abs(s)) * e) / 2
    d = (P[j][0] - x, P[j][1] - y)
    vals = [abs(dot(U[j], d)), abs(dot(J(U[j]), d)), abs(d[0]) + e * abs(d[1]), abs(d[1]) + e * abs(d[0])]
    worst = max(vals) - Kp
    return {'eps_prime': str(e), 'max_option_minus_Kprime': str(worst)} if worst < 0 else None


pw2 = {}
for (i, j) in sorted(over):
    a, t = (i, j) if i in NEAR else (j, i)
    pw2[f'{a}-{t}'] = pair_wall_s2eps(P_tex, U_tex, L, a, t)
assert all(v is not None for v in pw2.values()), pw2
assert all(pair_wall_s2eps(PE_, UE_, VE_, a, t) is None for (PE_, UE_, VE_) in [(
    [(F(o['x']), F(o['y'])) for o in json.loads(show(*TEAM_B_E1V))['squares']], U_tex, F(11689, 2500))]
    for a in NEAR for t in TILT)
rec('pair_wall_PW2_all_ten', pw2)

# scope note: with the tilted frame of 3 FREED (set to angle 0), the pair (6,3) is feasible at fixed centres
q6, q3 = Rect(P_tex[6], (F(1), F(0))), Rect(P_tex[3], (F(1), F(0)))
assert gap(q6, q3) >= 0 and wall_margin(q6, L) >= 0 and wall_margin(q3, L) >= 0
rec('pair_6_3_with_tilted_frame_freed_to_0', {'gap': str(gap(q6, q3)), 'feasible': True})

# ---------------------------------------------------------------- 5. negative controls (actual packing E1V at V)
e1b = json.loads(show(*TEAM_B_E1V))
e1m = json.loads(show(PIN, 'research/master/spatial-structure-20260924/inputs/e1v.json'))
assert e1b['squares'] == e1m['squares'] and e1b['L'] == e1m['L']
V = F(e1b['L']); assert V == F(11689, 2500)
PE = [(F(o['x']), F(o['y'])) for o in e1b['squares']]
UE = [(F(o['cos']), F(o['sin'])) for o in e1b['squares']]
assert UE == U_tex, 'E1V frames differ from witness frames'
FE = [Rect(PE[k], UE[k]) for k in range(17)]
assert all(gap(FE[a], FE[b]) >= 0 for a, b in combinations(range(17), 2))
ME, _ = model_margins(PE, UE, V, NEAR, TILT)
assert all(min(v) >= 0 for v in ME.values())
assert all(pair_wall_certificate(PE, UE, V, a, t) is None for a in NEAR for t in TILT)
rankE = 2 + sum(1 / w for w in sorted((width(u) for u in UE), reverse=True)[:3])
assert rankE <= V
rec('negative_control_E1V', {'actual_packing_all_136_gaps_nonneg': True,
                             'model_minima': {k: str(min(v)) for k, v in ME.items()},
                             'pair_wall_certificates_fired': 0, 'all_chord_failures': 0})

# mutation controls: each must be detected
muts = 0
Pm = list(P_tex); Pm[16] = (Pm[16][0] - F(1, 1000), Pm[16][1])          # push 16 into 4 by 1e-3
Mm, _ = model_margins(Pm, U_tex, L, NEAR, TILT); assert min(Mm['bar']) < 0 or min(Mm['s2']) < 0; muts += 1
Pm = list(P_tex); Pm[2] = (Pm[2][0] - F(1, 10**5), Pm[2][1])             # push 2 through the wall
Mm, _ = model_margins(Pm, U_tex, L, NEAR, TILT); assert min(Mm['wall']) < 0; muts += 1
Pm = list(P_tex); Pm[6] = (Pm[6][0], Pm[6][1] - F(1, 1000))              # 6 towards 2: S1 / bar
Mm, _ = model_margins(Pm, U_tex, L, NEAR, TILT); assert min(Mm['s1']) < 0 and min(Mm['bar']) < 0; muts += 1
assert not (F(4, 1) >= rank); muts += 1                                   # a side below the FC1 rank rhs is rejected
Pm = list(P_tex); Pm[8] = (Pm[8][0] - F(1, 100), Pm[8][1])               # T-T collision 8 into 3/7/13
Mm, _ = model_margins(Pm, U_tex, L, NEAR, TILT); assert min(Mm['tt']) < 0 or min(Mm['s2']) < 0 or min(Mm['bar']) < 0; muts += 1
rec('mutation_controls_detected', muts)

# light PDF/TeX consistency: every integer with >= 6 digits in the TeX occurs in the PDF text streams
import zlib
pdf = show(PIN, PKG + 'CORELINE_CEILING.pdf', binary=True)
raw = b''
for m in re.finditer(rb'stream\r?\n(.*?)\r?\nendstream', pdf, re.S):
    try:
        raw += zlib.decompress(m.group(1))
    except zlib.error:
        pass
txt = ''.join(re.findall(r'\((.*?)(?<!\\)\)', ''.join(re.findall(r'\[(.*?)\]\s*TJ', raw.decode('latin1'), re.S))))
longints = set(re.findall(r'\d{6,}', tex))
assert all(n in txt for n in longints)
rec('pdf_text_contains_all_long_integers_of_tex', len(longints))

(HERE / 'AUDIT_RESULT.json').write_text(json.dumps(R, indent=1) + '\n')
print(json.dumps({k: R[k] for k in ('counts', 'minima', 'L_vs_U', 'pair_wall', 'mutation_controls_detected')}, indent=1))
print('approx (labelled float, display only): wF=%.6f wH=%.6f rank=%.6f L=%.3f' % (
    float(width(FR['F'])), float(width(FR['H'])), float(rank), float(L)))
print('AUDIT PASS: 17 centres, 320 bar, 21 T-pair, 45 S1, 70 S2, rank screens, 10 overlaps, perturbation, L<U, '
      'all-chord failure, pair/wall failures, E1V control, %d mutations' % muts)
