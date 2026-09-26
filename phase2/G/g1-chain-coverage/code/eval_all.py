"""g1-chain-coverage: pointwise chain values on genuine packings (FLOAT).
usage: eval_all.py <set: paths|catalogue|basins> <out.npz> [start] [stop] [stride]
For every configuration: L_P (anchored bbox side after normalisation), min SAT gap, tilt profile, contact graph,
and three chain values
  full : level-0 + B1 bend, all links, directions = axes + face normals + 2deg grid + critical directions  (= c(P))
  rob  : level-0 + B1 bend, links only along a face normal of one of the two linked squares (SAT-forceable),
         directions = axes + face normals + 2deg grid
  b1   : B1 grammar (x,y,u chains + bend, no corner turns), u over axes + face normals + 0.5deg grid
"""
import sys, time, json, math, hashlib, os
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/code')
import numpy as np
import numba
from chaincov import normalise, chain_value, prepare, trace_tree, normal_mask

U = 4.675530093604550951634
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage'


@numba.njit(cache=True)
def sat_gaps(P):
    n = P.shape[0]
    M = np.full((n, n), 1e9)
    for i in range(n):
        ci = math.cos(P[i, 2]); si = math.sin(P[i, 2])
        for j in range(i + 1, n):
            dx = P[j, 0] - P[i, 0]; dy = P[j, 1] - P[i, 1]
            cj = math.cos(P[j, 2]); sj = math.sin(P[j, 2])
            D = P[j, 2] - P[i, 2]
            h = 0.5 * (abs(math.cos(D)) + abs(math.sin(D)))
            pm = max(abs(ci * dx + si * dy), abs(-si * dx + ci * dy), abs(cj * dx + sj * dy), abs(-sj * dx + cj * dy))
            M[i, j] = pm - 0.5 - h
            M[j, i] = M[i, j]
    return M


def tilts(P):
    d = np.degrees(P[:, 2]) % 90.0
    sg = np.where(d > 45.0, d - 90.0, d)
    return np.abs(sg), sg


def graph_hash(P, L, tol=1e-5):
    G = sat_gaps(P)
    n = len(P)
    h = 0.5 * (np.abs(np.cos(P[:, 2])) + np.abs(np.sin(P[:, 2])))
    walls = np.stack([P[:, 0] - h < tol, P[:, 0] + h > L - tol, P[:, 1] - h < tol, P[:, 1] + h > L - tol], 1)
    A = np.abs(G) < tol
    np.fill_diagonal(A, False)
    tau, _ = tilts(P)
    lab = [f'{int(round(tau[i] * 2))}:{int(walls[i].sum())}' for i in range(n)]
    for _ in range(4):
        lab = [hashlib.sha1((lab[i] + '|' + ','.join(sorted(lab[j] for j in np.where(A[i])[0]))).encode()).hexdigest()[:12] for i in range(n)]
    return hashlib.sha1(','.join(sorted(lab)).encode()).hexdigest()[:16], int(A.sum() // 2), int(walls.sum()), float(G.min())


def profile(P):
    tau, sg = tilts(P)
    tilted = np.sort(tau[tau > 2.0])
    groups = []
    if len(tilted):
        cur = [tilted[0]]
        for x in tilted[1:]:
            if x - cur[-1] <= 0.5:
                cur.append(x)
            else:
                groups.append(cur); cur = [x]
        groups.append(cur)
    big = max(groups, key=len) if groups else []
    block = float(np.mean(big)) if len(big) >= 3 else float('nan')
    return dict(n_axis=int((tau < 0.5).sum()), n_tilt=int((tau > 2.0).sum()), block=block, nblock=len(big),
                groups=[(round(float(np.mean(g)), 2), len(g)) for g in groups])


def tree_stats(res, P):
    tr = trace_tree(res)
    pr = res['_state'][0]
    th = pr['th']
    isn = normal_mask(P, th)
    kmap = {round(math.degrees(t), 6): k for k, t in enumerate(th)}
    ngen = 0
    gmin = 0.0
    for (j, i, deg, g) in tr['links']:
        k = kmap.get(round(deg, 6))
        if k is None or not (isn[k, i] or isn[k, j]):
            ngen += 1
        gmin = min(gmin, g)
    return len(tr['squares']), len(tr['links']), ngen, len(tr['turns']), len(tr['bends'])


def load_set(name):
    if name == 'paths':
        d = np.load(DIR + '/data/paths.npz')
        return d['X'], d['Lsq']
    if name == 'catalogue':
        from load_data import catalogue
        C = catalogue()
        return np.array([c['sq'] for c in C]), np.array([c['L'] for c in C])
    if name == 'basins':
        from load_data import basins
        B = basins()
        return np.array([b['sq'] for b in B]), np.array([b['L'] for b in B])
    raise ValueError(name)


def main():
    name, outf = sys.argv[1], sys.argv[2]
    X, Lref = load_set(name)
    start = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    stop = int(sys.argv[4]) if len(sys.argv) > 4 else len(X)
    stride = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    order = np.argsort(Lref, kind='stable')[start:stop:stride]     # lowest L first
    if os.environ.get('G1_RANDOM_ORDER'):
        order = np.random.default_rng(int(os.environ['G1_RANDOM_ORDER'])).permutation(order)
        if os.environ.get('G1_PRIORITY_LMIN'):
            # records with L - U >= LMIN first (each group internally in random order): stratified sampling by L
            lm = float(os.environ['G1_PRIORITY_LMIN'])
            hi = [k for k in order if Lref[k] - U >= lm]
            lo = [k for k in order if Lref[k] - U < lm]
            order = np.array(hi + lo, dtype=int)
    cols = ['idx', 'L', 'Lref', 'minsep', 'n_axis', 'n_tilt', 'block', 'nblock', 'ncontact', 'nwall',
            'c_full', 'dir_full', 'cen_full', 'nsq_full', 'nlk_full', 'ngen_full', 'nturn_full', 'nbend_full',
            'c_rob', 'dir_rob', 'cen_rob', 'nsq_rob', 'nlk_rob', 'ngen_rob', 'nturn_rob', 'nbend_rob',
            'c_b1', 'dir_b1', 'cpu', 'c_robx', 'c_robg']
    rows = []; ghs = []; grp = []
    t0 = time.process_time(); tw = time.time()
    for cnt, k in enumerate(order):
        c0 = time.process_time()
        P, L = normalise(X[k])
        gh, nc, nw, ms = graph_hash(P, L)
        pf = profile(P)
        # part 2 (G1_PRIORITY_LMIN set): the unrestricted grammar is evaluated on every 4th record only (it is tight on every
        # record of part 1 and on dilated packings; it costs > 50% of the CPU); other records get NaN for its columns
        full_every = 4 if os.environ.get('G1_PRIORITY_LMIN') else 1
        if cnt % full_every == 0:
            rf = chain_value(P, L, grid_deg=2.0, crit=True, bend=True, corner=True, maxsweep=int(os.environ.get('G1_FULL_SWEEPS', '15')), conv=1e-9)
            sf = tree_stats(rf, P)
        else:
            rf = dict(c=float('nan'), dir_deg=float('nan'), centre=-1)
            sf = (float('nan'),) * 5
        rr = chain_value(P, L, grid_deg=2.0, crit=False, bend=True, corner=True, maxsweep=40, conv=1e-10, robust=True)
        sr = tree_stats(rr, P)
        if os.environ.get('G1_SKIP_B1'):
            rb = dict(c=float('nan'), dir_deg=float('nan'))
        elif os.environ.get('G1_B1_V2'):
            # v2 (records >= 13500 and the part-1 recompute): B1 grammar with critical directions (dmax 3.0), 1 deg grid,
            # admission tol 1e-3 (valid: exact correction); v1 (tol 1e-7, 0.5 deg grid, no critical dirs) is brittle
            rb = chain_value(P, L, grid_deg=1.0, crit=True, dmax=3.0, bend=True, corner=False, maxsweep=20, conv=1e-10, tol=1e-3)
        else:
            rb = chain_value(P, L, grid_deg=0.5, crit=False, bend=True, corner=False, maxsweep=20, conv=1e-10)
        # rob_x: robust links + general exact turns (level infinity; ~ fixed-angle LP restricted to SAT links)
        rx = chain_value(P, L, grid_deg=2.0, crit=False, bend=True, corner=True, maxsweep=40, conv=1e-10, robust=True,
                         exact=True, xeps=1e-6)
        # rob_g: SAT links plus general-direction links with gap >= 0.01 (valid on positional neighbourhoods ~0.005)
        rg = chain_value(P, L, grid_deg=2.0, crit=False, dmax=3.0, bend=True, corner=True, maxsweep=40, conv=1e-10,
                         robust=True, gen_gap=0.01)
        rows.append([k, L, Lref[k], ms, pf['n_axis'], pf['n_tilt'], pf['block'], pf['nblock'], nc, nw,
                     rf['c'], rf['dir_deg'], rf['centre'], *sf, rr['c'], rr['dir_deg'], rr['centre'], *sr,
                     rb['c'], rb['dir_deg'], time.process_time() - c0, rx['c'], rg['c']])
        ghs.append(gh); grp.append(json.dumps(pf['groups']))
        if (cnt + 1) % 250 == 0 or cnt + 1 == len(order):
            np.savez_compressed(outf, data=np.array(rows, float), cols=np.array(cols), graph=np.array(ghs), groups=np.array(grp))
            print('%d/%d cpu %.1f s wall %.1f s' % (cnt + 1, len(order), time.process_time() - t0, time.time() - tw), flush=True)


if __name__ == '__main__':
    main()
