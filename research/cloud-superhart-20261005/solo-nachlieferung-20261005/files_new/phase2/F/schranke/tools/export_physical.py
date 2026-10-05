"""Export eines physischen Rahmen-LP (analysis/phys/tools/physical_frame_lp.py, Zustand state/<tag>.pkl) als
physisches Profil-Zertifikat für tools/verify_physical_profile.py und code/verify_physical.js (F/schranke, 05.10.2026).

usage: S=<phys-Ordner> python3 tools/export_physical.py PHYS_STATE.pkl OUT.json [scale=1e9]
Bahnsystem wie tools/export_rules.py (Basis-Präfix, Zusatz-Punktbahnen der Quelle, Regel-Site-Bahnen, Zusatz-Regelbahnen); die
Gewichte des physischen LP gehören zu einzelnen BILDERN (parents [oi, j]: Bahn oi des gebundenen Quellsystems, Bild j; j = -1
alle Bilder) und werden je Bild auf floor(w * scale) gerundet.  Bild-Zuordnung über die nativen Koordinaten der Sites (Punkte)
bzw. die Koeffizient-Site-Paare (gewichtete Schwellen) und die Site-Reihenfolge (schneidende Masken).  Klassen: die exakten
physischen Stücke (sourceclasses, Box + Spiegelkennung -> Vorzeichen) mit der Winkelkette der zugehörigen gebundenen Klasse.
Nur Export; die Gültigkeit prüfen allein die Prüfer."""
import os, sys, json, pickle
from fractions import Fraction as F
import numpy as np
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools'))
import rule_orbits as ro


def main():
    ph_path, out = sys.argv[1], sys.argv[2]
    scale = int(float(sys.argv[3])) if len(sys.argv) > 3 else 10 ** 9
    import tbnb, sysbuild
    import exact_class_verify as ev
    from interval_lp import make_intervals
    from bnb import T, THI
    ph = pickle.load(open(ph_path, 'rb'))
    st = pickle.load(open(ph['source'], 'rb'))
    fam = st['meta']['fam']
    tbnb.init_worker(os.path.join(SDIR, 'data', 'tbnb_' + fam))
    pts = list(st['cg_orbits']) + list(st.get('new_points', [])); rules = list(st.get('rules', []))
    S, rob, reg = sysbuild.build_system(tbnb.G['S'], pts, rules)
    native = [tuple(int(v) for v in p) for p in reg.pts]
    assert len(native) == len(S.xy), ('Sites', len(native), len(S.xy))
    base = json.load(open(os.path.join(os.environ['KLEDDAMAG_SRC'], '..', 'certificate.json')))
    NBP = len(base['point_orbits']); NBT = len(base['threshold_orbits']); NB = NBP + NBT
    assert len(S.orbits) == NB + len(pts) + len(rules), ('Bahnen', len(S.orbits), NB, len(pts), len(rules))
    # --- Bahnlisten des Zertifikats (wie export_rules)
    point_orbits = [[x, y] for x, y, _ in base['point_orbits']]
    threshold_orbits = [{k: v for k, v in e.items() if k != 'weight'} for e in base['threshold_orbits']]
    sites = set()
    for x, y in point_orbits:
        sites |= set(ro.d4_points(x, y))
    for orb in pts:
        orb = sorted((int(a), int(b)) for a, b in orb)
        assert orb == ro.d4_points(*orb[0]) and not (set(orb) & sites)
        sites |= set(orb); point_orbits.append([orb[0][0], orb[0][1]])
    n_rule_site = 0
    for spec in rules:
        for p in spec['native']:
            orb = ro.d4_points(int(p[0]), int(p[1]))
            if orb[0] in sites:
                assert set(orb) <= sites
                continue
            assert not (set(orb) & sites)
            sites |= set(orb); point_orbits.append([orb[0][0], orb[0][1]]); n_rule_site += 1
    cpoints = []
    for x, y in point_orbits:
        cpoints += ro.d4_points(x, y)
    look = {p: i for i, p in enumerate(cpoints)}
    for spec in rules:
        rs = dict(spec); rs['native'] = [tuple(int(v) for v in p) for p in spec['native']]
        r2 = ro.SiteRegistry(cpoints)
        ob = ro.to_orbit_native(rs, r2)
        sets = [[look[p] for p in im] for im in ob['native']]
        e = dict(sets=sets, threshold=int(ob['k']))
        if ob['masks']:
            e['winning_masks'] = [int(m) for m in ob['masks']]; e['threshold'] = 1
        else:
            co = list(ob['coeffs'])
            e['sets'] = [[v for _, v in sorted(zip(co, s_), key=lambda z: (-z[0], z[1]))] for s_ in sets]
            e['coefficients'] = co
        threshold_orbits.append(e)
    # --- Bild-Schlüssel des Zertifikats -> (Art, Bahn, Bild)
    key2img = {}
    for e, (x, y) in enumerate(point_orbits):
        for i, p in enumerate(ro.d4_points(x, y)):
            key2img[('pt', p)] = ('pt', e, i)
    for g, ent in enumerate(threshold_orbits):
        co = ent.get('coefficients', [1] * len(ent['sets'][0]))
        for i, s_ in enumerate(ent['sets']):
            nat = [cpoints[v] for v in s_]
            if ent.get('winning_masks'):
                k = ('mask', tuple(nat), tuple(sorted(int(m) for m in ent['winning_masks'])))
            else:
                k = ('thr', int(ent.get('threshold', 2)), tuple(sorted((-c, p) for c, p in zip(co, nat))))
            # gleiche Regel in zwei Bahnen (Doppelimport): Gewichte addieren sich linear auf dem ersten Bild (Ladung und Budget)
            key2img.setdefault(k, ('thr', g, i))
    # Zuordnung Quellbahn oi -> Zertifikatsbahn (für j = -1)
    def lp_key(ob, im):
        nat = [native[s] for s in im]
        if ob['kind'] == 'pt':
            return ('pt', nat[0])
        if ob.get('masks'):
            return ('mask', tuple(nat), tuple(sorted(int(m) for m in ob['masks'])))
        return ('thr', int(ob['k']), tuple(sorted((-c, p) for c, p in zip(ob['coeffs'], nat))))
    piw = [[0] * len(ro.d4_points(x, y)) for x, y in point_orbits]
    tiw = [[0] * len(e['sets']) for e in threshold_orbits]
    w = np.asarray(ph['vertex']['w'], float)
    assert len(w) == len(ph['parents'])
    nmiss = 0
    for col, (oi, j) in enumerate(ph['parents']):
        wi = int(np.floor(max(w[col], 0.0) * scale))
        if wi == 0:
            continue
        assert oi >= 0, 'Wandpunkt-Spalten werden nicht exportiert'
        ob = S.orbits[oi]
        ims = ob['images'] if j == -1 else [ob['images'][j]]
        for im in ims:
            k = lp_key(ob, im)
            if k not in key2img:
                nmiss += 1; continue
            kind, e, i = key2img[k]
            (piw if kind == 'pt' else tiw)[e][i] += wi
    assert nmiss == 0, ('Bilder ohne Zuordnung', nmiss)
    pw_all = []; tw_all = []
    for x in piw:
        pw_all += x
    cc = dict(base); cc['point_orbits'] = [[x, y, 0] for x, y in point_orbits]
    cc['threshold_orbits'] = [dict(e, weight=0) for e in threshold_orbits]; cc['budget_units'] = 0
    pts_x, _, triggers, _, D = ev.expand_noassert(cc)
    for x in tiw:
        tw_all += x
    M = ev.budget_of(pts_x, pw_all, triggers, tw_all)
    # --- Klassen
    A = ro.LNAT / ro.T
    width = F(st['width'])
    FULL = make_intervals(0, THI, F(1, 6000))
    tied = st['classes']
    def tied_chain(name, parent):
        if parent is not None:
            c = tied[parent]
        else:
            base_name = 'corner' if name.startswith('corner') else 'mid' if name.startswith('mid') else None
            cand = [c for c in tied if c['name'] == base_name]
            assert len(cand) == 1, ('gebundene Klasse für', name)
            c = cand[0]
        return c['k0'], c['k1']
    classes = []
    for sc in ph['sourceclasses']:
        k0, k1 = tied_chain(sc['name'], sc.get('parent'))
        t0 = FULL[k0]['a']; t1 = FULL[k1 - 1]['b']
        entries = []
        for iv in make_intervals(F(t0), F(t1), width):
            t, B, H = ev.native_interval(iv['a'], iv['b'], A)
            entries.append([str(iv['a']), str(iv['b']), str(t), str(B)])
        pieces = [dict(box=[str(F(v)) for v in pc[:4]], sign=(-1 if pc[4] else 1)) for pc in sc['pieces']]
        classes.append(dict(name=sc['name'], pieces=pieces, chain_start=str(t0), chain_end=str(t1), entries=entries))
    rep = ph['report']
    cert = dict(type='physical_profile_v1',
                description='physical profile %s of tied node %s %s (state %s), wall counts %s' % (os.path.basename(ph_path), fam, st['meta']['id'],
                             os.path.basename(ph['source']), '-'.join(str(v) for v in rep.get('counts') or ())),
                target=str(T), normalized_target=str(T), A=str(A), r_denominator=10 ** 10, weight_scale=scale,
                base_certificate_sha256='280af3d46150ca990917d714d83ee73baf4e6c45a0563090bf35588fb22de6e5',
                coordinate_denominator=base['coordinate_denominator'], L=base['L'],
                point_orbits=point_orbits, point_image_weights=piw, threshold_orbits=threshold_orbits, threshold_image_weights=tiw,
                budget_units=M, classes=classes, profile=[sc['n'] for sc in ph['sourceclasses']],
                extra_point_orbits=len(point_orbits) - NBP, extra_threshold_orbits=len(threshold_orbits) - NBT,
                source_node=dict(fam=fam, id=st['meta']['id'], tied_classes=tied, wall_counts=rep.get('counts')))
    json.dump(cert, open(out, 'w'))
    print(json.dumps(dict(out=out, budget_units=M, extra_point_orbits=cert['extra_point_orbits'], extra_threshold_orbits=cert['extra_threshold_orbits'],
                          nonzero_point_images=sum(1 for x in piw for v in x if v), nonzero_rule_images=sum(1 for x in tiw for v in x if v),
                          profile=cert['profile'], classes=[(c['name'], len(c['pieces'])) for c in classes])))


if __name__ == '__main__':
    main()
