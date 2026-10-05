"""Exact verification of the 'max tilt > alpha' certificate from run_maxtilt_prog stage pickle.
Parallel over intervals with multiprocessing."""
import sys, json, time, pickle, os
from fractions import Fraction as F
import numpy as np
from multiprocessing import Pool
import exact_class_verify as ev
from interval_lp import make_intervals

CERT = os.path.join(ev.KSRC, '..', 'certificate.json')
T = F(4675530093604551, 10**15)
LNAT = F(4613, 1000)

def job(args):
    k, a, b = args
    t, B, H = ev.native_interval(F(a), F(b), LNAT / T)
    arrays = ev.geometry(*DATA, t, B, H)
    m, cells, win = ev.accumulate(*arrays)
    return k, int(m), int(cells)

def init(data):
    global DATA
    DATA = data

if __name__ == '__main__':
    pk = sys.argv[1]; scale = int(float(sys.argv[2])); nproc = int(sys.argv[3])
    d = pickle.load(open(pk, 'rb'))
    ivs = make_intervals(0, d['tmax'], d['width'])
    c = json.load(open(CERT))
    cc = ev.integer_weights_from_orbits(c, d['w'], scale)
    data = ev.expand_noassert(cc)
    points, pw, triggers, tw, D = data
    M = ev.budget_of(points, pw, triggers, tw)
    print('intervals', len(ivs), 'budget M', M, 'scale', scale, flush=True)
    t0 = time.time()
    res = {}
    with Pool(nproc, initializer=init, initargs=(data,)) as pool:
        for k, m, cells in pool.imap_unordered(job, [(k, iv['a'], iv['b']) for k, iv in enumerate(ivs)]):
            res[k] = (m, cells)
            if len(res) % 20 == 0:
                g = min(v[0] for v in res.values())
                print(f'  done {len(res)}/{len(ivs)} Gamma so far {g} (17*G - M = {17*g - M}) t={time.time()-t0:.0f}s', flush=True)
    G = min(v[0] for v in res.values())
    out = dict(status='PASS' if 17 * G > M else 'FAIL', alpha_deg=d['alpha'], tmax=str(d['tmax']), width=str(d['width']),
               T=str(T), intervals=len(ivs), budget_units=M, minimum_units=G, surplus=17 * G - M, scale=scale,
               seconds=time.time() - t0, per_interval=[[k, res[k][0], res[k][1]] for k in sorted(res)])
    json.dump(out, open(pk.replace('.pkl', '_exact.json'), 'w'), indent=1)
    print('RESULT', out['status'], 'Gamma', G, 'M', M, 'surplus 17G-M', 17 * G - M, 'time', out['seconds'], flush=True)
