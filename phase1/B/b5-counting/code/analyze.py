"""b5-counting: structural decomposition of fractional packing witnesses (FLOAT analysis).

All configurations are converted to CENTRED coordinates (container [-L/2, L/2]^2),
theta in [0, pi/2) (square orientation mod 90 deg; tilt tau = min(theta, 90-theta)),
fully D4-expanded with per-image masses m.  Signed angles are kept per image (no per-square
folding); tilt tau is used only as a descriptive statistic.
"""
import json, math, pickle, sys, os, glob
from fractions import Fraction as Fr
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from vsep import vertex_separation  # exact-ish vertex-probe max depth

WORK = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work'
U = 4.675530093604550951634
F45 = 2.5 + 3 / math.sqrt(2)          # chain value at 45 deg
D4 = [np.array(m, float) for m in ([[1, 0], [0, 1]], [[-1, 0], [0, 1]], [[1, 0], [0, -1]], [[-1, 0], [0, -1]],
                                    [[0, 1], [1, 0]], [[0, -1], [1, 0]], [[0, 1], [-1, 0]], [[0, -1], [-1, 0]])]


def d4_expand(cx, cy, th, m, per_orbit_total=True, dedup=False):
    """expand poses by D4. per_orbit_total: m is the orbit total (each of 8 images gets m/8).
    else m is per distinct image (dedup images)."""
    X, Y, T, W = [], [], [], []
    for x, y, t, w in zip(cx, cy, th, m):
        seen = set()
        for M in D4:
            c = M @ np.array([x, y]); det = round(np.linalg.det(M))
            tt = (t if det > 0 else -t) % (math.pi / 2)
            if dedup:
                key = (round(c[0], 9), round(c[1], 9), round(tt, 9))
                if key in seen:
                    continue
                seen.add(key)
            X.append(c[0]); Y.append(c[1]); T.append(tt)
            W.append(w / 8 if per_orbit_total else w)
    return np.array(X), np.array(Y), np.array(T), np.array(W)


def load_w1192():
    d = json.load(open(f'{WORK}/probe-profile-charging/W1192_f3.json'))
    L = float(Fr(d['L0']))
    cx, cy, th, m = [], [], [], []
    for r in d['reps']:
        cx.append(float(Fr(r[0])) - L / 2); cy.append(float(Fr(r[1])) - L / 2)
        th.append(2 * math.atan(r[2] / r[3])); m.append(float(Fr(r[4])))
    X, Y, T, W = d4_expand(cx, cy, th, m, per_orbit_total=False, dedup=True)
    return L, X, Y, T, W


def load_sol(fn):
    d = json.load(open(fn))
    L = d['L']
    s = np.array(d['support'], float)
    X, Y, T, W = d4_expand(s[:, 0], s[:, 1], s[:, 2], s[:, 3], per_orbit_total=True)
    return L, X, Y, T, W


def load_pkl(fn, L=U):
    d = pickle.load(open(fn, 'rb'))
    x = d['x']
    cols = d['cols'][:len(x)]
    cx, cy, th, m = [], [], [], []
    for (a, b, phi), xv in zip(cols, x):
        if xv <= 1e-12:
            continue
        cx.append(a - L / 2); cy.append(b - L / 2); th.append(math.radians(phi) % (math.pi / 2)); m.append(xv)
    # fraclp orbit(): distinct images, weight x per image; image angle rule: reflections negate phi
    X, Y, T, W = d4_expand(cx, cy, th, m, per_orbit_total=False, dedup=True)
    return L, X, Y, T, W


def load_integral(fn, avg=True):
    a = np.load(fn)
    if a.ndim == 1:  # burns: 17*3 + L
        L = float(a[-1]); a = a[:-1].reshape(17, 3)
    else:
        L = U
    cx = a[:, 0] - L / 2; cy = a[:, 1] - L / 2; th = a[:, 2] % (math.pi / 2)
    if avg:
        X, Y, T, W = d4_expand(cx, cy, th, np.ones(len(cx)), per_orbit_total=True)
        return L, X, Y, T, W
    return L, cx, cy, th, np.ones(len(cx))


def chain45(L=F45 + 1e-9, v0=(0.2072, 0.0, 0.0)):
    """45-deg chain: BL 2-stack (squares [0,1]^2, [0,1]x[1,2]), three 45-deg squares along
    u=(1,1)/sqrt2 starting at u = 3/sqrt2 (face through (1,2)), TR corner square.
    v0: offsets of the 3 tilted centres perpendicular to the diagonal (v=(y-x)/sqrt2)."""
    sq = [(0.5, 0.5, 0.0), (0.5, 1.5, 0.0), (L - 0.5, L - 0.5, 0.0)]
    u0 = 3 / math.sqrt(2)
    for k in range(3):
        u = u0 + 0.5 + k; v = v0[k]
        x = (u - v) / math.sqrt(2); y = (u + v) / math.sqrt(2)
        sq.append((x, y, math.pi / 4))
    return L, sq


def tilt_deg(th):
    t = np.degrees(th % (math.pi / 2))
    return np.minimum(t, 90 - t)


def stats(name, L, X, Y, T, W, depth=True):
    out = {'name': name, 'L': L}
    M = W.sum(); out['mass_raw'] = M
    if depth:
        mx, _ = vertex_separation(X, Y, T, W, L, fund=False)
        out['maxdepth'] = float(mx)
    else:
        mx = 1.0; out['maxdepth'] = None
    s = 1.0 / max(1.0, mx)
    Wn = W * s
    out['mass_valid'] = float(Wn.sum())
    tau = tilt_deg(T)
    bands = [('axis<=2', 0, 2.0001), ('2-15', 2.0001, 15), ('15-34', 15, 34), ('34-43', 34, 43), ('43-45', 43, 45.01)]
    out['bands'] = {b: float(Wn[(tau >= lo) & (tau < hi)].sum()) for b, lo, hi in bands}
    hi = tau >= 34
    # distance of centre from nearest main diagonal
    dd = np.minimum(np.abs(X - Y), np.abs(X + Y)) / math.sqrt(2)
    for r in (0.3, 0.6):
        out[f'hi_near_diag_{r}'] = float(Wn[hi & (dd < r)].sum())
        out[f'hi_frac_near_diag_{r}'] = float(Wn[hi & (dd < r)].sum() / max(1e-12, Wn[hi].sum()))
    # uniform baseline for 45-deg squares: centre uniform in [-(L/2-a), L/2-a]^2, a = 1/sqrt2
    a = L / 2 - 1 / math.sqrt(2)
    rng = np.random.default_rng(1)
    P = rng.uniform(-a, a, (400000, 2))
    dP = np.minimum(np.abs(P[:, 0] - P[:, 1]), np.abs(P[:, 0] + P[:, 1])) / math.sqrt(2)
    for r in (0.3, 0.6):
        out[f'baseline_frac_near_diag_{r}'] = float((dP < r).mean())
    # corner-flush axis squares and 2-stack partners
    ax = tau <= 2.0001
    c0 = L / 2 - 0.5
    ax_abs = np.abs(X); ay_abs = np.abs(Y)
    corner = ax & (np.abs(ax_abs - c0) < 0.03) & (np.abs(ay_abs - c0) < 0.03)
    out['corner_axis_mass'] = float(Wn[corner].sum())
    stackp = ax & (((np.abs(ax_abs - c0) < 0.03) & (np.abs(ay_abs - (c0 - 1)) < 0.06)) |
                   ((np.abs(ay_abs - c0) < 0.03) & (np.abs(ax_abs - (c0 - 1)) < 0.06)))
    out['stack_partner_mass'] = float(Wn[stackp].sum())
    wall = ax & (np.maximum(ax_abs, ay_abs) > c0 - 0.03)
    out['wall_flush_axis_mass'] = float(Wn[wall].sum())
    # radial profile of tilted mass along the diagonal band: projection |u| on nearest diagonal
    band = hi & (dd < 0.6)
    u = np.where(np.abs(X - Y) < np.abs(X + Y), np.abs(X + Y), np.abs(X - Y)) / math.sqrt(2)
    edges = np.arange(0, 3.6, 0.25)
    h, _ = np.histogram(u[band], bins=edges, weights=Wn[band])
    out['hi_diag_u_hist'] = {f'{edges[i]:.2f}-{edges[i+1]:.2f}': round(float(h[i]), 4) for i in range(len(h))}
    # diagonal coverage profile (main diagonal y=x, arc parameter s in [0, L*sqrt2])
    ns = 1300
    sgrid = (np.arange(ns) + 0.5) / ns * L * math.sqrt(2)
    px = -L / 2 + sgrid / math.sqrt(2) + 1.3e-7; py = -L / 2 + sgrid / math.sqrt(2) - 0.7e-7
    cov_ax = np.zeros(ns); cov_hi = np.zeros(ns); cov_all = np.zeros(ns)
    c = np.cos(T); sn = np.sin(T)
    for i0 in range(0, len(X), 4000):
        sl = slice(i0, i0 + 4000)
        dx = px[:, None] - X[None, sl]; dy = py[:, None] - Y[None, sl]
        uu = dx * c[None, sl] + dy * sn[None, sl]; vv = -dx * sn[None, sl] + dy * c[None, sl]
        ins = (np.abs(uu) < 0.5) & (np.abs(vv) < 0.5)
        w = Wn[sl]
        cov_all += ins @ w
        cov_ax += ins @ (w * ax[sl])
        cov_hi += ins @ (w * hi[sl])
    ds = L * math.sqrt(2) / ns
    out['diag_len'] = L * math.sqrt(2)
    out['diag_integral_all'] = float(cov_all.sum() * ds)
    out['diag_integral_axis'] = float(cov_ax.sum() * ds)
    out['diag_integral_hi'] = float(cov_hi.sum() * ds)
    out['diag_max_cov'] = float(cov_all.max())
    # thirds: ends vs middle
    thirds = np.array_split(np.arange(ns), 3)
    out['diag_mid_third_hi_share'] = float(cov_hi[thirds[1]].sum() / max(1e-12, cov_all[thirds[1]].sum()))
    out['diag_end_thirds_axis_share'] = float((cov_ax[thirds[0]].sum() + cov_ax[thirds[2]].sum()) /
                                              max(1e-12, cov_all[thirds[0]].sum() + cov_all[thirds[2]].sum()))
    out['_cov'] = (sgrid.tolist(), cov_all.tolist(), cov_ax.tolist(), cov_hi.tolist())
    return out


def template_overlap(L, X, Y, T, W, tmpl, dc=0.12, dt=2.5):
    """mass of (X,Y,T,W) within centre distance dc and tilt-signed-angle distance dt (deg)
    of some D4 image of template poses (centred coords); tmpl list of (x,y,th)."""
    tx, ty, tt, _ = d4_expand([p[0] for p in tmpl], [p[1] for p in tmpl], [p[2] for p in tmpl],
                             np.ones(len(tmpl)), per_orbit_total=True)
    hit = np.zeros(len(X), bool)
    for x, y, t in zip(tx, ty, tt):
        dth = np.degrees(np.abs(((T - t) + math.pi / 4) % (math.pi / 2) - math.pi / 4))
        hit |= (np.hypot(X - x, Y - y) < dc) & (dth < dt)
    return float(W[hit].sum())


if __name__ == '__main__':
    res = []
    items = []
    items.append(('W1192 (149/32, pure point, exact-depth witness)',) + load_w1192())
    SKIP_RASTER = '--noraster' in sys.argv
    for f in ([] if SKIP_RASTER else sorted(glob.glob(f'{WORK}/arch-relaxation/code/sol_17_*.json'))):
        items.append((f'arch-relax {os.path.basename(f)} (raster rows)',) + load_sol(f))
    items.append(('arch-relax polished_17_4.645 (exact rows, fixed support)',) +
                 load_sol(f'{WORK}/arch-relaxation/code/polished_17_4.645_00.json'))
    for f in ['witnu_0-9.pkl', 'witnu_0-1-2-3-4-5.pkl', 'witlam_0-10_8-7.pkl', 'witlam_0-12_9-5.pkl',
              'witlam_0-11_8-6.pkl', 'witlam_9-17.pkl']:
        items.append((f'probe-profile {f} (at U, band LP)',) + load_pkl(f'{WORK}/probe-profile-charging/{f}'))
    items.append(('E1 D4-average (integral ref)',) + load_integral(os.path.join(HERE, '../data/E1.npy')))
    items.append(('Burns D4-average (integral ref)',) + load_integral(os.path.join(HERE, '../data/burns.npy')))
    Lc, sq = chain45()
    cx = [p[0] - Lc / 2 for p in sq]; cy = [p[1] - Lc / 2 for p in sq]; th = [p[2] for p in sq]
    items.append(('45-deg chain (6 sq) D4-average',) + (Lc,) + d4_expand(cx, cy, th, np.ones(6)))
    # templates (centred coords)
    e1 = np.load(os.path.join(HERE, '../data/E1.npy'))
    tE1 = [(p[0] - U / 2, p[1] - U / 2, p[2] % (math.pi / 2)) for p in e1]
    tE1_tilted = [p for p in tE1 if tilt_deg(np.array([p[2]]))[0] > 30]
    tE1_sq7 = [tE1[7]]
    for (name, L, X, Y, T, W) in items:
        keep = W > 1e-7
        X, Y, T, W = X[keep], Y[keep], T[keep], W[keep]
        st = stats(name, L, X, Y, T, W, depth=('raster' in name))
        s = 1.0 / max(1.0, st['maxdepth'] or 1.0)
        # templates scaled to this L: chain45 at this L (tilted positions measured from BL corner)
        Lc2, sq2 = chain45(L)
        tch = [(p[0] - L / 2, p[1] - L / 2, p[2]) for p in sq2]
        sc = L / U
        tE1s = [(p[0] * sc, p[1] * sc, p[2]) for p in tE1_tilted]
        st['ovl_chain45_tilted'] = template_overlap(L, X, Y, T, W * s, [p for p in tch if p[2] > 0.1])
        st['ovl_chain45_axis'] = template_overlap(L, X, Y, T, W * s, [p for p in tch if p[2] <= 0.1])
        st['ovl_E1_tilted_block'] = template_overlap(L, X, Y, T, W * s, [p for p in tE1s if abs(p[2] - tE1[0][2]) < 1e-6])
        st['ovl_E1_sq7'] = template_overlap(L, X, Y, T, W * s, [(tE1[7][0] * sc, tE1[7][1] * sc, tE1[7][2])])
        res.append(st)
        print(f"\n== {name}  L={L:.6f}  nsq={len(X)}", flush=True)
        for k, v in st.items():
            if k in ('name', 'L', '_cov'):
                continue
            if isinstance(v, float):
                print(f"   {k}: {v:.4f}")
            else:
                print(f"   {k}: {v}")
    outdir = os.path.join(HERE, '../data')
    json.dump(res, open(os.path.join(outdir, 'analysis_stats%s.json' % ('_noraster' if SKIP_RASTER else '')), 'w'), indent=1)
    print('wrote', os.path.join(outdir, 'analysis_stats.json'))
