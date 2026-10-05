"""Band-Profil-Kind um eine echte Konfiguration (F/schranke, 02.10.2026).

usage: source env.sh; python3 tools/profile_child.py --classes NODE.json --census REC.jsonl --shadow SHADOW.json --out CHILD.json
       [--cuts 11.8,20,28,36,41] [--only NAME,NAME,...]
Die Konfiguration des e3-Zensus (conf_from_record, unrundet) wird den Klassen des Knotens zugeordnet (sb3 subnode.match,
wie tools/carve_step.py).  Jede Klasse wird in die Neigungsbänder ihrer Quadrate zerlegt (Bandgrenzen --cuts in Grad,
Kettenschritt k = floor(tan(θ/2)·6000)): liegen alle Quadrate einer Klasse in einem Band, wird ihr Intervall [k0, k1) auf
dieses Band verengt, sonst entstehen Band-Unterklassen mit den passenden Anzahlen.  Das Ergebnis ist ein gültiger Teilknoten
(Kette gewöhnlicher gebundener Neigungsteilungen), der die Konfiguration enthält.  Ausgabe: Klassenliste (JSON) und eine
Zeile 'PROFILE {...}' mit der Zuordnung.
--only (02.10. 23:25): nur diese Klassen verengen, alle anderen unverändert (Probe: welche Klassen tragen die Mischung?);
'name*' = alle Klassen mit diesem Präfix.
"""
import os, sys, json, math, argparse
from fractions import Fraction as F
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code'))
sys.path.insert(0, os.path.join(SDIR, 'burns', 'src', 'g1', 'sb3', 'code'))
sys.path.insert(0, os.path.join(SDIR, 'burns', 'src', 'e3', 'code'))
sys.path.insert(0, os.path.join(SDIR, 'burns', 'src', 'e3', 'vendor', 'np'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--classes', required=True); ap.add_argument('--census', required=True); ap.add_argument('--shadow', required=True)
    ap.add_argument('--out', required=True); ap.add_argument('--cuts', default='11.8,20,28,36,41')
    ap.add_argument('--only', default='')
    a = ap.parse_args()
    import subnode, e3_minL as M
    from common import load_shadow
    classes = json.load(open(a.classes))
    rec = json.loads(open(a.census).read().strip().splitlines()[-1])
    _, sqs = load_shadow(a.shadow)
    confT = M.conf_from_record(classes, rec, sqs)
    conf = []
    for x, y, th in confT:
        r = math.radians(th)
        conf.append((F(repr(float(x))), F(repr(float(y))), F(repr(math.cos(r))), F(repr(math.sin(r)))))
    m = subnode.match(conf, classes)
    if m is None:
        print('PROFILE ' + json.dumps(dict(status='nomatch'))); return
    cuts = [int(math.tan(math.radians(float(d)) / 2) * 6000) for d in a.cuts.split(',')]
    edges = [0] + cuts + [2486]
    ks = {}
    for k, i, ims in m:
        kk = int(math.floor(ims[0][3] * 6000))
        ks.setdefault(k, []).append(kk)
    out = []; prof = []
    only = set(x for x in a.only.split(',') if x)
    for k, c in enumerate(classes):
        lst = sorted(ks.get(k, []))
        assert len(lst) == int(c['n']), (c.get('name'), lst, c['n'])
        nm = str(c.get('name'))
        if only and not any(nm == x or (x.endswith('*') and nm.startswith(x[:-1])) for x in only):
            out.append(dict(c)); prof.append((c.get('name'), int(c['n']), int(c['k0']), int(c['k1']))); continue
        bands = {}
        for kk in lst:
            b = max(j for j in range(len(edges) - 1) if edges[j] <= kk)
            bands[b] = bands.get(b, 0) + 1
        for b, cnt in sorted(bands.items()):
            y = dict(c)
            y['k0'] = max(int(c['k0']), edges[b]); y['k1'] = min(int(c['k1']), edges[b + 1])
            assert y['k0'] < y['k1'], (c, b)
            y['n'] = cnt
            if len(bands) > 1:
                y['name'] = '%s.b%d' % (c.get('name'), b)
            out.append(y)
            prof.append((y.get('name'), cnt, y['k0'], y['k1']))
    json.dump(out, open(a.out, 'w'))
    print('PROFILE ' + json.dumps(dict(status='ok', L_minus_T=rec.get('L_minus_T'), classes=prof)))


if __name__ == '__main__':
    main()
