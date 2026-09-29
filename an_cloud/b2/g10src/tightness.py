"""FLOAT tightness evaluation of the library at E1 and Burns (and the rho2 optimum by local search)."""
import math
import json
import numpy as np
from scipy.optimize import minimize
import configs

U = 4.675530093604551


def omega(a):
    return abs(math.cos(a)) + abs(math.sin(a))


def H(d):
    return (1 + omega(d)) / 2


def verts(x, y, a):
    c, s = math.cos(a), math.sin(a)
    u = np.array([c, s]) / 2; v = np.array([-s, c]) / 2
    z = np.array([x, y])
    return [z + u + v, z - u + v, z - u - v, z + u - v]


def dist_pt_square(p, x, y, a):
    c, s = math.cos(a), math.sin(a)
    d = np.array(p) - np.array([x, y])
    lu, lv = c * d[0] + s * d[1], -s * d[0] + c * d[1]
    return math.hypot(max(abs(lu) - 0.5, 0), max(abs(lv) - 0.5, 0))


def pair_margin(A, B):
    """max over 8 options of n.(zB-zA) - H  (>=0 disjoint; 0 = contact)"""
    (x1, y1, a1), (x2, y2, a2) = A, B
    d = (x2 - x1, y2 - y1)
    best = -9
    for a in (a1, a2):
        for k in range(4):
            g = a + k * math.pi / 2
            best = max(best, math.cos(g) * d[0] + math.sin(g) * d[1] - H(a1 - a2))
    return best


def contact_stats(sq, L, tol=1e-7):
    n = len(sq)
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n) if pair_margin(sq[i], sq[j]) < tol]
    walls = []
    for i, (x, y, a) in enumerate(sq):
        h = omega(a) / 2
        for nm, g in (('L', x - h), ('R', L - x - h), ('B', y - h), ('T', L - y - h)):
            if g < tol:
                walls.append((i, nm))
    return pairs, walls


def corner_capacity_at(sq, L):
    """for each container corner: the two squares nearest to it and max of their distances"""
    out = []
    for cx, cy in ((0, 0), (L, 0), (0, L), (L, L)):
        ds = sorted((dist_pt_square((cx, cy), x, y, a), i) for i, (x, y, a) in enumerate(sq))
        out.append({'corner': (cx, round(cy, 4)), 'nearest': [(i, round(d, 6)) for d, i in ds[:3]],
                    'max_of_two_nearest': ds[1][0]})
    return out


def rho2_local(t1=0.0, t2=0.289):
    """float local optimisation of max(d1,d2) s.t. disjoint (option: fixed separating axis by search)"""
    best = None
    for p0 in range(2):
        for k in range(4):
            def cons_sep(v):
                t1, a1, b1, t2, a2, b2 = v
                w1, w2 = math.cos(t1) + math.sin(t1), math.cos(t2) + math.sin(t2)
                c1 = np.array([a1 + w1 / 2, b1 + w1 / 2]); c2 = np.array([a2 + w2 / 2, b2 + w2 / 2])
                g = (t1 if p0 == 0 else t2) + k * math.pi / 2
                n = np.array([math.cos(g), math.sin(g)])
                return n @ (c2 - c1) - H(t1 - t2)

            def f(v):
                t1, a1, b1, t2, a2, b2 = v
                return v[-1] * 0 + 0

            def obj(v):
                return v[6]

            def g1(v):
                t1, a1, b1, t2, a2, b2, R = v
                w1 = math.cos(t1) + math.sin(t1)
                return R - dist_pt_square((0, 0), a1 + w1 / 2, b1 + w1 / 2, t1)

            def g2(v):
                t1, a1, b1, t2, a2, b2, R = v
                w2 = math.cos(t2) + math.sin(t2)
                return R - dist_pt_square((0, 0), a2 + w2 / 2, b2 + w2 / 2, t2)
            for start in ([t1, 0.0, 0.3, t2, 0.5, 0.0, 0.9], [t2, 0.3, 0.0, t1, 0.0, 0.5, 0.9],
                          [0.3, 0.0, 0.2, 0.9, 0.3, 0.0, 0.95], [0.0, 0.0, 0.0, 0.5, 0.6, 0.0, 1.0]):
                r = minimize(obj, start, method='SLSQP',
                             constraints=[{'type': 'ineq', 'fun': lambda v: cons_sep(v[:6])},
                                          {'type': 'ineq', 'fun': g1}, {'type': 'ineq', 'fun': g2}],
                             bounds=[(0, math.pi / 2), (0, 1), (0, 1), (0, math.pi / 2), (0, 1), (0, 1), (0, 2)],
                             options={'ftol': 1e-14, 'maxiter': 500})
                if r.success and (best is None or r.x[6] < best[0]):
                    best = (r.x[6], list(r.x), p0, k)
    return best


if __name__ == '__main__':
    out = {}
    for name in ('E1', 'Burns', 'L3', 'M2', 'Cantrell'):
        sq, L = configs.get(name)
        pairs, walls = contact_stats(sq, L)
        cc = corner_capacity_at(sq, L)
        out[name] = {'L': L, 'n_contact_pairs': len(pairs), 'n_wall_contacts': len(walls),
                     'corner_capacity': cc, 'min_corner_max2': min(c['max_of_two_nearest'] for c in cc)}
        print(name, L, 'contacts', len(pairs), 'walls', len(walls),
              'corner max-of-two-nearest', [round(c['max_of_two_nearest'], 5) for c in cc])
    b = rho2_local()
    out['rho2_float'] = {'value': b[0], 'x': b[1], 'axis_owner': b[2], 'k': b[3]}
    print('rho2 float', b)
    json.dump(out, open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover/g10work/data/tightness.json', 'w'), indent=1, default=str)
