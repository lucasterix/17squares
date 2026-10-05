"""Spaltenbibliothek einer Familie aus vorhandenen Zuständen (F/schranke, 03.10.2026).  Nur lesend auf den Quellen.

Sammelt aus allen Zustands-pkl einer Familie (Wurzelrunden, Baumknoten; gleiche Basis, gleiches natives Gitter) die
Punkt-Bahnen (cg_orbits, new_points) und Regel-Bahnen (rules), dedupliziert (Punkt-Bahn als sortierte native Bildmenge,
Regel über rule_orbits.canon_key) und schreibt eine Datei im Zustandsformat (meta.fam, cg_orbits=[], new_points, rules),
die rulecg.py über RR_IMPORT einliest.  Optional nur Spalten, die im Quellzustand aktiv waren (w > 0).
usage: python3 tools/lib_build.py FAM OUT.pkl [--active] DIR_OR_GLOB ...
"""
import os, sys, glob, pickle, argparse, time
import numpy as np
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'tools'))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('fam'); ap.add_argument('out'); ap.add_argument('--active', action='store_true')
    ap.add_argument('src', nargs='+')
    a = ap.parse_args()
    import rule_orbits as ro
    t0 = time.time()
    files = []
    for s in a.src:
        if os.path.isdir(s):
            files += glob.glob(os.path.join(s, '%s_*.pkl' % ('f*' if a.fam == 'all' else a.fam)))
        else:
            files += glob.glob(s)
    files = sorted(set(files))
    pts = {}; rules = {}; nst = 0; bad = 0
    for f in files:
        try:
            st = pickle.load(open(f, 'rb'))
        except Exception:
            bad += 1; continue
        if not isinstance(st, dict) or (a.fam != 'all' and st.get('meta', {}).get('fam') != a.fam) or 'vertex' not in st:
            continue
        nst += 1
        P = list(st.get('cg_orbits', [])) + list(st.get('new_points', [])); R = list(st.get('rules', []))
        w = np.asarray(st['vertex'].get('w', []))
        nb = st.get('nbase', 0)
        for j, orb in enumerate(P):
            if a.active and not (len(w) > nb + j and w[nb + j] > 0):
                continue
            key = tuple(sorted(tuple(int(v) for v in p) for p in orb))
            pts.setdefault(key, [list(p) for p in key])
        for j, sp in enumerate(R):
            if a.active and not (len(w) > nb + len(P) + j and w[nb + len(P) + j] > 0):
                continue
            k = ro.canon_key(sp)
            rules.setdefault(k, sp)
    out = dict(meta=dict(fam=a.fam, id='lib', sources=len(files), states=nst, active_only=a.active), cg_orbits=[],
               new_points=list(pts.values()), rules=list(rules.values()), vertex=dict(M=None, w=None, mu=None))
    pickle.dump(out, open(a.out, 'wb'))
    print('%s: %d Dateien, %d Zustände (%d unlesbar), %d Punkt-Bahnen, %d Regeln (%.0f s) -> %s' % (
        a.fam, len(files), nst, bad, len(pts), len(rules), time.time() - t0, a.out))


if __name__ == '__main__':
    main()
