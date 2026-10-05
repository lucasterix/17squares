"""Gewichte übertragen (F/schranke, 03.10.2026): schließt das w eines ausgeschlossenen Knotens auch einen anderen Knoten?

usage: source env.sh; python3 tools/wcheck.py --fam FAM --state EXCL.pkl --classes NODE.json [--out DERIVED.pkl]
Für die Gewichte w (und alle Spalten) des Zustands EXCL werden die Float-Minima über die Klassen des Knotens berechnet
(tbnb.class_mins_tied_grouped, alle Intervalle, wie true_check) und das normierungsfreie Blattkriterium
Σ n_k·min_k > C(w)·(1 + CHECK_SAFETY) geprüft.  Bei Erfolg und --out: abgeleiteter Zustand = EXCL mit den Klassen des Knotens
(dieselben Gewichte und Spalten); er geht wie jedes Blatt durch die exakte Prüfung (cert_batch: Export, Python- und JS-Prüfer;
tree_certify verlangt, dass die Zertifikatsklassen exakt die Knotenklassen sind).  Ausgabe: Zeile 'RESULT {...}'.  NUMERISCH.
"""
import os, sys, json, time, pickle, argparse
import numpy as np
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fam', required=True); ap.add_argument('--state', required=True); ap.add_argument('--classes', required=True)
    ap.add_argument('--out')
    a = ap.parse_args()
    t0 = time.time()
    import tbnb, sysbuild
    tbnb.init_worker(os.path.join(SDIR, 'data', 'tbnb_' + a.fam))
    st = pickle.load(open(a.state, 'rb'))
    classes = json.load(open(a.classes))
    pts = list(st['cg_orbits']) + list(st.get('new_points', [])); rules = list(st.get('rules', []))
    S, rob, reg = sysbuild.build_system(tbnb.G['S'], pts, rules)
    w = np.asarray(st['vertex']['w'], dtype=float)
    assert len(w) == len(S.orbits), (len(w), len(S.orbits))

    class SW: pass
    sw = SW(); sw.S = S; sw.L = tbnb.LF
    W = {o: float(w[o]) for o in range(len(w)) if w[o] > 0}
    C = float(S.cost @ w)
    fcs = [tbnb.fclass(c, st['width']) for c in classes]
    mins = [float(x) for x in tbnb.class_mins_tied_grouped(fcs, W, 1, sw)]
    tot = sum(int(c['n']) * m for c, m in zip(classes, mins))
    safety = float(os.environ.get('CHECK_SAFETY', '5e-4'))
    ok = tot > C * (1 + safety)
    rec = dict(fam=a.fam, src=os.path.basename(a.state), ok=bool(ok), surplus=(tot - C) / C, tot=tot, C=C,
               mins=[round(m, 5) for m in mins], secs=round(time.time() - t0, 1))
    if ok and a.out:
        meta = dict(st['meta']); meta.update(wtransfer_from=os.path.basename(a.state))
        new = dict(st); new['classes'] = classes; new['meta'] = meta
        new['order'] = sorted(range(len(classes)), key=lambda i: -classes[i]['n'])
        new['fcs'] = [dict(n=fc['n'], box=fc['box']) for fc in [fcs[i] for i in new['order']]]
        new['hist'] = list(st.get('hist') or []) + [dict(status='excluded', wtransfer=os.path.basename(a.state), surplus=rec['surplus'])]
        tmp = a.out + '.tmp'
        pickle.dump(new, open(tmp, 'wb')); os.replace(tmp, a.out)
        rec['state_out'] = a.out
    print('RESULT ' + json.dumps(rec), flush=True)


if __name__ == '__main__':
    main()
