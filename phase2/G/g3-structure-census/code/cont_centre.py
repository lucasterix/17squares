"""Continuation (FLOAT) of the CENTRE-STEEP depth class from E1 / Burns: for r = r0, r0+h, ..., 0 minimise the
container side subject to 'every square has tilt <= 20 deg or signed distance >= r from the container centre'
(r < 0: the centre may lie inside a steep square only at depth < |r|), starting each step from the previous
solution (small moves: squeeze + short MBH).  Output runs/cont_centre.jsonl
Usage: cont_centre.py SEEDNAME(E1|Burns) R0 STEP [TAU]"""
import sys, json, math, time
import numpy as np
from engine_g3 import Ctx, squeeze, mbh, minimize_E, container_feasible, tilts_deg, FEAS
from core_s6 import normalize
from run_g3 import in_class, signed_dist_centre, finish
WS = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
N = 17
U = 4.675530093604551
name, r0, step = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
tt = float(sys.argv[4]) if len(sys.argv) > 4 else 20.0
target = {'E1': U, 'Burns': 4.6776483}[name]
recs = [json.loads(l) for l in open(WS + '/phase1/C/catalogue.jsonl')]
r = min((x for x in recs if abs(x['L'] - target) < 1e-6), key=lambda x: x['L'])
X, L = normalize(np.array(r['X']), N)
tau = tilts_deg(X)
sd = signed_dist_centre(X, L)
steep = tau > tt
print('%s: L=%.9f, depth of centre in steep squares: %s' % (name, L, np.round(-sd[steep & (sd < 0)], 4)), flush=True)
rng = np.random.default_rng(7)
out = open('../runs/cont_centre.jsonl', 'a')
rs = list(np.arange(r0, 1e-12, step)) + [0.0]
for rv in rs:
    t0 = time.process_time()
    ctx = Ctx(N)
    ctx.cp[:] = 1
    ctx.cptau = math.radians(tt)
    ctx.cpr = float(rv)
    # feasible start at slightly larger L, then squeeze and a short MBH (dL small)
    Lt = L
    ok = False
    for grow in range(40):
        Y = X.copy()
        Y[:2 * N] *= Lt / L
        if minimize_E(Y, ctx, Lt, maxiter=20000) <= FEAS:
            ok = True
            break
        Lt *= 1.0005
    if not ok:
        print('r=%.3f: no feasible start' % rv, flush=True)
        break
    Y, Lt = squeeze(Y, ctx, Lt)
    Y, Lt, acc = mbh(Y, Lt, ctx, rng, 300, 60, dL=2e-6)
    rec = finish(Y, Lt, ctx, 'cpoint', [tt, float(rv)], t0, dict(kind='cont', seed=name, r=float(rv)))
    rec['spec'] = 'cont_centre:%s:%g' % (name, tt)
    out.write(json.dumps(rec) + '\n')
    out.flush()
    print('r=%+.3f  L=%s  (+%s)  acc=%d cpu=%.1fs' % (rv, rec.get('L'), (rec['L'] - U) if rec.get('L') else None, acc,
                                                     time.process_time() - t0), flush=True)
    if rec.get('L') is not None:
        X, L = Y, Lt
