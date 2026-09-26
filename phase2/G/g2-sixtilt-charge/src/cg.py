# cg.py -- class LP with exact cutting planes AND column generation of new point-site orbits.  FLOAT design tool.
# Columns: orbit weights (Kleddamag-transported orbits + generated single-site orbits), plus gs, ga.
# Pricing (LP duality): a new orbit o is profitable iff  sum_p mu_p F_o(p) > lambda * M_o,
#   mu = row duals of the position rows, lambda = LP value (dual of the budget row).
#   For a single-site orbit: F_o(p) = #(orbit points in core(p)), M_o = #orbit points.
import sys, os, time, json, math, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from fractions import Fraction as Fr
import highspy
from numba import njit
from design import *
from exact_sep import ExactSep, int_weights, quarter_boxes
from cp_lp import build_design, select_intervals, grid_rows

INF = highspy.kHighsInf


class Model:
    def __init__(self, des, ns, na):
        self.des = des
        self.ns, self.na = ns, na
        self.h = h = highspy.Highs()
        h.setOptionValue('output_flag', False)
        h.setOptionValue('threads', 1)
        n = des.norb
        # columns: 0 = gs, 1 = ga, then orbits
        h.addVars(2, np.array([-INF, -INF]), np.array([INF, INF]))
        h.changeColsCost(2, np.array([0, 1], np.int32), np.array([float(ns), float(na)]))
        h.changeObjectiveSense(highspy.ObjSense.kMaximize)
        h.addRow(0.0, INF, 2, np.array([0, 1], np.int32), np.array([1.0, -1.0]))   # row 0: gs - ga >= 0
        h.addRow(1.0, 1.0, 0, np.array([], np.int32), np.array([], float))          # row 1: budget
        self.ncol_orb = 0
        self.pos = []          # (j, x, y, kind)
        self.exact = {}        # row index (in self.pos) -> exact centre strings
        self.added = []        # design extensions, in order: ('pt', [x, y]) or ('rule', pts, kind, coeff, k, winsets)
        self.add_orbit_columns(des.Mo, None)

    def add_orbit_columns(self, Mo_new, F_existing):
        """append orbit columns; Mo_new: budgets; F_existing: (npos x k) values at existing position rows."""
        k = len(Mo_new)
        starts, idx, val = [], [], []
        for c in range(k):
            starts.append(len(idx))
            idx.append(1); val.append(float(Mo_new[c]))
            if F_existing is not None:
                nz = np.nonzero(F_existing[:, c])[0]
                idx.extend((nz + 2).tolist()); val.extend(F_existing[nz, c].tolist())
        self.h.addCols(k, np.zeros(k), np.zeros(k), np.full(k, INF), len(idx), np.array(starts, np.int32),
                       np.array(idx, np.int32), np.array(val, float))
        self.ncol_orb += k

    def add_rows(self, F, kind, posinfo):
        F = np.atleast_2d(F)
        g = 0 if kind == 's' else 1
        starts, idx, val = [], [], []
        for r in F:
            nz = np.nonzero(r)[0]
            starts.append(len(idx))
            idx.extend((nz + 2).tolist() + [g]); val.extend(r[nz].tolist() + [-1.0])
        m = len(F)
        self.h.addRows(m, np.zeros(m), np.full(m, INF), len(idx), np.array(starts, np.int32),
                       np.array(idx, np.int32), np.array(val, float))
        self.pos.extend([(j, x, y, kind) for (j, x, y) in posinfo])

    def solve(self):
        self.h.run()
        sol = self.h.getSolution()
        x = np.array(sol.col_value)
        rd = np.array(sol.row_dual)
        return dict(status=self.h.modelStatusToString(self.h.getModelStatus()), gs=x[0], ga=x[1], w=x[2:],
                    value=self.ns * x[0] + self.na * x[1], mu=np.abs(rd[2:]), lam=abs(rd[1]))


@njit(cache=True)
def _rho(pts, P, cs, sn, hB, mu):
    out = np.zeros(pts.shape[0])
    for i in range(pts.shape[0]):
        s = 0.0
        for k in range(P.shape[0]):
            dx = pts[i, 0] - P[k, 0]; dy = pts[i, 1] - P[k, 1]
            u = cs[k] * dx + sn[k] * dy; v = -sn[k] * dx + cs[k] * dy
            if abs(u) <= hB[k] and abs(v) <= hB[k]:
                s += mu[k]
        out[i] = s
    return out


def price_points(model, rows, res, L, hc=0.01, K=40, min_sep=0.03, ratio_min=1.002):
    mu = res['mu']
    sup = np.nonzero(mu > 1e-9)[0]
    P = np.array([[model.pos[i][1], model.pos[i][2]] for i in sup])
    th = np.array([rows[model.pos[i][0]]['theta'] for i in sup])
    hB = np.array([float(rows[model.pos[i][0]]['B']) / 2 for i in sup])
    m = mu[sup]
    cand = []
    g = np.arange(hc / 2, L / 2, hc)
    for x in g:
        for y in g:
            if x <= y:
                cand.append((x, y))
    cand = np.array(cand)
    imgs = []
    for (x, y) in cand:
        imgs.append([(x, y), (L - x, y), (x, L - y), (L - x, L - y), (y, x), (L - y, x), (y, L - x), (L - y, L - x)])
    imgs = np.array(imgs).reshape(-1, 2)
    rho = _rho(imgs, P, np.cos(th), np.sin(th), hB, m).reshape(-1, 8)
    load = rho.sum(axis=1)
    ratio = load / (res['lam'] * 8.0)
    order = np.argsort(-ratio)
    chosen = []
    for i in order:
        if ratio[i] < ratio_min or len(chosen) >= K:
            break
        x, y = cand[i]
        if all(max(abs(x - a), abs(y - b)) >= min_sep for (a, b, _) in chosen):
            chosen.append((x, y, ratio[i]))
    return chosen, float(ratio[order[0]]), float(rho.max())


def extend_design_points(model, chosen, rows):
    des = model.des
    reps = [(Fr(x).limit_denominator(10 ** 6), Fr(y).limit_denominator(10 ** 6)) for (x, y, _) in chosen]
    des2, added = add_point_orbits(des, reps)
    model.added.extend([('pt', [str(x), str(y)]) for (x, y) in reps])
    if added == 0:
        return 0
    n0 = des.norb
    # values of the new orbits at existing positions
    Fnew = np.zeros((len(model.pos), des2.norb - n0))
    byj = {}
    for i, (j, x, y, kind) in enumerate(model.pos):
        byj.setdefault(j, []).append(i)
    for j, lst in byj.items():
        C = np.array([[model.pos[i][1], model.pos[i][2]] for i in lst])
        F = orbit_rows_fast(des2, rows[j]['theta'], float(rows[j]['B']), C)[:, n0:]
        Fnew[lst] = F
    model.add_orbit_columns(des2.Mo[n0:], Fnew)
    model.des = des2
    return added


def cutting_round(model, rows, ss, sl, boxes, res, ns, na):
    des = model.des
    w = res['w']
    wi = int_weights(w, 1e12 / max(1e-300, float(des.Mo @ w)))
    sep = ExactSep(des, wi)
    M = sep.M
    mins, newrows = {}, []
    for j in ss + sl:
        vals = []
        for b in boxes:
            m, c, ce = sep.box_min(rows[j], b)
            if m is not None:
                vals.append((m, c, ce))
        mins[j] = min(v[0] for v in vals)
        tgt = res['gs'] if j in ss else res['ga']
        for (m, c, ce) in vals:
            if m / M < tgt * (1 - 1e-7):
                newrows.append((j, c, ce))
    Gs = min(mins[j] for j in ss) if ss else None
    Gl = min(mins[j] for j in sl) if sl else Gs
    Ga = min(Gs, Gl) if ss else Gl
    LB = ((ns * Gs if ss else 0) + na * Ga) / M
    for (j, c, ce) in newrows:
        F = orbit_rows_fast(des, rows[j]['theta'], float(rows[j]['B']), np.array([c]))
        model.add_rows(F, 's' if j in ss else 'l', [(j, c[0], c[1])])
        model.exact[len(model.pos) - 1] = (str(ce[0]), str(ce[1]))
    return LB, len(newrows), mins, wi, (Gs, Gl, M)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--T', default='11689/2500')
    ap.add_argument('--alpha', type=float, default=20.0)
    ap.add_argument('--ns', type=int, default=12)
    ap.add_argument('--na', type=int, default=5)
    ap.add_argument('--nsmall', type=int, default=16)
    ap.add_argument('--nlarge', type=int, default=16)
    ap.add_argument('--h', type=float, default=0.1)
    ap.add_argument('--boxes', type=int, default=3)
    ap.add_argument('--cp_iters', type=int, default=8)
    ap.add_argument('--outer', type=int, default=6)
    ap.add_argument('--K', type=int, default=40)
    ap.add_argument('--hc', type=float, default=0.01)
    ap.add_argument('--tri', type=int, default=0)
    ap.add_argument('--ext_init', default=None)
    ap.add_argument('--cyc', type=int, default=0)
    ap.add_argument('--out', required=True)
    ap.add_argument('--budget_s', type=float, default=3000)
    a = ap.parse_args()
    log = open(a.out + '.log', 'a')
    def P(*x):
        s = ' '.join(str(v) for v in x)
        print(s, flush=True); log.write(s + '\n'); log.flush()
    t00 = time.time()
    des, wK, nK = build_design('split', Fr(a.T), 0.0)
    init_added = []
    if a.ext_init:
        ext = json.load(open(a.ext_init))
        for item in ext['added']:
            if item[0] == 'pt':
                des, _ = add_point_orbits(des, [(Fr(item[1][0]), Fr(item[1][1]))])
            else:
                _, pts, kind, coeff, k, winsets = item
                des, _ = add_rule_orbits(des, [([(Fr(x), Fr(y)) for (x, y) in pts], kind, tuple(coeff), k, tuple(tuple(W) for W in winsets))])
            init_added.append(item)
    rows = interval_chain(2048)
    small, large, ss, sl = select_intervals(rows, a.alpha, a.nsmall, a.nlarge)
    if a.ns == 0:
        sl = sorted(set(ss + sl)); ss = []
    P('== cg', json.dumps(vars(a)), 'norb', des.norb)
    model = Model(des, a.ns, a.na)
    model.added = [tuple(x) if not isinstance(x, tuple) else x for x in init_added]
    for j in ss + sl:
        F, C = grid_rows(des, rows[j], a.h)
        model.add_rows(F, 's' if j in ss else 'l', [(j, x, y) for x, y in C])
    boxes = quarter_boxes(des.Lc, a.boxes)
    L = float(des.Lc)
    best = None
    for outer in range(a.outer):
        for it in range(a.cp_iters):
            t0 = time.time()
            res = model.solve()
            LB, nnew, mins, wi, (Gs, Gl, M) = cutting_round(model, rows, ss, sl, boxes, res, a.ns, a.na)
            rec = dict(outer=outer, it=it, UB=round(res['value'], 6), LB=round(LB, 6), gs=round(17 * res['gs'], 5), ga=round(17 * res['ga'], 5),
                       Gs=None if Gs is None else round(17 * Gs / M, 5), Gl=round(17 * Gl / M, 5), new=nnew,
                       rows=len(model.pos), cols=model.ncol_orb, t=round(time.time() - t0, 1))
            P(json.dumps(rec))
            if best is None or LB > best['LB']:
                best = dict(LB=LB, UB=res['value'], outer=outer, it=it)
                np.savez(a.out + '_best.npz', wi=wi, LB=LB, UB=res['value'])
            if nnew == 0:
                break
            if time.time() - t00 > a.budget_s:
                break
        res = model.solve()
        json.dump(dict(T=a.T, added=model.added), open(a.out + '_ext.json', 'w'))
        json.dump(model.exact, open(a.out + '_exactpos.json', 'w'))
        np.savez(a.out + '_last.npz', pos=np.array([(p[0], p[1], p[2]) for p in model.pos]),
                 kind=np.array([p[3] == 's' for p in model.pos]), dual=res['mu'], w=res['w'], value=res['value'])
        chosen, rmax, rhomax = price_points(model, rows, res, L, hc=a.hc, K=a.K) if a.K > 0 else ([], 0.0, 0.0)
        tri_c = []
        if a.tri > 0:
            tri_c, trmax, ntri = price_triangles(model, rows, res, L, K=a.tri)
        if a.cyc > 0:
            cyc_c, cymax, ncyc = price_cycles(model, rows, res, L, K=a.cyc)
            print('  [cyc] best ratio', round(cymax, 5), 'chosen', len(cyc_c), flush=True)
            tri_c = tri_c + cyc_c
        added = extend_design_points(model, chosen, rows) if chosen else 0
        added_t = extend_design_rules(model, [c for c, r in tri_c], rows) if tri_c else 0
        P(json.dumps(dict(outer=outer, pricing_max_ratio=round(rmax, 5), rho_max=round(rhomax, 4), added=added,
                          tri_added=added_t, tri_best=round(tri_c[0][1], 5) if tri_c else None, UB_before=round(res['value'], 6))))
        added += added_t
        # save design extension (representatives) for reproducibility
        json.dump(dict(T=a.T, extra_reps=[[str(x), str(y)] for (x, y) in model.des.sites[:0]]), open(a.out + '_meta.json', 'w'))
        if added == 0 or time.time() - t00 > a.budget_s:
            break
    np.savez(a.out + '_design_sites.npz', xy=model.des.xy, norb=model.des.norb)
    P('== done', round(time.time() - t00, 1), 's; best', json.dumps(best))



# ------------------------------------------------------------------ triangle (2-of-3 clique) pricing
ROT = (0, 3, 5, 6)   # indices of rotations among d4_images order; the others are reflections


def sym_positions(model, rows, res, L, eps=1e-6, topn=500):
    mu = res['mu']
    sup = [i for i in np.argsort(-mu) if mu[i] > eps][:topn]
    Q = []
    for i in sup:
        j, x, y, kind = model.pos[i]
        th = rows[j]['theta']; B = float(rows[j]['B'])
        imgs = d4_images(x, y, L)
        for g in range(8):
            cx, cy = imgs[g]
            Q.append((cx, cy, th if g in ROT else -th, B, mu[i] / 8.0))
    return np.array(Q)


def _square(cx, cy, th, B):
    c, s = math.cos(th), math.sin(th)
    return [(cx + c * u - s * v, cy + s * u + c * v) for (u, v) in ((-B / 2, -B / 2), (B / 2, -B / 2), (B / 2, B / 2), (-B / 2, B / 2))]


def _clip(poly, sq):
    # clip convex polygon by convex square (ccw vertices)
    out = poly
    n = len(sq)
    for k in range(n):
        ax, ay = sq[k]; bx, by = sq[(k + 1) % n]
        inp = out; out = []
        if not inp:
            break
        def inside(p):
            return (bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax) >= 0
        for m in range(len(inp)):
            P = inp[m]; Qp = inp[(m + 1) % len(inp)]
            pin, qin = inside(P), inside(Qp)
            if pin:
                out.append(P)
            if pin != qin:
                dx, dy = Qp[0] - P[0], Qp[1] - P[1]
                den = (bx - ax) * dy - (by - ay) * dx
                if den != 0:
                    t = -((bx - ax) * (P[1] - ay) - (by - ay) * (P[0] - ax)) / den
                    out.append((P[0] + t * dx, P[1] + t * dy))
    return out



def _overlap(a, b, eps=1e-4):
    """positive-area overlap of two squares (cx, cy, theta, B) by the separating-axis test (margin eps)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    for th in (a[2], a[2] + math.pi / 2, b[2], b[2] + math.pi / 2):
        nx, ny = math.cos(th), math.sin(th)
        ha = a[3] / 2 * (abs(math.cos(a[2] - th)) + abs(math.sin(a[2] - th)))
        hb = b[3] / 2 * (abs(math.cos(b[2] - th)) + abs(math.sin(b[2] - th)))
        if abs(dx * nx + dy * ny) >= ha + hb - eps:
            return False
    return True

def _inter_point(a, b):
    pa = _square(*a[:4]); pb = _square(*b[:4])
    poly = _clip(pa, pb)
    if len(poly) < 3:
        return None
    # area check
    ar = 0.5 * abs(sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly))))
    if ar < 1e-6:
        return None
    return (sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly))


def price_triangles(model, rows, res, L, K=30, topn=80, min_ratio=1.001, maxcand=3000, prefilter=0.0):
    Q = sym_positions(model, rows, res, L, topn=topn)
    n = len(Q)
    lam = res['lam']
    # adjacency by float SAT test via clipping area (positive-area overlap)
    cen = Q[:, :2]
    nb = [[] for _ in range(n)]
    for i in range(n):
        d = np.hypot(cen[:, 0] - cen[i, 0], cen[:, 1] - cen[i, 1])
        for j in np.nonzero((d < 1.42) & (np.arange(n) > i))[0]:
            if d[j] < 1e-9 or not _overlap(Q[i], Q[j]):
                continue
            nb[i].append(j); nb[j].append(i)
    tri = []
    for i in range(n):
        si = set(nb[i])
        for j in nb[i]:
            if j <= i:
                continue
            for k in nb[j]:
                if k <= j or k not in si:
                    continue
                wsum = Q[i, 4] + Q[j, 4] + Q[k, 4]
                if wsum > lam * prefilter:
                    tri.append((wsum, i, j, k))
    tri.sort(reverse=True)
    cands = []
    for (wsum, i, j, k) in tri[:maxcand]:
        z1 = _inter_point(Q[i], Q[j]); z2 = _inter_point(Q[i], Q[k]); z3 = _inter_point(Q[j], Q[k])
        if z1 is None or z2 is None or z3 is None:
            continue
        pts = [z1, z2, z3]
        if min(math.dist(pts[a], pts[b]) for a in range(3) for b in range(a + 1, 3)) < 0.02:
            continue   # nearly a common point: a point site does the job
        cands.append(([(Fr(p[0]).limit_denominator(10 ** 6), Fr(p[1]).limit_denominator(10 ** 6)) for p in pts], 'thr', (1, 1, 1), 2, ()))
        if len(cands) >= maxcand:
            break
    print('  [tri] triangles', len(tri), 'candidates', len(cands), flush=True)
    if not cands:
        return [], 0.0, len(tri)
    # true load of each candidate orbit over all rows (temporary design with only the candidates)
    des = model.des
    tmp, added = rules_only_design(des.Lc, des.D, cands)
    loads = np.zeros(tmp.norb)
    mu = res['mu']
    byj = {}
    for idx, (j, x, y, kind) in enumerate(model.pos):
        if mu[idx] > 1e-12:
            byj.setdefault(j, []).append(idx)
    for j, lst in byj.items():
        C = np.array([[model.pos[i][1], model.pos[i][2]] for i in lst])
        F = orbit_rows_fast(tmp, rows[j]['theta'], float(rows[j]['B']), C)
        loads += mu[lst] @ F
    ratio = loads / (lam * tmp.Mo)
    order = np.argsort(-ratio)
    # map tmp orbit k -> candidate index (rule_lists skips degenerate rules, keep order)
    chosen = []
    kept = [c for c in cands if len(set((round(float(x), 9), round(float(y), 9)) for (x, y) in c[0])) == 3]
    for k in order[:K]:
        if ratio[k] <= min_ratio:
            break
        chosen.append((kept[k], float(ratio[k])))
    return chosen, float(ratio[order[0]]) if len(order) else 0.0, len(tri)


def extend_design_rules(model, chosen_rules, rows):
    des = model.des
    des2, added = add_rule_orbits(des, chosen_rules)
    model.added.extend([('rule', [[str(x), str(y)] for (x, y) in r[0]], r[1], list(r[2]), r[3], [list(W) for W in r[4]]) for r in chosen_rules])
    if added == 0:
        return 0
    n0 = des.norb
    Fnew = np.zeros((len(model.pos), des2.norb - n0))
    byj = {}
    for i, (j, x, y, kind) in enumerate(model.pos):
        byj.setdefault(j, []).append(i)
    for j, lst in byj.items():
        C = np.array([[model.pos[i][1], model.pos[i][2]] for i in lst])
        Fnew[lst] = orbit_rows_fast(des2, rows[j]['theta'], float(rows[j]['B']), C)[:, n0:]
    model.add_orbit_columns(des2.Mo[n0:], Fnew)
    model.des = des2
    return added



# ------------------------------------------------------------------ odd-cycle (2-of-5, budget 2) pricing
def price_cycles(model, rows, res, L, K=30, topn=40, min_ratio=1.001, maxcand=1500, prefilter=0.0, clen=5, max_nodes=300000):
    Q = sym_positions(model, rows, res, L, topn=topn)
    n = len(Q)
    lam = res['lam']
    need = (clen // 2) * lam * prefilter
    cen = Q[:, :2]
    adj = [set() for _ in range(n)]
    for i in range(n):
        d = np.hypot(cen[:, 0] - cen[i, 0], cen[:, 1] - cen[i, 1])
        for j in np.nonzero((d < 1.42) & (d > 1e-9))[0]:
            if _overlap(Q[i], Q[int(j)]):
                adj[i].add(int(j))
    mass = Q[:, 4]
    order = list(np.argsort(-mass))
    rank = {v: r for r, v in enumerate(order)}
    mmax = float(mass.max())
    cycles = []
    seen = set()
    counter = [0]
    def dfs(path, tot):
        counter[0] += 1
        if len(cycles) >= 20 * maxcand or counter[0] > max_nodes:
            return
        if len(path) == clen:
            if path[0] in adj[path[-1]] and tot > need:
                key = frozenset(path)
                if key not in seen:
                    seen.add(key); cycles.append((tot, list(path)))
            return
        if tot + (clen - len(path)) * mmax <= need:
            return
        for w in adj[path[-1]]:
            if rank[w] > rank[path[0]] and w not in path:   # start = highest-mass vertex of the cycle
                path.append(w); dfs(path, tot + mass[w]); path.pop()
    for v in order[:200]:
        dfs([v], mass[v])
        if len(cycles) >= 20 * maxcand or counter[0] > max_nodes:
            break
    cycles.sort(key=lambda t: -t[0])
    cands = []
    nnone = nclose = 0
    for tot, cyc in cycles[:maxcand * 4]:
        pts = []
        ok = True
        for i in range(clen):
            z = _inter_point(Q[cyc[i]], Q[cyc[(i + 1) % clen]])
            if z is None:
                ok = False; break
            pts.append(z)
        if not ok:
            nnone += 1
            continue
        if min(math.dist(pts[a], pts[b]) for a in range(clen) for b in range(a + 1, clen)) < 0.02:
            nclose += 1
            continue
        cands.append(([(Fr(p[0]).limit_denominator(10 ** 6), Fr(p[1]).limit_denominator(10 ** 6)) for p in pts],
                      'thr', tuple([1] * clen), 2, ()))
        if len(cands) >= maxcand:
            break
    print('  [cyc] cycles', len(cycles), 'candidates', len(cands), 'no-overlap', nnone, 'close', nclose, flush=True)
    if not cands:
        return [], 0.0, len(cycles)
    des = model.des
    tmp, added = rules_only_design(des.Lc, des.D, cands)
    loads = np.zeros(tmp.norb)
    mu = res['mu']
    byj = {}
    for idx, (j, x, y, kind) in enumerate(model.pos):
        if mu[idx] > 1e-12:
            byj.setdefault(j, []).append(idx)
    for j, lst in byj.items():
        C = np.array([[model.pos[i][1], model.pos[i][2]] for i in lst])
        F = orbit_rows_fast(tmp, rows[j]['theta'], float(rows[j]['B']), C)
        loads += mu[lst] @ F
    ratio = loads / (lam * tmp.Mo)
    order2 = np.argsort(-ratio)
    chosen = []
    for k in order2[:K]:
        if ratio[k] <= min_ratio:
            break
        chosen.append((cands[k], float(ratio[k])))
    return chosen, float(ratio[order2[0]]), len(cycles)


if __name__ == '__main__':
    main()
