"""rdz4_table.py -- BUILD (not prove) orthant lists for rdz4_profile.py from certified curves.

For each certified weight (SPEC_IN: {"T_z", "weights": [...]}), each tail level x in XS, each k in
KS (k = number of tilts > 1/64 rad; 'any' = no count restriction) and each number e = 1, 2, 3 of
exceptional squares, find the largest candidate y (a bin end point, y >= x) such that the orthant
    k = any :  (y^e ; x^(17-e))                     [tau_1..tau_e <= y, all others <= x]
    k given :  (y^e ; x^(k-e) ; (1/64 rad)^(17-k))  [generator (y^e, x^(k-e)), tail 0]
passes the exclusion test of rdz4_profile.py, keep the best weight, and write SPEC_OUT listing
those orthants (the proof is the run of rdz4_profile.py on SPEC_OUT) and a one-line-per-row table.
Usage: rdz4_table.py SPEC_IN XS KS SPEC_OUT
"""
import sys, json
from fractions import Fraction as Fr
from rdz4_profile import load_curve, deficit, zone_ok, RAD64

def excluded(bins, top, Tz, gen, tail):
    ys = (gen + [tail] * 17)[:17]
    if gen[0] > top: return False
    jstar = sum(1 for y in ys if y != RAD64 and y > Tz)
    return sum(deficit(bins, top, y) for y in ys[:min(17, 9 + jstar)]) < 1

def main():
    spec = json.load(open(sys.argv[1])); XS = [Fr(v) for v in sys.argv[2].split(',')]
    KS = [v for v in sys.argv[3].split(',')]; out = sys.argv[4]
    Tz = Fr(spec['T_z']); assert zone_ok(Tz)
    curves = {w['name']: load_curve(w['file'], w['certs'], w.get('drop_bins', ()))[:2] for w in spec['weights']}
    orth = []; rows = []
    for x in XS:
        for kk in KS:
            for e in (1, 2, 3):
                k = None if kk == 'any' else int(kk)
                if k is not None and e >= k: continue
                best = None
                for nm, (bins, top) in curves.items():
                    cands = sorted(set([b for (a, b, _) in bins if b >= x] + [a for (a, b, _) in bins if a >= x]))
                    for y in cands:
                        if k is None: gen, tail = [y] * e, x
                        else: gen, tail = [y] * e + [x] * (k - e), RAD64
                        if excluded(bins, top, Tz, gen, tail) and (best is None or y > best[0]):
                            best = (y, nm, gen, tail)
                if best and best[0] > x:
                    orth.append({'weight': best[1], 'gen': [str(v) for v in best[2]], 'tail': str(best[3]),
                                 'note': f"k = {kk}, e = {e}, x = {x}"})
                    rows.append(f"x={float(x):5.2f} k={kk:>3} e={e}: y_max = {float(best[0]):6.3f} ({best[1]})")
                else:
                    rows.append(f"x={float(x):5.2f} k={kk:>3} e={e}: none beyond x")
    json.dump({'T_z': spec['T_z'], 'weights': spec['weights'], 'orthants': orth}, open(out, 'w'), indent=1)
    print('\n'.join(rows))

if __name__ == '__main__':
    main()
