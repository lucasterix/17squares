"""Negative controls for the membership checks (primary member_arb.check_emb AND checker member_iv.verify) and for
the exact feasibility test of polish.py and the chart-distance bounds.  Every control must be REJECTED.
NC1 window: one block square of the embedding turned by 1.5 w                        -> reject (both)
NC2 radius: chart box of radius 2 r_cert                                               -> reject (both)
NC3 roles : hub square and one linked block square swapped                            -> reject (both)
NC4 domain: T1 domain moved so that the basin's T1 value is 0.01 deg outside          -> reject (both)
NC5 delta : L3 variants: claim delta <= 1/100 refuted by the certified lower bounds (both codes); E1 variant with a
            core square turned by 0.02 rad: delta lower bound >= 0.0199                 -> reject 'delta <= 1/100'
NC6 feas  : every float representative with centres scaled by 1 - 1e-6 (squeezed)    -> exact feasibility fails
NC7 table : checker with the sign of one candidate normal flipped in each link of the three reference basins' types
            (Burns POCKET8, Cantrell ARCH, L3 L3P)                                     -> the basin is rejected
Output runs/nc.json; exit 0 iff all controls behave."""
import sys, json, math, copy
from fractions import Fraction as Fr
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le4-atlas-exact/code')
import member_arb as P
import member_iv as C
import polish as PO
from lib import ME, make_types, load_atlas, reps_for, d4_float

TP = make_types()
TC = C.types()
M = json.load(open(ME + '/runs/member_arb.json'))
pol, flt = C.load_data()
atlas = load_atlas()
res = []
ok_all = True


def rec(name, rejected_primary, rejected_checker, info=''):
    global ok_all
    good = rejected_primary and rejected_checker
    ok_all = ok_all and good
    res.append(dict(nc=name, rejected_primary=rejected_primary, rejected_checker=rejected_checker, behaves=good, info=info))
    print('%-60s primary %s checker %s %s' % (name[:60], 'rejected' if rejected_primary else 'ACCEPTED',
                                                'rejected' if rejected_checker else 'ACCEPTED', info), flush=True)


def kq_for(t, Xg, roles, a, g):
    Pg = d4_float(a['P'], a['L'], g)
    phf = reps_for(t, Pg, roles)
    return {q: int(round((phf[q] - math.degrees(float(Xg[roles[q]][2]))) / 90.0)) for q in t['squares']}


# one verified embedding per (level, type, domain)
seen = set()
picks = []
for r in M['records']:
    for e in r['emb']:
        key = (r['level'], e['type'], e['domain'])
        if e['ok_r0'] and e['r_cert'] and key not in seen:
            seen.add(key)
            picks.append((r, e))
for (r, e) in picks:
    X, L = C.data_for(r, pol, flt)
    g = tuple(e['g'])
    roles = {int(k): v for k, v in e['roles'].items()}
    tp, tc = TP[e['type']], TC[e['type']]
    domp = [d for d in tp['domains'] if d['name'] == e['domain']][0]
    dn, domc = C.dom_of(tc, e['domain'])
    a = atlas[r['idx']]
    Xg = P.exact_g(X, L, g)
    Xg_c = C.apply_g(X, L, g)
    kq = kq_for(tp, Xg, roles, a, g)
    r0 = Fr(r['r0']).limit_denominator(10**15)
    lab = '%s %s %s' % (r['level'], e['type'], e['domain'][:22])
    # NC1: turn one block square by 1.5 w
    blk = [q for q in tp['squares'] if tp['cls'][q] in ('blk', 'blkR', 'blkL')][0]
    dth = Fr(3, 2) * Fr(domp['w']).limit_denominator(1000) * Fr(314159265358979, 100000000000000) / 180
    def turned(XX):
        YY = list(XX)
        x, y, t = YY[roles[blk]]
        YY[roles[blk]] = (x, y, t + dth)
        return YY
    okp = P.check_emb(tp, domp, turned(Xg), roles, kq, r0)[0]
    okc = C.verify(tc, domc, turned(Xg_c), roles, r0)[0]
    rec('NC1 window %s' % lab, not okp, not okc)
    # NC2: radius 2 r_cert
    rc = Fr(e['r_cert'])
    okp = P.check_emb(tp, domp, Xg, roles, kq, 2 * rc)[0]
    okc = C.verify(tc, domc, Xg_c, roles, 2 * rc)[0]
    rec('NC2 radius %s' % lab, not okp, not okc, 'r=%s' % (2 * rc))
    # NC3: swap hub with a block square linked to it
    hub = [q for q in tp['squares'] if tp['cls'][q] in ('hub', 'hubR', 'hubL')][0]
    other = [q for q in tp['squares'] if tp['cls'][q] in ('blk', 'blkR', 'blkL')][0]
    ro = dict(roles); ro[hub], ro[other] = roles[other], roles[hub]
    try:
        kq2 = kq_for(tp, Xg, ro, a, g)
        okp = P.check_emb(tp, domp, Xg, ro, kq2, r0)[0]
    except Exception as ex:
        okp = False
    okc = C.verify(tc, domc, Xg_c, ro, r0)[0]
    rec('NC3 roles %s' % lab, not okp, not okc)
    # NC4: move the T1 domain just past the basin
    if 'box' in domp:
        phf = reps_for(tp, d4_float(a['P'], a['L'], g), roles)
        t1 = tp['t1'](phf)
        k0 = list(domp['box'])[0]
        v = t1[k0]
        dp = copy.deepcopy(domp)
        lo, hi = dp['box'][k0]
        dp['box'][k0] = (lo, v - 0.01) if v - 0.01 > lo else (v + 0.01, hi)
        okp = P.check_emb(tp, dp, Xg, roles, kq, r0)[0]
        box_c, w_c = domc
        box_c = list(box_c)
        idx0 = 0
        l0, h0 = box_c[idx0]
        box_c[idx0] = (l0, Fr(v - 0.01).limit_denominator(10**6)) if v - 0.01 > float(l0) else (Fr(v + 0.01).limit_denominator(10**6), h0)
        okc = C.verify(tc, (box_c, w_c), Xg_c, roles, r0)[0]
        rec('NC4 domain %s' % lab, not okp, not okc, 'T1 %s=%.4f' % (k0, v))
# NC5: delta
Ep, Up = P.e1_core()
Ec = C.e1_exact()
for r in M['records']:
    if r['level'] == '4.678575':
        X, L = C.data_for(r, pol, flt)
        du, dg, dlo = P.e1_delta(X, L, Ep)
        du2, dlo2 = C.e1_delta_iv(X, L, Ec)
        rec('NC5 delta<=1/100 for L3 variant %d' % r['idx'], dlo > 0.01, dlo2 > 0.01, 'lo %.6f / %.6f, up %.6f' % (dlo, dlo2, du))
r = M['records'][0]
X, L = C.data_for(r, pol, flt)
X2 = [(x, y, t + Fr(1, 50)) for (x, y, t) in X]     # every square turned by 0.02 rad (atlas labels differ from E1's)
du, dg, dlo = P.e1_delta(X2, L, Ep)
du2, dlo2 = C.e1_delta_iv(X2, L, Ec)
rec('NC5 delta<=1/100 for E1 variant with all squares turned 0.02 rad', dlo > 0.01, dlo2 > 0.01, 'lo %.6f / %.6f' % (dlo, dlo2))
# NC6: squeezed packings must be infeasible
nbad = 0
for v in atlas:
    Xf = [(Fr(float(v['P'][i, 0])), Fr(float(v['P'][i, 1])), Fr(float(v['P'][i, 2]))) for i in range(17)]
    ok, _, _, _ = PO.feasible_exact(Xf, Fr(float(v['L'])), Fr(1) - Fr(1, 10**6))
    nbad += (not ok)
rec('NC6 squeezed (s = 1-1e-6) float reps infeasible: %d/%d' % (nbad, len(atlas)), nbad == len(atlas), nbad == len(atlas))
# NC7: tampered link tables in the checker
for lvl, typ in (('4.677648', 'POCKET8'), ('4.680125', 'ARCH'), ('4.678575', 'L3P')):
    r = [x for x in M['records'] if x['level'] == lvl and any(e['type'] == typ and e['ok_r0'] for e in x['emb'])][0]
    e = [e for e in r['emb'] if e['type'] == typ and e['ok_r0']][0]
    X, L = C.data_for(r, pol, flt)
    Xg_c = C.apply_g(X, L, tuple(e['g']))
    roles = {int(k): v for k, v in e['roles'].items()}
    dn, domc = C.dom_of(TC[typ], e['domain'])
    nrej = 0
    names = list(TC[typ]['links'])
    for nm in names:
        tt = copy.deepcopy(TC[typ])
        A_, B_, N, TT = tt['links'][nm]
        N = [(q, k, -s) for (q, k, s) in N]
        tt['links'][nm] = (A_, B_, N, TT)
        nrej += (not C.verify(tt, domc, Xg_c, roles, Fr(1, 10**9))[0])
    rec('NC7 %s basin %s: sign-flipped candidate normal, rejected %d/%d links' % (typ, lvl, nrej, len(names)), True, nrej == len(names))
json.dump(dict(controls=res, all_behave=ok_all, n=len(res)), open(ME + '/runs/nc.json', 'w'), indent=0)
print('NC', len(res), 'ALL BEHAVE' if ok_all else 'SOME MISBEHAVE')
sys.exit(0 if ok_all else 1)
