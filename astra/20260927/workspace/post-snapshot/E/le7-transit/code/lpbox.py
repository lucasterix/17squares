"""Exact-at-fixed-angles LP value of a word / separation type, and adversarial box minima over angle boxes (FLOAT).

v_W(theta) = min L over centres (free) s.t.  n_q(theta_q + k pi/2).(c_o - c_q) >= 1/2 + h(theta_o - theta_q)  for (q,o,k) in W
                                              h(theta_i) <= x_i, y_i <= L - h(theta_i)  for all i (walls, always valid).
This is the exact minimum of L over all packings that contain the word W at angles theta (if W types every pair, over the
genuine packings of that separation type).  adv_min(): coordinate search over candidate angle offsets (g1-style, plus group
moves and random restarts) -> an UPPER estimate of min over the box (FLOAT; a value < U certifies failure of the word).
"""
import math
import numpy as np
from scipy.optimize import linprog

n = 17
U = 4.675530093604550951634


class Word:
    def __init__(self, W):
        self.W = [(int(a[0]), int(a[1]), int(a[2])) for a in W]
        self.q = np.array([a[0] for a in self.W], int)
        self.o = np.array([a[1] for a in self.W], int)
        self.k = np.array([a[2] for a in self.W], float)
        m = len(self.W)
        nv = 2 * n + 1
        self.nv = nv
        A = np.zeros((m + 4 * n, nv))
        # wall rows (constant coefficients)
        for i in range(n):
            for ax in (0, 1):
                r = m + 4 * i + 2 * ax
                A[r, ax * n + i] = -1.0
                A[r + 1, ax * n + i] = 1.0; A[r + 1, 2 * n] = -1.0
        self.A = A
        self.m = m
        self.c = np.zeros(nv); self.c[2 * n] = 1.0

    def value(self, theta, want_x=False):
        m = self.m
        A = self.A
        b = np.empty(m + 4 * n)
        if m:
            ang = theta[self.q] + self.k * np.pi / 2
            nx, ny = np.cos(ang), np.sin(ang)
            D = theta[self.o] - theta[self.q]
            hh = 0.5 * (np.abs(np.cos(D)) + np.abs(np.sin(D)))
            A[:m, :] = 0.0
            ar = np.arange(m)
            A[ar, self.o] = -nx; A[ar, n + self.o] = -ny
            A[ar, self.q] += nx; A[ar, n + self.q] += ny
            b[:m] = -(0.5 + hh)
        h = 0.5 * (np.abs(np.cos(theta)) + np.abs(np.sin(theta)))
        b[m:] = -np.repeat(h, 4)
        res = linprog(self.c, A_ub=A, b_ub=b, bounds=[(None, None)] * self.nv, method='highs')
        if res.status != 0:
            return (-np.inf, None) if want_x else -np.inf
        return (float(res.fun), res.x) if want_x else float(res.fun)


def angle_groups(theta, tol=math.radians(1.0)):
    t = np.degrees(theta) % 90.0
    t = np.where(t > 45, t - 90, t)
    order = np.argsort(t)
    groups, cur = [], [order[0]]
    for a, b in zip(order[:-1], order[1:]):
        if t[b] - t[a] <= math.degrees(tol):
            cur.append(b)
        else:
            groups.append(cur); cur = [b]
    groups.append(cur)
    return [np.array(g) for g in groups]


def adv_min(word, th0, w, rng, restarts=2, sweeps=2, cand=(-1.0, -0.5, 0.5, 1.0), budget=1500):
    """adversarial search for min over theta in [th0-w, th0+w]^n of word.value(theta)."""
    nev = [0]

    def F(x):
        nev[0] += 1
        return word.value(th0 + x)
    groups = [g for g in angle_groups(th0) if len(g) >= 2]
    best_x, best = np.zeros(n), F(np.zeros(n))
    for rs in range(restarts + 1):
        x = np.zeros(n) if rs == 0 else rng.choice([-w, w], n) * (rng.random(n) < 0.5)
        fx = F(x)
        for sw in range(sweeps):
            improved = False
            for g in groups:
                for cc in cand:
                    y = x.copy(); y[g] = cc * w
                    fy = F(y)
                    if fy < fx - 1e-13:
                        x, fx, improved = y, fy, True
            for s in rng.permutation(n):
                for cc in cand:
                    y = x.copy(); y[s] = cc * w
                    fy = F(y)
                    if fy < fx - 1e-13:
                        x, fx, improved = y, fy, True
                if nev[0] > budget:
                    break
            if not improved or nev[0] > budget:
                break
        if fx < best:
            best, best_x = fx, x.copy()
        if nev[0] > budget:
            break
    return best, best_x, nev[0]


def full_type(X):
    """best single separating normal for EVERY pair at X (types all 136 pairs)."""
    x, y, t = X[:n], X[n:2 * n], X[2 * n:]
    out = []
    for i in range(n):
        for j in range(i + 1, n):
            dx, dy = x[j] - x[i], y[j] - y[i]
            D = t[j] - t[i]
            h = 0.5 * (abs(math.cos(D)) + abs(math.sin(D)))
            best = None
            for q, o, sgn in ((i, j, 1.0), (j, i, -1.0)):
                for k in range(4):
                    a = t[q] + k * np.pi / 2
                    g = sgn * (math.cos(a) * dx + math.sin(a) * dy) - 0.5 - h
                    if best is None or g > best[3]:
                        best = (q, o, k, g)
            out.append(best)
    return out
