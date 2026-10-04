"""chk_versions.py -- independent check of the 'other exact versions' table (worker e1-contacts-check).

Replay (repository root, Python 3.12 stdlib, never -O):
    python teams/team-b/runs/20260923-02/e1-contacts-check/chk_versions.py
Last line on success: VERSIONS CHECK: PASS

Rebuilt here from the stated definitions (no producer code imported):
  E1R  lp-branch/e1_rational_at_V.json (Fractions);  E1V struct-extremal/e1v_certificate.json
  (half-angle tangents);  E1V-5: square 5 shifted by the stored dx, which must equal
  V - max_x(square 5);  E1V-78: square 7 translated by the stored amount along the best
  projection-gap axis of (7,8), oriented from 7 to 8 (the amount must equal that gap);
  TI-S1/S2: square 13 (then 4) of E1V slid along its own u to the lower end of its free range,
  free range computed here as the connected component of 0 in the union of closed feasible
  t-intervals (face by face, exact Fractions);  E1p/E1pp: E1 in K with 13 moved by -sigma u,
  sigma = u.a13 - 1/2 - (2c + s), then 4 moved by -g u, g = (a4 - a13').u - 1.
"""
import json
import os
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import chk_kfield as KF  # noqa: E402
import chk_geom as G  # noqa: E402
from chk_inventory import inventory, enc  # noqa: E402
from chk_kfield import dec  # noqa: E402

TB = os.path.join(KF.ROOT, 'teams', 'team-b', 'runs')
V_SIDE = Fr(11689, 2500)
FAILS = []


def check(cond, msg):
    if not cond:
        FAILS.append(msg)
        print('FAIL:', msg)


def summary(L, sq):
    inv = inventory(L, sq)
    contacts = sorted(p for p, r in inv['pairs'].items() if r['contact'])
    zm = sorted(p for p, r in inv['pairs'].items() if r['ZM'])
    nonc = sorted(((r['gamma'].lo, p) for p, r in inv['pairs'].items() if not r['contact']))
    g = inv['pairs'][nonc[0][1]]['gamma']
    return {'admissible': inv['admissible'], 'contacts': contacts, 'zm': zm, 'walls': sorted(inv['walls']),
            'min_gap': (nonc[0][1], g), 'min_wall': inv['wall_min_nonzero'], 'inv': inv}


def load_e1r():
    d = json.load(open(os.path.join(TB, '20260922-01', 'lp-branch', 'e1_rational_at_V.json'), encoding='utf-8'))
    assert Fr(d['L']) == V_SIDE
    return V_SIDE, [(Fr(s['x']), Fr(s['y']), Fr(s['cos']), Fr(s['sin'])) for s in d['squares']]


def load_e1v():
    d = json.load(open(os.path.join(TB, '20260922-01', 'struct-extremal', 'e1v_certificate.json'), encoding='utf-8'))
    sq = []
    for pos, s in enumerate(d['squares_E1V']):
        assert s['i'] == pos
        t = Fr(s['half_angle_tangent'])
        sq.append((Fr(s['cx']), Fr(s['cy']), (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)))
    return V_SIDE, sq, d


def slide_range(L, sq, k, u):
    """connected component of 0 of {t : square k translated by t*u is admissible}; exact."""
    lo_all, hi_all = None, None
    Vk = G.verts(sq[k])
    for j in range(17):
        if j == k:
            continue
        Vj = G.verts(sq[j])
        ivs = []
        # faces of k (normal n moves with k): m(t) = n.(P_j - a_k - t u) - 1/2
        # faces of j: m(t) = n.(P_k + t u - a_j) - 1/2
        for own, oth, sgn_ in ((k, j, -1), (j, k, 1)):
            ax, ay = sq[own][0], sq[own][1]
            Po = Vj if own == k else Vk
            for n in G.normals(sq[own]):
                nu = sgn_ * (n[0] * u[0] + n[1] * u[1])
                lo, hi, empty = None, None, False
                for (px, py) in Po:
                    m0 = n[0] * (px - ax) + n[1] * (py - ay) - Fr(1, 2)
                    # m0 + t*nu >= 0
                    if nu == 0:
                        if m0 < 0:
                            empty = True
                    elif nu > 0:
                        b = -m0 / nu
                        lo = b if lo is None else max(lo, b)
                    else:
                        b = -m0 / nu
                        hi = b if hi is None else min(hi, b)
                if empty or (lo is not None and hi is not None and lo > hi):
                    continue
                ivs.append((lo, hi))
        # component of 0 in the union of closed intervals (None = unbounded)
        comp = None
        for a, b in ivs:
            if (a is None or a <= 0) and (b is None or b >= 0):
                comp = [a, b]
                break
        assert comp is not None, 'overlap at t = 0'
        changed = True
        while changed:
            changed = False
            for a, b in ivs:
                a_le = comp[1] is None or a is None or a <= comp[1]
                b_ge = comp[0] is None or b is None or b >= comp[0]
                if a_le and b_ge:
                    na = None if (a is None or comp[0] is None) else min(a, comp[0])
                    nb = None if (b is None or comp[1] is None) else max(b, comp[1])
                    if [na, nb] != comp:
                        comp = [na, nb]
                        changed = True
        if comp[0] is not None:
            lo_all = comp[0] if lo_all is None else max(lo_all, comp[0])
        if comp[1] is not None:
            hi_all = comp[1] if hi_all is None else min(hi_all, comp[1])
    for (px, py) in Vk:
        for coord, uc in ((px, u[0]), (py, u[1])):
            # 0 <= coord + t uc <= L
            if uc > 0:
                lo_all = max(lo_all, -coord / uc) if lo_all is not None else -coord / uc
                hi_all = min(hi_all, (L - coord) / uc) if hi_all is not None else (L - coord) / uc
            elif uc < 0:
                hi_all = min(hi_all, -coord / uc) if hi_all is not None else -coord / uc
                lo_all = max(lo_all, (L - coord) / uc) if lo_all is not None else (L - coord) / uc
    return lo_all, hi_all


def moved(sq, k, dx, dy):
    s = list(sq)
    q = s[k]
    s[k] = (q[0] + dx, q[1] + dy, q[2], q[3])
    return s


def main():
    t_start = time.time()
    PJ = json.load(open(os.path.join(TB, '20260923-02', 'e1-contacts', 'E1_CONTACTS.json'), encoding='utf-8'))
    prod = PJ['other_exact_versions']
    versions = {}
    L, sq = load_e1r()
    versions['E1R'] = (L, sq)
    L, sqv, dv = load_e1v()
    versions['E1V'] = (L, sqv)
    # E1V-5
    dx = Fr(dv['variants']['E1V-5']['dx'])
    shift = V_SIDE - max(p[0] for p in G.verts(sqv[5]))
    check(dx == shift, 'E1V-5 stored dx = V - max x of square 5')
    versions['E1V-5'] = (V_SIDE, moved(sqv, 5, dx, 0))
    # E1V-78
    disp = Fr(dv['variants']['E1V-78']['displacement_along_normal'])
    P7, P8 = G.verts(sqv[7]), G.verts(sqv[8])
    best = None
    for q in (7, 8):
        for n in G.normals(sqv[q])[:2]:
            p7 = [x * n[0] + y * n[1] for x, y in P7]
            p8 = [x * n[0] + y * n[1] for x, y in P8]
            for g, nn in ((min(p8) - max(p7), n), (min(p7) - max(p8), (-n[0], -n[1]))):
                if best is None or g > best[0]:
                    best = (g, nn)
    check(best[0] == disp, 'E1V-78 stored displacement = best (7,8) projection gap')
    versions['E1V-78'] = (V_SIDE, moved(sqv, 7, disp * best[1][0], disp * best[1][1]))
    # TI-S1, TI-S2
    u13 = (sqv[13][2], sqv[13][3])
    r13 = slide_range(V_SIDE, sqv, 13, u13)
    s1 = moved(sqv, 13, r13[0] * u13[0], r13[0] * u13[1])
    u4 = (sqv[4][2], sqv[4][3])
    r4a = slide_range(V_SIDE, sqv, 4, u4)
    r4 = slide_range(V_SIDE, s1, 4, u4)
    s2 = moved(s1, 4, r4[0] * u4[0], r4[0] * u4[1])
    versions['TI-S1'] = (V_SIDE, s1)
    versions['TI-S2'] = (V_SIDE, s2)
    print('[TI] slide range of 13 in E1V [%.9f, %.9f]; of 4 in E1V [%.9f, %.9f]; of 4 after S1 [%.9f, %.9f]'
          % (float(r13[0]), float(r13[1]), float(r4a[0]), float(r4a[1]), float(r4[0]), float(r4[1])))
    tr = prod['TI_slide_ranges']
    for nm, r in (('square13_along_u_in_E1V', r13), ('square4_along_u_in_E1V', r4a), ('square4_along_u_after_S1', r4)):
        ok = abs(float(r[0]) - float(tr[nm][0])) < 1e-9 and abs(float(r[1]) - float(tr[nm][1])) < 1e-9
        check(ok, 'TI slide range %s matches producer' % nm)
    # E1p, E1pp in K
    E = KF.e1_exact()
    L1, sq1 = E['L'], E['sq']
    c, s = sq1[13][2], sq1[13][3]
    check((c - sq1[4][2]).is_zero() and (s - sq1[4][3]).is_zero(), 'squares 4 and 13 have equal angle')
    sigma = c * sq1[13][0] + s * sq1[13][1] - Fr(1, 2) - 2 * c - s
    e1p = moved(sq1, 13, -(sigma * c), -(sigma * s))
    g4 = (sq1[4][0] - e1p[13][0]) * c + (sq1[4][1] - e1p[13][1]) * s - 1
    e1pp = moved(e1p, 4, -(g4 * c), -(g4 * s))
    versions['E1p'] = (L1, e1p)
    versions['E1pp'] = (L1, e1pp)
    print('[E1p/E1pp] sigma = %s, g4 = %s' % (dec(enc(sigma).lo_f(), 16), dec(enc(g4).lo_f(), 16)))
    # sigma equals the E1 gap of (9,13) exactly?  (the gap is attained on 13's -u face at 9's corner (2,1))
    V1 = [G.verts(q) for q in sq1]
    m = G.margins(sq1, V1, 13, 2, 9)
    check(any((x - sigma).is_zero() for x in m), 'sigma = margin of a vertex of 9 on the -u face of 13 (exact)')
    rows = []
    for nm in ('E1R', 'E1V', 'E1V-5', 'E1V-78', 'TI-S1', 'TI-S2', 'E1p', 'E1pp'):
        L_, sq_ = versions[nm]
        sm = summary(L_, sq_)
        pv = prod[nm]
        same_c = [list(p) for p in sm['contacts']] == pv['closed_contact_pairs']
        same_w = sorted([list(w) for w in sm['walls']]) == sorted([list(w) for w in pv['wall_contacts']])
        same_zm = [list(p) for p in sm['zm']] == pv['first_zero_margin_pairs']
        g = sm['min_gap'][1]
        pg = pv['min_nonzero_pair_gap']
        same_g = (list(sm['min_gap'][0]) == pg['pair'] and abs(float(g.lo_f()) - float(pg['enclosure'][0])) < 1e-15)
        check(sm['admissible'] == pv['admissible'] and same_c and same_w and same_zm and same_g,
              '%s matches producer' % nm)
        rows.append(nm)
        if nm in ('E1R', 'E1V'):
            c22 = [(0, 5), (0, 8), (0, 10), (0, 14), (1, 7), (2, 6), (2, 9), (3, 6), (3, 8), (3, 13), (3, 15),
                   (4, 8), (4, 16), (5, 16), (6, 9), (7, 8), (7, 10), (7, 15), (11, 12), (11, 16), (12, 13), (12, 16)]
            gs = [sm['inv']['pairs'][p]['gamma'].lo_f() for p in c22]
            print('[%s] gaps of the 22 E1 contact pairs in [%.5e, %.5e]; min wall margin %.5e at %s'
                  % (nm, float(min(gs)), float(max(gs)), float(sm['min_wall'][0].lo_f()), sm['min_wall'][1]))
        print('[%s] admissible %s; closed contacts %d %s; wall incidences %d; ZM %d; min gap %s at %s; '
              'producer match: contacts %s walls %s ZM %s mingap %s'
              % (nm, sm['admissible'], len(sm['contacts']), sm['contacts'] if len(sm['contacts']) < 5 else '',
                 len(sm['walls']), len(sm['zm']), dec(g.lo_f(), 12), sm['min_gap'][0], same_c, same_w, same_zm, same_g))
    print('time %.1f s' % (time.time() - t_start))
    print('VERSIONS CHECK: %s' % ('PASS' if not FAILS else 'FAIL (%d)' % len(FAILS)))


if __name__ == '__main__':
    main()
