"""B-g1 candidates on angle boxes (FLOAT).  For a transit record T (census row with its polished basin config Xpol,
same labels) the following words are tested; m(word, box) = min over angles in the box and all centres of L subject to the
word's separations (along the stated face normals) + all wall rows (valid relaxation for every packing containing the word):
  rec0   : contacts of T's typed-LP optimum at T's angles (T's own word)
  bas_s  : stressed contacts of the basin minimum Xpol (positive LP dual at Xpol's angles; = the basin's L-determining word)
  bas_c  : all contacts of Xpol
  type   : T's full single-normal separation type (= census m_typed)
validity at T: every separation of the word holds at T (gap >= -1e-9) -> the word is present in T.
Boxes: T's angles +- w (B-g1) and the basin angles +- W (funnel window).  3 starts per NLP; upper estimates of box minima.
usage: wordbox2.py <census.jsonl> <nrec> <out.jsonl>"""
import sys, os, json, time, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nlp import n, U, normalize, polish_typed, single_type, lp_fixed, contacts

ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le7-transit'
CEN, NREC, OUT = sys.argv[1], int(sys.argv[2]), sys.argv[3]
d = np.load(ME + '/data/transit663.npz')
R = [json.loads(l) for l in open(CEN)][:NREC]
done = set()
if os.path.exists(OUT):
    for line in open(OUT):
        done.add(json.loads(line)['k'])
WT = [float(np.radians(v)) for v in (0.5, 1.0, 2.0)]
WB = [float(np.radians(v)) for v in (1.0, 2.0, 3.0, 5.0)]


def gap_along(X, a):
    q, o, k = a[0], a[1], a[2]
    x, y, t = X[:n], X[n:2 * n], X[2 * n:]
    ang = t[q] + k * np.pi / 2
    D = t[o] - t[q]
    h = 0.5 * (abs(math.cos(D)) + abs(math.sin(D)))
    return math.cos(ang) * (x[o] - x[q]) + math.sin(ang) * (y[o] - y[q]) - 0.5 - h


def boxmin(Xc, W, th, w, rng, starts=3):
    best = None
    for s in range(starts):
        Xs = Xc.copy()
        if s > 0:
            Xs[2 * n:] = th + rng.uniform(-w, w, n)
        o = polish_typed(Xs, W, th - w, th + w)
        if o['maxviol'] < 1e-8 and (best is None or o['L'] < best):
            best = o['L']
    return best


for r in R:
    k = r['k']
    if k in done:
        continue
    t0 = time.process_time()
    rng = np.random.default_rng(1000 + k)
    Xr = d['X'][k]
    X0, L0 = normalize(np.concatenate([Xr[:, 0], Xr[:, 1], Xr[:, 2]]))
    th = X0[2 * n:].copy()
    Xp = np.array(r['Xpol']); thp = Xp[2 * n:].copy()
    typ = single_type(X0)
    Xs = polish_typed(X0, typ, th, th)['X']
    rec0 = [a[:3] for a in typ if gap_along(Xs, a) <= 1e-6]
    Wc = [a[:3] for a in contacts(Xp)]
    v, ds, dw = lp_fixed(Xp, Wc)
    Ws = [a for a, y in zip(Wc, ds) if y > 1e-9]
    row = dict(k=k, L0=L0, Lpol=r['Lpol'], lp_bas=v, n_rec0=len(rec0), n_bas_s=len(Ws), n_bas_c=len(Wc), n_type=len(typ),
               nwall_stressed=int((dw > 1e-9).sum()), res={})
    for nm, W in (('rec0', rec0), ('bas_s', Ws), ('bas_c', Wc)):
        g = [gap_along(X0, a) for a in W]
        row['valid_' + nm] = bool(min(g) >= -1e-9) if g else True
        row['mingap_' + nm] = float(min(g)) if g else None
        for w in WT:
            row['res']['T|%s|%.2f' % (nm, math.degrees(w))] = boxmin(X0, W, th, w, rng)
    for nm, W in (('bas_s', Ws), ('bas_c', Wc)):
        for w in WB:
            row['res']['B|%s|%.2f' % (nm, math.degrees(w))] = boxmin(Xp, W, thp, w, rng)
    row['word_s'] = [list(map(int, a)) for a in Ws]
    row['cpu'] = time.process_time() - t0
    with open(OUT, 'a') as f:
        f.write(json.dumps(row) + '\n')
