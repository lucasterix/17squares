"""test: from Burns-like MBH endpoints (path records with Lsq in [4.67764,4.67770]), does a generic deep end-phase
(energy MBH at L(1-r), r = 1e-3 -> 2.5e-4 halving on failure, then v1 descent) reach E1?"""
import json, glob, time, sys
import numpy as np
from engine import emb_at, squeeze, scale_to, minimize_E, perturb, FEAS
from polish import tilts
n = 17
recs = []
for f in glob.glob('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/runs/camp17_w*_path.jsonl'):
    for line in open(f):
        d = json.loads(line)
        recs.append(d)
# last path record of each seed = chain endpoint (squeezed); keep Burns-level ones
last = {}
for d in recs:
    if d['seed'] not in last or d['Lsq'] < last[d['seed']]['Lsq']:
        last[d['seed']] = d
burns = [d for d in last.values() if 4.67764 < d['Lsq'] < 4.67772]
print('burns-level endpoints available:', len(burns), flush=True)
hits = 0; t0 = time.process_time()
for k, d in enumerate(burns[:int(sys.argv[1])]):
    rng = np.random.default_rng(4242 + k)
    X = np.array(d['X']); L = d['Lsq']
    c0 = time.process_time()
    r = 1e-3
    while r >= 2.4e-4:
        Lt = L * (1 - r)
        Y, f = emb_at(scale_to(X, n, L, Lt), n, Lt, rng, 600, 150)
        if f <= FEAS:
            X, L = squeeze(Y, n, Lt)
        else:
            r *= 0.5
    fails = 0
    for h in range(40000):
        Lt = L - 1e-5
        Y, kind = perturb(scale_to(X, n, L, Lt), n, Lt, rng)
        if minimize_E(Y, n, Lt) <= FEAS:
            X, L = squeeze(Y, n, Lt); fails = 0
        else:
            fails += 1
            if fails >= 800:
                break
    hit = L < 4.675530093604551 + 2e-5
    hits += hit
    tau, _ = tilts(X, n)
    print(k, 'seed', d['seed'], 'start %.6f -> %.7f' % (d['Lsq'], L), 'E1' if hit else '', 'cpu %.1f' % (time.process_time() - c0), sorted([round(x, 1) for x in tau if x > 2]), flush=True)
print('E1 from Burns endpoints:', hits, '/', min(len(burns), int(sys.argv[1])), 'cpu', time.process_time() - t0)
