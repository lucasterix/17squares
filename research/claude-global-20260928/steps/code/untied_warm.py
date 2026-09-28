"""Warm-started untied cutting-plane loop (numerical search phase only).

Rows (placements) of converged runs are stored with class NAMES; a new run with classes of the
same names and identical boxes re-adds them as initial rows (valid constraints of the new LP,
since each stored placement lies in the class it is added to).  The loop is loop_fast_early with
a mild purge (rows are only purged above `purge_min` and after `purge_age` non-binding solves),
which avoids the cycling seen with aggressive purging.
"""
import time, pickle
import numpy as np
from untied_lp import UntiedClassLP

STD = ['interior', 'corner_BL', 'corner_BR', 'corner_TR', 'corner_TL', 'side_B', 'side_R', 'side_T', 'side_L']


def load_library(files, active_only=False, fallback=2500, seed=0):
    """rows (class name, placement, core half-side) from saved runs.  active_only: rows with a
    positive final dual; files without duals contribute a random subset of `fallback` rows."""
    out = []
    rng = np.random.default_rng(seed)
    for fn in files:
        try:
            d = pickle.load(open(fn, 'rb'))
        except Exception:
            continue
        if 'placements' not in d:
            continue
        names = d.get('names', STD)
        mu = d.get('mu')
        P = d['placements']
        if active_only and (mu is None or not len(mu)):
            sel = rng.permutation(len(P))[:fallback]
        elif active_only:
            sel = [i for i in range(len(P)) if i < len(mu) and mu[i] > 1e-9]
        else:
            sel = range(len(P))
        for i in sel:
            ci, p, b = P[i]
            out.append((names[ci], tuple(float(v) for v in p), float(b)))
    return out


def in_box(p, box, eps=1e-12):
    return box[0] - eps <= p[0] <= box[1] + eps and box[2] - eps <= p[1] <= box[3] + eps


ROT = {'interior': 'interior', 'side_B': 'side_R', 'side_R': 'side_T', 'side_T': 'side_L', 'side_L': 'side_B',
       'corner_BL': 'corner_BR', 'corner_BR': 'corner_TR', 'corner_TR': 'corner_TL', 'corner_TL': 'corner_BL'}
REF = {'interior': 'interior', 'side_B': 'side_B', 'side_T': 'side_T', 'side_L': 'side_R', 'side_R': 'side_L',
       'corner_BL': 'corner_BR', 'corner_BR': 'corner_BL', 'corner_TL': 'corner_TR', 'corner_TR': 'corner_TL'}


def d4_rows(lib, L):
    """all 8 D4 images of library rows: rotation (x,y) -> (L-y, x) keeps theta mod 90; the reflection
    x -> L-x maps theta -> -theta.  Class names are mapped with the walls."""
    out = []
    for nm, p, b in lib:
        if nm not in ROT:
            continue
        for refl in (False, True):
            x, y, t = p; n2 = nm
            if refl:
                x, t, n2 = L - x, -t, REF[n2]
            for r in range(4):
                out.append((n2, (x, y, t), b))
                x, y, n2 = L - y, x, ROT[n2]
    return out


def add_library(lp, names, lib):
    idx = {n: i for i, n in enumerate(names)}
    if not hasattr(lp, 'age'):
        lp.age = []
    cnt = 0
    for nm, p, b in lib:
        ci = idx.get(nm)
        if ci is None:
            continue
        if not any(in_box(p, bx) for bx in lp.classes[ci]['boxes']):
            continue
        lp.add_row(ci, p, b); lp.age.append(0); cnt += 1
    return cnt


def loop_warm(lp, need, strides=(16, 4, 1), maxit=3000, verbose=True, K=3, tol=1e-7, cap=600, every=5,
              check_every=15, safety=0.02, purge_age=8, purge_min=16000, early=True):
    it = 0; M = None
    if not hasattr(lp, 'age'):
        lp.age = []
    for s_ in strides:
        clean = 0; off = 0
        while clean < s_ and it < maxit:
            t0 = time.time()
            M = lp.solve_track()
            if early and it % check_every == check_every - 1 and M < need - 0.1:
                mins, gs = lp.full_deficit()
                Mw = float(lp.S.cost @ lp.w)
                tot = sum(cl['n'] * m for cl, m in zip(lp.classes, mins))
                if verbose:
                    print(f'  early-check it {it}: sum n*min = {tot:.4f} vs cost {Mw:.4f}', flush=True)
                if tot > Mw + safety * Mw / max(1.0, sum(cl['n'] for cl in lp.classes)):
                    return M, True
            W = {o: float(lp.w[o]) for o in range(lp.K) if lp.w[o] > 0}
            cands = []
            for ci, cl in enumerate(lp.classes):
                g = 1.0 if ci == 0 else lp.G[ci]
                for box in cl['boxes']:
                    for mirror in cl.get('mirrors', (False, True)):
                        for iv in cl.get('ivs', lp.ivs)[off::s_]:
                            for v, p in lp.sweep(iv, box, mirror, W, g - tol, K):
                                if v < g - tol:
                                    cands.append((v - g, ci, p, iv['b']))
            cands.sort(key=lambda t: t[0])
            for _, ci, p, b in cands[:cap]:
                lp.add_row(ci, p, b)
                lp.age.append(0)
            npg = lp.purge(max_age=purge_age, keep_min=purge_min)
            clean = clean + 1 if not cands else 0
            if verbose and (it % every == 0 or (s_ == 1 and clean == s_)):
                print(f'  it {it} stride {s_} obj={M:.6f} rows={lp.nrows} viol={len(cands)} purged={npg} t={time.time()-t0:.1f}', flush=True)
            off = (off + 1) % s_; it += 1
    return lp.solve_track(), False


def save_rows(lp, names, path, extra=None):
    d = {'w': lp.w, 'G': lp.G, 'gidx': lp.S.gidx, 'placements': lp.placements, 'age': list(getattr(lp, 'age', [])),
         'mu': np.array(getattr(lp, 'mu', [])), 'names': names}
    if extra:
        d.update(extra)
    pickle.dump(d, open(path, 'wb'))
