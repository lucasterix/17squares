"""scan42.py -- falsification scan of TI near E1 (worker rti).  Exact (K arithmetic), resumable.

Replay (repository root; Python 3.12 stdlib; never -O):
    python teams/team-b/runs/20260923-01/rti/scan42.py BASE        (BASE in E1p, E1, E1pp)
Writes teams/team-b/runs/20260923-01/rti/logs/scan42_BASE.json (one record per signed motion).

For every signed single-parameter motion m = +-e_k of the seven tilted squares (21 parameters:
dx, dy, dth of squares 0, 3, 4, 5, 7, 8, 13), combined with dL = -1, the family
    C(tau) = BASE + tau*(m, dL = -1),  tau = STEP = 1e-5,   fault line at the UNSHIFTED height h = 1
is evaluated exactly:
  * 'deriv': exact one-sided derivatives d/dtau at 0+ of vert, horiz, band, above (dual jets over K);
  * 'value': the exact capacities at tau = STEP (translations: exact affine formula valid on
    (0, STEP] from the lin-mode kernel; rotations: exact evaluation with the exact rational rotation
    of half-angle tangent STEP*dth/2, composed with the exact K rotation);
  * 'adm7': exact admissibility of the seven tilted squares in [0, L]^2 at tau = STEP (pairwise
    interior-disjoint and inside the container; the axis squares are NOT placed);
  * 'ok': all four capacities >= requirement (10, 10, 4, 6) at tau = STEP and adm7.
A record with ok = True would be a single-motion (B2) witness at radius STEP.
"""
import json
import os
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from e1_local import T, bases, moved, suite, REQ, PNAMES  # noqa: E402
from cap_kernel import Jet, verts, admissible, StructureBreak  # noqa: E402
from kfield import K  # noqa: E402

STEP = Fr(1, 10 ** 5)


def finite_config(base, v, tau):
    L0, sq0 = bases()[base]
    out = []
    for i, q in enumerate(sq0):
        cx, cy, c, s = q
        if i in T:
            k = 3 * T.index(i)
            dx, dy, dth = v.get(k, 0), v.get(k + 1, 0), v.get(k + 2, 0)
            cx, cy = cx + tau * dx, cy + tau * dy
            if dth:
                r = tau * dth / 2
                cr, sr = (1 - r * r) / (1 + r * r), 2 * r / (1 + r * r)
                c, s = c * cr - s * sr, s * cr + c * sr
        out.append((cx, cy, c, s))
    return L0 + tau * v.get(21, 0), out, Fr(1) + tau * v.get(22, 0)


def num(x):
    return float(x)


def run(base):
    path = os.path.join(HERE, 'logs', f'scan42_{base}.json')
    recs = json.load(open(path)) if os.path.exists(path) else {}
    base_vals = recs.get('_base')
    if base_vals is None:
        L0, sq0 = bases()[base]
        r = suite(L0, sq0, Fr(1))
        base_vals = {k: num(x) for k, x in r.items()}
        recs['_base'] = base_vals
        print(base, 'base', base_vals, flush=True)
    for k in range(21):
        for sg in (1, -1):
            key = f'{PNAMES[k]}{"+" if sg > 0 else "-"}'
            if key in recs:
                continue
            t0 = time.time()
            v = {k: sg, 21: -1}
            Ld, sqd, hd = moved(base, v, 'dual')
            der = suite(Ld, sqd, hd)
            deriv = {w: num(x.q) for w, x in der.items()}
            val = None
            note = ''
            if k % 3 != 2:
                try:
                    Ll, sql, hl = moved(base, v, 'lin', STEP)
                    res = suite(Ll, sql, hl)
                    val = {w: x.at(STEP) for w, x in res.items()}
                except StructureBreak as e:
                    note = f'lin structure break at tau={float(e.tau_star):.3g}; finite evaluation used'
            if val is None:
                Lf, sqf, hf = finite_config(base, v, STEP)
                val = suite(Lf, sqf, hf)
            Lf, sqf, hf = finite_config(base, v, STEP)
            adm7 = admissible([sqf[i] for i in T], Lf)
            okc = all((val[w] - REQ[w]).sign() >= 0 if isinstance(val[w], K) else val[w] >= REQ[w]
                      for w in val)
            recs[key] = {'deriv': deriv, 'value_minus_req': {w: num(val[w] - REQ[w]) for w in val},
                         'adm7': adm7, 'caps_ok': okc, 'ok': bool(okc and adm7), 'note': note,
                         'sec': round(time.time() - t0, 1)}
            print(base, key, recs[key], flush=True)
            with open(path, 'w', encoding='utf-8', newline='\n') as f:
                json.dump(recs, f, indent=1)
    n_ok = sum(1 for k2, r in recs.items() if not k2.startswith('_') and r['ok'])
    n_capok = sum(1 for k2, r in recs.items() if not k2.startswith('_') and r['caps_ok'])
    print(f'SCAN {base}: {len(recs) - 1} motions; capacities all >= requirement in {n_capok}; '
          f'with 7-cluster admissible: {n_ok}')


if __name__ == '__main__':
    run(sys.argv[1] if len(sys.argv) > 1 else 'E1p')
