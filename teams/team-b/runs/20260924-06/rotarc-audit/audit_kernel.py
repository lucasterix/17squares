"""rotarc-audit, part B: adversarial exact controls for exact_rotation.py
(master 5b7ff746, copied to inputs/). The kernel's outputs are compared with an
independent direct separating-axis evaluator that works in Q(sqrt d), so reported
irrational endpoints are checked without the kernel's own reduction formula.

Standard library, exact arithmetic, explicit raises. Floats are never used.
Replay: python audit_kernel.py    Expected last line: PART B PASS
"""
from fractions import Fraction as F
from pathlib import Path
import json
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE/'inputs'))
import exact_rotation as ER  # noqa: E402  (master kernel under audit)


def need(cond, msg):
    if not cond:
        raise RuntimeError('CHECK FAILED: ' + msg)


class QS:
    """x + y*sqrt(d), d a positive non-square integer (or y == 0)."""
    def __init__(self, x, y=F(0), d=1):
        self.x, self.y, self.d = F(x), F(y), d

    def _co(self, o):
        if not isinstance(o, QS):
            o = QS(o, 0, self.d)
        if self.y and o.y:
            need(self.d == o.d, 'same field')
        return o

    def __add__(self, o):
        o = self._co(o); return QS(self.x + o.x, self.y + o.y, self.d if self.y else o.d)
    __radd__ = __add__

    def __neg__(self):
        return QS(-self.x, -self.y, self.d)

    def __sub__(self, o):
        return self + (-self._co(o))

    def __rsub__(self, o):
        return (-self) + o

    def __mul__(self, o):
        o = self._co(o); d = self.d if self.y else o.d
        return QS(self.x*o.x + self.y*o.y*d, self.x*o.y + self.y*o.x, d)
    __rmul__ = __mul__

    def inv(self):
        n = self.x*self.x - self.y*self.y*self.d
        need(n != 0, 'nonzero norm')
        return QS(self.x/n, -self.y/n, self.d)

    def __truediv__(self, o):
        return self*self._co(o).inv()

    def sign(self):
        x, y, d = self.x, self.y, self.d
        if y == 0:
            return (x > 0) - (x < 0)
        if x >= 0 and y > 0:
            return 1
        if x <= 0 and y < 0:
            return -1
        t = x*x - y*y*d
        need(t != 0, 'irrational cannot vanish')
        return (t > 0) - (t < 0) if x > 0 else (t < 0) - (t > 0)

    def __lt__(self, o): return (self - o).sign() < 0
    def __le__(self, o): return (self - o).sign() <= 0
    def __gt__(self, o): return (self - o).sign() > 0
    def __ge__(self, o): return (self - o).sign() >= 0


def as_qs(val):
    if isinstance(val, F):
        return QS(val)
    c, b, a = val.coeff
    D = b*b - 4*a*c
    return QS(F(-b, 2*a), F(val.branch, 2*a), D)


def qmax(xs):
    m = xs[0]
    for t in xs[1:]:
        if t > m:
            m = t
    return m


def qmin(xs):
    m = xs[0]
    for t in xs[1:]:
        if t < m:
            m = t
    return m


def direct_ok(q, centre, obstacles, L=None, a=F(1)):
    """Independent vertex-projection SAT + containment at orientation q (QS)."""
    one = QS(1)
    den = one + q*q
    e = ((one - q*q)/den, (q*2)/den)
    Je = (-e[1], e[0])
    mv = [(centre[0] + (e[0]*sx + Je[0]*sy)*(a/2), centre[1] + (e[1]*sx + Je[1]*sy)*(a/2))
          for sx in (-1, 1) for sy in (-1, 1)]
    if L is not None:
        for z in mv:
            for t in z:
                if t < 0 or t > L:
                    return False
    for (b, u, k) in obstacles:
        Ju = (-u[1], u[0])
        ov = [(QS(b[0] + (u[0]*sx + Ju[0]*sy)*k/2), QS(b[1] + (u[1]*sx + Ju[1]*sy)*k/2))
              for sx in (-1, 1) for sy in (-1, 1)]
        sep = False
        for n in (e, Je, (QS(u[0]), QS(u[1])), (QS(Ju[0]), QS(Ju[1]))):
            pa = [n[0]*z[0] + n[1]*z[1] for z in mv]
            pb = [n[0]*z[0] + n[1]*z[1] for z in ov]
            if qmin(pb) >= qmax(pa) or qmin(pa) >= qmax(pb):
                sep = True
                break
        if not sep:
            return False
    return True


def run(centre, obstacles, L=None, a=F(1)):
    factors = [ER.pair_branches(centre, b, u, moving_side=a, obstacle_side=k) for (b, u, k) in obstacles]
    if L is not None:
        factors.append(ER.containment_branches(centre, L, moving_side=a))
    return ER.solve(factors), factors


def parts_from(res_factors):
    """Recompute the component endpoints as kernel objects (solve() only returns descriptions)."""
    factors = res_factors
    pts = [F(0), F(1)]
    for br in factors:
        for branch in br:
            for p in branch:
                pts.extend(r for r in ER.roots(p) if ER.cmp(r, F(0)) >= 0 and ER.cmp(r, F(1)) <= 0)
    pts.sort(key=ER.cmp_to_key(ER.cmp))
    uniq = []
    for p in pts:
        if not uniq or ER.cmp(p, uniq[-1]):
            uniq.append(p)
    return uniq


def verify(centre, obstacles, L=None, a=F(1), label=''):
    """Check every event point and every open cell of the kernel's partition with the
    independent evaluator; compare with the kernel's components."""
    res, factors = run(centre, obstacles, L, a)
    pts = parts_from(factors)
    point_ok = [direct_ok(as_qs(p), centre, obstacles, L, a) for p in pts]
    cells = [ER.between(x, y) for x, y in zip(pts, pts[1:])]
    cell_ok = [direct_ok(QS(t), centre, obstacles, L, a) for t in cells]
    # rebuild components from the independent evaluations
    comps = []
    i = 0
    while i < len(pts):
        if not point_ok[i]:
            i += 1; continue
        j = i
        while j < len(cell_ok) and cell_ok[j]:
            j += 1
        comps.append((pts[i], pts[j])); i = j + 1
    got = res['components_chart']
    need(len(got) == len(comps), f'{label}: component count {len(got)} vs independent {len(comps)}')
    def key(d):
        return d['rational'] if 'rational' in d else (tuple(d['polynomial_ascending']), d['branch'])
    for (x, y), (gx, gy) in zip(comps, got):
        need(key(ER.describe(x)) == key(gx) and key(ER.describe(y)) == key(gy), f'{label}: endpoints agree')
    need(res['feasible'] == bool(comps), f'{label}: feasibility agrees')
    if res['witness'] is not None:
        w = res['witness']
        if 'rational' in w:
            need(direct_ok(QS(F(w['rational'])), centre, obstacles, L, a), f'{label}: rational witness feasible')
        else:
            c, b, aa = w['polynomial_ascending']
            D = b*b - 4*aa*c
            need(direct_ok(QS(F(-b, 2*aa), F(w['branch'], 2*aa), D), centre, obstacles, L, a), f'{label}: root witness feasible')
    return res, comps


out = {}
O = (F(0), F(0))
AX = (F(1), F(0))

# B1: two isolated IRRATIONAL feasible orientations q = (5 -+ sqrt 14)/11 (designed analytically:
# obstacle 1's arc is {cos+sin >= 6/5}, obstacle 2's is {cos+sin <= 6/5}).
obs = [((F(7, 15), F(7, 15)), AX, F(1, 10)), ((F(11, 10), F(0)), AX, F(1))]
res, comps = verify(O, obs, label='B1')
need(len(comps) == 2 and all(ER.cmp(x, y) == 0 for x, y in comps), 'B1 two isolated points')
need(all(isinstance(x, ER.Root) and x.coeff == (1, -10, 11) for x, _ in comps), 'B1 roots of 11q^2-10q+1')
need(res['circle_components'] == 2, 'B1 two circle components')
# neighbourhood exclusion on both sides of each point, exact
for x, _ in comps:
    lo, hi = x.bounds()
    for t in (lo - F(1, 10**6), hi + F(1, 10**6)):
        need(not direct_ok(QS(t), O, obs), 'B1 infeasible beside the isolated point')
out['B1_isolated_irrational'] = res['components_chart']

# B2: isolated RATIONAL point from a double root (vertex (3/10,2/5) at distance exactly 1/2).
obs2 = [((F(4, 5), F(9, 10)), AX, F(1))]
res, comps = verify(O, obs2, label='B2')
need(len(comps) == 1 and comps[0] == (F(1, 2), F(1, 2)), 'B2 single point q=1/2')
out['B2_double_root_point'] = res['components_chart']

# B3 whole circle, B4 empty, B5 wrap through the identified endpoint.
res, comps = verify(O, [((F(3), F(0)), AX, F(1))], label='B3')
need(res['circle_components'] == 1 and comps == [(F(0), F(1))], 'B3 whole circle')
res, comps = verify(O, [((F(1, 5), F(1, 7)), (F(3, 5), F(4, 5)), F(1))], label='B4')
need(not res['feasible'], 'B4 empty')
res, comps = verify(O, [((F(11, 10), F(0)), AX, F(1))], label='B5')
need(res['circle_components'] == 1 and len(comps) == 2, 'B5 wrap merges to one arc')
# B6: contact with containment only; margin exactly 1/2 forces q in {0,1}.
res, comps = verify((F(1, 2), F(1, 2)), [], L=F(3), label='B6')
need(comps == [(F(0), F(0)), (F(1), F(1))] and res['circle_components'] == 1, 'B6 wall contact point')

# B7: randomized differential (unequal sides, all quadrants, containment on/off).
rng = random.Random(20260924)
trials = 0; multi = 0; irr_endpoints = 0
for k in range(400):
    m = rng.randrange(1, 4)
    a = F(rng.randrange(2, 8), 4)
    obs = []
    for _ in range(m):
        t = F(rng.randrange(-12, 13), 13)
        u = ((1 - t*t)/(1 + t*t), 2*t/(1 + t*t))
        b = (F(rng.randrange(-30, 31), 16), F(rng.randrange(-30, 31), 16))
        obs.append((b, u, F(rng.randrange(1, 9), 5)))
    L = None
    centre = O
    if rng.randrange(3) == 0:
        centre = (F(rng.randrange(5, 30), 16), F(rng.randrange(5, 30), 16)); L = F(2)
    res, comps = verify(centre, obs, L, a, label=f'B7#{k}')
    trials += 1
    if res['circle_components'] > 1:
        multi += 1
    irr_endpoints += sum(isinstance(x, ER.Root) for c in comps for x in c)
    if m == 1 and L is None:
        need(res['circle_components'] <= 1, 'single obstacle is one arc (control)')
out['B7'] = {'trials': trials, 'with_several_components': multi, 'irrational_endpoints_checked': irr_endpoints}

with (HERE/'audit_kernel_out.json').open('w', encoding='utf-8', newline='\n') as fh:
    fh.write(json.dumps(out, indent=1) + '\n')
print(json.dumps(out['B7']))
print('PART B PASS')
