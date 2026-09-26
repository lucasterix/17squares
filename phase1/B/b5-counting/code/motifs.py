"""Chain/pocket contact-motif detector for fractional or integral configurations (FLOAT).
Motifs (all D4 images considered; centred coordinates, container [-L/2,L/2]^2):
  STACK  : a tilted square (tilt>=30) whose boundary passes within eps of a 2-stack outer corner
           (+-(L/2-1), +-(L/2-2)) or (+-(L/2-2), +-(L/2-1)) with the corner OUTSIDE its interior.
  INNER  : same for a corner square's inner corner (+-(L/2-1), +-(L/2-1)).
  FACE   : tilted-tilted face-to-face pairs (same angle within 1 deg, centre offset ~1 along a
           common face normal, lateral offset < 1): reported as mass-weighted pair density.
Reported as mass (per image mass summed).  Also: support mass on the 2-stack squares and corner
squares, so that a 'fractional chain flow' can be compared with integral references.
"""
import sys, os, math, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from analyze import load_w1192, load_integral, load_pkl, chain45, d4_expand, tilt_deg, U, WORK


def point_face_dist(px, py, X, Y, T):
    """signed distance-like quantity: max(|u|,|v|) - 0.5 of point in each square frame
    (>=0 outside; equals 0 on the boundary)."""
    dx = px - X; dy = py - Y
    c = np.cos(T); s = np.sin(T)
    u = dx * c + dy * s; v = -dx * s + dy * c
    return np.maximum(np.abs(u), np.abs(v)) - 0.5


def motifs(L, X, Y, T, W, eps=0.02):
    tau = tilt_deg(T)
    hi = tau >= 30
    a = L / 2
    stack_pts = [(sx * (a - 1), sy * (a - 2)) for sx in (1, -1) for sy in (1, -1)] + \
                [(sx * (a - 2), sy * (a - 1)) for sx in (1, -1) for sy in (1, -1)]
    inner_pts = [(sx * (a - 1), sy * (a - 1)) for sx in (1, -1) for sy in (1, -1)]
    st = np.zeros(len(X), bool); inn = np.zeros(len(X), bool)
    for (px, py) in stack_pts:
        dd = point_face_dist(px, py, X, Y, T)
        st |= hi & (dd >= -1e-9) & (dd < eps)
    for (px, py) in inner_pts:
        dd = point_face_dist(px, py, X, Y, T)
        inn |= hi & (dd >= -1e-9) & (dd < eps)
    # face-to-face tilted pairs
    idx = np.nonzero(hi & (W > 1e-6))[0]
    face_mass = 0.0
    for ii, i in enumerate(idx):
        j = idx[ii + 1:]
        if len(j) == 0:
            continue
        dth = np.degrees(np.abs(((T[j] - T[i]) + math.pi / 4) % (math.pi / 2) - math.pi / 4))
        ok = dth < 1.0
        if not ok.any():
            continue
        j = j[ok]
        dx = X[j] - X[i]; dy = Y[j] - Y[i]
        c = math.cos(T[i]); s = math.sin(T[i])
        u = np.abs(dx * c + dy * s); v = np.abs(-dx * s + dy * c)
        f = ((np.abs(u - 1) < eps) & (v < 1 - 1e-9)) | ((np.abs(v - 1) < eps) & (u < 1 - 1e-9))
        face_mass += float((np.minimum(W[i], W[j]) * f).sum())
    ax = tau <= 2
    c0 = a - 0.5
    corner = ax & (np.abs(np.abs(X) - c0) < 0.03) & (np.abs(np.abs(Y) - c0) < 0.03)
    stackp = ax & (((np.abs(np.abs(X) - c0) < 0.03) & (np.abs(np.abs(Y) - (c0 - 1)) < 0.06)) |
                   ((np.abs(np.abs(Y) - c0) < 0.03) & (np.abs(np.abs(X) - (c0 - 1)) < 0.06)))
    return dict(L=L, tilted_mass=float(W[hi].sum()), STACK_touch_mass=float(W[st].sum()),
                INNER_touch_mass=float(W[inn].sum()), FACE_pair_mass=face_mass,
                corner_sq_mass=float(W[corner].sum()), stack_partner_mass=float(W[stackp].sum()),
                tilted_touch_share=float(W[st | inn].sum() / max(1e-12, W[hi].sum())),
                tilt_hist_hi={f'{lo}-{lo+3}': round(float(W[hi & (tau >= lo) & (tau < lo + 3)].sum()), 4)
                              for lo in range(30, 45, 3)})


if __name__ == '__main__':
    items = []
    items.append(('W1192 @149/32',) + load_w1192())
    items.append(('E1 D4avg',) + load_integral(os.path.join(HERE, '../data/E1.npy')))
    items.append(('Burns D4avg',) + load_integral(os.path.join(HERE, '../data/burns.npy')))
    Lc, sq = chain45()
    items.append(('chain45 (6sq) D4avg',) + (Lc,) + d4_expand([p[0] - Lc / 2 for p in sq], [p[1] - Lc / 2 for p in sq],
                                                          [p[2] for p in sq], np.ones(6)))
    for f in ['witnu_0-9.pkl', 'witlam_0-10_8-7.pkl', 'witlam_0-11_8-6.pkl', 'witlam_0-12_9-5.pkl']:
        items.append((f'{f} @U',) + load_pkl(f'{WORK}/probe-profile-charging/{f}'))
    extra = sys.argv[1:]
    for fn in extra:
        d = json.load(open(fn))
        s = np.array(d['support'])
        fx = np.array(d['fixed']) if d.get('fixed') else np.zeros((0, 3))
        X = np.concatenate([s[:, 0], fx[:, 0]]); Y = np.concatenate([s[:, 1], fx[:, 1]])
        T = np.concatenate([s[:, 2], fx[:, 2]]) % (math.pi / 2); W = np.concatenate([s[:, 3], np.ones(len(fx))])
        items.append((os.path.basename(fn),) + (d['L'], X, Y, T, W))
    res = []
    for (name, L, X, Y, T, W) in items:
        keep = W > 1e-7
        m = motifs(L, X[keep], Y[keep], T[keep], W[keep])
        m['name'] = name
        res.append(m)
        print(name, json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in m.items() if k != 'name'}), flush=True)
    json.dump(res, open(os.path.join(HERE, '../data/motifs.json'), 'w'), indent=1)
