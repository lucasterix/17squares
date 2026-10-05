"""Export eines (ausschließenden) Wurzelzustands mit Punkt- UND Regel-Bahnen als Klassenprofil-Zertifikat (F/schranke).

usage: source env.sh; python3 tools/export_rules.py STATE.pkl OUT.json [scale=1e9]
Format = verify_classprofile-Format plus 'extra_threshold_orbits' = R:
  point_orbits    = Basis (exaktes Präfix) + K Zusatz-Punkt-Bahnen [X, Y, w] (CG-Punkte mit Gewicht, danach die neuen
                    Regel-Sites als Bahnen mit Gewicht 0);
  threshold_orbits= Basis (gleiche Struktur, neue Gewichte) + R Zusatz-Regel-Bahnen (sets als Site-Indizes in der
                    Reihenfolge von exact_general.expand, threshold, coefficients bzw. winning_masks, weight).
Gewichte: floor(w * scale) wie run_classprofile.export.  Klassen wie tbnb_certify.leaf_spec (Knotenreihenfolge).
"""
import os, sys, json, pickle
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools'))
from fractions import Fraction as F
import numpy as np
import rule_orbits as ro


def main():
    st_path, out = sys.argv[1], sys.argv[2]
    scale = int(float(sys.argv[3])) if len(sys.argv) > 3 else 10 ** 9
    import exact_class_verify as ev
    from interval_lp import make_intervals
    from bnb import T, THI
    st = pickle.load(open(st_path, 'rb'))
    w = np.asarray(st['vertex']['w'], float)
    base = json.load(open(os.path.join(os.environ['KLEDDAMAG_SRC'], '..', 'certificate.json')))
    NB = len(base['point_orbits']) + len(base['threshold_orbits'])
    cc = ev.integer_weights_from_orbits(base, w, scale)
    pts = list(st['cg_orbits']) + list(st.get('new_points', []))
    rules = list(st.get('rules', []))
    assert len(w) == NB + len(pts) + len(rules), ('Gewichtslänge', len(w), NB, len(pts), len(rules))
    LD = ro.LD
    sites = set()
    for x, y, _ in cc['point_orbits']:
        sites |= set(ro.d4_points(x, y))
    for j, orb in enumerate(pts):
        orb = sorted((int(a), int(b)) for a, b in orb)
        assert orb == ro.d4_points(*orb[0]), 'Punkt-Bahn nicht vollständig'
        assert not (set(orb) & sites), 'Punkt-Bahn trifft vorhandene Site'
        sites |= set(orb)
        cc['point_orbits'].append([orb[0][0], orb[0][1], int(np.floor(max(w[NB + j], 0.0) * scale))])
    n_rule_site_orbits = 0
    for spec in rules:
        for p in spec['native']:
            orb = ro.d4_points(int(p[0]), int(p[1]))
            if orb[0] in sites:
                assert set(orb) <= sites
                continue
            assert not (set(orb) & sites)
            sites |= set(orb); cc['point_orbits'].append([orb[0][0], orb[0][1], 0]); n_rule_site_orbits += 1
    points = []
    for x, y, _ in cc['point_orbits']:
        points += ro.d4_points(x, y)
    look = {p: i for i, p in enumerate(points)}
    assert len(look) == len(points)
    j0 = NB + len(pts)
    for r, spec in enumerate(rules):
        rs = dict(spec); rs['native'] = [tuple(int(v) for v in p) for p in spec['native']]
        reg = ro.SiteRegistry(points)
        ob = ro.to_orbit_native(rs, reg)
        assert len(reg.pts) == len(points), 'Regel-Site fehlt in den Punkt-Bahnen'
        sets = [[look[p] for p in im] for im in ob['native']]
        e = dict(sets=sets, threshold=int(ob['k']), weight=int(np.floor(max(w[j0 + r], 0.0) * scale)))
        if ob['masks']:
            e['winning_masks'] = [int(m) for m in ob['masks']]; e['threshold'] = 1
        else:
            co = list(ob['coeffs'])
            e['sets'] = [[v for _, v in sorted(zip(co, s_), key=lambda z: (-z[0], z[1]))] for s_ in sets]
            e['coefficients'] = co
        cc['threshold_orbits'].append(e)
    pts_x, pw, triggers, tw, D = ev.expand_noassert(cc)
    M = ev.budget_of(pts_x, pw, triggers, tw)
    A = ro.LNAT / ro.T
    width = F(st['width'])
    FULL = make_intervals(0, THI, F(1, 6000))
    classes = []
    for c in st['classes']:
        t0 = FULL[c['k0']]['a']; t1 = FULL[c['k1'] - 1]['b']
        entries = []
        for iv in make_intervals(F(t0), F(t1), width):
            t, B, H = ev.native_interval(iv['a'], iv['b'], A)
            entries.append([str(iv['a']), str(iv['b']), str(t), str(B)])
        classes.append(dict(name=c.get('name', 'c'), box=[str(F(v)) for v in c['box']], chain_start=str(t0), chain_end=str(t1),
                            entries=entries,
                            coverage='tied piece of root %s: every square of the class has a D4 image in this box with '
                                     'tan(theta/2) in [t0, t1]' % st['meta']['id']))
    cert = dict(description='root %s %s, rule-CG state %s' % (st['meta']['fam'], st['meta']['id'], os.path.basename(st_path)),
                target=str(T), A=str(A), r_denominator=10 ** 10, weight_scale=scale,
                base_certificate_sha256='280af3d46150ca990917d714d83ee73baf4e6c45a0563090bf35588fb22de6e5',
                coordinate_denominator=cc['coordinate_denominator'], L=cc['L'],
                point_orbits=cc['point_orbits'], threshold_orbits=cc['threshold_orbits'], budget_units=M,
                classes=classes, profile=[c['n'] for c in st['classes']],
                extra_point_orbits=len(pts) + n_rule_site_orbits, extra_threshold_orbits=len(rules))
    json.dump(cert, open(out, 'w'))
    print(json.dumps(dict(out=out, budget_units=M, extra_point_orbits=cert['extra_point_orbits'], rule_site_orbits=n_rule_site_orbits,
                          extra_threshold_orbits=len(rules), nonzero_rule_weights=int(sum(1 for e in cc['threshold_orbits'][len(base['threshold_orbits']):] if e['weight'])),
                          profile=cert['profile'])))


if __name__ == '__main__':
    main()
