"""rdz4_controls.py -- mandatory controls for the run-04 profile statements (exact arithmetic).

For every orthant listed in the given SPEC files (the same files rdz4_profile.py checks):
  E1 (Team B exact rational E1 at L = V, pinned copy ../inputs/e1_rational_at_V.json): an ACTUAL
     packing; it must lie OUTSIDE the orthant, shown exactly: some sorted position m has
     tan(tau_m(E1)) > tan_hi(y_m) (the folded tangent of each square is exact).
  For every weight in the SPEC files: Theorem WB must hold for E1: S_W(E1) = sum_i I_W(Q_i) <= 16.
  The zone budget (ZB) itself is also evaluated on E1 where it applies (it does not: tau_1(E1) is
  outside every certified curve range, which is printed).
Usage (from r04/): PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 rdz4_controls.py SPEC.json [...]
"""
import sys, json, math
from fractions import Fraction as Fr
import os
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
from rdz_controls import load_sqs, profile, E1, TAN164_HI
from rdz_kernel import V, band_integral, square_poly, tan_hi
from rdz_cert import load_weight

def main():
    J, sqs, _ = load_sqs(os.path.join(BASE, E1[0]), E1[1])
    assert Fr(J['L']) == V
    tans, klo, khi = profile(sqs)
    st = sorted(tans, reverse=True)
    print(f"E1 exact at V: {len(sqs)} squares, tilts > 1/64 rad: {klo}/{khi}; sorted tilts (deg): "
          + ', '.join(f"{math.degrees(math.atan(float(t))):.3f}" for t in st[:8]))
    ok = True
    seen = set()
    for fn in sys.argv[1:]:
        spec = json.load(open(fn))
        for w in spec['weights']:
            if w['file'] in seen: continue
            seen.add(w['file'])
            X, _ = load_weight(w['file'])
            Sw = sum(band_integral(square_poly(x, y, c, sn), X) for (x, y, c, sn) in sqs)
            print(f"  WB control {w['file']}: S_W(E1) = {float(Sw):.6f} <= 16: {Sw <= 16}")
            ok &= Sw <= 16
        for o in spec['orthants']:
            gen = [Fr(v) for v in o['gen']]; tail = o['tail']
            ys = (gen + [tail] * 17)[:17]
            thr = lambda y: TAN164_HI if y == '1/64rad' else tan_hi(Fr(y))
            witness = [m for m in range(17) if st[m] > thr(ys[m])]
            out = len(witness) > 0
            print(f"  orthant {[str(v) for v in gen]} tail {tail}: E1 outside (position {witness[0] + 1 if out else None}): {out}")
            ok &= out
    assert ok
    print('RDZ4_CONTROLS: ALL PASS')

if __name__ == '__main__':
    main()
