"""Common box of angle deviations (FLOAT): largest w such that min over the box [-w_k, w_k] (all 11 word
squares deviating simultaneously from the common block angle b / from axis-parallel) of min_b G >= U.
G = min over the branch disjunctions of the word LP (cells on).  The min over the box is searched by
(a) the worst-sign vertex of the per-direction rates, (b) random vertices, (c) coordinate descent from the
best vertices; branch minimisation by greedy flips + full enumeration check at the final point.
Usage: common_box.py <mode> where mode in {uniform, scaled}; scaled uses w_k = s * window_k (per-direction)."""
import sys, json, math, time
import numpy as np
from scipy.optimize import minimize_scalar
sys.path.insert(0, '.')
from word import *

t_cpu0 = time.process_time()
rng = np.random.default_rng(20260926)
DIRS = BLOCK + FRAME          # 11 deviation coordinates (block deviations relative to b)


def G_greedy(ang, cells=True):
    active = [l[0] for l in LINKS if l[3] == 'pp' and abs(ang[l[1]] - ang[l[2]]) > 1e-15]
    br = {a: 0 for a in active}
    best = word_lp(ang, br, cells)
    improved = True
    while improved:
        improved = False
        for a in active:
            br2 = dict(br); br2[a] = 1 - br2[a]
            v = word_lp(ang, br2, cells)
            if v < best - 1e-13:
                best, br, improved = v, br2, True
    return best, br


def min_b(dev, full=False, span=1.0):
    fun = (lambda b: G(burns_angles(b, dev))) if full else (lambda b: G_greedy(burns_angles(b, dev))[0])
    bs = BB + np.linspace(-span, span, 9)*D2R
    vals = [fun(b) for b in bs]
    k = int(np.argmin(vals))
    if k in (0, len(bs) - 1):
        return min_b(dev, full, span*3) if span < 10 else (vals[k], bs[k])
    r = minimize_scalar(fun, bounds=(bs[k-1], bs[k+1]), method='bounded', options=dict(xatol=1e-9))
    return (r.fun, r.x) if r.fun < vals[k] else (vals[k], bs[k])


def worst_in_box(w, signs0, nrand=12, ncd=1):
    """w: array of half-widths (rad).  returns (min value, deviation)"""
    cands = [np.array(signs0, float)]
    for _ in range(nrand):
        cands.append(rng.choice([-1.0, 1.0], size=len(DIRS)))
    vals = []
    for sg in cands:
        dev = {q: sg[i]*w[i] for i, q in enumerate(DIRS)}
        vals.append((min_b(dev)[0], sg))
    vals.sort(key=lambda t: t[0])
    best_v, best_s = vals[0]
    # coordinate descent over {-1, -0.5, 0, 0.5, 1} per coordinate from the best two vertices
    for (v0, s0) in vals[:ncd]:
        s = s0.copy(); v = v0
        for sweep in range(1):
            changed = False
            for i in range(len(DIRS)):
                for alt in (-1.0, 0.0, 1.0):
                    if alt == s[i]: continue
                    s2 = s.copy(); s2[i] = alt
                    dev = {q: s2[j]*w[j] for j, q in enumerate(DIRS)}
                    v2 = min_b(dev)[0]
                    if v2 < v - 1e-12:
                        v, s, changed = v2, s2, True
            if not changed: break
        if v < best_v: best_v, best_s = v, s
    return best_v, best_s


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else 'uniform'
    scan = json.load(open('../runs/scan_dirs_cells.json'))
    rates = {}
    signs0 = []
    for q in DIRS:
        rp = scan['dirs']['%d+' % q]['rate_0.0001']; rm = scan['dirs']['%d-' % q]['rate_0.0001']
        rates[q] = (rp, rm)
        signs0.append(1.0 if rp >= rm else -1.0)
    wins = np.array([min(scan['dirs']['%d+' % q]['window_rad'], scan['dirs']['%d-' % q]['window_rad']) for q in DIRS])
    print("per-direction rates:", rates)
    print("worst-sign vertex signs:", dict(zip(DIRS, signs0)))
    first_order = sum(max(r[0], r[1], 0) for r in rates.values())
    print("first-order additive estimate: common uniform w = %.5f deg (sum of rates %.4f /rad)" %
          ((LB - U)/first_order/D2R, first_order))
    out = dict(mode=mode, rates=rates, first_order_sum=first_order, steps=[])
    lo, hi = 0.0, (0.5 if mode == 'uniform' else 1.0)
    if mode == 'uniform':
        scale = lambda x: np.full(len(DIRS), x*D2R)
    else:
        scale = lambda x: x*wins
    # bracket
    for it in range(9):
        mid = 0.5*(lo + hi) if it > 0 else hi
        v, s = worst_in_box(scale(mid), signs0, nrand=12)
        ok = v >= U
        out['steps'].append(dict(x=mid, worst=v, ok=bool(ok), signs=s.tolist()))
        print("x=%.5f (%s)  worst min_b G = %.10f  (%s U)  signs=%s" % (mid, 'deg' if mode == 'uniform' else 'x window',
              v, '>=' if ok else '<', s.tolist()), flush=True)
        if it == 0 and ok:
            lo = hi; break
        if ok: lo = mid
        else: hi = mid
    # final full-enumeration check at the certified-by-search value
    wfin = scale(lo)
    v_last = [st for st in out['steps'] if st['x'] == lo]
    if v_last:
        s = np.array(v_last[-1]['signs'])
        dev = {q: s[i]*wfin[i] for i, q in enumerate(DIRS)}
        vfull, bfull = min_b(dev, full=True)
        out['final_full_enum'] = dict(value=vfull, b_deg=bfull/D2R)
        print("final point full branch enumeration: %.10f (U=%.10f)" % (vfull, U))
    out['result_x'] = lo
    out['cpu_s'] = time.process_time() - t_cpu0
    json.dump(out, open('../runs/common_box_%s.json' % mode, 'w'), indent=1)
    print("common box (%s): x = %.5f ; cpu %.1f s" % (mode, lo, out['cpu_s']))
