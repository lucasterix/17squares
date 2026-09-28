"""Independent coverage check for frame patterns (second implementation, coordinates-based D4).

Pattern = counts on the 8 boundary positions of the unit square: corners (0,0),(1,0),(1,1),(0,1)
with count 0/1 and wall midpoints with the side counts; the three positions of a wall carry at
most 4 squares (Lemma A).  D4 acts by coordinate maps.  A pattern P is excluded
  - by an untied pool (exact gammas of the 9 standard classes, budget M) if for some g in D4:
    (17-f) Gamma_int + sum_positions count_P(p) Gamma_class(g(p)) > M;
  - by a tied aggregate certificate with classes (interior, corner, side) and profile
    (n_i, n_c, n_s) if #corners = n_c, #sides >= n_s and (#sides = n_s or Gamma_side >= Gamma_int);
    with classes (interior, side) only (n_c = 0): the same rule with #corners = 0;
  - by a tied B&B family report (tbnb_certify.py, PASS) with profile (interior, corner c, side s)
    if #corners = c and #sides = s;
  - by a tied aggregate (interior, frame) with profile (n_i, n_f) if f <= n_f and
    (f = n_f or Gamma_int >= Gamma_frame).
Inputs are the verifier outputs (PASS required); gammas are read from them.
Usage: python3 verify_coverage.py fmin fmax 'exclude_json' files...   (files: *_verify.json of tied
certificates, *_ucert_pool.json of untied certificates)"""
import sys, json, itertools
from fractions import Fraction as F
h = F(1, 2)
pos = [(0, 0), (h, 0), (1, 0), (1, h), (1, 1), (h, 1), (0, 1), (0, h)]
cls_of = {(0, 0): 'corner_BL', (1, 0): 'corner_BR', (1, 1): 'corner_TR', (0, 1): 'corner_TL',
          (h, 0): 'side_B', (1, h): 'side_R', (h, 1): 'side_T', (0, h): 'side_L'}
walls = {'B': [(0, 0), (h, 0), (1, 0)], 'R': [(1, 0), (1, h), (1, 1)], 'T': [(0, 1), (h, 1), (1, 1)], 'L': [(0, 0), (0, h), (0, 1)]}
syms = []
for sw in (False, True):
    for sx in (False, True):
        for sy in (False, True):
            def g(p, sw=sw, sx=sx, sy=sy):
                x, y = p
                if sw:
                    x, y = y, x
                if sx:
                    x = 1 - x
                if sy:
                    y = 1 - y
                return (x, y)
            syms.append(g)


def canon(cnt):
    return min(tuple({g(p): cnt[p] for p in pos}[q] for q in pos) for g in syms)


fmin, fmax = int(sys.argv[1]), int(sys.argv[2])
excl = json.loads(sys.argv[3]) if sys.argv[3] else []
files = sys.argv[4:]
pools = []; tied = []; families = []
for fn in files:
    d = json.load(open(fn))
    if 'gamma' in d:
        pools.append((fn, {k: int(v) for k, v in d['gamma'].items()}, int(d['budget_units'])))
    elif 'tbnb_profile' in d:
        # tied B&B family (tbnb_certify.py report with PASS): all patterns with the given frame
        # count and number of occupied corners
        assert d['status'] == 'PASS', fn
        pr = d['tbnb_profile']
        families.append((fn, pr['corner'] + pr['side'], pr['corner']))
    else:
        assert d['status'] == 'PASS', fn
        gm = {c['name']: int(c['gamma']) for c in d['classes']}
        prof = dict(zip([c['name'] for c in d['classes']], d['profile']))
        tied.append((fn, prof, gm))


def excl_key(corners, sides):
    cm = {'BL': (0, 0), 'BR': (1, 0), 'TR': (1, 1), 'TL': (0, 1)}
    sm = {'B': (h, 0), 'R': (1, h), 'T': (h, 1), 'L': (0, h)}
    cnt = {p: 0 for p in pos}
    for c in corners:
        cnt[cm[c]] = 1
    for w, n in zip('BRTL', sides):
        cnt[sm[w]] = n
    return canon(cnt)


EX = set(excl_key(c, s) for c, s in excl)
seen = set(); covered = {}; uncovered = []
for cs in itertools.product((0, 1), repeat=4):
    for sd in itertools.product(range(5), repeat=4):
        cnt = {}
        for i, v in zip([0, 2, 4, 6], cs):
            cnt[pos[i]] = v
        for i, v in zip([1, 3, 5, 7], sd):
            cnt[pos[i]] = v
        if any(sum(cnt[p] for p in walls[w]) > 4 for w in walls):
            continue
        k = canon(cnt)
        if k in seen:
            continue
        seen.add(k)
        f = sum(k)
        if not (fmin <= f <= fmax) or k in EX:
            continue
        ncorner = sum(cs); nside = sum(sd)
        by = None
        for fn, gam, M in pools:
            for g in syms:
                tot = (17 - f) * gam['interior'] + sum(cnt[p] * gam[cls_of[g(p)]] for p in pos)
                if tot > M:
                    by = (fn, tot - M); break
            if by:
                break
        if not by:
            for fn, prof, gm in tied:
                names = set(prof)
                if names in ({'interior', 'corner', 'side'},):
                    if ncorner == prof['corner'] and nside >= prof['side'] and (nside == prof['side'] or gm['side'] >= gm['interior']):
                        by = (fn, None); break
                if names == {'interior', 'side'}:
                    # tied profile without a corner class: only patterns with no occupied corner
                    if ncorner == 0 and nside >= prof['side'] and (nside == prof['side'] or gm['side'] >= gm['interior']):
                        by = (fn, None); break
                if names == {'interior', 'frame'}:
                    if f <= prof['frame'] and (f == prof['frame'] or gm['interior'] >= gm['frame']):
                        by = (fn, None); break
        if not by:
            for fn, ff, cc in families:
                if f == ff and ncorner == cc:
                    by = (fn, None); break
        if by:
            covered[k] = by
        else:
            uncovered.append(k)
print('f in [%d,%d]: patterns %d covered %d uncovered %d' % (fmin, fmax, len(covered) + len(uncovered), len(covered), len(uncovered)))
for k in uncovered:
    print('  UNCOVERED', dict(zip(['BL', 'B', 'BR', 'R', 'TR', 'T', 'TL', 'L'], k)))
