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


def corner_tilt_split(classes):
    """Entartete Knoten (05.10. 03:15, Übernahme): zuerst die Neigung der Eckklasse teilen.  Befund f9_c4 r.0.5.3.0 (Teilbaum mit
    exakt entarteten LPs, Eckklasse mit 4 Ecken gesättigt): Kinder entarteter Knoten nach Ecken-Neigung 31 sofort zu, 3 wieder
    entartet; nach Ring-Neigung 1 zu, 11 wieder entartet.  Schnitt: Bandgrenze (TILT_CUTS) im Inneren des Neigungsbereichs der
    Ecken, die der Bereichsmitte am nächsten liegt, sonst die Mitte (Bereich >= 4°).  Gewöhnliche gebundene Teilung (i, 't', k)."""
    import math
    from bnb import tilt_index, k_to_deg
    cuts = [tilt_index(math.radians(float(d))) for d in os.environ.get('TILT_CUTS', '11.8,20,28,36,41').split(',')]
    best = None
    for i, c in enumerate(classes):
        if c['n'] < 1 or not str(c.get('name', '')).startswith('corner'):
            continue
        k0, k1 = c['k0'], c['k1']
        if k_to_deg(k1) - k_to_deg(k0) < 4.0:
            continue
        mid = (k0 + k1) // 2
        inner = [k for k in cuts if k0 + 2 < k < k1 - 2]
        cut = min(inner, key=lambda k: abs(k - mid)) if inner else mid
        width = k_to_deg(k1) - k_to_deg(k0)
        if best is None or width > best[0]:
            best = (width, i, int(cut))
    return None if best is None else (best[1], 't', best[2])


def geometric_split_sym(classes, res_pos, res_deg):
    """Wie tbnb.geometric_split (größtes Stück, Ausdehnung x, y in T-Einheiten bzw. t in Grad/30, gewichtet mit 1 + 0,1 n,
    Schnitt in der Mitte), aber ohne x/y-Schnitte an der Spiegelachse eines symmetrischen Stücks (Bereich [lo, hi] mit
    lo + hi = T).  Bei gebundenen Klassen hat dort jedes Quadrat ein D4-Bild in beiden Hälften, also enthält JEDES Kind alle
    Packungen des Knotens (Kopien, keine Verfeinerung; vgl. tbnb.quadrant_split für symmetrische Quadrate).  Befund
    04.10. 23:20: alle 5 entarteten Teilungen der laufenden Bäume schnitten an der Achse (f9_c4 r.0.5.3.0 …: 29 Kinder als
    Kopien).  Gibt es keinen anderen Kandidaten, gilt tbnb.geometric_split.  Gewöhnliche gebundene Teilung (i, dim, cut)."""
    from fractions import Fraction as Fr
    from bnb import k_to_deg
    import tbnb
    T = float(tbnb.T)
    best = None
    for i, c in enumerate(classes):
        x0, x1, y0, y1 = (float(Fr(v)) for v in c['box'])
        (fx0, fx1), (fy0, fy1) = tbnb.legal_range(c, 'x'), tbnb.legal_range(c, 'y')
        tdeg = k_to_deg(c['k1']) - k_to_deg(c['k0'])
        for dim, ext, ok in (('x', fx1 - fx0, fx1 - fx0 > res_pos and abs(x0 + x1 - T) > 1e-3),
                             ('y', fy1 - fy0, fy1 - fy0 > res_pos and abs(y0 + y1 - T) > 1e-3),
                             ('t', tdeg / 30.0, tdeg > res_deg and c['k1'] - c['k0'] >= 2)):
            if ok:
                sc = float(ext) * (1 + 0.1 * c['n'])
                if best is None or sc > best[0]:
                    best = (sc, i, dim)
    if best is None:
        return tbnb.geometric_split(classes, res_pos, res_deg)
    sc, i, dim = best
    c = classes[i]
    if dim == 't':
        return (i, 't', (c['k0'] + c['k1']) // 2)
    if tbnb.feas_on():
        flo, fhi = tbnb.legal_range(c, dim)
        return (i, dim, str(tbnb.rational_cut(c, dim, (flo + fhi) / 2, 1024)))
    x0, x1, y0, y1 = (Fr(v) for v in c['box'])
    lo, hi = (x0, x1) if dim == 'x' else (y0, y1)
    mid = Fr(round(float((lo + hi) / 2) * 1024), 1024)
    if not lo < mid < hi:
        mid = (lo + hi) / 2
    return (i, dim, str(mid))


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
    face_info = None
    if spl is None and abs(M - need) < dtol and os.environ.get('FACE_SPLIT', '0') == '1':
        # 05.10. 17:10 (Übernahme): an exakt entarteten Knoten die Teilung mit den wenigsten Kindern wählen, die den Elternwert
        # behalten können (Breite der optimalen Dualfläche, tools/face_split.py); die übrigen Kinder liegen schon mit den vererbten
        # Spalten unter need.  Nur die Wahl; gewöhnliche gebundene Teilung (tbnb_certify.replay prüft exakt)
        import time as _t
        sys.path.insert(0, os.path.join(SDIR, 'tools'))
        import sysbuild, face_split
        c0 = _t.process_time()
        lf = open(os.path.join(SDIR, 'logs', 'face_%s_%s.log' % (a.fam, a.id)), 'w')
        try:
            fs, ftab = face_split.face_split(st, tbnb, sysbuild, log=lambda s_: (lf.write(s_ + '\n'), lf.flush()))
        except Exception as e:
            fs, ftab = None, []
            lf.write('face_split Fehler %r\n' % (e,))
        lf.close()
        if fs is not None:
            spl = (fs[0], fs[1], int(fs[2]) if fs[1] == 't' else fs[2]); why = 'face'
            b_ = [r_ for r_ in ftab if r_['i'] == fs[0] and r_['dim'] == fs[1] and str(r_['cut']) == str(fs[2])]
            face_info = dict(cpu=round(_t.process_time() - c0, 1), surv=(b_[0]['surv'] if b_ else None), ncand=len(ftab))
    if spl is None and abs(M - need) < dtol:
        # 04.10. 23:30 (Übernahme): erst die Bandregel auf der fraktionalen Packung (auch bei entartetem LP vorhanden), sonst
        # geometrisch ohne wirkungslose Achsenschnitte symmetrischer Stücke (geometric_split_sym)
        spl = corner_tilt_split(classes) if os.environ.get('DEGEN_CORNER_FIRST', '1') == '1' else None
        why = 'degenerate-corner'
        if spl is None:
            spl = tilt_first(classes, frac) if a.tilt_first else None
            why = 'degenerate-tilt'
        if spl is None:
            spl = geometric_split_sym(classes, res_pos, res_deg); why = 'degenerate'
    pM = a.parent_M
    if (a.renormed or a.parent_renormed) and a.parent_key != key:
        pM = None          # SAT_FIX: LP-Werte unter verschiedenen Normierungsklassen sind nicht vergleichbar
    # Bandregel vor der Stagnationsregel (seit 02.10. 23:03): Band-Kinder brauchen oft mehrere Bandschritte, bevor die Lücke
    # fällt; ihr LP-Wert gleicht dann dem der Eltern, und die geometrische Stagnations-Teilung würde die Bänder verlassen
    probe_info = None
    # 05.10. 02:10 (Übernahme): Bandregel vor der Teilungs-Vorprüfung (TILT_BEFORE_PROBE=1 Standard).  Befund: Kinder der
    # Vorprüfungsteilungen starten im Median auf Elternniveau, 14 von 119 sofort zu; Bandteilungen 29 % sofort zu, alte
    # Messung 02.10.: Startverbesserung −0,017 gegen −0,005 (Median).  Die Vorprüfung bewertet nur das schlechteste Kind auf
    # festen Zeilen und verfehlt Teilungen, die große Teile sofort lösen (f10_c3 r.2.4.3: Wand 11,8° schließt ein Kind sofort)
    if spl is None and a.tilt_first and os.environ.get('TILT_BEFORE_PROBE', '1') == '1':
        spl = tilt_first(classes, frac)
        if spl is not None:
            why = 'tilt'
    if spl is None and os.environ.get('SPLIT_PROBE', '0') == '1':
        # Teilungs-Vorprüfung (03.10.2026, tools/split_choice.py): Kinder-LPs auf den festen Elternzeilen; gewählt wird der
        # Kandidat mit dem größten Gewinn des schlechtesten geprüften Kindes, wenn er SPLIT_PROBE_MIN erreicht.  Nur die
        # Wahl ändert sich; die Teilung bleibt eine gewöhnliche gebundene Teilung (tbnb_certify.replay).
        import time as _t
        sys.path.insert(0, os.path.join(SDIR, 'tools'))
        import sysbuild, split_choice
        c0 = _t.process_time()
        lf = open(os.path.join(SDIR, 'logs', 'probe_%s_%s.log' % (a.fam, a.id)), 'w')
        res = split_choice.probe(st, tbnb, sysbuild, ncut=int(os.environ.get('SPLIT_PROBE_NCUT', '1')),
                                 log=lambda s_: (lf.write(s_ + '\n'), lf.flush()), tlimit=float(os.environ.get('SPLIT_PROBE_TLIM', '1200')))
        probe_info = dict(cpu=round(_t.process_time() - c0, 1), n=len(res), best=(res[0]['gain'] if res else None))
        lf.write('PROBE ' + json.dumps(dict(probe_info, top=[dict(gain=r_['gain'], i=r_['i'], dim=r_['dim'], cut=r_['cut']) for r_ in res[:5]]), default=str) + '\n')
        lf.close()
        if res and res[0]['gain'] >= float(os.environ.get('SPLIT_PROBE_MIN', '0.002')):
            spl = (res[0]['i'], res[0]['dim'], res[0]['cut']); why = 'probe'
    if spl is None and a.tilt_first:
        spl = tilt_first(classes, frac)
        if spl is not None:
            why = 'tilt'
    if spl is None and pM is not None and abs(M - pM) < float(os.environ.get('STAGNANT_TOL', '1e-3')):
        spl = geometric_split_sym(classes, res_pos, res_deg); why = 'stagnant'
    if spl is None:
        spl = tbnb.choose_split_tied(classes, frac, res_pos, res_deg); why = 'median'
        # 05.10. 02:00: Median-Schnitt x/y auf einem symmetrischen Stück erzeugt ein Kopie-Kind -> Bandregel bzw. geometric_split_sym
        if spl is not None and spl[1] in ('x', 'y') and os.environ.get('PROBE_CAND_V2', '1') == '1':
            from fractions import Fraction as _F
            _c = classes[spl[0]]; _b = [float(_F(v)) for v in _c['box']]
            _lo, _hi = (_b[0], _b[1]) if spl[1] == 'x' else (_b[2], _b[3])
            if abs(_lo + _hi - float(tbnb.T)) < 1e-3:
                spl = tilt_first(classes, frac) or geometric_split_sym(classes, res_pos, res_deg); why = 'median-sym'
    if spl is None:
        print(json.dumps(dict(id=a.id, split=None, why='residual', children=[], norm_key=key)))
        return
    kids = tbnb.split_children_tied(classes, tuple(spl))
    out = [prep(a.fam, '%s.%d' % (a.id, k), ch, chs) for k, ch in enumerate(kids)]
    print(json.dumps(dict(id=a.id, split=list(spl), why=why, M=M, need=need, norm_key=key, children=out, probe=probe_info, face=face_info), default=str))


if __name__ == '__main__':
    main()
