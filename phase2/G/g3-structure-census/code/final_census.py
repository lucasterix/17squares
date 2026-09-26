"""Final census table for the chosen candidate parameterisations (FLOAT).
For each candidate: fraction satisfied among ALL configurations with L <= U+e (e=0.01,0.02,0.05), among DISTINCT
basin levels (catalogue+basins_all, one entry per level rounded to 1e-6 counts as satisfied only if all its
entries satisfy), and the data margin = min L over data violators - U.  Output: runs/final_census.json + .md"""
import json, math, numpy as np
from collections import defaultdict
U = 4.675530093604550951634
N = 17
T = np.load('../data/census_table.npz', allow_pickle=False)
L = T['L']; tau = T['tau'].astype(float); sg = T['sg'].astype(float); xy = T['xy'].astype(float)
wg = T['wg'].astype(float); src = T['src']; key = T['key']
M = len(L)
mg = wg.min(1)
CORN = ((0, 2), (1, 2), (0, 3), (1, 3))


def corner_axis(tm, dl):
    ok = np.ones(M, bool)
    for a, b in CORN:
        ok &= ((np.maximum(wg[:, a, :], wg[:, b, :]) <= dl) & (tau <= tm)).any(1)
    return ok


def wall_axis_min(k, tm, dl):
    return (((wg <= dl) & (tau[:, None, :] <= tm)).sum(2) >= k).all(1)


def frame(k, tm, dl):
    return (((mg <= dl) & (tau <= tm)).sum(1) >= k)


def td(t1, t2, m):
    return (((tau > t1) & (tau < t2)).sum(1) <= m)


def centre_steep(ts):
    th = np.radians(sg)
    c = L / 2
    u = np.cos(th) * (c[:, None] - xy[:, 0]) + np.sin(th) * (c[:, None] - xy[:, 1])
    w = -np.sin(th) * (c[:, None] - xy[:, 0]) + np.cos(th) * (c[:, None] - xy[:, 1])
    inside = (np.abs(u) < 0.5) & (np.abs(w) < 0.5)
    return (inside & (tau > ts)).any(1)


def no_steep_corner(ts, dl):
    ok = np.ones(M, bool)
    for a, b in CORN:
        ok &= ~((np.maximum(wg[:, a, :], wg[:, b, :]) <= dl) & (tau >= ts)).any(1)
    return ok


def central_far(tm, rho):
    d = np.hypot(xy[:, 0] - (L / 2)[:, None], xy[:, 1] - (L / 2)[:, None])
    return ~((d <= rho) & (tau <= tm)).any(1)


def axis_on_frame(tm, dl):
    return ~((tau <= tm) & (mg > dl)).any(1)


def steep_core(k, rho, ts=20):
    d = np.hypot(xy[:, 0] - (L / 2)[:, None], xy[:, 1] - (L / 2)[:, None])
    return ((tau > ts) & (d <= rho)).sum(1) >= k


def wall_max(k, dl):
    return ((wg <= dl).sum(2) <= k).all(1)


CANDS = [
    ('CORNER-AXIS(10deg,0.5)', lambda: corner_axis(10, 0.5)),
    ('CORNER-AXIS(5deg,0.5)', lambda: corner_axis(5, 0.5)),
    ('CORNER-AXIS(10deg,0.3)', lambda: corner_axis(10, 0.3)),
    ('CORNER-AXIS(any,0.1) [refuted at V]', lambda: corner_axis(45, 0.1)),
    ('NO-STEEP-IN-CORNER(20deg,0.05)', lambda: no_steep_corner(20, 0.05)),
    ('WALL-AXIS-MIN(2,5deg,0.1)', lambda: wall_axis_min(2, 5, 0.1)),
    ('WALL-AXIS-MIN(3,5deg,0.1)', lambda: wall_axis_min(3, 5, 0.1)),
    ('WALL-MAX(4,0.1) [repo wall lemma type]', lambda: wall_max(4, 0.1)),
    ('FRAME(8,10deg,0.2)', lambda: frame(8, 10, 0.2)),
    ('FRAME(7,10deg,0.15)', lambda: frame(7, 10, 0.15)),
    ('FRAME-ANY(10,0.2)', lambda: frame(10, 90, 0.2)),
    ('FRAME-ANY(11,0.5)', lambda: frame(11, 90, 0.5)),
    ('FRAME(10,5deg,0.1) [fails at U]', lambda: frame(10, 5, 0.1)),
    ('TILT-DICHOTOMY(6,30;m=2)', lambda: td(6, 30, 2)),
    ('TILT-DICHOTOMY(10,30;m=2)', lambda: td(10, 30, 2)),
    ('TILT-DICHOTOMY(10,30;m=1)', lambda: td(10, 30, 1)),
    ('TILT-DICHOTOMY(7.4,30;m=0) [refuted at V]', lambda: td(7.4, 30, 0)),
    ('AXIS-COUNT(10,7deg) [refuted at V]', lambda: (tau <= 7).sum(1) >= 10),
    ('TILTED-MAX(7,20deg)', lambda: (tau > 20).sum(1) <= 7),
    ('CENTRE-STEEP(20deg)', lambda: centre_steep(20)),
    ('CENTRE-STEEP(35deg)', lambda: centre_steep(35)),
    ('CENTRAL-FAR(20deg,0.35)', lambda: central_far(20, 0.35)),
    ('CENTRAL-FAR(20deg,1.6)', lambda: central_far(20, 1.6)),
    ('AXIS-ON-FRAME(1deg,0.3)', lambda: axis_on_frame(1, 0.3)),
    ('AXIS-ON-FRAME(10deg,0.5)', lambda: axis_on_frame(10, 0.5)),
    ('STEEP-CORE(4 steep centres within 1.0)', lambda: steep_core(4, 1.0)),
    ('WALL-AXIS-MIN(1,5deg,0.05)', lambda: wall_axis_min(1, 5, 0.05)),
]


def main():
    lev = defaultdict(list)
    for k in np.where(np.isin(src, ['cat', 'bas']))[0]:
        lev[round(L[k], 6)].append(k)
    out = []
    md = ['| candidate | all L<=U+0.01 | all L<=U+0.02 | all L<=U+0.05 | levels <=U+0.02 | data margin (min L viol - U) | first violator |',
          '|---|---|---|---|---|---|---|']
    for name, fn in CANDS:
        ok = fn()
        row = dict(name=name)
        for e in (0.01, 0.02, 0.05):
            sel = L <= U + e
            row['frac_%g' % e] = float(ok[sel].mean())
            row['n_%g' % e] = int(sel.sum())
        levs = [lv for lv in lev if lv <= U + 0.02]
        row['levels_ok'] = int(sum(1 for lv in levs if ok[lev[lv]].all()))
        row['levels'] = len(levs)
        v = ~ok
        if v.any():
            k = int(np.argmin(np.where(v, L, 9)))
            row['data_margin'] = float(L[k] - U)
            row['first_violator'] = str(key[k])
        else:
            row['data_margin'] = None
            row['first_violator'] = 'none <= U+0.05'
        out.append(row)
        md.append('| %s | %.4f | %.4f | %.4f | %d/%d | %s | %s |' % (
            name, row['frac_0.01'], row['frac_0.02'], row['frac_0.05'], row['levels_ok'], row['levels'],
            ('%.5f' % row['data_margin']) if row['data_margin'] is not None else '> 0.05', row['first_violator']))
    json.dump(out, open('../runs/final_census.json', 'w'), indent=1)
    open('../runs/final_census.md', 'w').write('\n'.join(md) + '\n')
    print('\n'.join(md))


if __name__ == '__main__':
    main()
