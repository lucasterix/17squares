"""Batch of mountain-pass estimates (FLOAT upper estimates, fixed-level elastic band).  One process, sequential.
usage: passes_batch.py <K> <tmax_s_per_pair> <pairs: la:lb[:variant],...>"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from passes import to_X, match, run, side, BAS, U

ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le7-transit'
K = int(sys.argv[1]); TMAX = float(sys.argv[2])
pairs = [p.split(':') for p in sys.argv[3].split(',')]
os.makedirs(ME + '/runs/passes', exist_ok=True)
bas = json.load(open(BAS))
logf = open(ME + '/logs/passes_batch.log', 'a')
lg = lambda s: (logf.write(s + '\n'), logf.flush())
for p in pairs:
    la, lb = float(p[0]), float(p[1]); var = int(p[2]) if len(p) > 2 else 0
    out = ME + '/runs/passes/%s_%s_v%d_K%d.json' % (p[0], p[1], var, K)
    if os.path.exists(out):
        continue
    ca = sorted([b for b in bas if abs(b['L'] - la) < 2e-6], key=lambda b: b['L'])
    cb = sorted([b for b in bas if abs(b['L'] - lb) < 2e-6], key=lambda b: b['L'])
    if not ca or not cb:
        lg('missing level %s or %s' % (p[0], p[1])); continue
    A = to_X(ca[0]['sq']); Braw = to_X(cb[min(var, len(cb) - 1)]['sq'])
    cost, B = match(A, Braw)
    lg('PAIR %s -> %s var %d  match cost %.4f  LA-U %.6f LB-U %.6f' % (p[0], p[1], var, cost, side(A) - U, side(B) - U))
    t0 = time.process_time()
    r = run(A, B, K=K, log=lg, tmax=TMAX)
    r.update(A_level=la, B_level=lb, match_cost=cost, variant=var)
    json.dump(r, open(out, 'w'))
    lg('RESULT %s -> %s ok %s pass-U %.6f barrier_above_base %.6f highest image %s cpu %.0f check %.1e' % (
        p[0], p[1], r['ok'], r.get('lam_minus_U', -1), r.get('barrier_above_base', -1), r.get('highest_image'),
        time.process_time() - t0, r.get('maxE_check', -1)))
