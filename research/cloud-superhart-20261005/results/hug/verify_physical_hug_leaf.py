"""Blattprüfer 'physisches Hug-Blatt' (Cloud-Lauf 06.10.2026; Beweis HUG_PHYSISCHES_BLATT_BEWEIS.md).  EXAKT.

Prüft für einen gebundenen Knoten N (Klassen als JSON wie im Baum) und ein Manifest der Wandfall-Zertifikate:
 1. Struktur von N (§1): genau eine Klasse 'corner…' (n = 3, Box in [0,D]^2), genau eine Klasse hugL/hugR (n = 1, Box in
    [4/5,6/5]x[0,D] bzw. [T-6/5,T-4/5]x[0,D]), Klassen 'mid…' alle mit Box genau [6/5,T-6/5]x[0,D], übrige Klassen 'int…',
    alle mit signs = [1].
 2. Fallliste (§3e): eigene Aufzählung aller Matrizen m (Zeilen = Mid-Klassen, Spalten = Wände B,R,T,L) mit Zeilensummen n_j
    und Spaltensummen <= Kapazität (hugL (2,2,2,3), hugR (2,3,2,2)); die Fälle des Manifests sind genau diese, ohne Doppel.
 3. Je Fall: die Klassen des Zertifikats sind GENAU das Profil P_m(N) (§4) als Mehrmenge (Stücke mit Vorzeichen, Kettenbereich,
    Zahl), und source_node.wall_counts des Zertifikats ist m.
 4. Je Fall: Python- (verify_physical_profile.py) und JS-Bericht (verify_physical.js) PASS, SHA-256 beider Berichte gleich der
    Zertifikatdatei, gleicher Überschuss und gleiche Klassenminima.
usage: verify_physical_hug_leaf.py NODE_CLASSES.json CHAIN.json MANIFEST.json [OUT.json]
  MANIFEST.json: {"cases": [{"counts": {mid-Klasse: [B,R,T,L]}, "cert": Pfad, "py": Pfad, "js": Pfad}, ...]}
  (Pfade relativ zum Manifest).  CHAIN.json: {"full": [[a, b], ...]} (Baumkette, Bruch-Strings)."""
import sys, os, json, hashlib, itertools
from fractions import Fraction as F
T = F(4675530093604551, 10 ** 15); D = F(4, 5); W6 = F(6, 5)


def rot(b):
    x0, x1, y0, y1 = b
    return (T - y1, T - y0, x0, x1)


def eight(b):
    pos = []; cur = tuple(b)
    for _ in range(4):
        pos.append(cur); cur = rot(cur)
    return [(p, 1) for p in pos] + [((T - p[1], T - p[0], p[2], p[3]), -1) for p in pos]


def canon(pieces):
    return sorted([[str(F(v)) for v in b], s] for b, s in pieces)


def matrices(ns, cap):
    rows = [[v for v in itertools.product(*[range(c + 1) for c in cap]) if sum(v) == n] for n in ns]
    for combo in itertools.product(*rows):
        if all(sum(r[k] for r in combo) <= cap[k] for k in range(4)):
            yield combo


def main():
    node = json.load(open(sys.argv[1])); chain = json.load(open(sys.argv[2]))['full']
    mpath = sys.argv[3]; man = json.load(open(mpath)); base = os.path.dirname(os.path.abspath(mpath))
    for c in node:
        assert c.get('signs', [1]) == [1], ('Vorzeichenmenge', c['name'])
    corners = [c for c in node if c['name'].startswith('corner')]
    hugs = [c for c in node if c['name'].startswith('hug')]
    mids = [c for c in node if c['name'].startswith('mid')]
    ints = [c for c in node if not (c['name'].startswith('corner') or c['name'].startswith('hug') or c['name'].startswith('mid'))]
    assert len(corners) == 1 and int(corners[0]['n']) == 3, 'genau eine Eckklasse mit n = 3'
    assert len(hugs) == 1 and int(hugs[0]['n']) == 1 and hugs[0]['name'] in ('hugL', 'hugR'), 'genau ein Hug'
    assert mids, 'Mid-Klassen'
    assert all(c['name'].startswith('int') for c in ints), 'übrige Klassen int…'
    assert len({c['name'] for c in mids}) == len(mids), 'Mid-Namen eindeutig'
    corner, hug = corners[0], hugs[0]
    cb = [F(v) for v in corner['box']]
    assert 0 <= cb[0] <= cb[1] <= D and 0 <= cb[2] <= cb[3] <= D, 'Eck-Box in [0,D]^2'
    hb = [F(v) for v in hug['box']]
    if hug['name'] == 'hugL':
        assert F(4, 5) <= hb[0] <= hb[1] <= W6 and 0 <= hb[2] <= hb[3] <= D, 'hugL-Box'
        X = 0; cap = (2, 2, 2, 3)
    else:
        assert T - W6 <= hb[0] <= hb[1] <= T - F(4, 5) and 0 <= hb[2] <= hb[3] <= D, 'hugR-Box'
        X = 1; cap = (2, 3, 2, 2)
    for m in mids:
        assert [F(v) for v in m['box']] == [W6, T - W6, F(0), D], ('Mid-Box', m['name'])
    n_tot = sum(int(c['n']) for c in node)
    assert n_tot == 17, ('17 Quadrate', n_tot)

    def crange(c):
        return [str(F(chain[int(c['k0'])][0])), str(F(chain[int(c['k1']) - 1][1]))]
    zones = [(F(0), D, F(0), D), (T - D, T, F(0), D), (T - D, T, T - D, T), (F(0), D, T - D, T)]
    walls = [(W6, T - W6, F(0), D)]
    for _ in range(3):
        walls.append(rot(walls[-1]))
    names = [m['name'] for m in mids]
    expected_cases = {json.dumps([list(r) for r in combo]) for combo in matrices([int(m['n']) for m in mids], cap)}
    got_cases = []
    res = []
    for case in man['cases']:
        cnt = case['counts']
        assert sorted(cnt) == sorted(names), ('Mid-Klassen im Fall', sorted(cnt))
        key = json.dumps([list(map(int, cnt[nm])) for nm in names])
        got_cases.append(key)
        cf = os.path.join(base, case['cert']); raw = open(cf, 'rb').read(); cert = json.loads(raw); sha = hashlib.sha256(raw).hexdigest()
        assert cert.get('type') == 'physical_profile_v1', 'Zertifikatstyp'
        wc = cert['source_node']['wall_counts']
        assert {k: list(map(int, v)) for k, v in wc.items()} == {k: list(map(int, v)) for k, v in cnt.items()}, ('Wandzahlen', wc, cnt)
        expected = []
        for c in ints:
            expected.append([canon(eight([F(v) for v in c['box']])), crange(c), int(c['n'])])
        for k, z in enumerate(zones):
            if k != X:
                expected.append([canon([(z, 1), (z, -1)]), crange(corner), 1])
        expected.append([canon([(tuple(hb), 1)]), crange(hug), 1])
        for m in mids:
            for k, wv in enumerate(walls):
                if int(cnt[m['name']][k]):
                    expected.append([canon([(wv, 1), (wv, -1)]), crange(m), int(cnt[m['name']][k])])
        got = []
        for cl, n in zip(cert['classes'], cert['profile']):
            got.append([canon([([F(v) for v in pc['box']], int(pc['sign'])) for pc in cl['pieces']]),
                        [str(F(cl['chain_start'])), str(F(cl['chain_end']))], int(n)])
        assert len(cert['classes']) == len(cert['profile']), 'Profil-Länge'
        key2 = lambda e: json.dumps(e, sort_keys=True)
        assert sorted(map(key2, got)) == sorted(map(key2, expected)), ('Profil weicht ab', key)
        py = json.load(open(os.path.join(base, case['py']))); js = json.load(open(os.path.join(base, case['js'])))
        assert py['status'] == 'PASS' and js['status'] == 'PASS', ('Prüferstatus', key, py['status'], js['status'])
        assert py['certificate_sha256'] == sha and js['certificate_sha256'] == sha, ('SHA-256', key)
        assert int(js['surplus']) == int(py['surplus']), ('Überschuss PY/JS', key)
        assert [int(v) if v is not None else None for v in js['class_minima']] == [c['gamma'] for c in py['classes']], ('Minima PY/JS', key)
        res.append(dict(counts=cnt, certificate=case['cert'], sha256=sha, surplus=int(py['surplus'])))
    assert len(got_cases) == len(set(got_cases)), 'doppelte Fälle'
    assert set(got_cases) == expected_cases, ('Fallliste unvollständig/fremd', len(expected_cases - set(got_cases)), len(set(got_cases) - expected_cases))
    out = dict(status='PASS', node_classes=sys.argv[1], hug=hug['name'], capacity=list(cap), mid_classes=names, cases=len(res),
               min_surplus=min(r['surplus'] for r in res), certificates=res)
    s = json.dumps(out, indent=1)
    if len(sys.argv) > 4:
        open(sys.argv[4], 'w').write(s + '\n')
    print(s)


if __name__ == '__main__':
    main()
