"""Generic continuation (FLOAT) of a violation class from a low basin: parameter p_k runs through a list of values;
each step starts from the previous solution (feasible start by slow growth, penalty squeeze, short MBH with small
dL), labels chosen by run_g3.build_ctx(trial=0) on the current configuration.  Output runs/cont_class.jsonl
Usage: cont_class.py CLS 'p1,p2,..' K 'v1,v2,..' SEED(E1|Burns) D4"""
import sys, json, math, time
import numpy as np
from engine_g3 import squeeze, mbh, minimize_E, FEAS
from core_s6 import normalize
from run_g3 import build_ctx, finish, d4
WS = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
N = 17
U = 4.675530093604551
cls = sys.argv[1]
P0 = [float(v) for v in sys.argv[2].split(',')]
K = int(sys.argv[3])
vals = [float(v) for v in sys.argv[4].split(',')]
name = sys.argv[5]
g = int(sys.argv[6])
target = {'E1': U, 'Burns': 4.6776483}[name]
recs = [json.loads(l) for l in open(WS + '/phase1/C/catalogue.jsonl')]
r = min((x for x in recs if abs(x['L'] - target) < 1e-6), key=lambda x: x['L'])
X, L = normalize(np.array(r['X']), N)
X = d4(X, L, g)
rng = np.random.default_rng(11)
out = open('../runs/cont_class.jsonl', 'a')
for v in vals:
    t0 = time.process_time()
    P = list(P0)
    P[K] = v
    ctx, meta = build_ctx(cls, P, X, L, rng, 0)
    Lt, ok = L, False
    for grow in range(60):
        Y = X.copy()
        Y[:2 * N] *= Lt / L
        if minimize_E(Y, ctx, Lt, maxiter=20000) <= FEAS:
            ok = True
            break
        Lt *= 1.0005
    if not ok:
        print('%s P=%s: no feasible start' % (cls, P), flush=True)
        break
    Y, Lt = squeeze(Y, ctx, Lt)
    Y, Lt, acc = mbh(Y, Lt, ctx, rng, 400, 80, dL=2e-6)
    meta.update(kind='cont', seed=name, d4=g)
    rec = finish(Y, Lt, ctx, cls, P, t0, meta)
    rec['spec'] = 'cont:%s:%s:%s' % (cls, name, ':'.join('%g' % p for p in P))
    out.write(json.dumps(rec) + '\n')
    out.flush()
    print('%s P=%s  L=%s (+%.5f) acc=%d cpu=%.1fs' % (cls, P, rec.get('L'), (rec['L'] - U) if rec.get('L') else float('nan'),
                                                     acc, time.process_time() - t0), flush=True)
    if rec.get('L') is not None:
        X, L = Y, Lt
