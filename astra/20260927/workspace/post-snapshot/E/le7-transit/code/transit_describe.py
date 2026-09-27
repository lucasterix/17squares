import numpy as np, json, collections
U = 4.675530093604550951634
d = np.load('data/transit663.npz')
X = d['X']; L = d['L']
def tilts(Xi):
    a = np.degrees(Xi[:, 2]) % 90.0
    return np.where(a > 45.0, a - 90.0, a)
T = np.array([tilts(x) for x in X])
na = (np.abs(T) < 1.0).sum(1)
print('n_axis(<1deg) hist', collections.Counter(na.tolist()).most_common())
# signed tilt multiset rounded to 1 deg
ms = collections.Counter()
for t in T:
    tt = sorted(np.round(t[np.abs(t) >= 1.0]).astype(int).tolist())
    ms[tuple(tt)] += 1
print('distinct tilt multisets (1deg)', len(ms))
for k, v in ms.most_common(12): print(v, k)
# absolute tilt quantiles of tilted squares
at = np.abs(T[np.abs(T) >= 1.0])
print('abs tilt quantiles', np.quantile(at, [0, .1, .25, .5, .75, .9, 1]))
print('pos in chain quantiles', np.quantile(d['pos'], [0, .1, .5, .9, 1]))
print('eng', collections.Counter(d['eng'].tolist()), 'mode', collections.Counter(d['mode'].tolist()))
print('ncontact q', np.quantile(d['ncontact'], [0, .5, 1]), 'nwall q', np.quantile(d['nwall'], [0, .5, 1]))
print('number of distinct chains', len(set(zip(d['fidx'].tolist(), d['seed'].tolist()))))
