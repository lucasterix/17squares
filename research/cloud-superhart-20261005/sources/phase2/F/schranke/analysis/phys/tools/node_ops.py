"""Knotenoperationen des Regel-CG-Baumtreibers nach den Produktionsregeln (F/schranke, 01.10.2026).

usage: source env.sh
  python3 tools/node_ops.py prep --fam FAM --id NID --classes NODE.json
      Vorprüfung eines Knotens wie tbnb._evaluate vor dem LP:
        'empty'  : eine Klasse mit n >= 1 hat keine zulässige Lage (EXAKT, bnb_certify.empty_class mit der vollen
                   Kette, genau die Prüfung von tbnb_certify für 'empty'-Blätter);
        'reduce' : Quadrant-Reduktion (i, 'q', None) nach tbnb.quadrant_split, ein Kind NID.0 (Klassen exakt nach
                   tbnb_certify.split_children_tied); das Kind wird wieder vorgeprüft (Kette);
        'eval'   : LP nötig.
  python3 tools/node_ops.py children --fam FAM --id NID --state STATE [--parent_M PM]
      Teilung eines nicht ausgeschlossenen Knotens wie tbnb._evaluate nach dem LP: annulus_split, sonst bei
      |M - need| < DEGEN_TOL bzw. |M - parent_M| < STAGNANT_TOL geometric_split, sonst choose_split_tied mit der
      fraktionalen Dualmasse (Platzierungen mit mu > 1e-7) des Zustands; Kinder = tbnb.split_children_tied (Ids
      NID.k), jedes Kind vorgeprüft wie bei 'prep'.  Kein Ergebnis ('residual'), wenn keine Teilung mehr möglich ist.
Ausgabe: eine JSON-Zeile auf stdout.  Die Gültigkeit der Teilungen prüft tbnb_certify.replay exakt (unverändert).
"""
import os, sys, json, argparse, pickle
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code'))


def chain_strings():
    import tbnb_certify as tc
    return [[str(v) for v in e] for e in tc.full_chain()]


def tilt_first(classes, frac):
    """Regel 'Neigung zuerst' / Band-Regel (02.10.; Befunde tools/tilt_survey.py und Band-Probe an f9_c4 r.0.5.3.1:
    echte Beinahe-Packungen haben einen achsenparallelen Rand und einen um 37-45° gekippten Block; das LP mischt über
    breite Neigungsbänder).  Kandidaten-Schnitte: TILT_CUTS (Standard 11.8,20,28,36,41 Grad; Bänder <= 8,2° nach der Band-Probe 02.10. 20:18).
    Für jede Klasse und jeden Schnitt im Inneren ihres Neigungsintervalls: Masse der fraktionalen Packung unterhalb
    und oberhalb; gewählt wird die Teilung mit dem größten min(unten, oben) >= TILT_MIN (Standard 1 Quadrat).
    Gewöhnliche gebundene Teilung (i, 't', k); sonst None."""
    import math
    from bnb import tilt_index
    tmin = float(os.environ.get('TILT_MIN', '1.0'))
    cuts = [tilt_index(math.radians(float(d))) for d in os.environ.get('TILT_CUTS', '11.8,20,28,36,41').split(',')]
    best = None
    for i, c in enumerate(classes):
        if c['n'] < 1:
            continue
        for cut in cuts:
            if not (c['k0'] < cut < c['k1']):
                continue
            lo = hi = 0.0
            for m, p in frac[i]:
                if tilt_index(p[2]) < cut:
                    lo += m
                else:
                    hi += m
            sc = min(lo, hi)
            if sc >= tmin and (best is None or sc > best[0]):
                best = (sc, i, cut)
    if best is None:
        return None
    return (best[1], 't', int(best[2]))


def prep(fam, nid, classes, chs):
    import tbnb, bnb_certify as bc
    if any(c['n'] >= 1 and bc.empty_class(c, chs) for c in classes):
        return dict(id=nid, kind='empty', classes=classes)
    qs = tbnb.quadrant_split(classes)
    if qs is not None:
        kid = tbnb.split_children_tied(classes, qs)
        assert len(kid) == 1
        return dict(id=nid, kind='reduce', classes=classes, split=list(qs), child=prep(fam, nid + '.0', kid[0], chs))
    return dict(id=nid, kind='eval', classes=classes)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('op', choices=['prep', 'children', 'geo', 'children_split', 'tiltcheck'])
    ap.add_argument('--fam', required=True); ap.add_argument('--id', required=True)
    ap.add_argument('--classes'); ap.add_argument('--state'); ap.add_argument('--parent_M', type=float)
    ap.add_argument('--renormed', action='store_true'); ap.add_argument('--parent_key'); ap.add_argument('--parent_renormed', action='store_true')
    ap.add_argument('--split', help='JSON [i, dim, cut] für children_split')
    ap.add_argument('--why', default='carve', help="children_split: Teilungsgrund im Ergebnis (Standard 'carve'; Band-Gitter: 'grid')")
    ap.add_argument('--tilt_first', action='store_true', help='children: Regel Neigung zuerst (tilt_first) vor dem Median')
    a = ap.parse_args()
    import tbnb
    rundir = os.path.join(SDIR, 'data', 'tbnb_' + a.fam)
    tbnb.init_worker(rundir)
    root = json.load(open(os.path.join(rundir, 'root.json')))
    res_pos = root.get('res_pos', 0.05); res_deg = root.get('res_deg', 2.0)
    chs = chain_strings()
    if a.op == 'prep':
        classes = json.load(open(a.classes))
        print(json.dumps(prep(a.fam, a.id, classes, chs)))
        return
    if a.op == 'children_split':
        # Burns-Äste (Fenster-Ausfräsen, carve_step): vorgegebene gebundene Teilung, Kinder wie bei 'children' vorgeprüft
        classes = json.load(open(a.classes)); spl = json.loads(a.split)
        if spl[1] == 't':
            spl[2] = int(spl[2])
        kids = tbnb.split_children_tied(classes, tuple(spl))
        out = [prep(a.fam, '%s.%d' % (a.id, k), ch, chs) for k, ch in enumerate(kids)]
        print(json.dumps(dict(id=a.id, split=list(spl), why=a.why, children=out), default=str))
        return
    if a.op == 'geo':
        # Burns-Äste (Auftrag 02.10., Stufe 2): Knoten mit Familienmitglied ohne LP geometrisch teilen (Produktionsregel
        # tbnb.geometric_split: größtes Stück in der Mitte), damit die Lokalisierung für SEMI/g10 wächst
        classes = json.load(open(a.classes))
        spl = tbnb.geometric_split(classes, res_pos, res_deg)
        if spl is None:
            print(json.dumps(dict(id=a.id, split=None, why='residual', children=[]))); return
        kids = tbnb.split_children_tied(classes, tuple(spl))
        out = [prep(a.fam, '%s.%d' % (a.id, k), ch, chs) for k, ch in enumerate(kids)]
        print(json.dumps(dict(id=a.id, split=list(spl), why='burns_geo', children=out), default=str))
        return
    st = pickle.load(open(a.state, 'rb'))
    classes = st['classes']; order = st['order']
    mu = st['vertex']['mu']; M = float(st['vertex']['M']); need = int(st['meta']['need'])
    frac = [[] for _ in classes]
    for r_, (ci, p, b) in enumerate(st['placements']):
        if r_ < len(mu) and mu[r_] > 1e-7:
            frac[order[ci]].append((float(mu[r_]), p))
    if a.op == 'tiltcheck':
        # Band-Schnell (02.10. 22:15): mischt eine Klasse über eine Bandgrenze, würde tilt_first teilen?
        spl = tilt_first(classes, frac)
        print(json.dumps(dict(id=a.id, tilt=list(spl) if spl else None)))
        return
    import renorm as rn
    key = rn.norm_key(classes[order[0]])
    why = 'annulus'
    spl = tbnb.annulus_split(classes) if os.environ.get('ANNULUS', '1') == '1' else None
    # SAT_FIX: nach einer Umnormierung geometrisch nur, wenn auch das umnormierte LP exakt entartet ist; sonst unverändert
    dtol = float(os.environ.get('SAT_TOL', '1e-6')) if a.renormed else float(os.environ.get('DEGEN_TOL', '1e-3'))
    if spl is None and abs(M - need) < dtol:
        spl = tbnb.geometric_split(classes, res_pos, res_deg); why = 'degenerate'
    pM = a.parent_M
    if (a.renormed or a.parent_renormed) and a.parent_key != key:
        pM = None          # SAT_FIX: LP-Werte unter verschiedenen Normierungsklassen sind nicht vergleichbar
    # Bandregel vor der Stagnationsregel (seit 02.10. 23:03): Band-Kinder brauchen oft mehrere Bandschritte, bevor die Lücke
    # fällt; ihr LP-Wert gleicht dann dem der Eltern, und die geometrische Stagnations-Teilung würde die Bänder verlassen
    if spl is None and a.tilt_first:
        spl = tilt_first(classes, frac)
        if spl is not None:
            why = 'tilt'
    if spl is None and pM is not None and abs(M - pM) < float(os.environ.get('STAGNANT_TOL', '1e-3')):
        spl = tbnb.geometric_split(classes, res_pos, res_deg); why = 'stagnant'
    if spl is None:
        spl = tbnb.choose_split_tied(classes, frac, res_pos, res_deg); why = 'median'
    if spl is None:
        print(json.dumps(dict(id=a.id, split=None, why='residual', children=[], norm_key=key)))
        return
    kids = tbnb.split_children_tied(classes, tuple(spl))
    out = [prep(a.fam, '%s.%d' % (a.id, k), ch, chs) for k, ch in enumerate(kids)]
    print(json.dumps(dict(id=a.id, split=list(spl), why=why, M=M, need=need, norm_key=key, children=out), default=str))


if __name__ == '__main__':
    main()
