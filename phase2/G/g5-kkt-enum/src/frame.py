"""g5-kkt-enum: KKT stress frameworks of unit-square packings (FLOAT analysis tool).

Configuration P: array (n,3) of (x, y, theta) (centre, rotation in radians), container [0,L]^2.
Constraint rows (vertex-on-edge / vertex-on-wall) and their gradients come from B2's cclib.contact_rows
(copied verbatim to b2_cclib.py).  Variables z = (x_1..x_n, y_1..y_n, th_1..th_n, L).
KKT stress polytope  P = {lam >= 0 : A lam = e_L}  (force + torque balance of every square, sum of R+T wall
multipliers = 1).  Everything computed here is FLOAT.
"""
import math
import hashlib
import itertools
import numpy as np
from scipy.optimize import linprog
import b2_cclib as cc

HALF_PI = math.pi / 2


# ----------------------------------------------------------------------------- normal form labels
def norm_angle(t):
    """theta = t' + m*90deg with t' in (-45deg, 45deg]; returns (t', m mod 4)."""
    m = math.floor((t + math.pi / 4) / HALF_PI)
    tp = t - m * HALF_PI
    if tp <= -math.pi / 4 + 1e-8:  # boundary (tolerance 1e-8 rad): map -45 to +45
        tp += HALF_PI
        m -= 1
    return tp, m % 4


def edge_index(nrm, t):
    """index j of the edge of a square with rotation t whose outward normal is nrm (normal angle t + j*90deg)."""
    a = math.atan2(nrm[1], nrm[0]) - t
    return int(round(a / HALF_PI)) % 4


def row_labels(rows, P):
    """normalised labels for every row.
    pair row (vertex k of a on edge j of b): ('P', a, b, vlab_a, elab_b)
    wall row (vertex k of i on wall W):       ('W', i, W, vlab_i)"""
    n = len(P)
    ms = [norm_angle(P[i, 2])[1] for i in range(n)]
    out = []
    for r in rows:
        d = r['desc']
        if d[0] == 'wall':
            _, i, w, k = d
            # b2 marks left/bottom as 'L','B' (ax 0/1) and right/top as 'R','T'
            out.append(('W', i, w, (k + ms[i]) % 4))
        else:
            _, a, b, k = d
            j = edge_index(r['nrm'], P[b, 2])
            out.append(('P', a, b, (k + ms[a]) % 4, (j + ms[b]) % 4))
    return out


# ----------------------------------------------------------------------------- stress LP
def build(P, L, tol=1e-7):
    P = np.asarray(P, float)
    rows = cc.contact_rows(P, L, tol=tol)
    A = np.array([r['g'] for r in rows]).T if rows else np.zeros((3 * len(P) + 1, 0))
    return rows, A


def e_full(n):
    e = np.zeros(3 * n + 1)
    e[-1] = 1.0
    return e


def lp_feas(A, e, cols):
    if len(cols) == 0:
        return False, None
    res = linprog(np.zeros(len(cols)), A_eq=A[:, cols], b_eq=e, bounds=[(0, None)] * len(cols), method='highs')
    if res.status != 0:
        return False, None
    lam = np.zeros(A.shape[1])
    lam[cols] = res.x
    return True, lam


def max_support(A, e, cols, cap=1e-3, eps=1e-9):
    """relative-interior-type stress: maximise sum min(lam_k, cap); then single-row LPs for the undecided rows."""
    k = len(cols)
    Ak = A[:, cols]
    c = np.concatenate([np.zeros(k), -np.ones(k)])
    Aeq = np.hstack([Ak, np.zeros((A.shape[0], k))])
    Aub = np.hstack([-np.eye(k), np.eye(k)])
    res = linprog(c, A_ub=Aub, b_ub=np.zeros(k), A_eq=Aeq, b_eq=e,
                  bounds=[(0, None)] * k + [(0, cap)] * k, method='highs')
    if res.status != 0:
        return None, None
    lam = res.x[:k].copy()
    pos = lam > eps
    for q in np.where(~pos)[0]:
        cq = np.zeros(k); cq[q] = -1
        r2 = linprog(cq, A_eq=Ak, b_eq=e, bounds=[(0, None)] * k, method='highs')
        if r2.status == 0 and r2.x[q] > eps:
            pos[q] = True
            lam = 0.5 * (lam + r2.x)
    full = np.zeros(A.shape[1]); full[cols] = lam
    posf = np.zeros(A.shape[1], bool); posf[cols] = pos
    return full, posf


def vertex_stress(A, e, cols, rng):
    """a basic feasible solution (vertex of P) via a random positive cost."""
    k = len(cols)
    c = rng.uniform(1.0, 2.0, k)
    res = linprog(c, A_eq=A[:, cols], b_eq=e, bounds=[(0, None)] * k, method='highs-ds')
    if res.status != 0:
        return None
    lam = np.zeros(A.shape[1]); lam[cols] = res.x
    return lam


def selections(rows):
    """vertex-vertex pairs: rows of such a pair split by normal direction (pieces).  Returns list of
    (pair, [list of row-index lists per piece]).  A 'selection' keeps exactly one piece per vv pair."""
    groups = {}
    for q, r in enumerate(rows):
        if r['kind'] == 'pair' and r['vv']:
            a, b = r['sq']
            key = (min(a, b), max(a, b))
            nv = np.asarray(r['nrm'], float) * (1.0 if a < b else -1.0)   # oriented from min to max square
            lst = groups.setdefault(key, [])
            for (u, qs) in lst:
                if np.dot(u, nv) > 1 - 1e-9:                             # same oriented direction = same piece
                    qs.append(q)
                    break
            else:
                lst.append((nv, [q]))
    return [(k, [qs for (_, qs) in v]) for k, v in groups.items()]


# ----------------------------------------------------------------------------- graph utilities
def components(nodes, adj):
    seen, comps = set(), []
    for s in nodes:
        if s in seen:
            continue
        st, comp = [s], []
        seen.add(s)
        while st:
            u = st.pop(); comp.append(u)
            for v in adj.get(u, ()):
                if v not in seen:
                    seen.add(v); st.append(v)
        comps.append(comp)
    return comps


def articulation_points(nodes, adj):
    idx, low, ap = {}, {}, set()
    counter = [0]

    def dfs(u, parent):
        idx[u] = low[u] = counter[0]; counter[0] += 1
        children = 0
        for v in adj.get(u, ()):
            if v not in idx:
                children += 1
                dfs(v, u)
                low[u] = min(low[u], low[v])
                if parent is not None and low[v] >= idx[u]:
                    ap.add(u)
            elif v != parent:
                low[u] = min(low[u], idx[v])
        if parent is None and children > 1:
            ap.add(u)
    import sys
    sys.setrecursionlimit(10000)
    for s in nodes:
        if s not in idx:
            dfs(s, None)
    return ap


# ----------------------------------------------------------------------------- framework analysis
WALLS = ('L', 'R', 'B', 'T')


def wall_name(r):
    return r['desc'][2]


def analyse(P, L, tol=1e-7, eps=1e-9, rng=None, want_hash=True):
    """Full KKT/framework analysis of one configuration.  Returns dict (FLOAT)."""
    if rng is None:
        rng = np.random.default_rng(0)
    P = np.asarray(P, float)
    n = len(P)
    rows, A = build(P, L, tol)
    m_all = len(rows)
    e = e_full(n)
    out = dict(n=n, L=float(L), m_active=m_all)
    if m_all == 0:
        out['kkt'] = False
        return out
    cols_all = np.arange(m_all)
    # vv handling: LP with all rows (union of pieces) and per selection
    sels = selections(rows)
    out['n_vv_pairs'] = len(sels)
    ok_union, _ = lp_feas(A, e, cols_all)
    sel_ok = []
    cols_sel = cols_all
    if sels:
        vvrows = set(q for _, pcs in sels for pc in pcs for q in pc)
        base = [q for q in cols_all if q not in vvrows]
        combos = list(itertools.product(*[range(len(pcs)) for _, pcs in sels]))
        if len(combos) > 64:
            combos = [combos[i] for i in rng.choice(len(combos), 64, replace=False)]
        first = None
        for cmb in combos:
            cols = list(base)
            for (key, pcs), ch in zip(sels, cmb):
                cols += pcs[ch]
            ok = lp_feas(A, e, np.array(sorted(cols)))[0]
            sel_ok.append(ok)
            if ok and first is None:
                first = np.array(sorted(cols))
        if first is not None:
            cols_sel = first
    out['kkt_union'] = bool(ok_union)
    out['kkt_all_selections'] = bool(all(sel_ok)) if sel_ok else bool(ok_union)
    out['n_selections_tested'] = len(sel_ok)
    out['n_selections_ok'] = int(sum(sel_ok))
    out['kkt'] = bool(ok_union) and (not sel_ok or any(sel_ok))
    if not out['kkt']:
        return out
    lam, pos = max_support(A, e, cols_sel, eps=eps)
    if lam is None:
        out['kkt'] = False
        return out
    S = np.where(pos)[0]
    labels = row_labels(rows, P)
    stressed = sorted(set(i for q in S for i in rows[q]['sq']))
    ns = len(stressed)
    out['n_stressed'] = ns
    out['n_rattler'] = n - ns
    out['m_support'] = int(len(S))
    # ranks and dimensions (restricted to stressed coordinates + L)
    coords = [i for i in stressed] + [n + i for i in stressed] + [2 * n + i for i in stressed] + [3 * n]
    AS = A[np.ix_(coords, S)]
    rk = int(np.linalg.matrix_rank(AS, tol=1e-9))
    out['rank_support'] = rk
    out['dim_stress'] = int(len(S) - rk)           # affine dimension of the stress polytope (on its support)
    out['dim_flex1'] = int(3 * ns + 1 - rk)         # first-order flexes of the stressed part (support rows)
    out['maxwell_3s1'] = 3 * ns + 1
    # translational (fixed-angle) rank
    coordsT = [i for i in stressed] + [n + i for i in stressed] + [3 * n]
    out['rank_support_T'] = int(np.linalg.matrix_rank(A[np.ix_(coordsT, S)], tol=1e-9))
    # a vertex stress
    lv = vertex_stress(A, e, S, rng)
    if lv is not None:
        Sv = np.where(lv > eps)[0]
        sv = sorted(set(i for q in Sv for i in rows[q]['sq']))
        cv = [i for i in sv] + [n + i for i in sv] + [2 * n + i for i in sv] + [3 * n]
        out['vertex_m'] = int(len(Sv))
        out['vertex_s'] = len(sv)
        out['vertex_rank'] = int(np.linalg.matrix_rank(A[np.ix_(cv, Sv)], tol=1e-9))
        out['vertex_indep'] = bool(out['vertex_rank'] == len(Sv))
        out['vertex_le_3s1'] = bool(len(Sv) <= 3 * len(sv) + 1)
    # wall forces, virtual work
    Fw = {w: 0.0 for w in WALLS}
    for q in S:
        r = rows[q]
        if r['kind'] == 'wall':
            Fw[wall_name(r)] += lam[q]
    out['F'] = {w: float(Fw[w]) for w in WALLS}
    out['Fx'] = float(0.5 * (Fw['L'] + Fw['R']))
    out['Fy'] = float(0.5 * (Fw['B'] + Fw['T']))
    dk = cc.dil_weights(P, L, rows)
    out['virtual_work_err'] = float(abs(lam[S] @ dk[S] - L))
    out['d_min_wall'] = float(min([dk[q] for q in S if rows[q]['kind'] == 'wall'], default=np.nan))
    out['d_min_pair'] = float(min([dk[q] for q in S if rows[q]['kind'] == 'pair'], default=np.nan))
    # contacts = (unordered partner pair, normal line family); types
    contacts = {}
    reps = {}   # (a,b) -> list of (unit normal, group index): rows with parallel normals (mod pi) form one contact
    for q in S:
        r = rows[q]
        if r['kind'] == 'wall':
            key = ('W', r['sq'][0], wall_name(r))
        else:
            a, b = r['sq']
            nv = np.asarray(r['nrm'], float)
            lst = reps.setdefault((min(a, b), max(a, b)), [])
            gid = None
            for (u, g) in lst:
                if abs(u[0] * nv[1] - u[1] * nv[0]) < 1e-6:   # parallel or anti-parallel (angular distance mod pi)
                    gid = g
                    break
            if gid is None:
                gid = len(lst)
                lst.append((nv, gid))
            key = ('P', min(a, b), max(a, b), gid)
        contacts.setdefault(key, []).append(q)
    ctype = {'VE': 0, 'EE': 0, 'VV': 0, 'VW': 0, 'EW': 0}
    for key, qs in contacts.items():
        if key[0] == 'W':
            ctype['EW' if len(qs) >= 2 else 'VW'] += 1
        else:
            if any(rows[q]['vv'] for q in qs):
                ctype['VV'] += 1
            elif len(qs) >= 2:
                ctype['EE'] += 1
            else:
                ctype['VE'] += 1
    out['contact_types'] = ctype
    out['n_contacts'] = len(contacts)
    # adjacency (stressed graph), degrees
    adj = {}
    for key in contacts:
        if key[0] == 'W':
            u, v = key[1], key[2]
        else:
            u, v = key[1], key[2]
        adj.setdefault(u, set()).add(v)
        adj.setdefault(v, set()).add(u)
    deg_partners = [len(adj.get(i, ())) for i in stressed]
    nlines = {i: 0 for i in stressed}
    for key in contacts:
        if key[0] == 'W':
            nlines[key[1]] += 1
        else:
            nlines[key[1]] += 1; nlines[key[2]] += 1
    out['deg_hist'] = {int(d): int(deg_partners.count(d)) for d in sorted(set(deg_partners))}
    out['ncontact_hist'] = {int(d): int(list(nlines.values()).count(d)) for d in sorted(set(nlines.values()))}
    out['max_deg'] = int(max(deg_partners)) if deg_partners else 0
    # local force analysis per stressed square: directions of forces acting on it
    two_force, three_conc, allconc, n_parallel_only = 0, 0, 0, 0
    for i in stressed:
        fl = []  # (direction, point) per row acting on i
        for q in S:
            r = rows[q]
            if i not in r['sq']:
                continue
            f = r['nrm'] if (r['kind'] == 'wall' or r['sq'][0] == i) else -r['nrm']
            fl.append((np.array(f, float), np.array(r['pt'], float), lam[q]))
        dirs = [f for f, _, _ in fl]
        # parallel-only?
        par = all(abs(d[0] * dirs[0][1] - d[1] * dirs[0][0]) < 1e-7 for d in dirs)
        if par:
            n_parallel_only += 1
        if nlines[i] == 2:
            two_force += 1
        # concurrency of all lines of action (least squares point)
        if len(fl) >= 2 and not par:
            M = np.array([[-d[1], d[0]] for d, _, _ in fl])
            rhs = np.array([-d[1] * p[0] + d[0] * p[1] for d, p, _ in fl])
            x, *_ = np.linalg.lstsq(M, rhs, rcond=None)
            resid = float(np.max(np.abs(M @ x - rhs)))
            if resid < 1e-6:
                allconc += 1
                if nlines[i] == 3:
                    three_conc += 1
    out['sq_two_contacts'] = two_force
    out['sq_parallel_forces_only'] = n_parallel_only
    out['sq_all_lines_concurrent'] = allconc
    out['sq_three_concurrent'] = three_conc
    # components (without walls), wall pairing, cut vertices of H_W
    sq_adj = {i: set(v for v in adj.get(i, ()) if not isinstance(v, str)) for i in stressed}
    comps = components(stressed, sq_adj)
    pair_ok = True
    comp_info = []
    for comp in comps:
        cs = set(comp)
        wl = {w: 0.0 for w in WALLS}
        for q in S:
            r = rows[q]
            if r['kind'] == 'wall' and r['sq'][0] in cs:
                wl[wall_name(r)] += lam[q]
        ok = (abs(wl['L'] - wl['R']) < 1e-7 and abs(wl['B'] - wl['T']) < 1e-7 and (wl['R'] + wl['T']) > 1e-9)
        pair_ok &= ok
        comp_info.append(dict(size=len(comp), LR=float(wl['L']), BT=float(wl['B'])))
    out['n_components'] = len(comps)
    out['components'] = comp_info
    out['component_wall_pairing_ok'] = bool(pair_ok)
    gadj = {}
    for i in stressed:
        for v in adj.get(i, ()):
            vv = 'W' if isinstance(v, str) else v
            gadj.setdefault(i, set()).add(vv)
            gadj.setdefault(vv, set()).add(i)
    aps = articulation_points(list(gadj.keys()), gadj)
    out['square_cut_vertices'] = int(sum(1 for a in aps if a != 'W'))
    out['ground_is_cut'] = bool('W' in aps)
    # Euler/planarity sanity: contacts graph with 4 walls: E <= 3V-6
    V = ns + 4
    E = len(contacts)
    out['euler_ok'] = bool(E + 4 <= 3 * V - 6)  # + wall 4-cycle
    # framework hashes (level G0 untyped, G1 typed kinds, G2 full labels) - WL, min over D4 done by caller
    if want_hash:
        out['hash'] = framework_hashes(rows, labels, S, stressed, contacts, lam)
    return out


def _wl(nodes, nlab, edges, rounds=5):
    """edges: dict node -> list of (nbr, elabel). returns canonical string hash."""
    lab = dict(nlab)
    for _ in range(rounds):
        new = {}
        for u in nodes:
            ms = sorted(f'{el}>{lab[v]}' for v, el in edges.get(u, ()))
            new[u] = hashlib.sha1((lab[u] + '|' + ';'.join(ms)).encode()).hexdigest()[:16]
        lab = new
    return hashlib.sha1(','.join(sorted(lab.values())).encode()).hexdigest()[:16]


def framework_hashes(rows, labels, S, stressed, contacts, lam):
    """WL hashes of the stressed framework at three levels.  Walls keep their names (the caller minimises over D4)."""
    nodes = list(stressed) + list(WALLS)
    nlab = {i: 's' for i in stressed}
    nlab.update({w: 'w' + w for w in WALLS})
    res = {}
    for level in ('G0', 'G1', 'G2'):
        edges = {}
        for key, qs in contacts.items():
            if key[0] == 'W':
                i, w = key[1], key[2]
                if level == 'G0':
                    el = 'c'
                elif level == 'G1':
                    el = 'EW' if len(qs) >= 2 else 'VW'
                else:
                    el = 'W' + ','.join(sorted(str(labels[q][3]) for q in qs))
                edges.setdefault(i, []).append((w, el))
                edges.setdefault(w, []).append((i, el))
            else:
                a, b = key[1], key[2]
                if level == 'G0':
                    ea = eb = 'c'
                elif level == 'G1':
                    if any(rows[q]['vv'] for q in qs):
                        ea = eb = 'VV'
                    elif len(qs) >= 2:
                        ea = eb = 'EE'
                    else:
                        # direction: which square provides the vertex
                        va = rows[qs[0]]['sq'][0]
                        ea = 'Vout' if va == a else 'Vin'
                        eb = 'Vout' if va == b else 'Vin'
                else:
                    la = sorted(f'{labels[q][3]}{labels[q][4]}{"o" if rows[q]["sq"][0] == a else "i"}' for q in qs)
                    lb = sorted(f'{labels[q][3]}{labels[q][4]}{"o" if rows[q]["sq"][0] == b else "i"}' for q in qs)
                    ea, eb = ','.join(la), ','.join(lb)
                edges.setdefault(a, []).append((b, ea))
                edges.setdefault(b, []).append((a, eb))
        res[level] = _wl(nodes, nlab, edges)
    return res


# ----------------------------------------------------------------------------- D4 images of a configuration
def d4_images(P, L):
    """8 images of the configuration under the symmetry group of [0,L]^2."""
    P = np.asarray(P, float)
    out = []
    x, y, t = P[:, 0], P[:, 1], P[:, 2]
    for k in range(4):
        for refl in (False, True):
            X, Y, T = x.copy(), y.copy(), t.copy()
            if refl:
                X, T = L - X, -T
            for _ in range(k):
                X, Y, T = L - Y, X, T + HALF_PI
            out.append(np.stack([X, Y, T], 1))
    return out


def canonical_hashes(P, L, tol=1e-7):
    """min over D4 of the WL hashes (FLOAT invariant of the stressed framework)."""
    best = None
    for Q in d4_images(P, L):
        a = analyse(Q, L, tol=tol)
        if not a.get('kkt'):
            return None
        h = a['hash']
        if best is None:
            best = dict(h)
        else:
            for k in h:
                best[k] = min(best[k], h[k])
    return best
