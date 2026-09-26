"""FLOAT: common-box worst case of the exact word LP at a base point: random corners of the deviation box
(all 14 deviation params at +-w), branch minimisation by coordinate descent over the 8 parallel pairs."""
import math, sys, random, time, json
import word, flp, e1data
U = e1data.U; T0 = e1data.TH0; P0 = e1data.PHI7
DEV = [k for k in word.PARAMS if k not in ('th', 'p7')]
def val(p, br):
    r = flp.lp_at(br, p); return r['value'] if r['status'] == 'optimal' else math.inf
def worst_branch(p):
    br = {j: 0 for j in word.PP}; v = val(p, br)
    for _ in range(2):
        improved = False
        for j in word.PP:
            b2 = dict(br); b2[j] = 1 - b2[j]; v2 = val(p, b2)
            if v2 < v - 1e-13: br, v, improved = b2, v2, True
        if not improved: break
    return v, br
def probe(dth, dp, w_deg, nsamp, seed=1, devs=DEV):
    rnd = random.Random(seed)
    base = e1data.base_params(); base['th'] = T0 + math.radians(dth); base['p7'] = P0 + math.radians(dp)
    g0 = val(base, {})
    w = math.radians(w_deg); worst = (math.inf, None)
    for s in range(nsamp):
        p = dict(base)
        sg = {k: rnd.choice((-1, 1)) for k in devs}
        for k in devs: p[k] = sg[k]*w
        v, br = worst_branch(p)
        if v < worst[0]: worst = (v, sg)
    return g0 - U, worst[0] - U, worst[1]
if __name__ == '__main__':
    dth, dp = float(sys.argv[1]), float(sys.argv[2])
    t0 = time.process_time()
    for w in [float(x) for x in sys.argv[3].split(',')]:
        m0, mw, sg = probe(dth, dp, w, int(sys.argv[4]))
        print('dth %+.2f dp %+.2f  w %.3f deg: margin0 %.6f  worst sampled corner margin %+.6f  (%s)' % (dth, dp, w, m0, mw,
              ''.join('+' if sg[k] > 0 else '-' for k in DEV)), flush=True)
    print('cpu %.1f' % (time.process_time() - t0))
