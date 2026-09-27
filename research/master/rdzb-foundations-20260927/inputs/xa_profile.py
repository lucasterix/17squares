"""xa_profile.py -- the auditor's own orthant checker for Theorem ZB (no producer code imported).

Inputs
  * the orthant list of the producer's spec (data only): ../../20260923-03/rd-zone-2/r04/spec_ZB.json
  * the auditor's OWN certificates certs/{WA,WB}_*.jsonl (xa_cert.py); a bin (a, b, theta) counts as
    certified only if all 512 chunks of the standard chunk grid are present, each with status PASS, and
    the recorded chunk geometry equals the grid recomputed here (u-enclosures from xa_kernel).
  * optional: a THETA OVERRIDE file (bins certified at a different theta; see REPORT.md, robustness).
Checks (all exact):
  - T_z = 25/2 admissible: g(w) >= s, l_s(w) >= 2h, 2 sigma^2 < 1 at an UPPER bound w_hi >= w(T_z)
    (g, l_s decreasing in w on [1/s, oo); sigma = s + h - l_s(w) > 0 increasing in w).
  - Lemma WB-A numerics: w(1/64 rad) < 1/s, via an upper bound of w.
  - for every orthant: bins cover [0, y_1]; j* = #{y_m > T_z}; sum_{m <= min(17, 9 + j*)} bound(y_m) < 1,
    bound(y) = 0 if y <= 1/64 rad (tested through a LOWER bound of 1/64 rad in degrees), else
    max(0, 1 - Lam(y)), Lam(y) = min{theta_b : a_b < y} (y > 0).
  - coverage bookkeeping: y_1 > 9 (outside the CM9 cube), and whether the generator lies in a run-03 cube.
Usage: xa_profile.py [OVERRIDE.json]
"""
import sys, os, json, glob, gzip
from fractions import Fraction as Fr
from xa_kernel import S, H, PI_LO, PI_HI, u_above, rot_u, load_weight
import xa_cert

HERE = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.join(HERE, '..', '..', '20260923-03', 'rd-zone-2', 'r04')
WEIGHTS = {'WA': os.path.join(PROD, 'weights', 'WA_9x8_105.json'), 'WB': os.path.join(PROD, 'weights', 'WB_95x8_10.json')}

def w_upper(deg):
    """rational >= cos t + sin t at t = deg degrees (w increasing on [0,45]; u_above gives 2 atan u >= t)."""
    c, sn = rot_u(u_above(deg))
    return c + sn

def zone_admissible(Tz):
    w = w_upper(Tz)
    g = w - S * (w * w - 1) / 2
    l = w - S * (w * w - 1)
    sig = S + H - l
    assert w >= 1 / S            # monotonicity range used below
    return g >= S and l >= 2 * H and 2 * sig * sig < 1, (g, l, sig)

def wba_ok():
    # 1/64 rad = (45/(16 pi)) deg ... in degrees: 180/(64 pi) <= 180/(64 PI_LO)
    deg_hi = Fr(180, 64) / PI_LO
    c, sn = rot_u(u_above(deg_hi))
    return 1 / (c + sn) > S

ONE64_DEG_LO = Fr(180, 64) / PI_HI     # <= 1/64 rad in degrees

def _geo_ok(J, geo, th):
    u1, u2, zx, zy, r = geo
    return (J['status'] == 'PASS' and J['leaves'] >= 1 and Fr(J['worst']) >= th and
            (Fr(J['u1']), Fr(J['u2']), Fr(J['zx']), Fr(J['zy']), Fr(J['r'])) == (u1, u2, zx, zy, r))

def own_bins(name):
    """bins certified by the auditor: every chunk of the standard grid is covered either by a PASS chunk
    record or by a complete PASS sub-chunk tiling (xa_cert.subchunks), with geometry recomputed here."""
    wsha = load_weight(WEIGHTS[name])[1]
    per = {}
    fns = sorted(glob.glob(os.path.join(HERE, 'certs', name + '_*.jsonl')) + glob.glob(os.path.join(HERE, 'certs', name + '_*.jsonl.gz')))
    for fn in fns:
        for line in (gzip.open(fn, 'rt') if fn.endswith('.gz') else open(fn)):
            J = json.loads(line)
            if J['weight_sha256'] != wsha: continue
            key = (Fr(J['a']), Fr(J['b']), Fr(J['theta']))
            d = per.setdefault(key, {'chunk': {}, 'sub': {}})
            if J['kind'] == 'chunk':
                d['chunk'][tuple(J['id'])] = J
            else:
                d['sub'][(tuple(J['id']), tuple(J['nsub']), tuple(J['sub']))] = J
    bins = []
    for (a, b, th), d in per.items():
        U1, U2, grid = xa_cert.chunks(a, b)
        ok = True; leaves = 0; worst = None; nsubbed = 0
        for (u1, u2, zx, zy, r, cid) in grid:
            J = d['chunk'].get(cid)
            if J is not None and _geo_ok(J, (u1, u2, zx, zy, r), th):
                leaves += J['leaves']; w = Fr(J['worst']); worst = w if worst is None else min(worst, w)
                continue
            nsubs = set(k[1] for k in d['sub'] if k[0] == cid)
            good = False
            for ns in nsubs:
                sub = xa_cert.subchunks(u1, u2, zx, zy, r, *ns)
                recs = [d['sub'].get((cid, ns, sid)) for (_, _, _, _, _, sid) in sub]
                if all(R is not None and _geo_ok(R, s[:5], th) for R, s in zip(recs, sub)):
                    good = True; nsubbed += 1
                    leaves += sum(R['leaves'] for R in recs)
                    w = min(Fr(R['worst']) for R in recs); worst = w if worst is None else min(worst, w)
                    break
            if not good:
                ok = False; break
        if ok:
            bins.append((a, b, th, leaves, worst, nsubbed))
    return bins

def curve(bins):
    bins = sorted(bins)
    top = Fr(0)
    for (a, b, th, *_) in bins:
        if a > top: break
        top = max(top, b)
    return bins, top

def Lam(bins, y):
    if y == 0:
        return min(b[2] for b in bins if b[0] == 0)
    return min(b[2] for b in bins if b[0] < y)

def bound(bins, top, y):
    if y == 'R64' or y <= ONE64_DEG_LO:
        return Fr(0)
    assert y <= top
    return max(Fr(0), 1 - Lam(bins, y))

TSTAR = {3: Fr(1746, 100), 4: Fr(25, 2), 5: Fr(1118, 100), 6: Fr(52, 5), 7: Fr(10), 8: Fr(39, 4), 9: Fr(19, 2)}

def main():
    Tz = Fr(25, 2)
    zok, (g, l, sig) = zone_admissible(Tz)
    print(f'T_z = 25/2 admissible: {zok} (g-s = {float(g - S):.5f}, l-2h = {float(l - 2 * H):.5f}, 2sig^2 = {float(2 * sig * sig):.5f});  WB-A numerics: {wba_ok()}')
    assert zok and wba_ok()
    override = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else None
    curves = {}
    for nm in ('WA', 'WB'):
        bins = own_bins(nm)
        if override and nm in override:
            bins = [(Fr(a), Fr(b), Fr(t), 0, Fr(t), 0) for (a, b, t) in override[nm]]
        bins, top = curve(bins)
        curves[nm] = (bins, top)
        print(f'{nm}: {len(bins)} own-certified bins, contiguous coverage [0, {top}] deg, '
              f'{sum(b[3] for b in bins)} leaves')
    spec = json.load(open(os.path.join(PROD, 'spec_ZB.json')))
    nok = 0; nbold = 0; miny1 = None; results = []
    for o in spec['orthants']:
        nm = o['weight']; bins, top = curves[nm]
        gen = [Fr(v) for v in o['gen']]
        tail = 'R64' if o['tail'] == '1/64rad' else Fr(o['tail'])
        ys = (gen + [tail] * 17)[:17]
        assert all(gen[i] >= gen[i + 1] for i in range(len(gen) - 1))
        jstar = sum(1 for y in ys if y != 'R64' and y > Tz)
        cover = gen[0] <= top
        tot = sum(bound(bins, top, y) for y in ys[:min(17, 9 + jstar)]) if cover else None
        ok = cover and tot < 1
        nok += ok
        k = len(gen) if tail == 'R64' else None
        cube = TSTAR.get(k, Fr(19, 2)) if k is not None else Fr(19, 2)
        bold = gen[0] > max(cube, Fr(19, 2))
        nbold += bold
        miny1 = gen[0] if miny1 is None else min(miny1, gen[0])
        results.append((nm, [str(v) for v in gen], str(o['tail']), jstar, None if tot is None else float(tot), ok, bold))
        print(f"  [{nm}] gen {','.join(str(v) for v in gen)} tail {o['tail']}: j*={jstar} deficit sum "
              f"{'n/a' if tot is None else f'{float(tot):.6f}'} -> {'EXCLUDED' if ok else 'NOT PROVED'}; new vs run-03 cubes: {bold}")
    print(f'orthants excluded: {nok}/{len(spec["orthants"])}; not contained in a run-03 cube (Z95, K3..K8): {nbold}; min y_1 = {miny1} (> 9: {miny1 > 9})')
    print('XA PROFILE: ALL EXCLUDED' if nok == len(spec['orthants']) else 'XA PROFILE: SOME NOT PROVED')

if __name__ == '__main__':
    main()
