"""Kandidat B: globales Zähl-Lemma „höchstens k Quadrate in Region X“ per 2-Klassen-LP (F/schranke).  NUMERISCH.

usage: source env.sh; python3 tools/lemma_lp.py X0 X1 Y0 Y1 K0 K1 N_X [--orbits STATE.pkl] [--width 1/1500]
Profil: N_X Quadrate in der gebundenen Klasse X = (Box [X0,X1]x[Y0,Y1] als Brüche, Kette [K0, K1)) und 17 - N_X Quadrate
beliebig (Box [0, T]^2, volle Kette).  Ist das Profil ausgeschlossen (M < need), gilt global (Float, vor exakter
Prüfung): höchstens N_X - 1 Quadrate haben ein D4-Bild in X.  Orbitsystem: Basis, optional plus die Punkt-Bahnen
eines Zustands (global gültig).  Wie bei TT14 wäre die Aussage danach exakt zu zertifizieren.
"""
import os, sys, json, time, pickle, argparse
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools'))
from fractions import Fraction as F


def main():
    ap = argparse.ArgumentParser()
    for k in ('x0', 'x1', 'y0', 'y1'):
        ap.add_argument(k)
    ap.add_argument('k0', type=int); ap.add_argument('k1', type=int); ap.add_argument('nx', type=int)
    ap.add_argument('--orbits'); ap.add_argument('--width', default='1/1500'); ap.add_argument('--tbudget', type=float, default=5400)
    a = ap.parse_args()
    t0 = time.time(); c0 = time.process_time()
    import tbnb, sysbuild
    from tied_lp import TiedCappedLP
    from capped_lp import run_capped
    tbnb.init_worker(os.path.join(SDIR, 'data', 'tbnb_f10_c0'))
    T = tbnb.T
    clsX = dict(name='X', n=a.nx, box=[a.x0, a.x1, a.y0, a.y1], k0=a.k0, k1=a.k1, signs=[1])
    clsA = dict(name='all', n=17 - a.nx, box=['0', str(T), '0', str(T)], k0=0, k1=2486, signs=[1])
    classes = [clsX, clsA]
    order = sorted(range(2), key=lambda i: -classes[i]['n'])
    fcs = [tbnb.fclass(classes[i], a.width) for i in order]; need = fcs[0]['n']
    if a.orbits:
        st = pickle.load(open(a.orbits, 'rb'))
        S, _, _ = sysbuild.build_system(tbnb.G['S'], list(st['cg_orbits']) + list(st.get('new_points', [])), [])
    else:
        S = tbnb.G['S']
    lp = TiedCappedLP(S, tbnb.LF, fcs, cap=120.0, wmax=2.0)
    import numpy as np
    rng = np.random.default_rng(0); batch = []
    for j, fc in enumerate(fcs):
        box = fc['box']
        for _ in range(400):
            iv = fc['intervals'][rng.integers(len(fc['intervals']))]; r = iv['rf']
            x0, x1, y0, y1 = max(r, box[0]), min(tbnb.LF - r, box[1]), max(r, box[2]), min(tbnb.LF - r, box[3])
            if x0 <= x1 and y0 <= y1:
                batch.append((j, (rng.uniform(x0, x1), rng.uniform(y0, y1), iv['theta']), iv['b']))
    lp.add_rows(batch)
    status, M, info = run_capped(lp, need, maxit=400, eps_split=None, t_budget=a.tbudget, verbose=False, every=5,
                                 cap_rows=2000, stall_it=8, purge_min=12000)
    out = dict(X=clsX, need=need, status=status, M=M, gap=M - need, it=info.get('it'), surplus=info.get('surplus'),
               rows=lp.nrows, wall=round(time.time() - t0, 1), cpu=round(time.process_time() - c0, 1))
    print('RESULT ' + json.dumps(out), flush=True)


if __name__ == '__main__':
    main()
