"""Converse test (FLOAT): fix an integral 45-deg diagonal chain (6 squares: BL 2-stack, three 45-deg
squares along u=(1,1)/sqrt2, TR corner square) in [0,L]^2 and compute the fractional (point-depth<=1)
packing capacity of the complement with EXACT vertex-probe depth rows (no symmetry, group TRIV).
Output: best valid residual mass r (a FLOAT lower bound on the residual nu*); chain+fractional rest
reaches 17 iff r >= 11.

usage: cond_chain.py L timelimit mode [v0]
  mode = chain45 | none   (none: same LP without fixed squares, TRIV group, for comparison)
"""
import sys, json, time, math, hashlib, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from frac import TRIV
from frac3 import FracLP3
from vsep import vertex_separation

L = float(sys.argv[1]); tl = float(sys.argv[2]); mode = sys.argv[3]
v0 = [float(t) for t in sys.argv[4].split(',')] if len(sys.argv) > 4 else [0.2072, 0.0, 0.0]
WORK = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/arch-relaxation/code'
s2 = math.sqrt(2)


def chain45(L, v=(0.2072, 0.0, 0.0)):
    sq = [(0.5, 0.5, 0.0), (0.5, 1.5, 0.0), (L - 0.5, L - 0.5, 0.0)]
    u0 = 3 / s2
    for k in range(3):
        u = u0 + 0.5 + k; vv = v[k]
        sq.append(((u - vv) / s2, (u + vv) / s2, math.pi / 4))
    return sq


fixed = []
if mode == 'chain45':
    fixed = [(x - L / 2, y - L / 2, t) for (x, y, t) in chain45(L, v0)]
elif mode == 'e1chain':
    # negative control: E1's own chain squares 2,6,3,8,0,14 at L=U (E1 coordinates, container [0,U])
    E = np.load(os.path.join(HERE, '../data/E1.npy'))
    Ue = 4.675530093604550951634
    sc = L / Ue   # homothety if L != U (only L=U is a genuine control)
    fixed = [(E[k, 0] * sc - L / 2, E[k, 1] * sc - L / 2, float(E[k, 2]) % (math.pi / 2)) for k in (2, 6, 3, 8, 0, 14)]
elif mode.startswith('e1type'):
    # E1-type chain at block direction theta (deg, argv[4]); squares keep E1's offsets relative to the
    # 2-stack outer corner (1,2): u-rel (along u=(cos,sin)) and w-rel (w=(-sin,cos)).
    # e1type6: stack 2,6 + chain 3,8,0 + corner 14 ; e1type9: + second block column 13,4,5
    thd = float(sys.argv[4].split(',')[0]); th = math.radians(thd)
    uu = np.array([math.cos(th), math.sin(th)]); ww = np.array([-math.sin(th), math.cos(th)])
    rel = [(0.5, -0.427366), (1.5, -0.555417), (2.5, -0.831844)]
    if mode == 'e1type9':
        rel += [(0.396, -1.427366), (1.42, -1.555417), (2.443161, -1.831844)]
    sq = [(0.5, 0.5, 0.0), (0.5, 1.5, 0.0), (L - 0.5, L - 0.5, 0.0)]
    for (a, b) in rel:
        c = np.array([1.0, 2.0]) + a * uu + b * ww
        sq.append((c[0], c[1], th % (math.pi / 2)))
    fixed = [(x - L / 2, y - L / 2, t) for (x, y, t) in sq]
    v0 = [thd]
elif mode == 'e1all16':
    # control 2: all E1 squares except rattler 9 fixed -> residual must be >= 1 (square 9's cage)
    E = np.load(os.path.join(HERE, '../data/E1.npy'))
    fixed = [(E[k, 0] - L / 2, E[k, 1] - L / 2, float(E[k, 2]) % (math.pi / 2)) for k in range(17) if k != 9]
# sanity: fixed squares pairwise interior-disjoint and inside the container
from frac import overlap as _ov, bbox_half as _bh
for i in range(len(fixed)):
    fi = fixed[i]
    assert abs(fi[0]) <= L / 2 - _bh(fi[2]) + 1e-9 and abs(fi[1]) <= L / 2 - _bh(fi[2]) + 1e-9, ('outside', i, fi)
    for j in range(i):
        fj = fixed[j]
        assert not _ov(np.array(fi[0]), np.array(fi[1]), np.array(fi[2]), np.array(fj[0]), np.array(fj[1]), np.array(fj[2])), ('overlap', i, j)
print('fixed squares OK (pairwise disjoint, inside)', flush=True)
t0 = time.time()
F = FracLP3(L, group=TRIV, delta=0.01, dth_deg=1.0, fixed=fixed)
F.init(grid_pts=30, pose_step=0.2)
# warm start: D4 images of the 4.625 raster-LP support, minus poses overlapping the fixed squares
d = json.load(open(f'{WORK}/sol_17_4.625_00.json'))
from frac import D4, overlap, bbox_half
P = []
for (px, py, pt, w) in d['support']:
    for M in D4:
        c = np.array(M) @ np.array([px, py]) * (L / d['L'])
        det = round(np.linalg.det(np.array(M, float)))
        t = pt if det > 0 else (-pt) % (math.pi / 2)
        P.append((c[0], c[1], t))
P = np.array(P)
ok = F.valid(P)
P = P[ok]
F.add_cols((P[:, 0], P[:, 1], P[:, 2]))
print(f"mode {mode} L {L} fixed {len(fixed)} warm cols {len(P)} init {time.time()-t0:.0f}s", flush=True)
best = 0.0; bestx = None
for it in range(100000):
    obj, x, y = F.solve()
    newr, mx = F.separate_points(x, tol=1e-7)
    val = obj / max(1.0, mx)
    if val > best:
        best = val; bestx = (x.copy(), mx)
    newc = [] if newr else F.price(y, tol=1e-6, nrand=100000)
    if not newr and not newc:
        # robust pricing fallback: 1e6 random valid poses, add the lowest-charge ones
        pm_ = F.point_measure(y)
        NB = int(os.environ.get('B5_FALLBACK_M', '4'))
        Pq = np.concatenate([F.random_poses(1_000_000, np.random.default_rng(1000 + 7 * it + k)) for k in range(NB)])
        chq = F.exact_charge(pm_, y, Pq)
        o = np.argsort(chq)[:300]
        o = o[chq[o] < 1 - 1e-6]
        if len(o):
            newc = [Pq[k] for k in o]
            print(f"   fallback pricing: {len(o)} cols, min charge {chq[o[0]]:.4f}", flush=True)
    if it % 5 == 0:
        print(f"it {it} obj {obj:.5f} maxdepth {mx:.5f} valid {val:.5f} best {best:.5f} newr {len(newr)} "
              f"newc {len(newc)} minch {getattr(F, 'last_min_charge', float('nan'))} t {time.time()-t0:.0f}", flush=True)
    if not newr and not newc:
        print('converged (no new rows/cols)', flush=True); break
    if time.time() - t0 > tl:
        print('time limit', flush=True); break
    if newr: F.add_rows(newr)
    if newc:
        Q = np.array(newc); F.add_cols((Q[:, 0], Q[:, 1], Q[:, 2]))
obj, x, y = F.solve()
cx, cy, th, m = F.support_images(x)
mx, _ = vertex_separation(cx, cy, th, m, L, fund=False)
val = obj / max(1.0, mx)
if val > best:
    best = val; bestx = (x.copy(), mx)
xb, mxb = bestx
cx, cy, th, m = F.support_images(xb)
m = m / max(1.0, mxb)
# re-check depth of the saved (scaled) witness independently
mx2, _ = vertex_separation(cx, cy, th, m, L, fund=False)
# independent sampled dual check (different RNG seed, 2e6 random valid poses + fine theta grid)
pm = F.point_measure(y)
rng = np.random.default_rng(12345)
dmin = 9e9
for rep in range(int(os.environ.get('B5_CHECK_M', '5'))):
    Pq = F.random_poses(1_000_000, rng)
    ch = F.exact_charge(pm, y, Pq); dmin = min(dmin, float(ch.min()))
dual_value = float(sum(yv * r.get('cap', 1.0) for r, yv in zip(F.rows, y)))
print(f"DUALCHECK dual_value {dual_value:.5f} sampled_min_charge {dmin:.5f} => sampled upper estimate residual <= {dual_value/max(dmin,1e-9):.5f}", flush=True)
out = dict(L=L, mode=mode, v0=v0, fixed=fixed, dual_value=dual_value, dual_sampled_min_charge=dmin,
           dual_points=[[float(r['p'][0]), float(r['p'][1]), float(yv)] for r, yv in zip(F.rows, y) if yv > 1e-12 and r['type'] == 'pt'], residual_valid_mass=float(m.sum()), recheck_maxdepth=float(mx2),
           total_with_fixed=float(m.sum()) + len(fixed), last_obj=float(obj),
           support=[[float(a), float(b), float(c), float(w)] for a, b, c, w in zip(cx, cy, th, m) if w > 1e-10],
           note='centred coords [-L/2,L/2]^2; theta rad; FLOAT; depth by vertex probes (vsep.py); fixed squares excluded from columns')
tag = '_'.join(f'{t:.3f}' for t in v0)
fn = os.path.join(HERE, f'../data/cond_{mode}_{L:.5f}_v{tag}{os.environ.get("B5_TAG","")}.json')
s = json.dumps(out)
open(fn, 'w').write(s)
print(f"RESULT mode {mode} L {L} residual_valid_mass {m.sum():.5f} recheck_depth {mx2:.6f} total {m.sum()+len(fixed):.5f} "
      f"sha256 {hashlib.sha256(s.encode()).hexdigest()} time {time.time()-t0:.0f}", flush=True)
