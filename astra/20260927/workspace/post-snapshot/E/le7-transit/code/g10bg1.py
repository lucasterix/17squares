"""B-g1 with g10's exact local-table chain (copied engine, code/g10src; primary code path of g10, unchanged).
Box around a transit record T: centres = T's centres scaled by U/L_T (g10's scaled-reference convention, avoids the
anchoring artefact), half-width r in centres, angle offsets +-w for ALL 17 squares.  ok = exact chain certificate that
no packing in the box has side L <= U_hi (upper end of U's isolating interval).
Walk per record: w = 1/50 rad (1.146 deg, the B-g1 target); if ok also 1/30 rad (1.91 deg); if not ok also 1/100 rad.
usage: g10bg1.py <census.jsonl | perm:SEED> <start> <stop> <r> <out.jsonl>   (perm:7 = the census sample order)"""
import sys, os, json, time, math
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE + '/g10src')
import numpy as np
import assemble, tighten
assemble.Node.PARVER = 2
ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le7-transit'
U = 4.675530093604551
U_hi = F(6516737830346070288263373431971037812025159, 1393796574908163946345982392040522594123776)
CEN, A, B, R, OUT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), F(sys.argv[4]), sys.argv[5]
CD = ME + '/certs/bg1'
os.makedirs(CD, exist_ok=True)
d = np.load(ME + '/data/transit663.npz')
if CEN.startswith('perm:'):
    _perm = np.random.default_rng(int(CEN[5:])).permutation(len(d['L']))
    rows = [dict(k=int(v)) for v in _perm[A:B]]
else:
    rows = [json.loads(l) for l in open(CEN)][A:B]
done = set()
if os.path.exists(OUT):
    for line in open(OUT):
        e = json.loads(line); done.add((e['k'], e['w']))
n = 17


def run(k, w):
    Xr = d['X'][k]
    x, y, t = Xr[:, 0].copy(), Xr[:, 1].copy(), Xr[:, 2].copy()
    h = 0.5 * (np.abs(np.cos(t)) + np.abs(np.sin(t)))
    x -= (x - h).min(); y -= (y - h).min()
    L0 = max((x + h).max(), (y + h).max())
    s = U / L0
    sq = [(float(x[i] * s), float(y[i] * s), float(t[i])) for i in range(n)]
    cfg = assemble.Config('T%d' % k, sq, L0)
    t0 = time.process_time()
    try:
        res = tighten.chain_certify(cfg, R, w, U_hi, rounds=10, max_nodes=150, log=False)
        ok = bool(res['ok'])
        err = None
    except Exception as ex:
        res, ok, err = {}, False, repr(ex)[:200]
    cpu = time.process_time() - t0
    fn = None
    if ok:
        fn = CD + '/T%d_r%s_w%s.json' % (k, str(R).replace('/', '_'), str(w).replace('/', '_'))
        json.dump(res['cert'], open(fn, 'w'))
    rec = dict(k=k, L0=L0, r=str(R), w=str(w), ok=ok, cpu=cpu, rounds=res.get('rounds'), cert=fn, err=err,
               last_bound=(res.get('hist') or [{}])[-1].get('bound'))
    with open(OUT, 'a') as f:
        f.write(json.dumps(rec) + '\n')
    return ok


for r in rows:
    k = r['k']
    if (k, str(F(1, 50))) in done:
        continue
    if run(k, F(1, 50)):
        run(k, F(1, 30))
    else:
        run(k, F(1, 100))
