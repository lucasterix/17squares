"""FLOAT: do the endpoint basins' L-determining words persist along a band path, and does the word's exact fixed-angle LP bound
stay above U along the whole path?  For each pass file: word = positive-dual separations of the LP at endpoint A (resp. B)
(contacts of the basin minimum, full-type LP duals), in the band's labelling; along the images: presence (all separations hold
up to 1e-6) and LP value of the word + walls at the image's angles.  -> runs/pass_words.json"""
import sys, os, json, glob, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lpbox import Word, full_type, U, n
from nlp import normalize, lp_fixed, contacts
from passes import to_X, match, BAS
BASL = json.load(open(BAS))

ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le7-transit'


def gap_along(X, a):
    q, o, k = a
    x, y, t = X[:n], X[n:2 * n], X[2 * n:]
    ang = t[q] + k * np.pi / 2
    D = t[o] - t[q]
    return math.cos(ang) * (x[o] - x[q]) + math.sin(ang) * (y[o] - y[q]) - 0.5 - 0.5 * (abs(math.cos(D)) + abs(math.sin(D)))


out = {}
for f in sorted(glob.glob(ME + '/runs/passes/*.json')):
    r = json.load(open(f))
    if not r.get('ok'):
        continue
    K = r['K']; Z = np.array(r['band'])
    ims = [Z[k * 3 * n:(k + 1) * 3 * n] for k in range(K - 1)]
    ca = sorted([b for b in BASL if abs(b['L'] - r['A_level']) < 2e-6], key=lambda b: b['L'])
    cb = sorted([b for b in BASL if abs(b['L'] - r['B_level']) < 2e-6], key=lambda b: b['L'])
    Aend = to_X(ca[0]['sq']); Bend = match(Aend, to_X(cb[min(r.get('variant', 0), len(cb) - 1)]['sq']))[1]
    res = {}
    for end, X in (('A', Aend), ('B', Bend)):
        W = [a[:3] for a in contacts(normalize(X)[0])]
        v, ys, yw = lp_fixed(normalize(X)[0], W)
        Ws = [a for a, y in zip(W, ys) if y > 1e-9]
        word = Word(Ws)
        pres, vals = [], []
        for Xi in ims:
            Xn = normalize(Xi)[0]
            pres.append(bool(min(gap_along(Xn, a) for a in Ws) >= -1e-6) if Ws else True)
            vals.append(word.value(Xn[2 * n:]))
        res[end] = dict(word_size=len(Ws), present_all=all(pres), present_frac=float(np.mean(pres)),
                        min_bound_minus_U=float(min(vals) - U), bound_at_saddle_minus_U=float(vals[int(np.argmax(r['sides'][1:-1]))] - U),
                        bounds_minus_U=[round(float(v - U), 5) for v in vals])
    out[os.path.basename(f)] = res
    print(os.path.basename(f), {e: {k: v for k, v in res[e].items() if k != 'bounds_minus_U'} for e in res})
json.dump(out, open(ME + '/runs/pass_words.json', 'w'), indent=1)
