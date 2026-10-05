"""Zertifizierung der Schattenbox-Bibliothek (F/schranke, 03.10.2026).  Gleitkomma mit Sicherheitsrändern (Prototyp);
die exakte Fassung ersetzt certify_box durch eine rationale Rechnung mit demselben Ablauf.

Für jede Box (θ_i, Höhenklasse [h0, h1)): Behälter Halbebene y >= 0 (Site bei x = 50, Behälterseite 100: die anderen Wände
sind außer Reichweite), Lagen = Mittelpunkte in der Box (gedrehter Rahmen θ_i, relativ zur Site) × Kippung θ_i ± dth/2.
Geprüft: (1) der senkrechte Strahl von (50, h) trifft für alle h ∈ [h0, h1) den Kern der Box (Kern über h1 bei x = 50);
(2) certify_box(U = Strecke von (50, h0) bis zum Kerneintritt): kein Einheitsquadrat in der Halbebene trifft U, ohne jedes
Quadrat der Box zu überlappen.  Dann liegt jede Site der Höhenklasse für jede Lage der Box im Strahl-Schatten.
Ausgabe: dieselbe Bibliothek, nur zertifizierte Boxen (Rest gezählt), plus Statistik.
usage: source env.sh; python3 tools/shadow/wall_boxes_cert.py --lib B.pkl --out B_cert.pkl [--part i/n]
"""
import os, sys, math, time, pickle, argparse
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shadow_cert import certify_box
from shadow_lib import core_entry

X0 = 50.0; BIG = 100.0


def cert_one(box, thd, dth_half, h0, h1):
    u0, u1, v0, v1 = box
    tr = math.radians(thd); eu = np.array([math.cos(tr), math.sin(tr)]); ev = np.array([-math.sin(tr), math.cos(tr)])
    c0 = np.array([X0, 0.0]) + ((u0 + u1) / 2) * eu + ((v0 + v1) / 2) * ev
    du, dv = u1 - u0, v1 - v0
    d = np.array([0.0, 1.0])
    s_lo = np.array([X0, h0]); s_hi = np.array([X0, h1])
    t_lo = core_entry(s_lo, d, c0, tr, du, dv, dth_half)
    t_hi = core_entry(s_hi, d, c0, tr, du, dv, dth_half)
    if t_lo is None or t_hi is None:
        return False
    U = np.array([s_lo, s_lo + t_lo * d])
    ok, _ = certify_box(U, c0, tr, du, dv, dth_half, BIG)
    return ok


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--lib', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--part', default='0/1')
    a = ap.parse_args()
    d = pickle.load(open(a.lib, 'rb'))
    pi, pn = (int(x) for x in a.part.split('/'))
    th = d['thetas']; dth = d['dth']; hb = d['hbins']; dh = d['dh']
    keys = sorted(d['lib'])
    keys = [k for j, k in enumerate(keys) if j % pn == pi]
    out = {}; nok = nbad = 0; t0 = time.time(); area_ok = area_all = 0.0
    for j, (it, ih) in enumerate(keys):
        good = []
        for box in d['lib'][(it, ih)]:
            ar = (box[1] - box[0]) * (box[3] - box[2]); area_all += ar
            if cert_one(box, th[it], math.radians(dth / 2), hb[ih], hb[ih] + dh):
                good.append(box); nok += 1; area_ok += ar
            else:
                nbad += 1
        out[(it, ih)] = good
        if j % 50 == 0:
            print('%d/%d Klassen, Boxen ok %d, nicht %d, Fläche %.3f (%.0f s)' % (j, len(keys), nok, nbad, area_ok / max(area_all, 1e-12), time.time() - t0), flush=True)
    d2 = dict(d); d2['lib'] = out; d2['certified'] = dict(ok=nok, bad=nbad, area_frac=area_ok / max(area_all, 1e-12), part=a.part,
                                                           method='certify_box float+margins')
    pickle.dump(d2, open(a.out, 'wb'))
    print('fertig: ok %d, nicht %d, Flächenanteil %.3f' % (nok, nbad, area_ok / max(area_all, 1e-12)))


if __name__ == '__main__':
    main()
