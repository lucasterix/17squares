"""g4a-atlas-m2: type classification library (all outputs FLOAT).

A configuration P (17 x 3: x, y, theta) in [0,L]^2 is analysed as follows.
  * contact rows (cclib.contact_rows, tolerance 1e-7, fallback 1e-6, 1e-5), vertex-vertex rows excluded unless needed;
  * max-support torque-balanced (full KKT) stress -> stressed rows, stressed squares ("core");
  * TYPE KEY = WL hash of the stressed contact graph (nodes: stressed squares labelled A (axis, |tilt|<2 deg) or T,
    plus the four walls; edges labelled by contact kind: face-face 'ff', vertex-on-face 'vf' (directed), wall contact
    with multiplicity), minimised over the 8 elements of D4 acting on the wall labels -> invariant under D4 and relabelling;
  * FRAME PATTERN = per wall the number of stressed axis squares touching it, and the axis-occupied corners, D4-minimised;
  * ANGLE PATTERN = groups of stressed tilted squares with equal signed tilt (tol 1e-5 deg);
  * WORD LP G(params): min L over the centres of the stressed squares subject to containment and to every stressed
    separation (normal of the face-owner, rotating with the owner's angle), angles given by the pattern parameters
    (axis squares exactly 0, each tilted group one parameter).  G(basin) = L (dual = translational stress).
"""
import math, hashlib, itertools, json
import numpy as np
from scipy.optimize import linprog
import sys
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/code')
from cclib import verts, contact_rows, build_A, e_vec, max_support, normalize, signed_tilt_deg, pair_sep

U = 4.675530093604550951634
WALLS = 'LBRT'
ROT = {'L': 'B', 'B': 'R', 'R': 'T', 'T': 'L'}   # rotation by +90 deg: left wall -> bottom wall, ...
MIR = {'L': 'R', 'R': 'L', 'B': 'B', 'T': 'T'}   # x -> L - x


def d4_maps():
    out = []
    for m in (False, True):
        for k in range(4):
            g = {}
            for w in WALLS:
                z = w
                for _ in range(k):
                    z = ROT[z]
                if m:
                    z = MIR[z]
                g[w] = z
            out.append(g)
    return out


D4 = d4_maps()


def analyse_stress(P, L):
    n = len(P)
    for tol in (1e-7, 1e-6, 1e-5):
        rows = contact_rows(P, L, tol)
        if not rows:
            continue
        A = build_A(rows, n, 'full'); e = e_vec(n, 'full')
        nonvv = np.array([k for k in range(len(rows)) if not rows[k]['vv']], int)
        lam, pos = (max_support(A, e, cols=nonvv) if len(nonvv) else (None, None))
        if lam is not None:
            return rows, lam, pos, tol, False
        lam, pos = max_support(A, e)
        if lam is not None:
            return rows, lam, pos, tol, True
    return None, None, None, None, None


def graph_edges(rows, pos):
    """stressed contact graph: dict of edges."""
    wall_e = {}
    pair = {}
    for k in np.where(pos)[0]:
        r = rows[k]
        if r['kind'] == 'wall':
            i = r['sq'][0]
            wall_e[(i, r['wall'])] = wall_e.get((i, r['wall']), 0) + 1
        else:
            a, b = r['sq']          # vertex of a on face of b
            key = (min(a, b), max(a, b))
            pair.setdefault(key, set()).add((a, b))
    return wall_e, pair


def type_key(P, rows, pos, axis_tol=2.0):
    tilt = [signed_tilt_deg(t) for t in P[:, 2]]
    wall_e, pair = graph_edges(rows, pos)
    sq = sorted(set([i for (i, w) in wall_e] + [q for k in pair for q in k]))
    best = None
    for g in D4:
        lab = {}
        for i in sq:
            lab[('s', i)] = 'A' if abs(tilt[i]) < axis_tol else 'T'
        for w in WALLS:
            lab[('w', w)] = 'W' + g[w]
        nb = {v: [] for v in lab}
        for (i, w), m in wall_e.items():
            nb[('s', i)].append(('wall%d' % m, ('w', w)))
            nb[('w', w)].append(('wall%d' % m, ('s', i)))
        for (a, b), dirs in pair.items():
            if len(dirs) == 2:
                nb[('s', a)].append(('ff', ('s', b))); nb[('s', b)].append(('ff', ('s', a)))
            else:
                (va, fb), = tuple(dirs)   # vertex of va on face of fb
                nb[('s', va)].append(('vout', ('s', fb))); nb[('s', fb)].append(('vin', ('s', va)))
        cur = dict(lab)
        for _ in range(6):
            new = {}
            for v in cur:
                s = cur[v] + '|' + ','.join(sorted(el + ':' + cur[u] for (el, u) in nb[v]))
                new[v] = hashlib.sha1(s.encode()).hexdigest()[:16]
            cur = new
        h = hashlib.sha1(','.join(sorted(cur.values())).encode()).hexdigest()[:16]
        if best is None or h < best:
            best = h
    return best


def frame_pattern(P, rows, pos, L, axis_tol=2.0):
    tilt = [signed_tilt_deg(t) for t in P[:, 2]]
    wall_e, pair = graph_edges(rows, pos)
    stressed = set([i for (i, w) in wall_e] + [q for k in pair for q in k])
    touch = {}
    for (i, w) in wall_e:
        if abs(tilt[i]) < axis_tol:
            touch.setdefault(i, set()).add(w)
    best = None
    for g in D4:
        cnt = {w: 0 for w in WALLS}
        corners = set()
        for i, ws in touch.items():
            gw = set(g[w] for w in ws)
            for w in gw:
                cnt[w] += 1
            for c in ('LB', 'BR', 'RT', 'TL'):
                if c[0] in gw and c[1] in gw:
                    corners.add(c)
        s = 'L%dB%dR%dT%d|' % (cnt['L'], cnt['B'], cnt['R'], cnt['T']) + ''.join(c for c in ('LB', 'BR', 'RT', 'TL') if c in corners)
        if best is None or s < best:
            best = s
    n_ax = sum(1 for i in stressed if abs(tilt[i]) < axis_tol)
    return best, n_ax, len(stressed)


def angle_groups(P, sqs, axis_tol=2.0, tol=1e-5):
    groups = []   # list of (value_deg, [squares])
    for i in sqs:
        t = signed_tilt_deg(P[i, 2])
        if abs(t) < 1e-9 or (abs(t) < axis_tol and abs(t) < 1e-6):
            continue
        for g in groups:
            if abs(g[0] - t) < tol:
                g[1].append(i); break
        else:
            groups.append([t, [i]])
    return groups


class WordLP:
    """Exact-pattern word LP built from the stressed rows of a configuration."""

    def __init__(self, P, L, rows, pos, axis_zero_tol=1e-6):
        self.P = np.array(P, float); self.L0 = L
        pos = np.asarray(pos, bool)
        wall_e, pair = graph_edges(rows, pos)
        self.sq = sorted(set([i for (i, w) in wall_e] + [q for k in pair for q in k]))
        self.idx = {q: k for k, q in enumerate(self.sq)}
        th = self.P[:, 2]
        # pattern: squares whose angle is exactly axis (signed tilt < axis_zero_tol) are fixed at 0 (mod 90)
        self.base = {}
        self.groups = []
        for i in self.sq:
            t = signed_tilt_deg(th[i])
            if abs(t) < axis_zero_tol:
                self.base[i] = th[i] - math.radians(t)     # exact multiple of 90 deg
                continue
            for g in self.groups:
                if abs(g['t'] - t) < 1e-5:
                    g['sq'].append(i); break
            else:
                self.groups.append(dict(t=t, sq=[i]))
        for g in self.groups:
            for i in g['sq']:
                self.base[i] = th[i] - math.radians(t_of(th[i]))
        # links: (owner b, other a, offset of the face normal relative to theta_b)
        self.links = []
        for k in np.where(pos)[0]:
            r = rows[k]
            if r['kind'] != 'pair':
                continue
            a, b = r['sq']
            nb = r['nrm']
            off = math.atan2(nb[1], nb[0]) - th[b]
            off = (round(off / (math.pi / 2)) * (math.pi / 2))
            key = (b, a, round(off / (math.pi / 2)) % 4)
            if key not in [(l[0], l[1], round(l[2] / (math.pi / 2)) % 4) for l in self.links]:
                self.links.append((b, a, off))
        self.nv = 2 * len(self.sq) + 1

    def angles(self, params):
        """params: signed tilts (deg) per group; returns dict square -> absolute angle (rad)."""
        ang = {}
        for i in self.sq:
            ang[i] = self.base[i]
        for g, p in zip(self.groups, params):
            for i in g['sq']:
                ang[i] = self.base[i] + math.radians(p)
        return ang

    def params0(self):
        return [g['t'] for g in self.groups]

    def G(self, params=None, ang=None, want=False):
        if ang is None:
            ang = self.angles(self.params0() if params is None else params)
        m = len(self.sq); NV = self.nv; IL = NV - 1
        A = []; b = []
        for i in self.sq:
            k = self.idx[i]; t = ang[i]
            wx = 0.5 * (abs(math.cos(t)) + abs(math.sin(t)))
            for c in (0, 1):
                r = np.zeros(NV); r[2 * k + c] = -1; A.append(r); b.append(-wx)
                r = np.zeros(NV); r[2 * k + c] = 1; r[IL] = -1; A.append(r); b.append(-wx)
        for (ob, oa, off) in self.links:
            psi = ang[ob] + off
            n = np.array([math.cos(psi), math.sin(psi)])
            wa = abs(math.cos(ang[oa] - psi)) + abs(math.sin(ang[oa] - psi))
            rhs = 0.5 * (1.0 + wa)
            kb, ka = self.idx[ob], self.idx[oa]
            r = np.zeros(NV); r[2 * ka:2 * ka + 2] = -n; r[2 * kb:2 * kb + 2] = n
            A.append(r); b.append(-rhs)
        c = np.zeros(NV); c[IL] = 1
        res = linprog(c, A_ub=np.array(A), b_ub=np.array(b), bounds=[(None, None)] * NV, method='highs-ds')
        if res.status != 0:
            return (math.inf, None) if want else math.inf
        return (res.fun, res) if want else res.fun


def t_of(theta):
    return signed_tilt_deg(theta)
