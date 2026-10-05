"""Orbitsystem = Basis (Kleddamag 4,66001) + Punkt-Bahnen (nativ) + Regel-Bahnen (nativ), F/schranke 01.10.2026.

Reihenfolge der Spalten: Basisbahnen (wie kopt.orbits_from_cert), dann die Punkt-Bahnen in Listenreihenfolge (wie
tbnb_cg.ext_system), dann die Regel-Bahnen.  Site-Koordinaten in T-Einheiten exakt aus den nativen Ganzzahlen
(x_T = X / (D A)), wie ext_system.  Neue Sites werden hinten angehängt (rule_orbits.SiteRegistry).
"""
import os, json
import numpy as np
import rule_orbits as ro

_BASE = {}


def base_native():
    """native Koordinaten der Basis-Sites in der Reihenfolge von kload/expand (gecacht)."""
    if 'pts' not in _BASE:
        from exact_general import expand
        c = json.load(open(os.path.join(os.environ['KLEDDAMAG_SRC'], '..', 'certificate.json')))
        points, weights, triggers, tw, D = expand(c)
        assert D == ro.D
        _BASE['pts'] = [tuple(p) for p in points]
    return _BASE['pts']


def build_system(S_base, point_orbits, rule_specs, keep=None):
    """point_orbits: Liste nativer D4-Bahnen [[X, Y], ...]; rule_specs: Liste dict(native=[(X,Y),...], kind, k, coeffs, masks).
    Gibt (OrbitSystem, Liste der Regel-Bahn-dicts mit 'native'/'rule', Registry) zurück."""
    from kopt import OrbitSystem
    bn = base_native()
    assert len(bn) == len(S_base.xy)
    reg = ro.SiteRegistry(bn)
    orbs = list(S_base.orbits)
    for orb in point_orbits:
        ims = []
        for p in orb:
            p = (int(p[0]), int(p[1]))
            assert p not in reg.idx, 'Punkt-Bahn trifft vorhandene Site'
            ims.append((reg.get(p),))
        orbs.append(dict(kind='pt', images=ims, k=1, coeffs=(1,), masks=(), budget=1, extra=True))
    rob = []
    for spec in rule_specs:
        ob = ro.to_orbit_native(spec, reg)
        assert ob is not None
        rob.append(ob)
        orbs.append({k: ob[k] for k in ('kind', 'images', 'k', 'coeffs', 'masks', 'budget')})
    xy = np.vstack([S_base.xy, reg.new_xy()]) if len(reg.pts) > reg.n0 else S_base.xy.copy()
    if keep is not None:
        # Spaltenpool (03.10., tools/rulecg.py RR_POOL=1): LP-System nur aus den Bahnen keep (Indizes der vollen
        # Reihenfolge Basis | Punkte | Regeln); S.full_index bildet die LP-Spalten auf die volle Reihenfolge ab
        keep = np.asarray(sorted(set(int(i) for i in keep)), dtype=np.int64)
        S = OrbitSystem(xy, [orbs[i] for i in keep])
        S.full_index = keep; S.K_full = len(orbs)
    else:
        S = OrbitSystem(xy, orbs)
    # SHADOW_LIB (03.10. ≈ 06:50, NUMERISCH): Strahl-Schatten in Zeilen und Sweep (tools/shadow/shadow_sys.py).  Nur für
    # LP-Läufe setzen; Export und exakte Prüfer bauen ihre Systeme selbst und kennen (noch) keine Schatten.
    if os.environ.get('SHADOW_LIB'):
        import sys as _sys
        _sys.path.insert(0, os.path.join(os.environ['S'], 'tools', 'shadow'))
        if os.environ.get('SHADOW_KIND', 'corner') == 'corner':
            from shadow_sys2 import install as _sh_install
        else:
            from shadow_sys import install as _sh_install
        _sh_install(S, float(os.environ.get('SHADOW_L', '4.675530093604551')), os.environ['SHADOW_LIB'])
    return S, rob, reg
