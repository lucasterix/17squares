"""Fraktionale Packung eines Schatten-Zustands zusammenfassen (F/schranke, 03.10.2026).  NUMERISCH, nur lesend.
usage: source env.sh; python3 tools/shadow/sh_frac.py --fam FAM --state SH.pkl
Je Klasse: Dualmasse nach Lage (Wandkontakt / Spalt < 1 / frei) und Kippung, und die Schattenmasse Σ μ·Schattengewicht."""
import os, sys, math, pickle, argparse, collections
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools')); sys.path.insert(0, os.path.join(SDIR, 'tools', 'shadow'))
import numpy as np


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--fam', required=True); ap.add_argument('--state', required=True)
    a = ap.parse_args()
    import tbnb, sysbuild
    from shadow_node import ShadowRows, square_poly
    from kopt import OrbitSystem
    tbnb.init_worker(os.path.join(SDIR, 'data', 'tbnb_' + a.fam))
    st = pickle.load(open(a.state, 'rb'))
    pts = list(st['cg_orbits']) + list(st.get('new_points', [])); rules = list(st.get('rules', []))
    S, rob, reg = sysbuild.build_system(tbnb.G['S'], pts, rules)
    L = tbnb.LF
    fields = [f for f in str(st['meta'].get('fields', 'A')).split(',') if f]
    if len(fields) > 1:
        X = S.xy
        dw = np.minimum(np.minimum(X[:, 0], X[:, 1]), np.minimum(L - X[:, 0], L - X[:, 1]))
        extra = []
        for f in fields[1:]:
            for ob in S.orbits:
                if ob['kind'] == 'pt' and min(dw[im[0]] for im in ob['images']) < 1.0:
                    e = dict(ob); e['field'] = f; extra.append(e)
        S = OrbitSystem(S.xy, list(S.orbits) + extra)
    w = np.asarray(st['vertex']['w']); mu = np.asarray(st['vertex']['mu'])
    shr = ShadowRows(S, L, 72, fields=fields)
    classes = st['classes']
    agg = collections.defaultdict(float); aggm = collections.defaultdict(float); tot = 0.0
    for r, (ci, p, b) in enumerate(st['placements']):
        if r >= len(mu) or mu[r] < 1e-7:
            continue
        P = square_poly(*p)
        gap = min(P[:, 0].min(), P[:, 1].min(), L - P[:, 0].max(), L - P[:, 1].max())
        th = math.degrees(p[2]) % 90; th = min(th, 90 - th)
        kind = ('Kontakt' if gap < 0.01 else 'Spalt<1' if gap < 1 else 'frei') + ('/gekippt' if th > 5 else '/achsnah')
        sw = 0.0
        for f, sites in shr.shadow_sites(p).items():
            for s in sites:
                o = shr.orb[f].get(s)
                if o is not None and o < len(w):
                    sw += w[o]
        nm = classes[ci].get('name')
        agg[(nm, kind)] += mu[r]; aggm[(nm, kind)] += mu[r] * sw; tot += mu[r] * sw
    print('Zustand %s: M %.5f need %d Lücke %+.5f; Σ μ·Schatten %.4f' % (os.path.basename(a.state), st['vertex']['M'], classes[0]['n'],
                                                                       st['vertex']['M'] - classes[0]['n'], tot))
    for k in sorted(agg):
        print('  %-9s %-18s μ %.3f   μ·Schatten %.4f' % (k[0], k[1], agg[k], aggm[k]))


if __name__ == '__main__':
    main()
