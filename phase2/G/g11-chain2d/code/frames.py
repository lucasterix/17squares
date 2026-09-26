"""frame hierarchy on E1's word type: which orientation frames must a certificate use?
For E1-type genuine packings P(th, ph) (E1 spec, frame axis, block angle th, square 7 at ph; LP-optimal positions),
evaluate the best certificate (LP = upper bound of every tree/stress certificate) restricted to relations along:
  F0+Fb      : axis + block frame               (B1 chains, struts, sliders, Burns-type trees)
  F0+F7      : axis + 7's frame
  Fb+F7      : block + 7's frame
  F0+Fb+e1   : axis + block + 7 only along +-e1'  (single sandwich 15|7|10)
  F0+Fb+e2   : axis + block + 7 only along +-e2'
  F0+Fb+F7   : all three frames (= SAT faces)     -> should be tight
output JSON lines."""
import sys, json, math
import numpy as np
from g11core import relations_dirs, lp_bound, ac_bound, wax_of
from typefam import type_spec, lp_type
from data import load_e1, U


def frame_dirs(a):
    return [(math.cos(a + m * math.pi / 2), math.sin(a + m * math.pi / 2)) for m in range(4)]


def clean(d):
    return [(0.0 if abs(x) < 1e-15 else x, 0.0 if abs(y) < 1e-15 else y) for x, y in d]


def classes(th, ph):
    F0 = clean(frame_dirs(0.0)); Fb = frame_dirs(th); F7 = frame_dirs(ph)
    e1 = [F7[0], F7[2]]; e2 = [F7[1], F7[3]]
    return {'F0+Fb': F0 + Fb, 'F0+F7': F0 + F7, 'Fb+F7': Fb + F7, 'F0+Fb+e1': F0 + Fb + e1,
            'F0+Fb+e2': F0 + Fb + e2, 'F0+Fb+F7': F0 + Fb + F7}


def main(dths, dphs, tol=1e-7):
    P0, L0 = load_e1()
    spec = type_spec(P0)
    ang0 = P0[:, 2].copy(); blk = [0, 3, 4, 5, 8, 13]
    th0, ph0 = ang0[3], ang0[7]
    for dth in dths:
        for dph in dphs:
            a = ang0.copy(); th = th0 + math.radians(dth); ph = ph0 + math.radians(dph)
            a[blk] = th; a[7] = ph
            L, P = lp_type(a, spec)
            rec = {'dth': dth, 'dph': dph, 'L_minus_U': L - U}
            for name, dirs in classes(th, ph).items():
                R = relations_dirs(P, dirs, tol)
                v = lp_bound(wax_of(P), R)
                rec[name] = v - U
            print(json.dumps(rec), flush=True)


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'grid':
        dths = [-3, -2, -1, -0.5, -0.2, -0.1, -0.05, -0.02, 0.0]
        dphs = [-10, -6, -4, -2, -1, -0.5, -0.2, 0, 0.2, 0.5, 1, 2, 4, 6, 10]
        main(dths, dphs)


def burns_main(dbs, dps, tol=1e-7):
    from data import load_burns
    P0, L0 = load_burns()
    spec = type_spec(P0)
    ang0 = P0[:, 2].copy(); blk = [1, 4, 10, 11, 14]
    b0, p0 = ang0[1], ang0[2]
    for db in dbs:
        for dp in dps:
            a = ang0.copy(); b = b0 + math.radians(db); p = p0 + math.radians(dp)
            a[blk] = b; a[2] = p
            L, P = lp_type(a, spec)
            rec = {'db': db, 'dp': dp, 'L_minus_U': L - U}
            F0 = clean(frame_dirs(0.0)); Fb = frame_dirs(b); F2 = frame_dirs(p)
            # also the near-axis loose squares 0, 7, 12 have their own (tiny) tilts: include their frames in 'all'
            Fx = []
            for k in (0, 7, 12):
                Fx += frame_dirs(a[k])
            for name, dirs in {'F0+Fb': F0 + Fb, 'F0+F2': F0 + F2, 'Fb+F2': Fb + F2, 'F0+Fb+F2': F0 + Fb + F2,
                               'all': F0 + Fb + F2 + Fx}.items():
                R = relations_dirs(P, dirs, tol)
                rec[name] = lp_bound(wax_of(P), R) - U
            print(json.dumps(rec), flush=True)


if __name__ == '__main__' and sys.argv[1] == 'burns':
    burns_main([-3, -1, -0.5, -0.2, 0, 0.2, 0.5, 1, 3], [-10, -4, -1, 0, 1, 4, 10])
