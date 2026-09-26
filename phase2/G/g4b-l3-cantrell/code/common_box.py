"""Common uniform box (FLOAT, heuristic worst point): all deviations at once, d_q = s_q * w (s_q in {-1,0,1}), common
angles free.  s_q from the per-direction rates (runs/windows_*.json): the endpoint with the lower negative rate, or 0 if
both rates are >= 0 (V-shaped gain: the worst point of [-w,w] is 0).  Bisection on w; then random vertices at the final w as a check
(the true common box can only be smaller than the heuristic value: upper estimate)."""
import sys, math, json, time
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell/code')
from windows import *
import numpy as np

rng = np.random.default_rng(11)
which = sys.argv[1:] or ['C-arch', 'L3-H']
res = {}
for nm in which:
    t0 = time.time()
    wfile = DIR + '/runs/windows_C-arch_L3-H.json' if nm in ('C-arch', 'L3-H') else DIR + '/runs/windows_C-full_L3-full.json'
    W = json.load(open(wfile))[nm]
    case = CASES[nm]()
    M0, p0 = case.Gmin({})
    case.best_p = p0
    signs = {}
    for q, rr in W['rows']:
        (rp, wp), (rm, wm) = rr
        # worst point of [-w, w] to first order: the endpoint with the lower (negative) rate, or 0 if both rates >= 0
        signs[q] = 0 if min(rp, rm) >= 0 else (1 if rp < rm else -1)
    def M(w, sg=None):
        sg = sg or signs
        return case.Gmin({q: sg[q] * w for q in sg})[0]
    lo, hi = 0.0, 2.0
    if M(hi) >= U:
        lo = hi
    else:
        for _ in range(10):
            mid = 0.5 * (lo + hi)
            if M(mid) >= U:
                lo = mid
            else:
                hi = mid
    wbox = lo
    # random vertices at wbox and at 0.8*wbox
    chk = []
    for w in (wbox, 0.8 * wbox):
        vals = []
        for _ in range(6):
            sg = {q: int(rng.choice([-1, 0, 1])) for q in signs}
            vals.append(M(w, sg))
        chk.append((w, min(vals)))
    res[nm] = dict(M0=M0, signs=signs, wbox=wbox, M_at_wbox=M(wbox), random_checks=chk, secs=time.time() - t0)
    print('%s: heuristic common box w = %.3f deg (M(w) = %.7f, U+%.2e); signs %s; random vertices: %s  (%.0fs)' % (
        nm, wbox, res[nm]['M_at_wbox'], res[nm]['M_at_wbox'] - U, signs, ['w=%.3f min=%.7f (%+.1e)' % (w, v, v - U) for w, v in chk],
        time.time() - t0), flush=True)
    json.dump(res, open(DIR + '/runs/common_box_%s.json' % '_'.join(which), 'w'), indent=1)
