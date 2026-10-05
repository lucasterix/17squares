"""Negativkontrollen für Zertifikate mit Regel-Bahnen (F/schranke).  usage: python3 tools/neg_controls.py CERT.json
Erzeugt veränderte Kopien unter certs/neg_*.json und prüft sie mit tools/verify_classprofile_rules.py.
Erwartet: (1) Budget-1 -> abgelehnt; (2) nicht schneidende Masken -> abgelehnt; (3) unvollständige Regel-Bahn ->
abgelehnt; (4) Regel-Bilder vertauscht/Sites verschoben -> abgelehnt; (5) alle Zusatz-Regelgewichte 0 (Budget neu
gerechnet) -> FAIL (Regeln sind für den Ausschluss nötig); (6) Original -> PASS."""
import os, sys, json, copy, subprocess
SDIR = os.environ['S']
src = sys.argv[1]
c0 = json.load(open(src))
base = json.load(open(os.path.join(os.environ['KLEDDAMAG_SRC'], '..', 'certificate.json')))
nbt = len(base['threshold_orbits'])


def budget(c):
    D = c['coordinate_denominator']
    b = 0
    for x, y, w in c['point_orbits']:
        LD = 46130000000
        orb = {(a, bb) for u, v in ((x, y), (y, x)) for a in (u, LD - u) for bb in (v, LD - v)}
        b += w * len(orb)
    for e in c['threshold_orbits']:
        rules = e.get('winning_masks', ()); k = e.get('threshold', 2)
        coeff = e.get('coefficients', [1] * len(e['sets'][0]))
        b += e['weight'] * len(e['sets']) * (1 if rules else sum(coeff) // k)
    return b


def run(tag, c):
    p = os.path.join(SDIR, 'certs', 'neg_%s.json' % tag)
    json.dump(c, open(p, 'w'))
    r = subprocess.run([sys.executable, os.path.join(SDIR, 'tools', 'verify_classprofile_rules.py'), p,
                        os.path.join(os.environ['KLEDDAMAG_SRC'], '..', 'certificate.json')], capture_output=True, text=True)
    if r.stdout.strip().startswith('{'):
        st = json.loads(r.stdout); res = '%s (Überschuss %d)' % (st['status'], st['surplus'])
    else:
        res = 'ABGELEHNT: ' + (r.stderr.strip().splitlines()[-1] if r.stderr.strip() else '?')
    print('%-28s %s' % (tag, res), flush=True)
    os.remove(p)


extra = [j for j in range(nbt, len(c0['threshold_orbits'])) if c0['threshold_orbits'][j]['weight'] > 0]
j1 = extra[0]
# (1) Budget - 1
c = copy.deepcopy(c0); c['budget_units'] -= 1; run('budget_minus_1', c)
# (2) nicht schneidende Masken: aus 2-aus-3 (Schwelle) eine Intersecting-Regel mit disjunkten Masken {0},{1}
c = copy.deepcopy(c0); e = c['threshold_orbits'][j1]; e.pop('coefficients', None); e['threshold'] = 1; e['winning_masks'] = [1, 2]
c['budget_units'] = budget(c); run('masks_disjoint', c)
# (3) unvollständige Bahn: ein Bild entfernt
c = copy.deepcopy(c0); e = c['threshold_orbits'][j1]; e['sets'] = e['sets'][:-1]; c['budget_units'] = budget(c); run('orbit_incomplete', c)
# (4) Site eines Bildes ersetzt (Bahn nicht mehr D4-konsistent)
c = copy.deepcopy(c0); e = c['threshold_orbits'][j1]; s = e['sets'][1]; s[0] = (s[0] + 1) % 1000; c['budget_units'] = budget(c); run('image_site_moved', c)
# (5) alle Zusatz-Regelgewichte 0, Budget neu
c = copy.deepcopy(c0)
for j in range(nbt, len(c['threshold_orbits'])):
    c['threshold_orbits'][j]['weight'] = 0
c['budget_units'] = budget(c); run('rule_weights_zero', c)
# (6) Original
run('original', copy.deepcopy(c0))
