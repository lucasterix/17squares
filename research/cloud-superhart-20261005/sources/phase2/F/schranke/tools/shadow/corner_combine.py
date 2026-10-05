"""Eck-Bibliotheken vereinigen (F/schranke, 03.10.2026): Sites über Koordinaten, gemeinsames xy.
Eingaben: zusammengeführte Bibliotheken (corner_merge.py, mit 'xy'), gleiches θ-Raster und L.  Bei doppelten (θ, Site)
gewinnt die erste Eingabe.
usage: python3 tools/shadow/corner_combine.py OUT.pkl IN1.pkl IN2.pkl ..."""
import sys, pickle
import numpy as np


def main():
    out, ins = sys.argv[1], sys.argv[2:]
    keys = {}; xy = []; lib = {}; meta = None
    for p in ins:
        d = pickle.load(open(p, 'rb'))
        if meta is None:
            meta = {k: v for k, v in d.items() if k not in ('lib', 'xy')}
        else:
            assert np.allclose(d['thetas'], meta['thetas']) and abs(d['L'] - meta['L']) < 1e-12
        idx = []
        for x, y in d['xy']:
            k = (round(float(x), 9), round(float(y), 9))
            if k not in keys:
                keys[k] = len(xy); xy.append((float(x), float(y)))
            idx.append(keys[k])
        for (it, sj), B in d['lib'].items():
            kk = (it, idx[sj])
            if kk not in lib:
                lib[kk] = B
    meta['lib'] = lib; meta['xy'] = np.asarray(xy); meta['nsites'] = len(xy); meta['combined_from'] = ins
    pickle.dump(meta, open(out, 'wb'))
    print('Sites %d, Einträge %d' % (len(xy), len(lib)))


if __name__ == '__main__':
    main()
