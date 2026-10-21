"""Exact checks for the resolution of the PAT (LINE-near) objection.  Fractions / integers only.
Resolver: resolve/xaudit-c14-hole-placement-fw5f2 (Team A run 20260923-01).  Own code; no producer or
auditor module is imported.  Producer/auditor DATA files (bin lists, certificate status fields, witness
squares) and Team B's exact rational E1 at L = V (git show 49d4f23:...) are read as data.

Parts
 A  Own enumeration of the HP-CLASS hole patterns (types C, X/Y, XY), D4 orbits, locality classes
    (producer's definitions), and the clique structure of every LINE-class orbit: counts of orbits
    with a diagonal king-clique (the objection's 17 of 35), and absence of 3-cliques in LINE class.
 B  Lemma DFO (proved analytically in REPORT.txt): no unit square T meets (positive area) two
    diagonally adjacent band boxes of a 2x2 block while missing both other boxes of that block.
    B1 exact check of the two corner identities used in the proof, at random rational normals.
    B2 exact sampled test (INFORMATION ONLY, not a proof): random rational squares near a gap
       intersection, targeted at tilts where meeting both diagonal boxes is possible.
    B3 negative control: every square of Team B's exact rational E1 at V and of the 19 producer
       witness files satisfies DFO on every 2x2 block (as it must, DFO being universal).
 C  The auditor's alternative repair: exact comparisons of the certified step functions
    (603/10000 >= max ML; HOME bins cover [0,28]; ML vanishes above 55/2), and the certificate
    status fields of both the producer's and the auditor's independent certificate files.
 D  Exact recomputation of the LINE-near numerical conclusions from ML.
usage: /opt/homebrew/bin/python3 -B check_pat_repair.py      (last line PAT_REPAIR PASS)"""
import itertools, json, os, random, subprocess, sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(os.path.dirname(HERE))
PROD = os.path.join(RUN, 'c14-hole-placement')
AUD = os.path.join(RUN, 'xaudit-c14-hole-placement')
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'

V = Fr(11689, 2500); S = Fr(3937, 4000); D = V - 4 * S; H = S - D; H2 = H * H
assert D == Fr(3693, 5000) and H == Fr(4913, 20000)
OK = True
def check(cond, msg):
    global OK
    OK &= bool(cond)
    print(('  ok   ' if cond else '  FAIL ') + msg)

# ------------------------------------------------------------------ Part A: patterns
CELLS = [(k, l) for k in range(4) for l in range(4)]
D4 = [lambda k, l: (k, l), lambda k, l: (3 - l, k), lambda k, l: (3 - k, 3 - l), lambda k, l: (l, 3 - k),
      lambda k, l: (3 - k, l), lambda k, l: (k, 3 - l), lambda k, l: (l, k), lambda k, l: (3 - l, 3 - k)]

def canon(sups):
    return min(tuple(sorted(tuple(sorted(g(*c) for c in sp)) for sp in sups)) for g in D4)

def kingadj(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1])) <= 1

def cliques(U):
    U = sorted(U)
    return [set(C) for r in range(1, 5) for C in itertools.combinations(U, r)
            if all(kingadj(a, b) for a, b in itertools.combinations(C, 2))]

def is_diag_pair(C):
    if len(C) != 2: return False
    (a, b), (c, e) = sorted(C)
    return abs(a - c) == 1 and abs(b - e) == 1

def in_line(C):
    return len({k for k, _ in C}) <= 1 or len({l for _, l in C}) <= 1

def locality(s1, s2):
    cl = cliques(set(s1) | set(s2))
    if all(len(C) <= 1 or is_diag_pair(C) for C in cl): return 'HOME'
    if all(len(C) <= 1 or is_diag_pair(C) or in_line(C) for C in cl): return 'LINE'
    return 'GLOBAL'

def patterns():
    pats = {}
    for a, b in itertools.combinations(CELLS, 2):
        pats.setdefault(('C', canon([(a,), (b,)])), [(a,), (b,)])
    rng = [(a, b) for a in range(4) for b in range(a, 4)]
    row = lambda l, a, b: tuple((c, l) for c in range(a, b + 1))
    col = lambda k, a, b: tuple((k, r) for r in range(a, b + 1))
    for l1 in range(4):
        for l2 in range(4):
            for (a1, b1) in rng:
                for (a2, b2) in rng:
                    if a1 == b1 and a2 == b2: continue            # both constant: type C
                    if l1 == l2 and not (a1 < a2 and b1 < b2): continue   # same row: order kept, distinct
                    p = [row(l1, a1, b1), row(l2, a2, b2)]
                    pats.setdefault(('X/Y', canon(p)), p)
    for ls in range(4):
        for ks in range(4):
            for (a1, b1) in rng:
                for (a2, b2) in rng:
                    if a1 == b1 or a2 == b2: continue
                    if a1 <= ks <= b1 and a2 <= ls <= b2: continue       # holes would coincide at (k*,l*)
                    p = [row(ls, a1, b1), col(ks, a2, b2)]
                    pats.setdefault(('XY', canon(p)), p)
    return pats

print('Part A: hole patterns, locality classes, cliques')
pats = patterns()
tab = {}; line_info = {}
example = None
for (typ, cn), p in pats.items():
    cls = locality(*p)
    near = any(kingadj(a, b) for a in p[0] for b in p[1])
    key = (typ, cls, 'near' if near else 'far'); tab[key] = tab.get(key, 0) + 1
    if cls == 'LINE':
        cl = cliques(set(p[0]) | set(p[1]))
        hasdiag = any(is_diag_pair(C) for C in cl)
        big = any(len(C) >= 3 for C in cl)
        k2 = (typ, 'near' if near else 'far')
        info = line_info.setdefault(k2, [0, 0, 0]); info[0] += 1; info[1] += hasdiag; info[2] += big
        if hasdiag and example is None and typ == 'X/Y':
            example = (p, [sorted(C) for C in cl if is_diag_pair(C)])
for k in sorted(tab): print('   ', k, tab[k])
nt = lambda t: sum(v for (a, _, _), v in tab.items() if a == t)
check(nt('C') == 21 and nt('X/Y') == 154 and nt('XY') == 42, 'orbit counts C 21, X/Y 154, XY 42')
check(tab.get(('C', 'LINE', 'near')) == 4 and tab.get(('X/Y', 'LINE', 'near')) == 25 and tab.get(('XY', 'LINE', 'near')) == 6,
      'LINE-near orbits 4 + 25 + 6 = 35')
check(tab.get(('X/Y', 'LINE', 'far')) == 74 and tab.get(('XY', 'LINE', 'far')) == 12 and ('C', 'LINE', 'far') not in tab,
      'LINE-far orbits 74 + 12 = 86')
for k in sorted(line_info):
    print('    LINE', k, ': orbits %d, with a diagonal king-clique %d, with a clique of size >= 3 %d' % tuple(line_info[k]))
nd = {k: v[1] for k, v in line_info.items()}
check(nd.get(('C', 'near'), 0) == 0 and nd.get(('X/Y', 'near')) == 11 and nd.get(('XY', 'near')) == 6,
      "objection's count confirmed: 17 of 35 LINE-near orbits (11 X/Y, 6 XY) admit a diagonal king-clique")
check(nd.get(('X/Y', 'far')) == 0 and nd.get(('XY', 'far')) == 0, 'no LINE-far orbit admits a diagonal king-clique')
check(all(v[2] == 0 for v in line_info.values()), 'no LINE-class orbit has a king-clique of size >= 3 (used by the DFO repair)')
print('    example (X/Y, LINE-near):', example[0], 'diagonal cliques', example[1])

# ------------------------------------------------------------------ geometry kernel (exact)
def clip_area(P, x0, x1, y0, y1):
    """exact area of convex polygon P (list of Fraction pairs) intersected with [x0,x1]x[y0,y1]"""
    def cut(P, f):
        out = []
        n = len(P)
        for i in range(n):
            A, B = P[i - 1], P[i]
            fa, fb = f(A), f(B)
            if fb >= 0:
                if fa < 0:
                    lam = fa / (fa - fb); out.append((A[0] + (B[0] - A[0]) * lam, A[1] + (B[1] - A[1]) * lam))
                out.append(B)
            elif fa >= 0:
                lam = fa / (fa - fb); out.append((A[0] + (B[0] - A[0]) * lam, A[1] + (B[1] - A[1]) * lam))
        return out
    for f in (lambda p: p[0] - x0, lambda p: x1 - p[0], lambda p: p[1] - y0, lambda p: y1 - p[1]):
        if len(P) < 3: return Fr(0)
        P = cut(P, f)
    if len(P) < 3: return Fr(0)
    return abs(sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P)))) / 2

def square(x, y, c, s):
    assert c * c + s * s == 1
    return [(x + u * c - v * s, y + u * s + v * c) for u, v in ((Fr(1, 2), Fr(1, 2)), (Fr(-1, 2), Fr(1, 2)),
                                                                   (Fr(-1, 2), Fr(-1, 2)), (Fr(1, 2), Fr(-1, 2)))]

def boxrect(k, l):
    return (k * S + D, (k + 1) * S, l * S + D, (l + 1) * S)

def dfo_violations(P, kl_range):
    """list of 2x2 blocks (k,l) where P meets a diagonal (or anti-diagonal) pair and neither other box"""
    bad = []
    for k in kl_range:
        for l in kl_range:
            A = {c: clip_area(P, *boxrect(*c)) for c in ((k, l), (k + 1, l), (k, l + 1), (k + 1, l + 1))}
            if A[(k, l)] > 0 and A[(k + 1, l + 1)] > 0 and A[(k + 1, l)] == 0 and A[(k, l + 1)] == 0: bad.append((k, l, 'diag'))
            if A[(k + 1, l)] > 0 and A[(k, l + 1)] > 0 and A[(k, l)] == 0 and A[(k + 1, l + 1)] == 0: bad.append((k, l, 'anti'))
    return bad

def pyth(u):
    return (1 - u * u) / (1 + u * u), 2 * u / (1 + u * u)

# ------------------------------------------------------------------ Part B: DFO
print('Part B: Lemma DFO')
rnd = random.Random(20260923)
a, h = D / 2, H
O1 = [(a, -a), (a + h, -a), (a, -a - h), (a + h, -a - h)]
O2 = [(-x, -y) for x, y in O1]
Bp = [(a, a), (a + h, a), (a, a + h), (a + h, a + h)]
Bm = [(-x, -y) for x, y in Bp]
ok1 = True
for _ in range(2000):
    u0 = Fr(rnd.randint(1, 10 ** 6), 10 ** 6)
    c_, s_ = pyth(u0)
    for (u, v) in ((c_, -s_), (s_, -c_)):          # normals in the open fourth quadrant
        dot = lambda p, n: p[0] * n[0] + p[1] * n[1]
        n1, e = (u, v), (-v, u)
        g1 = min(dot(p, n1) for p in O1) - max(dot(p, n1) for p in O2)
        g2 = min(dot(p, e) for p in Bp) - max(dot(p, e) for p in Bm)
        ok1 &= (g1 == D * (u - v) == g2)
check(ok1, 'B1: min_O1 n.x - max_O2 n.x = d(u-v) = inf_B+ e.x - sup_B- e.x for 4000 rational normals n=(u,v), u>0>v, e=(-v,u)')
# B2: targeted exact sampling (information only)
cx = S + D / 2
n_both = 0; n_tot = 0; viol = 0; worst = None
while n_tot < 6000:
    u0 = Fr(rnd.randint(0, 2700), 10000)            # tan(t/2) in [0,0.27]  ->  t in [0, ~30.2 deg]
    c_, s_ = pyth(u0)
    if rnd.random() < 0.5: s_ = -s_
    x = cx + Fr(rnd.randint(-2000, 2000), 10000); y = cx + Fr(rnd.randint(-2000, 2000), 10000)
    P = square(x, y, c_, s_); n_tot += 1
    A = {c: clip_area(P, *boxrect(*c)) for c in ((0, 0), (1, 0), (0, 1), (1, 1))}
    if A[(0, 0)] > 0 and A[(1, 1)] > 0:
        n_both += 1
        m = max(A[(1, 0)], A[(0, 1)])
        if m == 0: viol += 1
        worst = m if worst is None or m < worst else worst
print('    B2 sample: %d squares, %d meet both diagonal boxes B(0,0), B(1,1); min over those of max orthogonal area = %s (%.3e)'
      % (n_tot, n_both, worst, float(worst) if worst is not None else float('nan')))
check(viol == 0 and n_both > 100, 'B2: no sampled square meets a diagonal pair while missing both orthogonal boxes (information only)')
# B3: negative controls on exact actual squares
e1 = json.loads(subprocess.run([GIT, '-C', RUN, 'show', '49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json'],
                               capture_output=True, text=True, check=True).stdout)
assert Fr(e1['L']) == V and len(e1['squares']) == 17
sq_e1 = [square(Fr(q['x']), Fr(q['y']), Fr(q['cos']), Fr(q['sin'])) for q in e1['squares']]
for P in sq_e1:
    assert all(0 <= px <= V and 0 <= py <= V for px, py in P)
bad_e1 = [dfo_violations(P, range(3)) for P in sq_e1]
def diag_incidences(sqs):
    n = 0
    for P in sqs:
        for k in range(3):
            for l in range(3):
                A = {c: clip_area(P, *boxrect(*c)) for c in ((k, l), (k + 1, l), (k, l + 1), (k + 1, l + 1))}
                if (A[(k, l)] > 0 and A[(k + 1, l + 1)] > 0) or (A[(k + 1, l)] > 0 and A[(k, l + 1)] > 0): n += 1
    return n
ndiag_e1 = diag_incidences(sq_e1)
# E1 is outside C14: count squares with tilt > 1/64 rad exactly.  ratio r = min(|c|,|s|)/max(|c|,|s|) = tan(tilt);
# tan(1/64) < 1/64 + (1/64)^3 (since tan x < x + x^3 for 0 < x <= 1/2), so r = 0 means tilt 0 and
# r >= 1/2 means tilt > 1/64.
rat = [min(abs(Fr(q['cos'])), abs(Fr(q['sin']))) / max(abs(Fr(q['cos'])), abs(Fr(q['sin']))) for q in e1['squares']]
check(sum(r == 0 for r in rat) == 10 and sum(r >= Fr(1, 2) for r in rat) == 7,
      'E1 at V: 10 axis-parallel squares and 7 squares with tan(tilt) >= 1/2 (tilt > 26 deg): seven tilts > 1/64 rad, '
      'so E1 is not in C14 (exactly three) and no part of PAT applies to it')
check(all(not b for b in bad_e1), 'B3: all 17 squares of E1 at V (exact rationals, container checked) satisfy DFO on all 9 blocks'
      ' (%d square-block incidences meet a diagonal or anti-diagonal pair, each also meets an orthogonal box)' % ndiag_e1)
wsq = []
for fn in sorted(os.listdir(PROD)):
    if fn.startswith('witness_') and fn.endswith('.json'):
        W = json.load(open(os.path.join(PROD, fn)))
        for q in W.get('squares', []):
            wsq.append(square(Fr(q['x']), Fr(q['y']), Fr(q['cos']), Fr(q['sin'])))
check(len(wsq) == 57 and all(not dfo_violations(P, range(3)) for P in wsq), 'B3: all %d exact witness squares (19 files) satisfy DFO'
      ' (%d square-block incidences meet a diagonal or anti-diagonal pair, each also meets an orthogonal box)' % (len(wsq), diag_incidences(wsq)))

# ------------------------------------------------------------------ Part C: auditor's alternative repair
print("Part C: the auditor's alternative repair (certified step functions)")
def bins(fn):
    out = []
    for line in open(fn):
        line = line.split('#')[0].strip()
        if line:
            a_, b_, t_ = line.split(); out.append((a_, b_, t_))
    return out
LB = bins(os.path.join(PROD, 'line_bins.txt')); HB = bins(os.path.join(PROD, 'home_bins.txt'))
def status_ok(certfile, B):
    got = {(r['a_deg'], r['b_deg'], r['theta']): r for r in json.load(open(certfile))['bins']}
    return all(k in got and got[k]['status'] == 'PASS' and got[k]['n_unresolved'] == 0 for k in B)
check(status_ok(os.path.join(PROD, 'line_cert.json'), LB) and status_ok(os.path.join(PROD, 'home_cert.json'), HB),
      "producer certificate files record PASS with 0 unresolved for all 46 LINE and 7 HOME bins (data only)")
check(status_ok(os.path.join(AUD, 'xa_line.json'), LB) and status_ok(os.path.join(AUD, 'xa_home.json'), HB),
      "auditor's independent certificate files record PASS with 0 unresolved for the same bins (data only)")
Lb = [(Fr(a_), Fr(b_), Fr(t_)) for a_, b_, t_ in LB]; Hb = [(Fr(a_), Fr(b_), Fr(t_)) for a_, b_, t_ in HB]
mlmax = max(t for _, _, t in Lb)
check(mlmax == Fr(60237569, 10 ** 9) and Fr(603, 10000) > mlmax, 'max ML = 60237569/10^9 < 603/10000')
hs = sorted(Hb)
check(hs[0][0] == 0 and hs[-1][1] == 28 and all(hs[i][1] == hs[i + 1][0] for i in range(len(hs) - 1))
      and all(t == Fr(603, 10000) for _, _, t in Hb), 'HOME bins tile [0,28] deg contiguously, theta = 603/10000 each')
check(max(b for _, b, _ in Lb) == Fr(55, 2) and min(a_ for a_, _, _ in Lb) == 0, 'ML bins lie in [0,55/2]; ML(t) = 0 for t > 55/2')
ML = lambda t: max([th for a_, b_, th in Lb if a_ <= t <= b_] or [Fr(0)])
HOMEv = lambda t: max([th for a_, b_, th in Hb if a_ <= t <= b_] or [Fr(0)])
pts = sorted({x for a_, b_, _ in Lb + Hb for x in (a_, b_)} | {Fr(0), Fr(45)})
probe = pts + [(pts[i] + pts[i + 1]) / 2 for i in range(len(pts) - 1)]
check(all(ML(t) <= HOMEv(t) for t in probe), 'ML(t) <= HOME bound(t) at every bin endpoint and open elementary piece of [0,45]')

# ------------------------------------------------------------------ Part D: LINE-near consequences
print('Part D: LINE-near numerical conclusions (exact, from ML)')
def minML(lo, hi):
    P = sorted({lo, hi} | {x for a_, b_, _ in Lb for x in (a_, b_) if lo < x < hi})
    return min(ML(t) for t in P + [(P[i] + P[i + 1]) / 2 for i in range(len(P) - 1)])
m125 = minML(Fr(0), Fr(25, 2))
check(3 * m125 > 2 * H2, 'all three tilts <= 12.5 deg: 3 min ML = %s > 2h^2 = %s' % (3 * m125, 2 * H2))
m5 = minML(Fr(0), Fr(5)); need = 2 * H2 - 2 * m5
check(minML(Fr(0), Fr(26)) > need, 't_min <= t_mid <= 5 deg and t_max <= 26 deg: 2 min ML[0,5] + min ML[0,26] > 2h^2')
check(not (ML(Fr(53, 2) - Fr(1, 10 ** 6)) > need), '(sharpness of the certified function) the same bound fails just below 26.5 deg')

print('PAT_REPAIR', 'PASS' if OK else 'FAIL')
sys.exit(0 if OK else 1)
