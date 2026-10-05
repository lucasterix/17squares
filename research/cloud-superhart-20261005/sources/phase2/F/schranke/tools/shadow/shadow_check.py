"""Gleitkomma-Prüfung eines Schatten-Blatts (F/schranke, 03.10.2026).  NUMERISCH (Schatten numerisch, Winkel abgetastet;
die exakte Fassung ersetzt nur die beiden Bausteine durch exakte: Sweep -> exact_box.min_units, Schatten -> shadow_cert).

usage: source env.sh; python3 tools/shadow/shadow_check.py --fam FAM --state SH.pkl [--cell0 0.4] [--cellmin 0.0125]
       [--block 8] [--nphi 72] [--jobs 1]

Behauptung: Σ_k n_k Γ'_k > C(w) mit Γ'_k <= min über die Klasse k von a'(p)·w, a' = a + Strahl-Schatten.
Untere Schranke je Zelle Z (Mittelpunkt-Teilbox × Block von Kettenintervallen):
  LB(Z) = min_{p ∈ Z} a(p)·w  (Sweep je Intervall auf der Teilbox, exakt in der Gleitkommarechnung des LP)
        + Σ_{s ∈ CSh(Kern(Z))} w_s  (Kern(Z) = Durchschnitt aller Quadrate der Zelle, innen angenähert durch ein Quadrat
          der Halbseite h = 0.5/(cos δ + sin δ) − (δx + δy) im Mittelwinkel, δ = halbe Blockbreite der Kippung, δx, δy halbe
          Boxmaße; jeder Punkt in CSh(Kern) liegt in CSh(p) für alle p der Zelle, siehe SCHRANKEN.md §3a).
Verfeinerung (Box halbieren), bis LB(Z) >= Ziel (G_k aus dem LP) oder die Mindestgröße erreicht ist.  Γ'_k = min LB.
"""
import os, sys, json, time, math, pickle, argparse
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools')); sys.path.insert(0, os.path.join(SDIR, 'tools', 'shadow'))
import numpy as np


def core_poly(box, th_lo, th_hi):
    x0, x1, y0, y1 = box
    dx, dy = (x1 - x0) / 2, (y1 - y0) / 2
    d = (th_hi - th_lo) / 2; tm = (th_lo + th_hi) / 2
    h = 0.5 / (math.cos(d) + math.sin(d)) - (dx + dy) - 1e-9
    if h <= 0.05:
        return None
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    c, s = math.cos(tm) * h, math.sin(tm) * h
    return np.array([(cx + c - s, cy + s + c), (cx - c - s, cy - s + c), (cx - c + s, cy - s - c), (cx + c + s, cy + s - c)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fam', required=True); ap.add_argument('--state', required=True)
    ap.add_argument('--cell0', type=float, default=0.4); ap.add_argument('--cellmin', type=float, default=0.0125)
    ap.add_argument('--block', type=int, default=8); ap.add_argument('--nphi', type=int, default=72)
    ap.add_argument('--safety', type=float, default=float(os.environ.get('CHECK_SAFETY', '1e-5')))
    a = ap.parse_args()
    t0 = time.time(); c0 = time.process_time()
    import tbnb, sysbuild, shadow_nb
    from interval_class_lp import IntervalClassLP
    from scipy.spatial import cKDTree
    tbnb.init_worker(os.path.join(SDIR, 'data', 'tbnb_' + a.fam))
    st = pickle.load(open(a.state, 'rb'))
    pts = list(st['cg_orbits']) + list(st.get('new_points', [])); rules = list(st.get('rules', []))
    S, rob, reg = sysbuild.build_system(tbnb.G['S'], pts, rules)
    LF = tbnb.LF
    classes = st['classes']; fcs = [tbnb.fclass(c, st['width']) for c in classes]
    w = np.asarray(st['vertex']['w'], float); G = np.asarray(st['vertex']['G'], float)
    W = {o: float(w[o]) for o in range(len(w)) if w[o] > 0}
    C = float(S.cost @ w)

    class SW: pass
    sw = SW(); sw.S = S; sw.L = LF
    # Gewicht je Site (Punkt-Bahnen), Diagonal-Sites ohne Schatten
    X = S.xy
    d = np.stack([X[:, 1], LF - X[:, 1], X[:, 0], LF - X[:, 0]], axis=1); ds = np.sort(d, axis=1)
    tie = (ds[:, 1] - ds[:, 0]) < 1e-9
    sw_site = np.zeros(len(X))
    for o, ob in enumerate(S.orbits):
        if w[o] <= 0:
            continue
        if ob['kind'] == 'pt' or (len(ob['images'][0]) == 1 and not ob.get('masks') and ob.get('k', 1) == 1):
            for im in ob['images']:
                if len(im) == 1:
                    sw_site[im[0]] = max(sw_site[im[0]], w[o])
    act = np.where((sw_site > 0) & ~tie & (ds[:, 0] < 1.0))[0]
    tree = cKDTree(X[act])
    print('SHC Kosten C %.6f, %d Klassen, aktive Wand-Sites %d' % (C, len(classes), len(act)), flush=True)

    def shadow_lb(box, th_lo, th_hi):
        P = core_poly(box, th_lo, th_hi)
        if P is None:
            return 0.0
        lo = P.min(axis=0); hi = P.max(axis=0)
        if min(lo[0], lo[1], LF - hi[0], LF - hi[1]) >= 1.0:
            return 0.0
        cx, cy = P.mean(axis=0)
        J = np.array(tree.query_ball_point((cx, cy), 0.7072 + 1.0), dtype=np.int64)
        if len(J) == 0:
            return 0.0
        idx = act[J]
        m = shadow_nb.cshadow_mask(P, np.ascontiguousarray(X[idx]), LF, a.nphi, 6)
        return float(sw_site[idx[m]].sum())

    res = []
    nsweep = 0; nshadow = 0
    for j, fc in enumerate(fcs):
        target = 1.0 if j == 0 else float(G[j])
        ivs = fc['intervals']; bx = fc['box']
        blocks = [ivs[i:i + a.block] for i in range(0, len(ivs), a.block)]
        gam = math.inf; worst = None; ncell = 0
        for blk in blocks:
            th_lo = 2 * math.atan(float(blk[0]['a'])); th_hi = 2 * math.atan(float(blk[-1]['tb']))
            # Anfangszellen
            x0, x1, y0, y1 = bx
            nx = max(1, int(math.ceil((x1 - x0) / a.cell0))); ny = max(1, int(math.ceil((y1 - y0) / a.cell0)))
            stack = [(x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx, y0 + (y1 - y0) * k / ny, y0 + (y1 - y0) * (k + 1) / ny)
                     for i in range(nx) for k in range(ny)]
            while stack:
                box = stack.pop()
                ma = math.inf
                for iv in blk:
                    for v, p in IntervalClassLP.sweep_iv(sw, iv, box, W, 1e300, 1):
                        ma = min(ma, v)
                nsweep += len(blk)
                if ma == math.inf:
                    continue                                  # leere Zelle (keine zulässige Lage)
                lb = ma
                if lb < target * (1 - 1e-9):
                    lb += shadow_lb(box, th_lo, th_hi); nshadow += 1
                ncell += 1
                if lb >= target * (1 - 1e-9):
                    continue
                if max(box[1] - box[0], box[3] - box[2]) <= a.cellmin:
                    if lb < gam:
                        gam = lb; worst = (box, th_lo, th_hi, ma)
                    continue
                bx0, bx1, by0, by1 = box
                if bx1 - bx0 >= by1 - by0:
                    xm = (bx0 + bx1) / 2; stack += [(bx0, xm, by0, by1), (xm, bx1, by0, by1)]
                else:
                    ym = (by0 + by1) / 2; stack += [(bx0, bx1, by0, ym), (bx0, bx1, ym, by1)]
        gam = min(gam, target)
        res.append(dict(cls=classes[j].get('name'), n=classes[j]['n'], target=target, gamma=gam, cells=ncell,
                        worst=None if worst is None else [list(map(float, worst[0])), math.degrees(worst[1]), math.degrees(worst[2]), worst[3]]))
        print('SHC Klasse %-10s n=%d Ziel %.6f  Γ\' >= %.6f  Zellen %d  (%.0f s)' % (classes[j].get('name'), classes[j]['n'], target, gam, ncell, time.time() - t0), flush=True)
    tot = sum(r['n'] * r['gamma'] for r in res)
    ok = tot > C * (1 + a.safety)
    rec = dict(state=os.path.basename(a.state), C=C, total=tot, surplus=(tot - C) / C, excluded=bool(ok), classes=res,
               sweeps=nsweep, shadow_evals=nshadow, cpu=round(time.process_time() - c0, 1), wall=round(time.time() - t0, 1))
    print('SHC ERGEBNIS ' + json.dumps(rec), flush=True)


if __name__ == '__main__':
    main()
