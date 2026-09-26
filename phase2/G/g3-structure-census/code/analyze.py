"""Census of candidate structure predicates on the table (FLOAT).  Prints fractions satisfied among configurations
with L <= U+e (e = 0.01, 0.02, 0.05), per source and per distinct basin (catalogue+basins), and the smallest L
among violators (data margin = upper bound on the class minimum of violators)."""
import sys, json, math, numpy as np
from collections import Counter, defaultdict
U = 4.675530093604550951634
V = 11689 / 2500
N = 17
T = np.load('../data/census_table.npz', allow_pickle=False)
L = T['L']; tau = T['tau'].astype(float); sg = T['sg'].astype(float); xy = T['xy'].astype(float)
wg = T['wg'].astype(float); pg = T['pg'].astype(float); loose = T['loose']; src = T['src']; key = T['key']
M = len(L)
iu = np.triu_indices(N, 1)
print('configs', M, Counter(src.tolist()))
# full pair gap matrices on demand
def gapmat(k):
    G = np.full((N, N), np.inf)
    G[iu] = pg[k]; G[(iu[1], iu[0])] = pg[k]
    return G

W, E, S, Nn = 0, 1, 2, 3
CORN = {'SW': (W, S), 'SE': (E, S), 'NW': (W, Nn), 'NE': (E, Nn)}


def corner_hold(tmax, delta):
    """(M,4) bool: corner held by a square with tilt<=tmax within cheb distance delta."""
    out = np.zeros((M, 4), bool)
    for c, (a, b) in enumerate(CORN.values()):
        cheb = np.maximum(wg[:, a, :], wg[:, b, :])
        out[:, c] = ((cheb <= delta) & (tau <= tmax)).any(1)
    return out


def corner_nearest_tilt():
    """(M,4): tilt of the square with the smallest cheb corner distance, and that distance."""
    tt = np.zeros((M, 4)); dd = np.zeros((M, 4))
    for c, (a, b) in enumerate(CORN.values()):
        cheb = np.maximum(wg[:, a, :], wg[:, b, :])
        j = np.argmin(cheb, 1)
        tt[:, c] = tau[np.arange(M), j]; dd[:, c] = cheb[np.arange(M), j]
    return tt, dd


def wall_counts(delta, tmax=90.0):
    return ((wg <= delta) & (tau[:, None, :] <= tmax)).sum(2)   # (M,4)


LEV = (0.01, 0.02, 0.05)
isbasin = np.isin(src, ['cat', 'bas'])


def report(name, ok):
    """ok: bool (M,).  fractions satisfied among all / polished (cat+bas+s6) / paths; min L of violators."""
    row = [name]
    for e in LEV:
        sel = L <= U + e
        row.append('%.4f(%d)' % (ok[sel].mean(), sel.sum()))
    selp = (src != 'path')
    row.append('pol %.3f' % ok[selp & (L <= U + 0.02)].mean())
    viol = ~ok
    if viol.any():
        k = np.argmin(np.where(viol, L, 9)); row.append('minLviol %.6f [%s] (+%.2e)' % (L[k], key[k], L[k] - U))
    else:
        row.append('no violator <= U+0.05')
    print(' | '.join(row))
    return viol


def main():
    print('== CORNER-AXIS(tau, delta): all four corners held by a square of tilt<=tau within cheb distance delta')
    for tm in (1.0, 5.0, 10.0):
        for dl in (1e-6, 0.01, 0.05, 0.1, 0.2, 0.3, 0.5):
            report('CA tau=%g delta=%g' % (tm, dl), corner_hold(tm, dl).all(1))
    print('== corners held count distribution (tau=5, delta=0.1 / 0.2) at L<=U+0.02')
    sel = L <= U + 0.02
    for dl in (1e-6, 0.1, 0.2):
        print(dl, Counter(corner_hold(5.0, dl).sum(1)[sel].tolist()))
    print('== CORNER-ANY(delta): every corner has some square within cheb delta')
    for dl in (0.05, 0.1, 0.2, 0.3):
        report('CANY delta=%g' % dl, corner_hold(90.0, dl).all(1))
    tt, dd = corner_nearest_tilt()
    print('== CORNER-NOT-STEEP(ts): the cheb-nearest square of every corner has tilt <= ts')
    for ts in (5.0, 10.0, 20.0, 30.0):
        report('CNS ts=%g' % ts, (tt <= ts).all(1))
    print('== WALL-MAX: every wall has <= 4 squares within delta')
    for dl in (1e-6, 0.05, 0.1):
        report('WMAX4 delta=%g' % dl, (wall_counts(dl) <= 4).all(1))
    print('== WALL-AXIS-MIN(k,tau,delta): every wall has >= k squares of tilt<=tau within delta')
    for k in (2, 3):
        for tm in (1.0, 5.0):
            for dl in (1e-6, 0.01, 0.05, 0.1, 0.2):
                report('WAM k=%d tau=%g delta=%g' % (k, tm, dl), (wall_counts(dl, tm) >= k).all(1))
    print('== FRAME(k,tau,delta): >= k squares of tilt<=tau within delta of some wall')
    mg = wg.min(1)   # (M,17)
    for k in (8, 9, 10):
        for tm in (1.0, 5.0):
            for dl in (1e-6, 0.01, 0.05, 0.1):
                report('FRAME k=%d tau=%g delta=%g' % (k, tm, dl), (((mg <= dl) & (tau <= tm)).sum(1) >= k))
    print('== TILT-DICHOTOMY(t1,t2,m): at most m tilts in the open band (t1,t2)')
    for t1, t2 in ((3, 30), (5, 30), (6, 30), (5, 33), (5, 35), (10, 30), (10, 35), (15, 30), (20, 30)):
        for m in (0, 1, 2):
            report('TD (%g,%g) m=%d' % (t1, t2, m), (((tau > t1) & (tau < t2)).sum(1) <= m))
    print('== TILT-DICHOTOMY excluding loose squares (m=0)')
    for t1, t2 in ((5, 30), (10, 30), (5, 35)):
        report('TDnl (%g,%g)' % (t1, t2), (((tau > t1) & (tau < t2) & ~loose).sum(1) == 0))
    print('== AXIS-COUNT(k,tau): >= k tilts <= tau ; TILTED-MAX(K,tau): <= K tilts > tau')
    for tm in (5.0, 10.0, 20.0):
        for k in (9, 10, 11):
            report('AX k=%d tau=%g' % (k, tm), ((tau <= tm).sum(1) >= k))
    for tm in (20.0, 25.0, 30.0):
        for K in (6, 7, 8):
            report('TMAX K=%d tau=%g' % (K, tm), ((tau > tm).sum(1) <= K))
    print('== STEEP-WINDOW(a,b,ts): every tilt > ts lies in [a,b]')
    for ts, a, b in ((25, 35, 42), (25, 36, 41), (20, 33, 43), (25, 30, 45)):
        report('SW ts=%g [%g,%g]' % (ts, a, b), (((tau > ts) & ((tau < a) | (tau > b))).sum(1) == 0))
    print('== NO-45(b): no tilt > b')
    for b in (41.0, 42.0, 43.0, 44.0):
        report('NO45 b=%g' % b, ((tau > b).sum(1) == 0))
    print('== loose count distribution at L<=U+0.01 (polished only / all)')
    sel = (L <= U + 0.01)
    print('polished', Counter(loose[sel & (src != 'path')].sum(1).tolist()))
    print('all', Counter(loose[sel].sum(1).tolist()))


if __name__ == '__main__':
    main()
