"""chk_inventory.py -- independent recomputation of E1's contact inventory (worker e1-contacts-check).

Replay (repository root, Python 3.12 stdlib, never -O):
    python teams/team-b/runs/20260923-02/e1-contacts-check/chk_inventory.py
Last line on success: E1 INVENTORY CHECK: PASS
Writes teams/team-b/runs/20260923-02/e1-contacts-check/inventory_check.json (deterministic).

Does NOT import any producer (e1-contacts), rti or cons-e1local code; their OUTPUT files are read
as data and compared.  Arithmetic: chk_kfield (own K arithmetic, zero = zero representative;
signs/gaps by 1400-bit fixed-point interval Horner; coordinates cross-checked by direct interval
evaluation of the unreduced archive formulas).
"""
import json
import os
import re
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import chk_kfield as KF  # noqa: E402
import chk_geom as G  # noqa: E402
from chk_kfield import I, Kel, dec  # noqa: E402

ROOT = KF.ROOT
ARCH = KF.ARCH
TB = os.path.join(ROOT, 'teams', 'team-b', 'runs')
PROD = os.path.join(TB, '20260923-02', 'e1-contacts')
FACE_ARCH = ['u+', 'v+', 'u-', 'v-']          # archive / rti names of F0..F3
ARCH_VORDER = [2, 3, 0, 1]                    # archive vertex order (1,1),(-1,1),(-1,-1),(1,-1) in our indices
FAILS = []


def check(cond, msg):
    if not cond:
        FAILS.append(msg)
        print('FAIL:', msg)


def enc(v):
    """enclosure of a K element or a Fraction."""
    if isinstance(v, Fr):
        return I.const(v)
    if v.is_zero():
        return I(0, 0)
    return v.enc()


def inventory(L, sq):
    """full inventory for a configuration (Kel or Fraction entries)."""
    V = [G.verts(q) for q in sq]
    res = {'pairs': {}, 'walls': [], 'wall_min_nonzero': None, 'admissible': True}
    nstrict = nzero = 0
    for q in range(17):
        for k, P in enumerate(V[q]):
            for wall, val in G.wall_values(L, P):
                sg = G.sgn(val)
                if sg < 0:
                    res['admissible'] = False
                if sg == 0:
                    nzero += 1
                    res['walls'].append((q, k, wall))
                else:
                    nstrict += 1
                    e = enc(val)
                    if res['wall_min_nonzero'] is None or e.lo < res['wall_min_nonzero'][0].lo:
                        res['wall_min_nonzero'] = (e, (q, k, wall))
    res['containment'] = (nstrict, nzero)
    for i in range(17):
        for j in range(i + 1, 17):
            faces = []
            for o, q in ((i, j), (j, i)):
                for F in range(4):
                    m = G.margins(sq, V, o, F, q)
                    sg = [G.sgn(x) for x in m]
                    faces.append({'o': o, 'F': F, 'q': q, 'm': m, 'sg': sg})
            # gamma = max_F min_k m
            gam = None
            for f in faces:
                mn = None
                for x, s_ in zip(f['m'], f['sg']):
                    e = I(0, 0) if s_ == 0 else enc(x)
                    mn = e if mn is None else KF.imin(mn, e)
                f['min_enc'] = mn
                f['minsg'] = min(f['sg'])
                gam = mn if gam is None else KF.imax(gam, mn)
            strict = any(f['minsg'] > 0 for f in faces)
            active = [f for f in faces if f['minsg'] == 0]
            weak = [f for f in faces if f['minsg'] >= 0]
            if not weak:
                res['admissible'] = False
            contact = (not strict) and bool(active)
            first = weak[0] if weak else None
            res['pairs'][(i, j)] = {
                'faces': faces, 'gamma': gam, 'contact': contact, 'strict': strict,
                'active': [(f['o'], f['F'], f['q'], [k for k in range(4) if f['sg'][k] == 0]) for f in active],
                'ZM': bool(first) and first['minsg'] == 0,
                'ZA': bool(active),
                'first': first,
            }
    return res


def archive_certificate_lines(inv):
    lines = []
    for (i, j), p in sorted(inv['pairs'].items()):
        # replicate the archive loop: first weakly separating face, vertex signs in archive order,
        # truncated at the first negative sign for the rejected faces (only the found face is printed)
        f = p['first']
        gs = [f['sg'][k] for k in ARCH_VORDER]
        lines.append('pair(%2d,%2d) separated by edge-line (%s) of sq%d; vertex signs %s'
                     % (i, j, FACE_ARCH[f['F']], f['o'], gs))
    return lines


def same_line(sq, fa, fb):
    """exact test: faces (o1,F1) and (o2,F2) lie on one geometric line."""
    o1, F1 = fa[0], fa[1]
    o2, F2 = fb[0], fb[1]
    if o1 == o2:
        return F1 == F2
    n1 = G.normals(sq[o1])[F1]
    n2 = G.normals(sq[o2])[F2]
    if not (G.is_zero(n1[0] + n2[0]) and G.is_zero(n1[1] + n2[1])):
        return False
    d = n1[0] * (sq[o2][0] - sq[o1][0]) + n1[1] * (sq[o2][1] - sq[o1][1]) - 1
    return G.is_zero(d)


def rows_of_face(sq, V, f):
    o, F, q, ks = f
    return [G.pair_row(sq, V, o, F, q, k) for k in ks]


def row_key(r):
    return tuple(sorted((c, tuple(v.a) + (v.d,) if isinstance(v, Kel) else (v,)) for c, v in r.items()
                        if not G.is_zero(v)))


def main():
    t_start = time.time()
    out = {'worker': 'e1-contacts-check', 'object': 'teams/team-b/runs/20260923-02/e1-contacts'}
    # ---------------------------------------------------------------- root and field
    nroots, nseq = KF.sturm_count(Fr(3, 8), Fr(1, 2))
    check(nroots == 1 and KF.pt_sign_at(Fr(3, 8)) != 0, 'Sturm: exactly one root of P_t in [3/8, 1/2]')
    print('[root] Sturm sequence length %d: %d root of P_t in (3/8, 1/2]; P_t(3/8) sign %d, P_t(1/2) sign %d; '
          't0 enclosure width 2^-%d' % (nseq, nroots, KF._SA, KF._SB, KF.S))
    E = KF.e1_exact()
    Dd = KF.e1_direct_interval()
    L, sq = E['L'], E['sq']
    for j, q in enumerate(sq):
        check((q[2] * q[2] + q[3] * q[3] - 1).is_zero(), 'c^2+s^2=1 sq%d' % j)
    check((L - Fr(46755, 10000)).sign() > 0 and (Fr(46756, 10000) - L).sign() > 0, 'L in (4.6755, 4.6756)')
    # cross-check exact reduction against direct interval evaluation of the unreduced formulas
    mism = 0
    for q, r in zip([(L,)] + [tuple(x) for x in sq], [(Dd['L'],)] + [tuple(x) for x in Dd['sq']]):
        for a, b in zip(q, r):
            if not enc(a).meets(b):
                mism += 1
    check(mism == 0, 'K representatives agree with direct interval evaluation')
    print('[E1] c^2+s^2 = 1 exact for 17 squares; L in (4.6755, 4.6756); K vs unreduced-formula '
          'enclosures: %d mismatches' % mism)
    # ---------------------------------------------------------------- 60-digit data, indexing
    d60 = json.load(open(os.path.join(ARCH, 'candidate_data.json'), encoding='utf-8'))
    for pos, s_ in enumerate(d60['squares']):
        check(s_['i'] == pos, 'candidate_data record i == position')
    sq60 = [(Fr(s_['x']), Fr(s_['y']), Fr(s_['cos']), Fr(s_['sin'])) for s_ in d60['squares']]
    L60 = Fr(d60['L'])
    dev = abs(L60 - enc(L).mid())
    for q, r in zip(sq60, sq):
        for a, b in zip(q, r):
            e = enc(b)
            dev = max(dev, abs(a - e.lo_f()), abs(a - e.hi_f()))
    t0dev = abs(Fr(d60['t0']) - KF.T0.mid())
    # identity is the only matching: every other assignment misses by > 1e-3 (check nearest centre)
    ident = True
    for a, q in enumerate(sq60):
        best = min(range(17), key=lambda b: abs(float(q[0]) - float(enc(sq[b][0]).mid()))
                   + abs(float(q[1]) - float(enc(sq[b][1]).mid())) + abs(float(q[2]) - float(enc(sq[b][2]).mid()))
                   + abs(float(q[3]) - float(enc(sq[b][3]).mid())))
        ident &= (best == a)
    check(dev < Fr(1, 10 ** 58) and ident, '60-digit data = E1 under the identity map')
    print('[index] candidate_data.json vs E1(K): identity map, max |coordinate difference| <= %.3e; '
          '|t0(data) - t0| <= %.1e' % (float(dev), float(t0dev)))
    out['max_coordinate_deviation_60digit'] = '%.4e' % float(dev)
    # ---------------------------------------------------------------- exact inventory of E1
    inv = inventory(L, sq)
    check(inv['admissible'], 'E1 admissible')
    contacts = sorted(p for p, r in inv['pairs'].items() if r['contact'])
    zm = sorted(p for p, r in inv['pairs'].items() if r['ZM'])
    za = sorted(p for p, r in inv['pairs'].items() if r['ZA'])
    print('[C1] %d closed contacts: %s' % (len(contacts), contacts))
    print('[C3] containment %s strict/zero; %d wall incidences' % (inv['containment'], len(inv['walls'])))
    wmin = inv['wall_min_nonzero']
    print('[C3] smallest nonzero wall margin %s at %s' % (dec(wmin[0].lo_f(), 16), wmin[1]))
    # gaps of non-contacts
    nonc = sorted(((r['gamma'].lo, p) for p, r in inv['pairs'].items() if not r['contact']))
    maxw = max(inv['pairs'][p]['gamma'].width() for _, p in nonc)
    small = []
    for _, p in nonc[:6]:
        g = inv['pairs'][p]['gamma']
        small.append((p, dec(g.lo_f(), 22), dec(g.hi_f(), 22)))
    print('[C2] smallest nonzero gaps (enclosures):')
    for p, lo, hi in small:
        print('   %s [%s, %s]' % (p, lo, hi))
    near = [p for lo, p in nonc if inv['pairs'][p]['gamma'].hi_f() < Fr(1, 1000)]
    print('[C2] near contacts (0 < gamma < 1e-3): %s; max enclosure width of nonzero gaps %.2e'
          % (near, float(maxw)))
    # (4,13) exactly 3/125?  find the achieving face/vertex margin and test exactly
    exact_rational = {}
    for p in [nonc[k][1] for k in range(4)]:
        r = inv['pairs'][p]
        best = max(r['faces'], key=lambda f: f['min_enc'].lo)
        kk = min(range(4), key=lambda k: enc(best['m'][k]).lo)
        mval = best['m'][kk]
        exact_rational[p] = (mval - Fr(3, 125)).is_zero() if isinstance(mval, Kel) else None
    print('[C2] gap equal to 3/125 exactly (achieving margin minus 3/125 is the zero element): %s'
          % {str(k): v for k, v in exact_rational.items()})
    # ---------------------------------------------------------------- 22 vs 24
    extra_zm = [p for p in zm if p not in contacts]
    extra_za = [p for p in za if p not in contacts]
    print('[ZM] first weakly separating face has an exact zero: %d pairs; minus contacts: %s'
          % (len(zm), extra_zm))
    print('[ZA] some weakly separating face has an exact zero: %d pairs; minus contacts: %s'
          % (len(za), extra_za))
    check(set(contacts) <= set(zm), 'every contact is a ZM pair')
    for p in extra_zm:
        f = inv['pairs'][p]['first']
        g = inv['pairs'][p]['gamma']
        print('   %s: first face F%d(sq%d) [%s], zero-margin vertices of sq%d: %s; gamma in [%s, %s]'
              % (p, f['F'], f['o'], FACE_ARCH[f['F']], f['q'], [k for k in range(4) if f['sg'][k] == 0],
                 dec(g.lo_f(), 16), dec(g.hi_f(), 16)))
    za_gaps = [float(inv['pairs'][p]['gamma'].lo_f()) for p in extra_za]
    print('   ZA-only gaps range [%.4f, %.4f]' % (min(za_gaps), max(za_gaps)))
    # archive certificate reproduction
    lines = archive_certificate_lines(inv)
    with open(os.path.join(ARCH, 'exact_certificate.txt'), encoding='utf-8') as fh:
        cert = fh.read().splitlines()
    cert_pairs = [ln for ln in cert if ln.startswith('pair(')]
    same = cert_pairs == lines
    m_cont = [ln for ln in cert if ln.startswith('containment')]
    m_sep = [ln for ln in cert if ln.startswith('separation')]
    check(same, 'archive exact_certificate.txt pair lines reproduced exactly')
    check(m_cont == ['containment: %d strict, %d exact zeros' % inv['containment']], 'archive containment line')
    check(m_sep == ['separation: 136 pairs, %d with a contact' % len(zm)], 'archive separation line')
    print('[archive] exact_certificate.txt: 136 pair lines reproduced byte-for-byte: %s; %s; %s'
          % (same, m_cont[0], m_sep[0]))
    # ---------------------------------------------------------------- active faces, lines, options
    V = [G.verts(q) for q in sq]
    c4 = {}
    n_opts_distinct = 1
    n_opts_raw = 1
    for p in contacts:
        act = inv['pairs'][p]['active']
        lines_ = []
        for f in act:
            for ln in lines_:
                if same_line(sq, ln[0], f):
                    ln.append(f)
                    break
            else:
                lines_.append([f])
        # first-order options: row sets (exact), merged when equal
        keys = []
        for f in act:
            kset = frozenset(row_key(r) for r in rows_of_face(sq, V, f))
            if kset not in keys:
                keys.append(kset)
        n_opts_distinct *= len(keys)
        n_opts_raw *= len(act)
        # tangential overlap: is each zero-margin vertex inside the owner's edge segment (closed)?
        # closed intersection on the separating line: tangential coordinates of the zero-margin
        # vertices, intersected with the owner's edge [-1/2, 1/2] (exact comparisons)
        kinds = set()
        for f in act:
            o, F, q, ks = f
            nx, ny = G.normals(sq[o])[F]
            tx, ty = -ny, nx
            ts = [tx * (V[q][k][0] - sq[o][0]) + ty * (V[q][k][1] - sq[o][1]) for k in ks]
            if len(ts) == 1:
                interior = G.sgn(Fr(1, 2) - ts[0]) > 0 and G.sgn(ts[0] + Fr(1, 2)) > 0
                kinds.add('vertex-interior' if interior else 'vertex-at-edge-end')
            else:
                a_ = min(ts, key=lambda z: enc(z).mid())
                b_ = max(ts, key=lambda z: enc(z).mid())
                lo_ = a_ if G.sgn(a_ + Fr(1, 2)) > 0 else Fr(-1, 2)
                hi_ = b_ if G.sgn(Fr(1, 2) - b_) > 0 else Fr(1, 2)
                kinds.add({1: 'segment', 0: 'point', -1: 'empty'}[G.sgn(hi_ - lo_)])
        c4[p] = {'active': ['F%d(sq%d)<-sq%d v%s' % (f[1], f[0], f[2], f[3]) for f in act],
                 'lines': len(lines_), 'options': len(keys), 'intersection': sorted(kinds)}
    print('[C4] active faces / lines / first-order options per contact pair:')
    for p in contacts:
        print('   %s: %s | lines %d | options %d | %s' % (p, '; '.join(c4[p]['active']), c4[p]['lines'],
                                                      c4[p]['options'], '/'.join(c4[p]['intersection'])))
    print('[C4] raw selections %d, first-order-distinct selections %d' % (n_opts_raw, n_opts_distinct))
    # ---------------------------------------------------------------- compare with producer JSON
    PJ = json.load(open(os.path.join(PROD, 'E1_CONTACTS.json'), encoding='utf-8'))
    pc = sorted(tuple(x['pair']) for x in PJ['E1']['C1_closed_contact_pairs'])
    check(pc == contacts, 'producer C1 list equals recomputed list')
    pw = sorted((w['square'], w['vertex'], w['wall']) for w in PJ['E1']['C3_wall_contacts'])
    check(pw == sorted(inv['walls']), 'producer wall list equals recomputed')
    # producer active faces
    prod_af = {}
    for x in PJ['E1']['C1_closed_contact_pairs']:
        pp = tuple(x['pair'])
        prod_af[pp] = sorted('F%s(sq%d)<-sq%d v%s' % (a['face'][1], a['owner'], a['other'], a['tight_vertices_of_other'])
                             for a in x['active_faces'])
    af_ok = all(prod_af[p] == sorted(c4[p]['active']) for p in contacts)
    check(af_ok, 'producer active faces equal recomputed')
    zmc = PJ['E1']['zero_margin_but_not_contact']
    prod_za_extra = sorted(tuple(x['pair']) for x in zmc)
    check(prod_za_extra == extra_za, 'producer ZA-not-contact list equals recomputed')
    print('[producer] C1 list equal: %s; wall list equal: %s; active faces equal: %s; ZA-extra equal: %s'
          % (pc == contacts, pw == sorted(inv['walls']), af_ok, prod_za_extra == extra_za))
    # ---------------------------------------------------------------- compare with cons-e1local output
    CJ = json.load(open(os.path.join(TB, '20260923-01', 'cons-e1local', 'analysis', 'e1_contacts.json'), encoding='utf-8'))
    cpairs = sorted(tuple(x['pair']) for x in CJ['tight_pairs'])
    cfaces_ok = True
    for x in CJ['tight_pairs']:
        p = tuple(x['pair'])
        cf = sorted('F%d(sq%d)<-sq%d v%s' % (f['face'], f['owner'], f['other'], f['tight_vertices']) for f in x['tight_faces'])
        if p in c4 and cf != sorted(c4[p]['active']):
            cfaces_ok = False
    wmap = {'x>=0': 'x=0', 'y>=0': 'y=0', 'x<=L': 'x=L', 'y<=L': 'y=L'}
    cw = sorted((w['square'], w['vertex'], wmap[w['wall']]) for w in CJ['tight_wall_vertices'])
    check(cpairs == contacts and cfaces_ok and cw == sorted(inv['walls']), 'cons-e1local output = recomputed (identity map)')
    print('[cons-e1local] tight pairs equal: %s; tight faces/vertices equal: %s; wall vertices equal: %s'
          % (cpairs == contacts, cfaces_ok, cw == sorted(inv['walls'])))
    # ---------------------------------------------------------------- compare with rti log
    rlog = open(os.path.join(TB, '20260923-01', 'rti', 'logs', 'contacts_inventory.log'), encoding='utf-8').read()
    blk = rlog.split('== E1p')[0]
    rci = sorted(tuple(int(a) for a in m) for m in re.findall(r'^\s+\((\d+), (\d+)\): ', blk, re.M))
    rzm = re.search(r'ZM (\d+) pairs, ZA (\d+) pairs, CI (\d+) pairs', blk)
    rflag = re.search(r'ZM-but-not-CI \(vertex.*?: (\[.*?\])', blk)
    rwall = re.search(r'wall zeros: (\d+)', blk)
    rti_ok = (rci == contacts and int(rzm.group(1)) == len(zm) and int(rzm.group(2)) == len(za)
              and int(rzm.group(3)) == len(contacts) and rflag.group(1) == str(extra_zm)
              and int(rwall.group(1)) == len(inv['walls']))
    check(rti_ok, 'rti contacts_inventory.log E1 block = recomputed')
    print('[rti] contacts_inventory.log E1: CI %s ZM %s ZA %s walls %s; equal to recomputed: %s'
          % (rzm.group(3), rzm.group(1), rzm.group(2), rwall.group(1), rti_ok))
    # ---------------------------------------------------------------- 60-digit data gaps (exact)
    inv60 = inventory(L60, sq60)
    g60c = max(abs(inv60['pairs'][p]['gamma'].lo_f()) for p in contacts)
    g60c = max(g60c, max(abs(inv60['pairs'][p]['gamma'].hi_f()) for p in contacts))
    g60o = min(inv60['pairs'][p]['gamma'].lo_f() for p in inv60['pairs'] if p not in contacts)
    md = Fr(0)
    for p in inv['pairs']:
        for fa, fb in zip(inv['pairs'][p]['faces'], inv60['pairs'][p]['faces']):
            for x, y in zip(fa['m'], fb['m']):
                e = enc(x)
                md = max(md, abs(y - e.lo_f()), abs(y - e.hi_f()))
    print('[E1_60] exact gaps of the decimal data: max |gamma| over the 22 C1 pairs %.3e; min gamma over the '
          'other 114 %.7f; max |margin(data) - margin(E1)| <= %.3e' % (float(g60c), float(g60o), float(md)))
    out['E1_60'] = {'max_abs_gamma_C1': '%.4e' % float(g60c), 'min_gamma_other': '%.9f' % float(g60o),
                    'max_margin_diff': '%.4e' % float(md)}
    # ---------------------------------------------------------------- record
    out['E1'] = {
        'C1': [list(p) for p in contacts], 'C1_count': len(contacts),
        'C2': [list(p) for p in near],
        'C3_count': len(inv['walls']), 'C3': [list(w) for w in sorted(inv['walls'])],
        'min_nonzero_wall_margin': [dec(wmin[0].lo_f(), 16), list(wmin[1])],
        'smallest_nonzero_gaps': [[list(p), lo, hi] for p, lo, hi in small],
        'ZM_count': len(zm), 'ZM_minus_C1': [list(p) for p in extra_zm],
        'ZA_count': len(za), 'ZA_minus_C1': [list(p) for p in extra_za],
        'C4': {'%d-%d' % p: c4[p] for p in contacts},
        'raw_selections': n_opts_raw, 'first_order_distinct_selections': n_opts_distinct,
        'archive_certificate_reproduced': same,
    }
    out['checks_failed'] = FAILS
    with open(os.path.join(HERE, 'inventory_check.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
    print('time %.1f s' % (time.time() - t_start))
    print('E1 INVENTORY CHECK: %s' % ('PASS' if not FAILS else 'FAIL (%d)' % len(FAILS)))


if __name__ == '__main__':
    main()
