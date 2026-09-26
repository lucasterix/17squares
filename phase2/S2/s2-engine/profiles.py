"""
Wave-1 angle profiles (signed angles in ONE fixed D4 normal form: every angle folded to (-45,45];
the whole profile may be replaced by its mirror image a -> -a, which is D4-equivalent).
Anchors: each profile's own float optimum = LP optimum (min L, fixed angles, face assignment of
max slack) started from the catalogue configuration with angles snapped to the profile.
run: python profiles.py   -> profiles.json
"""
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import mpmath as mp
from engine import Profile, polish_L, verify_packing, fold90

WS = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
mp.mp.dps = 40


def e1_angles():
    d = json.load(open(WS + '/phase1/shared/e1_exact.json'))
    t0 = mp.mpf(d['t0_float'])
    num = [int(c) for c in json.loads(d['W_num_desc'])] if isinstance(d['W_num_desc'], str) else d['W_num_desc']
    den = int(d['W_den'])
    w = mp.mpf(0)
    for c in num:
        w = w * t0 + c
    w = w / den
    th0 = 2 * mp.atan(t0) * 180 / mp.pi
    th7 = 2 * mp.atan(w) * 180 / mp.pi
    return float(th0), float(th7), d['U_float']


def load_configs():
    """all 17-square configurations: (L, [x], [y], [angle_deg], source)"""
    out = []
    d = json.load(open(WS + '/work/probe-structure/basins_all.json'))
    for k, b in enumerate(d):
        sq = b['sq']
        out.append((b['L'], [s[0] for s in sq], [s[1] for s in sq], [math.degrees(s[2]) for s in sq],
                    'work/probe-structure/basins_all.json[%d]' % k))
    for k, line in enumerate(open(WS + '/phase1/C/catalogue.jsonl')):
        r = json.loads(line)
        X = r['X']; n = 17
        out.append((r['L'], X[:n], X[n:2 * n], [math.degrees(a) for a in X[2 * n:3 * n]],
                    'phase1/C/catalogue.jsonl line %d' % (k + 1)))
    return out


def snap(angles, classes):
    """assign each square to the nearest class angle (mod 90)"""
    res = []
    for a in angles:
        best = min(classes, key=lambda c: abs(fold90(a - c)))
        res.append((best, abs(fold90(a - best))))
    return res


def anchor(target, Lref, configs, name, tolL=2e-6):
    """target: dict class_angle -> multiplicity.  returns best anchor record."""
    classes = list(target.keys())
    best = None
    tried = 0
    for (L, xs, ys, angs, src) in configs:
        if abs(L - Lref) > tolL:
            continue
        # try both mirror images (a -> -a with x -> y swap keeps the configuration valid)
        for mirror in (False, True):
            if mirror:
                a2 = [-a for a in angs]; X = ys; Y = xs
            else:
                a2 = angs; X = xs; Y = ys
            sn = snap(a2, classes)
            lab = [s[0] for s in sn]
            ms = {c: lab.count(c) for c in classes}
            if ms != target:
                # reassign the worst-fitting squares to fix multiplicities (rattlers)
                over = {c: ms[c] - target[c] for c in classes}
                order = sorted(range(17), key=lambda i: -sn[i][1])
                lab = list(lab)
                for i in order:
                    c = lab[i]
                    if over[c] > 0:
                        need = [cc for cc in classes if over[cc] < 0]
                        if not need:
                            break
                        cc = min(need, key=lambda z: abs(fold90(a2[i] - z)))
                        lab[i] = cc; over[c] -= 1; over[cc] += 1
                if any(v != 0 for v in over.values()):
                    continue
            tried += 1
            pr = Profile(lab, Lref + 0.01, name)
            xv = np.array(list(X) + list(Y))
            Lp, xp = polish_L(pr, xv)
            if Lp is None:
                continue
            pr2 = Profile(lab, Lp + 1e-12, name)
            ov, cont = verify_packing(pr2, xp)
            if ov > 1e-7 or cont > 1e-7:
                continue
            rec = dict(L_anchor=float(Lp), source=src, mirror=mirror, labels=[float(v) for v in lab],
                       overlap=float(ov), container=float(cont), maxsnap_deg=float(max(s[1] for s in sn)))
            if best is None or Lp < best['L_anchor'] - 1e-12:
                best = rec
    if best is not None:
        best['configs_tried'] = tried
    return best


def main():
    th0, th7, Ustr = e1_angles()
    U = 4.675530093604550951634
    a_blk = fold90(th0)
    a7 = fold90(th7)
    print('E1 exact angles: theta0=%.12f (folded %.12f), theta7=%.12f (folded %.12f)' % (th0, a_blk, th7, a7))
    configs = load_configs()
    P = {}
    P['E1'] = dict(target={0.0: 10, a_blk: 6, a7: 1}, Lref=U,
                   src='phase1/shared/e1_exact.json (t0, W); block 6 x theta0-90, square 7 x theta7, rattler 9 axis')
    P['Burns'] = dict(target={0.0: 11, 39.631881: 6}, Lref=4.677648294965,
                      src='basins_all.json / catalogue.jsonl entries with L=4.6776483 (angle 39.631881 deg from basins_all)')
    P['cross'] = dict(target={0.0: 16, 45.0: 1}, Lref=4 + 1 / math.sqrt(2),
                      src='construction 12 frame squares + s(5) pattern; catalogue entries L=4.7071068')
    P['S007'] = dict(target={0.0: 9, 41.92759: 6, 37.409828: 1, 21.600961: 1}, Lref=4.68168951856181,
                     src='basins_all.json entry L=4.68168951856181 (9 axis variant)')
    P['T4'] = dict(target={0.0: 13, 34.3204: 2, -34.3204: 2}, Lref=4.728581299705439,
                   src='basins_all.json best entry with exactly 4 tilts > 25 deg (optional <=5-tilt profile)')
    # refine Burns / S007 / T4 class angles from the catalogue (full double precision):
    # class angle := mean of the source angles within 1e-5 deg of the rounded value
    out = {}
    for name, spec in P.items():
        if name in ('Burns', 'S007', 'T4'):
            newt = {}
            for c, m in spec['target'].items():
                if c == 0.0:
                    newt[c] = m; continue
                vals = []
                for (L, xs, ys, angs, src) in configs:
                    if abs(L - spec['Lref']) > 2e-6:
                        continue
                    for a in angs:
                        for sg in (1, -1):
                            f = fold90(sg * a)
                            if abs(f - c) < 1e-5:
                                vals.append(f)
                newt[float(np.median(vals)) if vals else c] = m
                spec.setdefault('refined', {})[str(c)] = (float(np.median(vals)) if vals else None, len(vals))
            spec['target'] = newt
        rec = anchor(spec['target'], spec['Lref'], configs, name)
        prof = []
        for c, m in spec['target'].items():
            prof += [c] * m
        out[name] = dict(angles_deg=prof, multiset={repr(k): v for k, v in spec['target'].items()},
                         L_ref=spec['Lref'], source=spec['src'], anchor=rec, refined=spec.get('refined'))
        print(name, 'anchor', None if rec is None else (rec['L_anchor'], rec['source'], rec['mirror'], rec['maxsnap_deg'], rec['configs_tried']), flush=True)
    # Trump n=11
    src = json.load(open(os.path.join(HERE, 'scratch', 'trump11_src.json')))
    X = src['X']; n = 11
    angs = [fold90(math.degrees(a)) for a in X[2 * n:3 * n]]
    tilt = float(np.mean([a for a in angs if abs(a) > 20]))
    lab = [0.0 if abs(a) < 20 else tilt for a in angs]
    pr = Profile(lab, 3.9, 'trump11')
    Lp, xp = polish_L(pr, np.array(X[:n] + X[n:2 * n]))
    ov, cont = verify_packing(Profile(lab, Lp + 1e-12, 't'), xp)
    out['Trump11'] = dict(angles_deg=[0.0] * 6 + [tilt] * 5, multiset={'0.0': 6, str(tilt): 5},
                          L_ref=src['Lpol'], source='phase1/C/runs/cal11*_w0.jsonl (%s), Trump s11=3.877083590' % src['src'],
                          anchor=dict(L_anchor=float(Lp), overlap=float(ov), container=float(cont)))
    print('Trump11 tilt %.10f anchor %.12f' % (tilt, Lp))
    out['_meta'] = dict(U=U, E1_theta0_deg=th0, E1_theta7_deg=th7,
                        normal_form='angles folded to (-45,45]; profile up to global mirror a->-a')
    json.dump(out, open(os.path.join(HERE, 'profiles.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
