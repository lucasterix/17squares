"""Testhilfe: gebundenes Klassenprofil-Zertifikat -> physisches Format mit gleicher Bedeutung (jede Klasse ein Stück mit
Vorzeichen +1, Bildgewichte = Bahngewicht); --mirror: zusätzlich je Klasse das Spiegelstück (T-x1, T-x0, Vorzeichen -1).
Bei D4-invarianten Gewichten sind die Klassenminima in beiden Fällen gleich denen des gebundenen Prüfers.
usage: tied_to_physical.py TIED_CERT.json OUT.json [--mirror]"""
import sys, json
from fractions import Fraction as F
c = json.load(open(sys.argv[1])); mirror = '--mirror' in sys.argv
LD = int(F(c['L']) * c['coordinate_denominator'])
T = F(c['target'])
def d4(x, y):
    return sorted({(a, b) for u, v in ((x, y), (y, x)) for a in (u, LD - u) for b in (v, LD - v)})
out = dict(type='physical_profile_v1', target=c['target'], A=c['A'], r_denominator=c['r_denominator'],
           coordinate_denominator=c['coordinate_denominator'], L=c['L'],
           point_orbits=[[x, y] for x, y, w in c['point_orbits']],
           point_image_weights=[[w] * len(d4(x, y)) for x, y, w in c['point_orbits']],
           threshold_orbits=[{k: v for k, v in e.items() if k != 'weight'} for e in c['threshold_orbits']],
           threshold_image_weights=[[e['weight']] * len(e['sets']) for e in c['threshold_orbits']],
           budget_units=c['budget_units'], profile=c['profile'],
           extra_point_orbits=c.get('extra_point_orbits', 0), extra_threshold_orbits=c.get('extra_threshold_orbits', 0), classes=[])
for cl in c['classes']:
    pieces = [dict(box=cl['box'], sign=1)]
    if mirror:
        x0, x1, y0, y1 = (F(v) for v in cl['box'])
        pieces.append(dict(box=[str(T - x1), str(T - x0), str(y0), str(y1)], sign=-1))
    out['classes'].append(dict(name=cl['name'], pieces=pieces, chain_start=cl['chain_start'], chain_end=cl['chain_end'], entries=cl['entries']))
json.dump(out, open(sys.argv[2], 'w'))
print('ok', len(out['classes']), 'Klassen', 'mit Spiegelstücken' if mirror else '')
