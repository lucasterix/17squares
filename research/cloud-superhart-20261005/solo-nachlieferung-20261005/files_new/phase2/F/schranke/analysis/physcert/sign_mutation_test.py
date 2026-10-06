"""Vorzeichen-Mutationstest für die physischen Profilprüfer (F/schranke, 06.10.2026; Empfehlung 1 des Cloud-Audits).

Baut aus analysis/physcert/test_plain.json vier physische Zertifikate mit EINEM gewichteten Punktbild (Gewicht 1, Budget 1)
und einer Klasse 'probe' mit Zahl 2, einem Stück (winzige Box um c0) und dem Kettenausschnitt tan(theta/2) in [11/125, 13/125]
(theta ≈ 10,1°–11,9°).  Der Punkt p liegt bei c0 + r (cos 50°, sin 50°), r ≈ 1,212 h (h = halbe Kernseite).  Dann liegt p im
Kern jedes Quadrats mit Zentrum in der Box bei Orientierung +theta, aber in keinem bei -theta (Ränder ≈ 0,03 nativ).
  A: Stück (Box, -1), Punkt p          B: Stück (Box, +1), Punkt p
  C: Stück (Box', -1), Punkt p'        D: Stück (Box', +1), Punkt p'      (' = Spiegelung x -> L - x)
Richtige Semantik (Stück -1 = Orientierung -theta):  Ergebnis(A) = Ergebnis(D) != Ergebnis(B) = Ergebnis(C).
Ignorierte Vorzeichen (Stück -1 wie +1):             Ergebnis(A) = Ergebnis(B) und Ergebnis(C) = Ergebnis(D).
Welche Seite PASS ist, hängt nur von der Drehrichtungskonvention ab; geprüft wird das Muster.
usage: python3 sign_mutation_test.py OUTDIR      (schreibt OUTDIR/sign_{A,B,C,D}.json und OUTDIR/geometry.json)"""
import sys, os, json, math
from fractions import Fraction as F

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test_plain.json')
LNAT = F(4613, 1000)


def d4(x, y, LD):
    return {(a, b) for u, v in ((x, y), (y, x)) for a in (u, LD - u) for b in (v, LD - v)}


def main(out):
    os.makedirs(out, exist_ok=True)
    c = json.load(open(SRC))
    T = F(c['target']); A = F(c['A']); D = c['coordinate_denominator']; LD = int(LNAT * D)
    assert A == LNAT / T
    nb = len(c['point_orbits']) - c['extra_point_orbits']
    nbt = len(c['threshold_orbits']) - c['extra_threshold_orbits']
    ent = [e for e in c['classes'][0]['entries'] if F(e[0]) >= F(11, 125) and F(e[1]) <= F(13, 125)]
    assert ent and all(F(ent[i][1]) == F(ent[i + 1][0]) for i in range(len(ent) - 1))
    h = min(F(e[3]) for e in ent) / 2                     # halbe Kernseite (nativ), kleinste im Ausschnitt
    X0, X1, Y0, Y1 = F(2027, 1000), F(2029, 1000), F(2027, 1000), F(2029, 1000)   # Box in T-Einheiten
    c0 = ((X0 + X1) / 2 * A, (Y0 + Y1) / 2 * A)            # Boxmitte nativ
    r = 1.2123 * float(h); al = math.radians(50)
    p = (int(round((float(c0[0]) + r * math.cos(al)) * D)) + 1234, int(round((float(c0[1]) + r * math.sin(al)) * D)) + 5678)
    pm = (LD - p[0], p[1])
    boxm = [LNAT / A - X1, LNAT / A - X0, Y0, Y1]           # gespiegelte Box in T-Einheiten (x -> L - x nativ)
    # Geometrie-Gegenprobe in Gleitkomma: Abdeckung bei +phi und -phi für Ecken der Box und alle Intervallmitten
    def covered(cx, cy, px, py, phi, hh):
        dx, dy = px - cx, py - cy; ca, sa = math.cos(phi), math.sin(phi)
        u = dx * ca + dy * sa; v = -dx * sa + dy * ca
        return abs(u) < hh and abs(v) < hh
    geo = {'plus_all_covered': True, 'minus_none_covered': True, 'h_native': float(h), 'r_native': r}
    for e in ent:
        phi = 2 * math.atan(float(F(e[2]))); hh = float(F(e[3])) / 2
        for bx in (X0, X1):
            for by in (Y0, Y1):
                cx, cy = float(bx * A), float(by * A)
                geo['plus_all_covered'] &= covered(cx, cy, p[0] / D, p[1] / D, phi, hh)
                geo['minus_none_covered'] &= not covered(cx, cy, p[0] / D, p[1] / D, -phi, hh)
    assert geo['plus_all_covered'] and geo['minus_none_covered'], geo
    for tag, pt, box, sg in (('A', p, [X0, X1, Y0, Y1], -1), ('B', p, [X0, X1, Y0, Y1], 1), ('C', pm, boxm, -1), ('D', pm, boxm, 1)):
        q = dict(c)
        q['point_orbits'] = c['point_orbits'][:nb] + [[pt[0], pt[1]]]
        piw = [[0] * len(w) for w in c['point_image_weights'][:nb]]
        imgs = sorted(d4(pt[0], pt[1], LD))
        piw.append([1 if im == tuple(pt) else 0 for im in imgs])
        assert sum(piw[-1]) == 1
        q['point_image_weights'] = piw
        q['threshold_orbits'] = c['threshold_orbits'][:nbt]
        q['threshold_image_weights'] = [[0] * len(w) for w in c['threshold_image_weights'][:nbt]]
        q['extra_point_orbits'] = 1; q['extra_threshold_orbits'] = 0; q['budget_units'] = 1
        q['classes'] = [dict(name='probe', pieces=[dict(box=[str(v) for v in box], sign=sg)], chain_start=ent[0][0],
                             chain_end=ent[-1][1], entries=ent)]
        q['profile'] = [2]
        q['description'] = 'Vorzeichen-Mutationstest %s (sign %d, Punkt %s)' % (tag, sg, 'p' if pt == p else 'p gespiegelt')
        json.dump(q, open(os.path.join(out, 'sign_%s.json' % tag), 'w'))
    geo.update(p=list(p), p_mirror=list(pm), box=[str(v) for v in (X0, X1, Y0, Y1)], box_mirror=[str(v) for v in boxm],
               intervals=len(ent))
    json.dump(geo, open(os.path.join(out, 'geometry.json'), 'w'), indent=1)
    print(json.dumps(geo))


if __name__ == '__main__':
    main(sys.argv[1])
