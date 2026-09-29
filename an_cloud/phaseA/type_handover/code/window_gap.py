"""window_gap.py -- window-gap table: for every tier-1 atlas variant (L-U <= 0.01; all have E1's frame pattern at D=4/5)
and every certified open word type it embeds into (le4 embeddings used as PROPOSALS only), measure with the PRIMARY exact
test the largest cube box at side T around the scaled basin that the type accepts:
  angles:    phi_q in [phi_q^0 - r_a, phi_q^0 + r_a]   (degrees, representative angles, all word squares)
  positions: z_q in (T/L_b) z_q^0 + [-r_p, r_p]^2      (length units at side T, after the D4 element g)
(scale: by the convexity lemma the test at side T covers every L <= T).
Outputs runs/window_gap.json and runs/window_gap_cases.json (the accepted boxes as exact label boxes, for the arb replay).
Usage: python window_gap.py [max_records]"""
import sys, os, json, math, time
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from types_def import make_types
from handover import check_labels, T_SIDE
from nodes import load_polished, load_embeddings, load_float_variants, norm45

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
U = 4.675530093604551
t0 = time.process_time()
TY = make_types(load_cells=True)
pol = load_polished()
flt = load_float_variants()
embs = load_embeddings()

DOMMAP = [('S4.2 Thm5.1', 'S4.2 Thm5.1'), ('S4.2 Cor5.2', 'S4.2 Cor5.2'),
          ('h-word w=0.15', 'h-word w=0.15 [10,50.5]'), ('h-word w=0.1, phi4(Burns) in [10,50.5]', 'h-word w=0.1 [10,50.5]'),
          ('h-word w=0.1, phi4(Burns) in [57,80]', 'h-word w=0.1 [57,80]'),
          ('g4b Thm A:', 'g4b Thm A'), ('g4b Thm A-ext', 'g4b Thm A-ext'), ('g4b Thm A-far', 'g4b Thm A-far/bis'),
          ('g4b Thm B:', 'g4b Thm B'), ('g4b Thm B-bis', 'g4b Thm B-bis'), ('g4b Thm B-far', 'g4b Thm B-far/bis'),
          ('S1.6', 'S1.6 W* (cells)')]


def map_dom(name):
    for k, v in DOMMAP:
        if name.startswith(k):
            return v
    return None


def fr_round(x, den=10 ** 18, up=False):
    q = F(x)
    return F(-((-q.numerator * den) // q.denominator), den) if up else F((q.numerator * den) // q.denominator, den)


def basin_data(idx):
    if idx in pol:
        X = [tuple(F(v) for v in row) for row in pol[idx]['X']]
        return X, F(pol[idx]['L']), 'polished'
    d = flt[idx]
    return [tuple(F(v) for v in row) for row in d['P']], F(d['L']), 'float_rep'


def label_boxes(typ, X, L, g, roles, rp, ra):
    s = T_SIDE / L
    refl = (g[0] + g[1] + g[2]) % 2 == 1
    lab = {}
    for q in typ['squares']:
        x, y, th = X[roles[q]]
        x, y = x * s, y * s
        if g[0]:
            x, y = y, x
        if g[1]:
            x = T_SIDE - x
        if g[2]:
            y = T_SIDE - y
        thf = -float(th) if refl else float(th)
        d = norm45(thf)
        if typ['role'][q] != 'frm' and d < 0:
            d += 90.0
        lo = math.tan(math.radians(d - float(ra)) / 2); hi = math.tan(math.radians(d + float(ra)) / 2)
        lab[q] = dict(box=((x - rp, x + rp), (y - rp, y + rp)),
                      pieces=[(fr_round(lo * (1 - 1e-15) if lo > 0 else lo * (1 + 1e-15)),
                               fr_round(hi * (1 + 1e-15) if hi > 0 else hi * (1 - 1e-15), up=True))],
                      phi0=d)
    return lab


def accept(typ, dom, X, L, g, roles, rp, ra):
    lab = label_boxes(typ, X, L, g, roles, F(rp), F(ra))
    return check_labels(typ, dom, lab)


def bisect(fn, lo, hi, steps):
    """largest r in [lo, hi] (Fractions) with fn(r) True, assuming monotone; returns (r_ok or None)"""
    if not fn(lo):
        return None
    if fn(hi):
        return hi
    for _ in range(steps):
        mid = (lo + hi) / 2
        if fn(mid):
            lo = mid
        else:
            hi = mid
    return lo


tier1 = [r for r in embs if float(r['level']) - U <= 0.01 + 1e-9]
maxrec = int(sys.argv[1]) if len(sys.argv) > 1 else 10 ** 9
rows = []
cases = []
EPS_P = F(1, 10 ** 9); EPS_A = F(1, 10 ** 6)
done = set()
for rec in tier1[:maxrec]:
    idx = rec['idx']
    X, L, src = basin_data(idx)
    for e in rec['emb']:
        dname = map_dom(e['domain'])
        if dname is None or not e.get('ok_r0'):
            continue
        key = (idx, e['type'], dname, tuple(e['g']))
        if key in done:
            continue
        done.add(key)
        typ = TY[e['type']]; dom = typ['domains'][dname]
        roles = {int(k): v for k, v in e['roles'].items()}
        g = tuple(e['g'])
        r0 = accept(typ, dom, X, L, g, roles, EPS_P, EPS_A)
        row = dict(level=rec['level'], idx=idx, key=rec['key'], data=src, type=e['type'], domain=dname, g=list(g),
                   ok_at_basin=r0['ok'], fails_at_basin=[list(map(str, f)) for f in r0['fails']][:4])
        if not r0['ok']:
            rows.append(row); continue
        row['cell_margin_basin'] = float(r0['margins']['cell_min']); row['cell_bind_basin'] = r0['margins']['cell_bind']
        # largest angle radius (deg) with positions at the basin
        ra_max = bisect(lambda r: accept(typ, dom, X, L, g, roles, EPS_P, r)['ok'], EPS_A, F(3), 22)
        # largest position radius (length) at angle radii 1e-6 deg, 0.01 deg (chain floor), ra_max/2
        rp0 = bisect(lambda r: accept(typ, dom, X, L, g, roles, r, EPS_A)['ok'], EPS_P, F(1, 5), 22)
        ra_floor = F(1, 100)
        rp_floor = bisect(lambda r: accept(typ, dom, X, L, g, roles, r, ra_floor)['ok'], EPS_P, F(1, 5), 22) if ra_max and ra_max >= ra_floor else None
        rp_half = bisect(lambda r: accept(typ, dom, X, L, g, roles, r, ra_max / 2)['ok'], EPS_P, F(1, 5), 22) if ra_max else None
        row.update(ra_max_deg=float(ra_max) if ra_max else None, rp_max_at_ra0=float(rp0) if rp0 else None,
                   rp_max_at_ra_0p01=float(rp_floor) if rp_floor else None, rp_max_at_half_ra=float(rp_half) if rp_half else None)
        # residual sizes: centred (half widths) and worst case (full widths)
        acc = {}
        for rpos in (F(1, 50), F(1, 20)):
            for rdeg in (F(1), F(2)):
                acc['%s/%s centred' % (rpos, rdeg)] = accept(typ, dom, X, L, g, roles, rpos / 2, rdeg / 2)['ok']
                acc['%s/%s worst' % (rpos, rdeg)] = accept(typ, dom, X, L, g, roles, rpos, rdeg)['ok']
        row['residual_accept'] = acc
        rows.append(row)
        # record the certified boxes (rounded down to 3 significant digits) as cases for the arb replay
        for (rp_c, ra_c, tag) in ((rp0, EPS_A, 'rp0'), (rp_floor, ra_floor, 'rp@0.01'), (EPS_P, ra_max, 'ra_max')):
            if rp_c is None or ra_c is None:
                continue
            rp_r = F(float('%.3g' % (float(rp_c) * 0.98))) if rp_c > EPS_P else rp_c
            ra_r = F(float('%.3g' % (float(ra_c) * 0.98))) if ra_c > EPS_A else ra_c
            lab = label_boxes(typ, X, L, g, roles, rp_r, ra_r)
            ok = check_labels(typ, dom, lab)['ok']
            cases.append(dict(level=rec['level'], idx=idx, type=e['type'], domain=dname, tag=tag, rp=str(rp_r), ra=str(ra_r),
                              expect=ok, lab={str(q): dict(box=[[str(v) for v in lab[q]['box'][0]], [str(v) for v in lab[q]['box'][1]]],
                                                          pieces=[[str(p[0]), str(p[1])] for p in lab[q]['pieces']]) for q in lab}))
            # negative control: 1.5x the certified radius in the binding direction must be rejected (if above the floor)
            if tag in ('rp0', 'ra_max'):
                rp_n = rp_r * 3 / 2 + F(1, 1000) if tag == 'rp0' else rp_r
                ra_n = ra_r * 3 / 2 + F(1, 1000) if tag == 'ra_max' else ra_r
                labn = label_boxes(typ, X, L, g, roles, rp_n, ra_n)
                okn = check_labels(typ, dom, labn)['ok']
                cases.append(dict(level=rec['level'], idx=idx, type=e['type'], domain=dname, tag='NC_' + tag, rp=str(rp_n), ra=str(ra_n),
                                  expect=okn, nc=True,
                                  lab={str(q): dict(box=[[str(v) for v in labn[q]['box'][0]], [str(v) for v in labn[q]['box'][1]]],
                                                    pieces=[[str(p[0]), str(p[1])] for p in labn[q]['pieces']]) for q in labn}))
        print(rec['level'], idx, e['type'], dname, 'basin-cell %.4f' % row['cell_margin_basin'], 'ra_max %.4f' % (row['ra_max_deg'] or 0),
              'rp0 %.4f' % (row['rp_max_at_ra0'] or 0), 'rp@0.01 %s' % (('%.4f' % row['rp_max_at_ra_0p01']) if row['rp_max_at_ra_0p01'] else '-'),
              flush=True)
cpu = time.process_time() - t0
json.dump(dict(rows=rows, cpu_s=cpu), open(HERE + '/runs/window_gap.json', 'w'), indent=1)
json.dump(cases, open(HERE + '/runs/window_gap_cases.json', 'w'))
print('rows', len(rows), 'cases', len(cases), 'cpu %.1f s' % cpu)
