"""Fenster-Ausfräsen um ein Familienmitglied: nächster Schnitt für einen Knoten (F/schranke/burns, 02.10.2026).

usage: source env.sh; python3 tools/carve_step.py --classes NODE.json --census REC.jsonl --shadow SHADOW.json
Vorlage (nur gelesen, Logik wörtlich übernommen): sb3-handover code/e2e_tied.py windows() und carve(); Zuordnung der
Quadrate zu Klassenplätzen mit sb3 subnode.match (Kopie in burns/src/g1/sb3/code).  Teilungen mit
tbnb_certify.split_children_tied aus code/ (unverändert) -- genau die Funktion, mit der tbnb_certify.replay jede Teilung
exakt nachprüft; jeder Schnitt ist also eine gewöhnliche gebundene Teilung (x, y oder t), gültig unabhängig vom Mitglied.
Mitglied: beste Konfiguration des e3-Zensus (e3_minL.py) für diesen Knoten, unrundet rekonstruiert (conf_from_record).
Fenster je Klasse: Box ±dpos um das Bildzentrum, Neigung ±dk Kettenintervalle (Standard 1/100 und 12, wie sb3 = ±0,01 /
±0,23°).  Ausgabe (eine JSON-Zeile): status 'carve' mit split [i, dim, cut] und k (Index des Fenster-Kinds),
'window' (der Knoten ist das Fenster selbst) oder 'nomatch' (Mitglied liegt nicht im Knoten).
"""
import os, sys, json, math, argparse
from fractions import Fraction as F
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code'))
sys.path.insert(0, os.path.join(SDIR, 'burns', 'src', 'g1', 'sb3', 'code'))
sys.path.insert(0, os.path.join(SDIR, 'burns', 'src', 'e3', 'code'))
sys.path.insert(0, os.path.join(SDIR, 'burns', 'src', 'e3', 'vendor', 'np'))


def windows(classes, conf, dpos=F(1, 100), dk=12):
    """wie e2e_tied.windows: je Klassenindex Liste von Fenstern [x0,x1,y0,y1,k0,k1,count] (überlappende verschmolzen)"""
    import subnode
    m = subnode.match(conf, classes)
    if m is None:
        return None
    W = {}
    for k, i, ims in m:
        c = classes[k]; x0, x1, y0, y1 = (F(str(v)) for v in c['box']); k0, k1 = int(c['k0']), int(c['k1'])
        im = ims[0]
        w = [max(x0, im[1] - dpos), min(x1, im[1] + dpos), max(y0, im[2] - dpos), min(y1, im[2] + dpos),
             max(k0, math.floor(im[3] * 6000) - dk), min(k1, math.ceil(im[3] * 6000) + dk), 1]
        w[5] = max(w[5], w[4] + 1)
        W.setdefault(k, []).append(w)
    for k, ws in W.items():
        merged = True
        while merged:
            merged = False
            for a in range(len(ws)):
                for b in range(a + 1, len(ws)):
                    p, q = ws[a], ws[b]
                    if p[0] <= q[1] and q[0] <= p[1] and p[2] <= q[3] and q[2] <= p[3] and p[4] <= q[5] and q[4] <= p[5]:
                        ws[a] = [min(p[0], q[0]), max(p[1], q[1]), min(p[2], q[2]), max(p[3], q[3]), min(p[4], q[4]), max(p[5], q[5]), p[6] + q[6]]
                        del ws[b]; merged = True; break
                if merged:
                    break
    return W


def first_cut(classes, W):
    """erster Schritt von e2e_tied.carve: (split, k) oder None, wenn der Knoten schon das Fenster ist"""
    C = [dict(c) for c in classes]; A = [list(W.get(i, [])) for i in range(len(C))]
    for i, c in enumerate(C):
        ws = A[i]
        x0, x1, y0, y1 = (F(str(v)) for v in c['box']); k0, k1 = int(c['k0']), int(c['k1']); n = int(c['n'])
        if sum(w[6] for w in ws) != n:
            return 'bad'
        spl = None; k = None
        if len(ws) > 1:
            for dim, lo_i, hi_i, clo, chi in (('x', 0, 1, x0, x1), ('y', 2, 3, y0, y1), ('t', 4, 5, k0, k1)):
                for w in ws:
                    v = w[hi_i]
                    left = [u for u in ws if u[hi_i] <= v]; right = [u for u in ws if u[lo_i] >= v]
                    if left and right and len(left) + len(right) == len(ws) and clo < v < chi:
                        spl = [i, dim, int(v) if dim == 't' else str(v)]; k = sum(u[6] for u in left)
                        break
                if spl:
                    break
            if spl is None:
                return 'bad'
        elif len(ws) == 1:
            w = ws[0]
            if x0 < w[0]:
                spl, k = [i, 'x', str(w[0])], 0
            elif w[1] < x1:
                spl, k = [i, 'x', str(w[1])], n
            elif y0 < w[2]:
                spl, k = [i, 'y', str(w[2])], 0
            elif w[3] < y1:
                spl, k = [i, 'y', str(w[3])], n
            elif k0 < w[4]:
                spl, k = [i, 't', int(w[4])], 0
            elif w[5] < k1:
                spl, k = [i, 't', int(w[5])], n
        if spl is not None:
            return spl, k
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--classes', required=True); ap.add_argument('--census'); ap.add_argument('--shadow')
    ap.add_argument('--conf', help='Mitglied als JSON [[x, y, theta_deg], ...] bei Seite T (statt --census)')
    ap.add_argument('--conf_out', help='rekonstruiertes Mitglied hierhin schreiben (für die Kinder)')
    a = ap.parse_args()
    classes = json.load(open(a.classes))
    rec = {}
    if a.conf:
        confT = json.load(open(a.conf))
    else:
        rec = json.loads(open(a.census).read().strip().splitlines()[-1])
        import e3_minL as M
        from common import load_shadow
        _, sqs = load_shadow(a.shadow)
        try:
            confT = M.conf_from_record(classes, rec, sqs)
        except Exception as e:
            print(json.dumps(dict(status='nomatch', reason='Rekonstruktion: ' + repr(e)[:200]))); return
        if a.conf_out:
            json.dump([[float(x), float(y), float(t)] for x, y, t in confT], open(a.conf_out, 'w'))
    conf = []
    for x, y, th in confT:
        r = math.radians(th)
        conf.append((F(repr(float(x))), F(repr(float(y))), F(repr(math.cos(r))), F(repr(math.sin(r)))))
    W = windows(classes, conf)
    if W is None:
        print(json.dumps(dict(status='nomatch', reason='Mitglied passt nicht in die Klassen'))); return
    fc = first_cut(classes, W)
    if fc == 'bad':
        print(json.dumps(dict(status='nomatch', reason='Fenster nicht trennbar'))); return
    if fc is None:
        print(json.dumps(dict(status='window', L_minus_T=rec.get('L_minus_T')))); return
    spl, k = fc
    import tbnb_certify as tc
    kids = tc.split_children_tied([dict(c) for c in classes], tuple(spl))
    assert 0 <= k < len(kids)
    print(json.dumps(dict(status='carve', split=spl, k=k, nkids=len(kids), L_minus_T=rec.get('L_minus_T'))))


if __name__ == '__main__':
    main()
