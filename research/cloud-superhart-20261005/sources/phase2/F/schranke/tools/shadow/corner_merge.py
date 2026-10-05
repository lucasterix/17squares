"""Eck-Bibliothek zusammenführen und auf den Fundamentalbereich beschneiden (F/schranke, 03.10.2026).

Fundamentalbereich der D4-Wirkung auf die Mittelpunkte: F = {c : c_y <= c_x <= L/2}.  Jede Box (im gedrehten Rahmen θ_i,
kanonische Koordinaten) bleibt nur, soweit sie ganz in F liegt: Boxen, die die Diagonale c_y = c_x oder die Mitte
c_x = L/2 schneiden, werden bis Tiefe 4 geviertelt; Teilboxen ganz in F bleiben (Rand mit Abstand eps).  Damit überlappen
die D4-Bilder der Boxen einer Site nicht (keine Doppelzählung im Sweep).  Optional: je (θ, Site) nur die größten Boxen bis
zum Flächenanteil --keep_area.
usage: python3 tools/shadow/corner_merge.py OUT.pkl IN0.pkl IN1.pkl ... [--keep_area 0.95]
"""
import sys, math, pickle, argparse
import numpy as np


def inside_F(corners_xy, L, eps):
    x = corners_xy[:, 0]; y = corners_xy[:, 1]
    return bool(np.all(y <= x - eps) and np.all(x <= L / 2 - eps))


def _corners(b, ct, st_):
    u0, u1, v0, v1 = b
    cu = np.array([u0, u1, u1, u0]); cv = np.array([v0, v0, v1, v1])
    return np.stack([cu * ct - cv * st_, cu * st_ + cv * ct], 1)


def _shrink_to(b, ct, st_, a, c, eps):
    """größtes Teil-Rechteck von b (achsparallel im θ-Rahmen), das ganz in {a·(x,y) <= c − eps} liegt: Verschieben
    jeweils einer Seite (u0, u1, v0 oder v1); Rückgabe None, wenn keines bleibt"""
    u0, u1, v0, v1 = b
    # in (u, v): a·(x,y) = a·(u e_u + v e_v) = u (a·e_u) + v (a·e_v)
    au = a[0] * ct + a[1] * st_; av = -a[0] * st_ + a[1] * ct
    best = None
    def ok(bb):
        C = _corners(bb, ct, st_)
        return np.all(C @ a <= c - eps + 1e-15)
    if ok(b):
        return b
    cands = []
    # u-Seite verschieben (max über v der Ecken): au*u + max(av*v0, av*v1) <= c − eps
    mv = max(av * v0, av * v1)
    if au > 1e-15:
        cands.append((u0, min(u1, (c - eps - mv) / au), v0, v1))
    elif au < -1e-15:
        cands.append((max(u0, (c - eps - mv) / au), u1, v0, v1))
    mu = max(au * u0, au * u1)
    if av > 1e-15:
        cands.append((u0, u1, v0, min(v1, (c - eps - mu) / av)))
    elif av < -1e-15:
        cands.append((u0, u1, max(v0, (c - eps - mu) / av), v1))
    for bb in cands:
        if bb[0] < bb[1] and bb[2] < bb[3] and ok(bb):
            ar = (bb[1] - bb[0]) * (bb[3] - bb[2])
            if best is None or ar > best[0]:
                best = (ar, bb)
    return None if best is None else best[1]


def clip_box(b, ct, st_, L, eps, depth=0):
    """b auf F = {y <= x, x <= L/2} beschneiden: je Grenze das größte achsparallele Teilrechteck"""
    b2 = _shrink_to(b, ct, st_, np.array([-1.0, 1.0]), 0.0, eps)        # y − x <= −eps
    if b2 is None:
        return []
    b3 = _shrink_to(b2, ct, st_, np.array([1.0, 0.0]), L / 2, eps)      # x <= L/2 − eps
    if b3 is None:
        return []
    return [b3]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('ins', nargs='+')
    ap.add_argument('--keep_area', type=float, default=1.0); ap.add_argument('--eps', type=float, default=1e-6)
    ap.add_argument('--fam'); ap.add_argument('--state', help='Zustand, mit dem corner_table lief (Site-Koordinaten)')
    a = ap.parse_args()
    lib = {}; meta = None
    for p in a.ins:
        d = pickle.load(open(p, 'rb'))
        if meta is None:
            meta = {k: v for k, v in d.items() if k != 'lib'}
        lib.update(d['lib'])
    L = meta['L']; th = meta['thetas']
    out = {}; nin = nout = 0; ain = aout = 0.0
    for (it, sj), B in lib.items():
        t = math.radians(th[it]); ct, st_ = math.cos(t), math.sin(t)
        res = []
        for b in B:
            nin += 1; ain += (b[1] - b[0]) * (b[3] - b[2])
            res += clip_box(tuple(float(x) for x in b), ct, st_, L, a.eps)
        if not res:
            continue
        R = np.asarray(res, np.float32)
        ar = (R[:, 1] - R[:, 0]) * (R[:, 3] - R[:, 2])
        o = np.argsort(-ar); cum = np.cumsum(ar[o]) / ar.sum()
        k = int(np.searchsorted(cum, a.keep_area) + 1)
        R = R[o[:k]]
        out[(it, sj)] = R; nout += len(R); aout += float(((R[:, 1] - R[:, 0]) * (R[:, 3] - R[:, 2])).sum())
    meta['lib'] = out; meta['clipped_F'] = True; meta['keep_area'] = a.keep_area
    if a.state:
        import os
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from corner_table import site_set
        xy, L2 = site_set(a.fam or meta['fam'], a.state)
        assert len(xy) == meta['nsites'] and abs(L2 - L) < 1e-12
        meta['xy'] = xy
    pickle.dump(meta, open(a.out, 'wb'))
    print('Boxen ein %d (Fläche %.1f), aus %d (Fläche %.1f), Einträge %d' % (nin, ain, nout, aout, len(out)))


if __name__ == '__main__':
    main()
