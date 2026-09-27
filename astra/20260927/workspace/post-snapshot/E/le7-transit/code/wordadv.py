"""FLOAT: can ONE word (a fixed set of separations along fixed face normals, all 17 angles free in the box, centres free,
all walls) certify the +-w angle box around a transit record?  Exact LP at fixed angles + adversarial angle search
(lpbox.adv_min); the value found is an UPPER estimate of the word's box minimum, so 'fail' (value <= U) is reliable,
'pass' is FLOAT evidence.  Words:
  rec_s : positive-dual separations of the full-type LP at the record (the record's own L-determining network)
  rec_c : separations active (gap <= 1e-7) at the record's LP optimum
  bas_s : positive-dual separations at the record's polished basin minimum (census Xpol; same labels) -- the basin word
  bas_c : contacts of the basin minimum
  type  : the record's full single-normal type (all 136 pairs)
usage: wordadv.py <census.jsonl> <nrec> <w_rad> <out.jsonl>"""
import sys, os, json, math, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lpbox import Word, adv_min, full_type, U, n
from nlp import normalize, lp_fixed, contacts

ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le7-transit'
CEN, NR, W, OUT = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
d = np.load(ME + '/data/transit663.npz')
R = [json.loads(l) for l in open(CEN)][:NR]
done = set()
if os.path.exists(OUT):
    for line in open(OUT):
        done.add(json.loads(line)['k'])


def gap_along(X, a):
    q, o, k = a
    x, y, t = X[:n], X[n:2 * n], X[2 * n:]
    ang = t[q] + k * np.pi / 2
    D = t[o] - t[q]
    return math.cos(ang) * (x[o] - x[q]) + math.sin(ang) * (y[o] - y[q]) - 0.5 - 0.5 * (abs(math.cos(D)) + abs(math.sin(D)))


for r in R:
    k = r['k']
    if k in done:
        continue
    t0 = time.process_time()
    Xr = d['X'][k]
    X0, L0 = normalize(np.concatenate([Xr[:, 0], Xr[:, 1], Xr[:, 2]]))
    th = X0[2 * n:]
    Tf = [a[:3] for a in full_type(X0)]
    Wt = Word(Tf)
    v0, z0 = Wt.value(th, want_x=True)
    Xs = np.concatenate([z0[:n], z0[n:2 * n], th])
    _, ys, _ = lp_fixed(Xs, Tf)
    rec_s = [a for a, y in zip(Tf, ys) if y > 1e-9]
    rec_c = [a for a in Tf if gap_along(Xs, a) <= 1e-7]
    Xp = np.array(r['Xpol'])
    bc = [a[:3] for a in contacts(Xp)]
    _, yb, _ = lp_fixed(Xp, bc)
    bas_s = [a for a, y in zip(bc, yb) if y > 1e-9]
    row = dict(k=k, L0=L0, v0=v0, Lpol=r['Lpol'], w=W, res={}, sizes={})
    rng = np.random.default_rng(k)
    for nm, Wd in (('rec_s', rec_s), ('rec_c', rec_c), ('bas_s', bas_s), ('bas_c', bc), ('type', Tf)):
        present = all(gap_along(X0, a) >= -1e-7 for a in Wd)
        word = Word(Wd)
        vc = word.value(th)
        b, x, ne = adv_min(word, th, W, rng, budget=900)
        row['res'][nm] = dict(present=present, v_centre=vc, adv_min=b, evals=ne)
        row['sizes'][nm] = len(Wd)
    row['cpu'] = time.process_time() - t0
    with open(OUT, 'a') as f:
        f.write(json.dumps(row) + '\n')
