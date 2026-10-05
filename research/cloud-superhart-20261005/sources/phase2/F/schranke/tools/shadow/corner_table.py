"""Eck-Schattenbibliothek (F/schranke, 03.10.2026).  NUMERISCH (Zertifikat je Box später mit certify_box im echten Behälter).

Kanonischer Bereich der Lagen: Mittelpunkt nahe der UNTEREN Wand in der LINKEN Hälfte, c_x ∈ [h_θ, L/2], Spalt
g = c_y − h_θ ∈ [0, gmax), Kippung θ ∈ [0°, 90°) (Schritt dth).  Jede Lage nahe einer Wand ist das D4-Bild genau einer
solchen Lage (Wand nach unten drehen, rechte Hälfte spiegeln).  Behälter: der echte Behälter K = [0, L]² (Ecken zählen mit).
Für jede Gitterlage: Strahl-Schatten CSh (shadow_nb.cshadow_mask, Feld A = innere Normale der nächsten Wand, 72 Winkel plus
kritische Lagen) über alle Wand-Sites des Systems in Reichweite.  Je (θ, Site): beanspruchende Gitterlagen -> vorsichtig
erodiert (eine Zelle zählt nur, wenn ihre 4 Nachbarn ebenfalls beanspruchen; zusätzlich Durchschnitt mit den Nachbar-θ) ->
im gedrehten Rahmen von θ gerastert -> gierige Rechtecke.
Ausgabe: pickle {(i_theta, site): array (k,4) [u0,u1,v0,v1]} (absolute kanonische Koordinaten im Rahmen θ_i), Metadaten.
usage: source env.sh; python3 tools/shadow/corner_table.py --fam FAM --state ST.pkl --out C.pkl [--part i/n] [--step 0.02]
"""
import os, sys, math, time, pickle, argparse
import numpy as np
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools')); sys.path.insert(0, os.path.join(SDIR, 'tools', 'shadow'))
import shadow_nb
from wall_boxes import greedy_fast as greedy


def site_set(fam, state):
    import tbnb, sysbuild
    tbnb.init_worker(os.path.join(SDIR, 'data', 'tbnb_' + fam))
    st = pickle.load(open(state, 'rb'))
    pts = list(st['cg_orbits']) + list(st.get('new_points', [])); rules = list(st.get('rules', []))
    env = os.environ.pop('SHADOW_LIB', None)
    S, _, _ = sysbuild.build_system(tbnb.G['S'], pts, rules)
    if env:
        os.environ['SHADOW_LIB'] = env
    return S.xy.copy(), tbnb.LF


def claims_for_theta(xy, L, thd, step, gmax, nphi, nseg, skip=None):
    """Gitterlagen (ix, iy) -> beanspruchte Sites; Rückgabe dict site -> set((ix, iy)), Gitterachsen"""
    th = math.radians(thd); c, s = math.cos(th) / 2, math.sin(th) / 2
    hw = abs(c) + abs(s)
    cxs = np.arange(hw, L / 2 + 1e-9, step); gs = np.arange(0.0, gmax, step)
    X = xy
    d = np.stack([X[:, 1], L - X[:, 1], X[:, 0], L - X[:, 0]], axis=1); ds = np.sort(d, axis=1)
    wall = np.where((ds[:, 0] < 1.0) & (ds[:, 1] - ds[:, 0] > 1e-9))[0]
    if skip is not None:
        wall = wall[~skip[wall]]
    from scipy.spatial import cKDTree
    tree = cKDTree(X[wall])
    out = {}
    for ix, cx in enumerate(cxs):
        for iy, g in enumerate(gs):
            cy = hw + g
            P = np.array([(cx + c - s, cy + s + c), (cx - c - s, cy - s + c), (cx - c + s, cy - s - c), (cx + c + s, cy + s - c)])
            J = tree.query_ball_point((cx, cy), 0.7072 + 1.0)
            if not J:
                continue
            idx = wall[np.asarray(J, np.int64)]
            m = shadow_nb.cshadow_mask(P, np.ascontiguousarray(X[idx]), L, nphi, nseg)
            for sj in idx[m]:
                out.setdefault(int(sj), set()).add((ix, iy))
    return out, cxs, gs, hw


def boxes_from_claims(cells, cells_nb, cxs, gs, hw, thd, step, res):
    """Zellmenge (kanonische Mittelpunkte) -> erodiert -> im θ-Rahmen gerastert -> Rechtecke (absolute u, v)"""
    if not cells:
        return np.zeros((0, 4), np.float32)
    ca = np.array(sorted(cells)); nx = len(cxs); ny = len(gs)
    K0 = np.zeros((nx + 2, ny + 2), bool); K0[ca[:, 0] + 1, ca[:, 1] + 1] = True
    E = K0[1:-1, 1:-1] & K0[2:, 1:-1] & K0[:-2, 1:-1] & K0[1:-1, 2:] & K0[1:-1, :-2]
    for o in cells_nb:
        Kn = np.zeros((nx, ny), bool)
        if o:
            on = np.array(sorted(o)); okk = (on[:, 0] < nx) & (on[:, 1] < ny)
            Kn[on[okk, 0], on[okk, 1]] = True
        E &= Kn
    keep = set(map(tuple, np.argwhere(E).tolist()))
    if not keep:
        return np.zeros((0, 4), np.float32)
    th = math.radians(thd); ct, st_ = math.cos(th), math.sin(th)
    ks = np.array(sorted(keep)); cx = cxs[ks[:, 0]]; cy = hw + gs[ks[:, 1]]
    U = ct * cx + st_ * cy; V = -st_ * cx + ct * cy
    us = np.arange(U.min() - step, U.max() + step, res); vs = np.arange(V.min() - step, V.max() + step, res)
    UU, VV = np.meshgrid(us, vs, indexing='ij')
    XX = UU * ct - VV * st_; YY = UU * st_ + VV * ct
    ix = np.round((XX - cxs[0]) / step).astype(int); iy = np.round((YY - hw - gs[0]) / step).astype(int)
    inside = (ix >= 0) & (ix < len(cxs)) & (iy >= 0) & (iy < len(gs))
    K = np.zeros((len(cxs), len(gs)), bool); K[ks[:, 0], ks[:, 1]] = True
    G = np.zeros(UU.shape, bool)
    G[inside] = K[ix[inside], iy[inside]]
    out = []
    for (i0, i1, j0, j1) in greedy(G):
        out.append((us[i0] - res / 2, us[i1] + res / 2, vs[j0] - res / 2, vs[j1] + res / 2))
    return np.asarray(out, np.float32).reshape(-1, 4)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fam', required=True); ap.add_argument('--state', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--part', default='0/1'); ap.add_argument('--dth', type=float, default=0.5); ap.add_argument('--step', type=float, default=0.02)
    ap.add_argument('--gmax', type=float, default=1.0); ap.add_argument('--res', type=float, default=0.01)
    ap.add_argument('--nphi', type=int, default=72); ap.add_argument('--nseg', type=int, default=6)
    ap.add_argument('--only_new', help='Bibliothek (zusammengeführt, mit xy): deren Sites überspringen')
    a = ap.parse_args()
    xy, L = site_set(a.fam, a.state)
    skip = None
    if a.only_new:
        old = pickle.load(open(a.only_new, 'rb'))['xy']
        ok = {(round(float(x), 9), round(float(y), 9)) for x, y in old}
        skip = np.array([(round(float(x), 9), round(float(y), 9)) in ok for x, y in xy])
        print('überspringe %d bekannte Sites, neu %d' % (int(skip.sum()), int((~skip).sum())), flush=True)
    pi, pn = (int(x) for x in a.part.split('/'))
    thetas = np.arange(0.0, 90.0 - 1e-9, a.dth)
    blk = int(math.ceil(len(thetas) / pn))
    mine = list(range(pi * blk, min(len(thetas), (pi + 1) * blk)))
    lib = {}; t0 = time.time(); prev = {}
    # Nachbar-θ für die Erosion: θ_i ± dth (zyklisch mod 90°)
    need = sorted(set(j % len(thetas) for i in mine for j in (i - 1, i, i + 1)))
    claims = {}
    for j in need:
        claims[j] = claims_for_theta(xy, L, thetas[j], a.step, a.gmax, a.nphi, a.nseg, skip)
        print('θ %.1f° Ansprüche: %d Sites (%.0f s)' % (thetas[j], len(claims[j][0]), time.time() - t0), flush=True)
    for i in mine:
        out, cxs, gs, hw = claims[i]
        nb_ = [claims[(i - 1) % len(thetas)][0], claims[(i + 1) % len(thetas)][0]]
        for sj, cells in out.items():
            # Nachbar-θ: dieselbe Zelle muss dort auch beanspruchen (Gitter je θ verschieden: Zellindex gleich, Mittelpunkt
            # um höchstens (h_θ±dth − h_θ) verschoben; vorsichtige Näherung)
            cn = [o.get(sj, set()) for o in nb_]
            B = boxes_from_claims(cells, cn, cxs, gs, hw, thetas[i], a.step, a.res)
            if len(B):
                lib[(i, sj)] = B
        print('θ %.1f°: Boxen für %d Sites (%.0f s)' % (thetas[i], sum(1 for k in lib if k[0] == i), time.time() - t0), flush=True)
    pickle.dump(dict(lib=lib, thetas=thetas, dth=a.dth, step=a.step, fam=a.fam, nsites=len(xy), L=L, part=a.part,
                     xy_hash=float(np.sum(xy * np.arange(1, len(xy) + 1)[:, None]))), open(a.out, 'wb'))
    print('fertig', a.out, len(lib))


if __name__ == '__main__':
    main()
