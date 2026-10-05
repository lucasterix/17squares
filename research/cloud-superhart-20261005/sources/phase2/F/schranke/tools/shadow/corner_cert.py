"""Zertifizierung der Eck-Bibliothek (F/schranke, 03.10.2026).  Gleitkomma mit Sicherheitsrändern (Prototyp).

Je Box (θ_i, Site s; Mittelpunkte im gedrehten Rahmen θ_i, kanonische absolute Koordinaten; Kippung θ_i ± dth/2) im
echten Behälter K = [0, L]²: (1) der Strahl von s (innere Normale der nächsten Wand) trifft den Kern der Box; (2)
certify_box(U = Strecke von s bis zum Kerneintritt, K).  Boxen, die nicht bestehen, werden geviertelt (bis Tiefe 2), die
bestandenen Teile bleiben.  Ausgabe: Bibliothek im selben Format mit nur zertifizierten Boxen.
usage: source env.sh; python3 tools/shadow/corner_cert.py --lib C.pkl --out C_cert.pkl [--part i/n]
"""
import os, sys, math, time, pickle, argparse
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shadow_cert import certify_box
from shadow_lib import core_entry
import shadow_nb


def cert_box(b, s, d, thd, dth_half, L, depth=0):
    u0, u1, v0, v1 = (float(x) for x in b)
    tr = math.radians(thd); eu = np.array([math.cos(tr), math.sin(tr)]); ev = np.array([-math.sin(tr), math.cos(tr)])
    c0 = ((u0 + u1) / 2) * eu + ((v0 + v1) / 2) * ev
    du, dv = u1 - u0, v1 - v0
    t = core_entry(s, d, c0, tr, du, dv, dth_half)
    ok = False
    if t is not None:
        ok, _ = certify_box(np.array([s, s + t * d]), c0, tr, du, dv, dth_half, L)
    if ok:
        return [(u0, u1, v0, v1)]
    if depth >= 2 or du * dv < 4e-4:
        return []
    um, vm = (u0 + u1) / 2, (v0 + v1) / 2
    out = []
    for q in ((u0, um, v0, vm), (um, u1, v0, vm), (u0, um, vm, v1), (um, u1, vm, v1)):
        out += cert_box(q, s, d, thd, dth_half, L, depth + 1)
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--lib', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--part', default='0/1')
    a = ap.parse_args()
    d = pickle.load(open(a.lib, 'rb'))
    L = d['L']; th = d['thetas']; dth = d['dth']; xy = d['xy']
    D = shadow_nb.ray_dir(xy, L)
    pi, pn = (int(x) for x in a.part.split('/'))
    keys = sorted(d['lib']); keys = [k for j, k in enumerate(keys) if j % pn == pi]
    out = {}; t0 = time.time(); ain = aok = 0.0; nb_in = nb_ok = 0
    for j, (it, sj) in enumerate(keys):
        good = []
        for b in d['lib'][(it, sj)]:
            nb_in += 1; ain += (b[1] - b[0]) * (b[3] - b[2])
            res = cert_box(b, xy[sj], D[sj], th[it], math.radians(dth / 2), L)
            good += res
        if good:
            G = np.asarray(good, np.float32); out[(it, sj)] = G
            nb_ok += len(G); aok += float(((G[:, 1] - G[:, 0]) * (G[:, 3] - G[:, 2])).sum())
        if j % 500 == 0:
            print('%d/%d Einträge, Boxen %d -> %d, Fläche %.3f (%.0f s)' % (j, len(keys), nb_in, nb_ok, aok / max(ain, 1e-12), time.time() - t0), flush=True)
    d2 = dict(d); d2['lib'] = out; d2['certified'] = dict(part=a.part, area_frac=aok / max(ain, 1e-12), method='certify_box float+margins')
    pickle.dump(d2, open(a.out, 'wb'))
    print('fertig: Boxen %d -> %d, Fläche %.3f' % (nb_in, nb_ok, aok / max(ain, 1e-12)))


if __name__ == '__main__':
    main()
