"""Blattprüfer 'physisches Blatt' (F/schranke, 05.10.2026; Beweis PHYSISCHES_BLATT_BEWEIS.md).  EXAKT, unabhängig vom Export.

Prüft für einen gebundenen Knoten N (Klassen als JSON wie im Baum) und die drei Zertifikate der Wandzahl-Vertreter:
 1. Struktur von N: genau eine Klasse 'corner' (Zahl 4, Box in [0, D]^2), genau eine Klasse 'mid' (Zahl 5, Box genau
    [6/5, T-6/5] x [0, D]), alle übrigen Klassen 'int...'.
 2. Wandzahlen: alle 16 Vektoren in {0,1,2}^4 mit Summe 5 sind unter der Diedergruppe der Wandreihenfolge (B, R, T, L)
    zu genau einem der drei Vertreter (2,1,1,1), (2,2,1,0), (2,1,2,0) äquivalent; die drei Zertifikate tragen genau diese.
 3. Je Zertifikat sind die Klassen GENAU das Profil P_c(N): int-Klassen mit den acht Stücken (vier Drehungen +, vier
    Spiegelungen -) und Kettenbereich der gebundenen Klasse; vier Eckklassen (Zone i, beide Vorzeichen, Kette von corner);
    je Wand W mit c_W > 0 eine Klasse (gedrehte Box [6/5, T-6/5] x [0, D], beide Vorzeichen, Kette von mid).  Die
    Kettenbereiche (chain_start, chain_end) müssen mit denen der gebundenen Klasse übereinstimmen (lückenlose Unterteilung
    prüft der Profilprüfer).
 4. Je Zertifikat: Python-Bericht (tools/verify_physical_profile.py) und JS-Bericht (code/verify_physical.js) PASS, gleicher
    Überschuss, gleiche Klassenminima, SHA-256 des Zertifikats in beiden Berichten gleich der Datei.
usage: verify_physical_leaf.py NODE_CLASSES.json CHAIN.json CERT_2111 PY JS CERT_2210 PY JS CERT_2120 PY JS
   CHAIN.json: {'full': [[a, b], ...]} die feine Kette (Index k0..k1) als Bruch-Strings (tbnb.G['full'] a/b)."""
import sys, json, hashlib, itertools
from fractions import Fraction as F
T = F(4675530093604551, 10 ** 15); D = F(4, 5); W6 = F(6, 5)
REPS = [(2, 1, 1, 1), (2, 2, 1, 0), (2, 1, 2, 0)]


def rot(b):
    """Vierteldrehung wie physical_frame_lp.images: (x0,x1,y0,y1) -> (T-y1, T-y0, x0, x1)"""
    x0, x1, y0, y1 = b
    return (T - y1, T - y0, x0, x1)


def eight(b):
    pos = []; cur = tuple(b)
    for _ in range(4):
        pos.append(cur); cur = rot(cur)
    return [(p, 1) for p in pos] + [((T - p[1], T - p[0], p[2], p[3]), -1) for p in pos]


def canon(pieces):
    return sorted((tuple(str(F(v)) for v in b), s) for b, s in pieces)


def dihedral(v):
    out = set()
    for r in range(4):
        w = v[r:] + v[:r]
        out.add(w); out.add(tuple(reversed(w)))
    return out


def main():
    node = json.load(open(sys.argv[1])); chain = json.load(open(sys.argv[2]))['full']
    certs = [sys.argv[3 + 3 * i: 6 + 3 * i] for i in range(3)]
    # 1. Struktur
    corner = [c for c in node if c['name'] == 'corner']; mid = [c for c in node if c['name'] == 'mid']
    assert len(corner) == 1 and len(mid) == 1, 'genau eine corner- und eine mid-Klasse'
    corner, mid = corner[0], mid[0]
    assert corner['n'] == 4 and mid['n'] == 5, 'Zahlen corner 4, mid 5'
    cb = [F(v) for v in corner['box']]; mb = [F(v) for v in mid['box']]
    assert 0 <= cb[0] <= cb[1] <= D and 0 <= cb[2] <= cb[3] <= D, 'corner-Box in [0,D]^2'
    assert mb == [W6, T - W6, F(0), D], 'mid-Box genau [6/5, T-6/5] x [0, D]'
    ints = [c for c in node if c['name'] not in ('corner', 'mid')]
    assert all(c['name'].startswith('int') for c in ints), 'übrige Klassen int...'
    def crange(c):
        return str(F(chain[c['k0']][0])), str(F(chain[c['k1'] - 1][1]))
    # 2. Wandzahlen
    vecs = [v for v in itertools.product(range(3), repeat=4) if sum(v) == 5]
    assert len(vecs) == 16
    for v in vecs:
        hit = [r for r in REPS if r in dihedral(v)]
        assert len(hit) == 1, ('Vertreter', v, hit)
    # 3./4. Zertifikate
    zones = [(F(0), D, F(0), D), (T - D, T, F(0), D), (T - D, T, T - D, T), (F(0), D, T - D, T)]
    walls = [(W6, T - W6, F(0), D)]
    for _ in range(3):
        walls.append(rot(walls[-1]))
    res = []
    for rep, (cf, pyf, jsf) in zip(REPS, certs):
        raw = open(cf, 'rb').read(); cert = json.loads(raw); sha = hashlib.sha256(raw).hexdigest()
        assert cert.get('type') == 'physical_profile_v1'
        assert tuple(cert['source_node']['wall_counts']) == rep, ('Wandzahlen', cert['source_node']['wall_counts'], rep)
        expected = []
        for c in ints:
            expected.append((canon(eight([F(v) for v in c['box']])), crange(c), c['n']))
        for z in zones:
            expected.append((canon([(z, 1), (z, -1)]), crange(corner), 1))
        for k, wv in enumerate(walls):
            if rep[k]:
                expected.append((canon([(wv, 1), (wv, -1)]), crange(mid), rep[k]))
        got = []
        for cl, n in zip(cert['classes'], cert['profile']):
            got.append((canon([([F(v) for v in pc['box']], pc['sign']) for pc in cl['pieces']]), (str(F(cl['chain_start'])), str(F(cl['chain_end']))), n))
        key = lambda e: json.dumps(e, sort_keys=True)
        assert sorted(map(key, got)) == sorted(map(key, expected)), ('Profil weicht ab', rep)
        py = json.load(open(pyf)); js = json.load(open(jsf))
        assert py['status'] == 'PASS' and js['status'] == 'PASS', ('Prüfer', py['status'], js['status'])
        assert py['certificate_sha256'] == sha and js['certificate_sha256'] == sha, 'SHA-256'
        assert int(js['surplus']) == py['surplus'] and [int(v) if v is not None else None for v in js['class_minima']] == [c['gamma'] for c in py['classes']], 'PY/JS-Abgleich'
        res.append(dict(counts=rep, certificate=cf, sha256=sha, surplus=py['surplus']))
    out = dict(status='PASS', node_classes=sys.argv[1], certificates=res)
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
