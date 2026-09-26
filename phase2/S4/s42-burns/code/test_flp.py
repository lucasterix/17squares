import sys, math, time
import numpy as np
sys.path.insert(0, '.'); sys.path.insert(0, '../ref')
import geom, flp
import word
D2R = math.pi/180
U = 4.675530093604550951634

def scout_sub(ang_by_sq, keep):
    saved = word.LINKS
    word.LINKS = [l for l in saved if l[0] in keep]
    try:
        act = [l[0] for l in word.LINKS if l[3] == 'pp']
        best = math.inf
        for br in word.branches(act):
            best = min(best, word.word_lp(ang_by_sq, br))
    finally:
        word.LINKS = saved
    return best

def mine(sub, p):
    best = math.inf; stats = []
    for i, br in enumerate(geom.branches(sub)):
        res = flp.lp_at(sub, br, p)
        v = res['value'] if res['value'] is not None else math.inf
        best = min(best, v)
        if res['value'] is not None:
            B = flp.pick_basis(res['A'], res['r'], res)
            stats.append((len(res['nonbasic_rows']), res['ncol_nonbasic'], B is not None))
    return best, stats

rng = np.random.default_rng(1)
t0 = time.time()
for trial in range(8):
    b = (50.0 + rng.uniform(-3, 3))*D2R
    w = 0.1*D2R
    for sub in ('pocket', 'chain'):
        pars = geom.SUB[sub]['params']
        p = {'b': b}
        for nm in pars[1:]:
            p[nm] = rng.uniform(-w, w) if trial > 0 else 0.0
        ang = geom.angles_from_params(sub, p)
        full = {q: (b if q in geom.BLOCK else 0.0) for q in word.SQ}
        full.update(ang)
        keep = geom.SUB[sub]['links']
        vs = scout_sub(full, keep)
        vm, st = mine(sub, p)
        print(trial, sub, 'b=%.4f' % (b/D2R), 'scout %.10f mine %.10f diff %.2e' % (vs, vm, vm - vs),
              'f=%.10f h=%.10f' % (word.f_chain(b), word.h_pocket(b)), set(st))
print('time %.1f' % (time.time() - t0))
