"""Zustand verdichten (F/schranke, 03.10.2026): CG-Punkt- und Regel-Bahnen mit Gewicht 0 entfernen.

Die Basis bleibt das exakte Präfix; Klassen, Zeilen und Duale bleiben unverändert.  Das Blattkriterium hängt nur von den
Spalten mit Gewicht > 0 ab (Spalten mit Gewicht 0 tragen weder zu den Klassenminima noch zu den Kosten bei), also ist das
Zertifikat des verdichteten Zustands dasselbe Blatt mit kleinerer Datei.  Für Zustände mit Bibliotheks-Import gedacht
(Tausende Spalten mit Gewicht 0).
usage: python3 tools/compact_state.py IN.pkl OUT.pkl
"""
import sys, pickle
import numpy as np


def main():
    st = pickle.load(open(sys.argv[1], 'rb'))
    w = np.asarray(st['vertex']['w']); nb = st['nbase']
    P = list(st['cg_orbits']) + list(st.get('new_points', [])); R = list(st.get('rules', []))
    assert len(w) == nb + len(P) + len(R), (len(w), nb, len(P), len(R))
    jp = [j for j in range(len(P)) if w[nb + j] > 0]; jr = [j for j in range(len(R)) if w[nb + len(P) + j] > 0]
    out = dict(st); out['vertex'] = dict(st['vertex'])
    out['cg_orbits'] = [P[j] for j in jp]; out['new_points'] = []; out['rules'] = [R[j] for j in jr]
    out['vertex']['w'] = np.concatenate([w[:nb], w[nb + np.asarray(jp, dtype=np.int64)] if jp else np.zeros(0),
                                         w[nb + len(P) + np.asarray(jr, dtype=np.int64)] if jr else np.zeros(0)])
    out['meta'] = dict(st['meta']); out['meta']['compacted_from'] = sys.argv[1]
    pickle.dump(out, open(sys.argv[2], 'wb'))
    print('Punkte %d -> %d, Regeln %d -> %d' % (len(P), len(jp), len(R), len(jr)))


if __name__ == '__main__':
    main()
