"""Strahl-Schatten im LP-System aus der Eck-Bibliothek (F/schranke, 03.10.2026).  NUMERISCH bis zur Zertifizierung.

install(S, L, lib_path): wie shadow_sys.install, aber mit der Eck-Bibliothek (tools/shadow/corner_table.py, corner_merge.py):
kanonische Lagen im Fundamentalbereich F = {c_y <= c_x <= L/2} (echter Behälter, Ecken zählen mit), Kippung θ ∈ [0°, 90°).
Für eine globale Lage p gibt es genau ein g ∈ D4 mit g(c) ∈ F; s ∈ CSh(p) ⇔ g(s) ∈ CSh(g p).  Sweep-Boxen je Site s und
Winkel th: für jedes g die Boxen der kanonischen Site g(s) bei der kanonischen Kippung θ_g = ±th (mod 90°), zurück mit g⁻¹,
im Sweep-Rahmen von th als achsenparalleles Innenrechteck.  Weil die kanonischen Boxen in F liegen, überlappen die Bilder
verschiedener g nicht (keine Doppelzählung).
"""
import math, pickle
import numpy as np

# D4 auf [0, L]²: (Abbildung, Umkehrung, Spiegelung?)
def _maps(L):
    return [
        (lambda x, y: (x, y), lambda x, y: (x, y), False),
        (lambda x, y: (L - x, y), lambda x, y: (L - x, y), True),
        (lambda x, y: (x, L - y), lambda x, y: (x, L - y), True),
        (lambda x, y: (L - x, L - y), lambda x, y: (L - x, L - y), False),
        (lambda x, y: (y, x), lambda x, y: (y, x), True),
        (lambda x, y: (L - y, x), lambda x, y: (y, L - x), False),
        (lambda x, y: (y, L - x), lambda x, y: (L - y, x), False),
        (lambda x, y: (L - y, L - x), lambda x, y: (L - y, L - x), True),
    ]


def install(S, L, lib_path, hmax=1.0):
    if getattr(S, '_shadow', None) is not None:
        return S
    d = pickle.load(open(lib_path, 'rb'))
    lib = d['lib']; th_grid = np.asarray(d['thetas']); dth = float(d['dth']); nth = len(th_grid)
    X = S.xy; n = len(X)
    # Bild-Index je g: Koordinaten runden und zuordnen
    key = {(round(float(x), 9), round(float(y), 9)): i for i, (x, y) in enumerate(X)}
    # Bibliotheks-Sites (Indizes des Systems, mit dem die Bibliothek gerechnet wurde) über Koordinaten auf dieses System
    # abbilden; fehlende Sites entfallen (vorsichtig)
    lxy = d['xy']
    remap = np.array([key.get((round(float(x), 9), round(float(y), 9)), -1) for x, y in lxy], np.int64)
    lib = {(it, int(remap[sj])): B for (it, sj), B in lib.items() if remap[sj] >= 0}
    maps = _maps(L)
    img = np.full((8, n), -1, np.int64)
    for gi, (f, finv, refl) in enumerate(maps):
        gx, gy = f(X[:, 0], X[:, 1])
        for i in range(n):
            img[gi, i] = key.get((round(float(gx[i]), 9), round(float(gy[i]), 9)), -1)
    pt_orb = np.full(n, -1, np.int64)
    for o, ob in enumerate(S.orbits):
        if ob['kind'] == 'pt':
            for im in ob['images']:
                if len(im) == 1:
                    pt_orb[im[0]] = o
    # je θ-Index: alle Boxen, CSR nach kanonischer Site
    per_t = []
    for it in range(nth):
        sites = sorted(sj for (i2, sj) in lib if i2 == it)
        if not sites:
            per_t.append(None); continue
        B = [lib[(it, sj)] for sj in sites]
        cnt = np.array([len(b) for b in B], np.int64)
        ptr = np.zeros(n + 1, np.int64)
        np.add.at(ptr, np.array(sites) + 1, cnt)
        ptr = np.cumsum(ptr)
        per_t.append((np.concatenate(B).astype(float), ptr))
    d4 = np.minimum(np.minimum(X[:, 0], X[:, 1]), np.minimum(L - X[:, 0], L - X[:, 1]))
    wall_sites = np.where((d4 < hmax) & (pt_orb >= 0))[0]
    S._shadow = dict(per_t=per_t, img=img, pt_orb=pt_orb, sites=wall_sites, cache={}, th=th_grid, dth=dth)

    def boxes_for(th, sites=None):
        ck = (round(float(th), 12), None if sites is None else id(sites))
        c = S._shadow['cache'].get(ck)
        if c is not None:
            return c
        sel = wall_sites if sites is None else sites
        thd = math.degrees(th); ct, st_ = math.cos(th), math.sin(th)
        U0 = []; U1 = []; V0 = []; V1 = []; SI = []
        for gi, (f, finv, refl) in enumerate(maps):
            tg = (-thd if refl else thd) % 90.0
            it = int(round(tg / dth)) % nth
            pt = per_t[it]
            if pt is None:
                continue
            Bt, ptr = pt
            can = img[gi, sel]
            ok = can >= 0
            ss = sel[ok]; can = can[ok]
            cnt = ptr[can + 1] - ptr[can]
            m = cnt > 0
            if not m.any():
                continue
            ss = ss[m]; can = can[m]; cnt = cnt[m]
            rows = np.concatenate([np.arange(ptr[c], ptr[c + 1]) for c in can])
            sid = np.repeat(ss, cnt)
            Bb = Bt[rows]
            ti = math.radians(th_grid[it]); ci, si = math.cos(ti), math.sin(ti)
            cu = np.stack([Bb[:, 0], Bb[:, 1], Bb[:, 1], Bb[:, 0]], 1); cv = np.stack([Bb[:, 2], Bb[:, 2], Bb[:, 3], Bb[:, 3]], 1)
            kx = cu * ci - cv * si; ky = cu * si + cv * ci           # kanonische Mittelpunkte
            gx, gy = finv(kx, ky)                                    # global
            gu = ct * gx + st_ * gy; gv = -st_ * gx + ct * gy
            su = np.sort(gu, axis=1); sv = np.sort(gv, axis=1)
            u0 = su[:, 1]; u1 = su[:, 2]; v0 = sv[:, 1]; v1 = sv[:, 2]
            good = (u0 < u1) & (v0 < v1)
            U0.append(u0[good]); U1.append(u1[good]); V0.append(v0[good]); V1.append(v1[good]); SI.append(sid[good])
        if U0:
            res = (np.concatenate(U0), np.concatenate(U1), np.concatenate(V0), np.concatenate(V1), np.concatenate(SI))
        else:
            res = (np.zeros(0), np.zeros(0), np.zeros(0), np.zeros(0), np.zeros(0, np.int64))
        if len(S._shadow['cache']) > 32:
            S._shadow['cache'].clear()
        S._shadow['cache'][ck] = res
        return res

    S._shadow['boxes_for'] = boxes_for
    base_boxes = S.fs.boxes

    def boxes(th, b, weights):
        u0, u1, v0, v1, w = base_boxes(th, b, weights)
        ws_site = np.array([weights.get(int(pt_orb[s]), 0.0) for s in wall_sites])
        act = wall_sites[ws_site != 0]
        if len(act) == 0:
            return u0, u1, v0, v1, w
        su0, su1, sv0, sv1, si = boxes_for(th, act)
        if len(si) == 0:
            return u0, u1, v0, v1, w
        ws = np.array([weights.get(int(pt_orb[s]), 0.0) for s in si], float)
        return (np.concatenate([u0, su0]), np.concatenate([u1, su1]), np.concatenate([v0, sv0]), np.concatenate([v1, sv1]),
                np.concatenate([w, ws]))

    S.fs.boxes = boxes
    base_rs = S.row_sparse

    def row_sparse(p, b):
        nz, v = base_rs(p, b)
        cx, cy, th = p
        su0, su1, sv0, sv1, si = boxes_for(th)
        if len(si) == 0:
            return nz, v
        ct, st_ = math.cos(th), math.sin(th)
        u = ct * cx + st_ * cy; vv = -st_ * cx + ct * cy
        hit = (su0 <= u) & (u <= su1) & (sv0 <= vv) & (vv <= sv1)
        if not hit.any():
            return nz, v
        hs = np.unique(si[hit])
        d_ = dict(zip(nz.tolist(), v.tolist()))
        for o in pt_orb[hs].tolist():
            d_[o] = d_.get(o, 0) + 1
        k = np.array(sorted(d_), dtype=np.int64)
        return k, np.array([float(d_[i]) for i in k])

    S.row_sparse = row_sparse
    return S
