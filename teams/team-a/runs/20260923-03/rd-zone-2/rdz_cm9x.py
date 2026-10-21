"""rdz_cm9x.py -- how the area route sees Team B's CM9X relaxation witnesses (exact).

Inputs: inputs/cm9x_*.json, copied verbatim with
  git show 5ad22aa:teams/team-b/runs/20260923-01/cm9-evade/<name>.json
(sha256 pinned below).  Square convention (CM9X cm9x_core.py): half-angle tangent tau,
cos = (1-tau^2)/(1+tau^2), sin = 2 tau/(1+tau^2), centre (cx, cy), unit side.

For each witness (a RELAXATION, not a packing) this prints, in exact arithmetic:
  * the unsigned tilts (float display only);
  * S_unif = sum_i I_W(Q_i) for the uniform band weight (X = [[1]]), which Theorem WB bounds by 16
    for every actual packing with L <= V;
  * a phase p in Pi and a probe point of Lambda_p lying in the interiors of two of its squares
    (so the point capacity of Lemma P0 fails there), if one is found on a rational search grid.
Usage: PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 rdz_cm9x.py
"""
import json, hashlib, math
from fractions import Fraction as Fr
from rdz_kernel import S, D, H, V, band_integral, square_poly, rot_from_u

PINS = {
    'cm9x_witness_R3diag_m1_caseA_V.json': '5308f675c1008c36911de4f11ea3022dd4d373b66bcb2318755243205b3753ce',
    'cm9x_witness_R3diag_m1_caseC_L462.json': '1123d936133dd00f7a8c13925427e919e70a3dd31f08cb430c811672e12b1b5b',
    'cm9x_witness_R4D_m1_L466.json': 'ea0fdc66b5e5274e72fd23fd05038f88dea02d154b8efd708188959e5ef64fed',
    'cm9x_witness_R4D_m1_V.json': 'd299000c458a4cf1bb29042451450189066c3f4e64e59d4874dece157f11080d',
    'cm9x_witness_R4_m1_L466.json': 'b09f7553b75abdd17ee2550aad663e517adb52c0ef028aec93a17be90252fd29',
    'cm9x_witness_R4_m1_V.json': '4c1a15308b73efefe326c51e885a43be8d66e233a35da6edbc12472b310c6d00',
}

def inside(P, sq):
    cx, cy, c, sn = sq
    a = P[0] - cx; b = P[1] - cy
    return abs(a * c + b * sn) < Fr(1, 2) and abs(-a * sn + b * c) < Fr(1, 2)

def main():
    out = {}
    for fn, sha in PINS.items():
        raw = open('inputs/' + fn, 'rb').read()
        assert hashlib.sha256(raw).hexdigest() == sha, fn
        J = json.loads(raw)
        sqs = []
        tilts = []
        for r in J['squares']:
            c, sn = rot_from_u(Fr(r['tau']))
            sqs.append((Fr(r['cx']), Fr(r['cy']), c, sn))
            t = abs(math.degrees(math.atan2(float(sn), float(c)))) % 90
            tilts.append(min(t, 90 - t))
        L = Fr(J['L'])
        Su = sum(band_integral(square_poly(cx, cy, c, sn), [[Fr(1)]]) for (cx, cy, c, sn) in sqs)
        # search a double-covered probe point on a rational grid of phases
        dbl = None
        n = 24
        for i in range(n + 1):
            if dbl: break
            for j in range(n + 1):
                p = (D + H * Fr(i, n), D + H * Fr(j, n))
                for a in range(4):
                    for b in range(4):
                        P = (p[0] + a * S, p[1] + b * S)
                        k = [q for q in range(len(sqs)) if inside(P, sqs[q])]
                        if len(k) >= 2:
                            dbl = (p, P, k); break
                    if dbl: break
                if dbl: break
        wide = max(range(len(tilts)), key=lambda q: tilts[q])
        print(f"{fn}: L = {float(L):.6f}; max tilt {tilts[wide]:.3f} deg (square {wide}); "
              f"second largest {sorted(tilts)[-2]:.3f} deg; S_unif = {float(Su):.6f} "
              f"({'> 16: VIOLATES Theorem WB' if Su > 16 else '<= 16'})")
        if dbl:
            print(f"    probe point {tuple(float(x) for x in dbl[1])} of phase {tuple(float(x) for x in dbl[0])} "
                  f"lies in the interiors of squares {dbl[2]} (point capacity of Lemma P0 fails)")
        out[fn] = {'L': str(L), 'max_tilt_deg': tilts[wide], 'S_unif': str(Su), 'S_unif_float': float(Su),
                   'violates_WB_uniform': Su > 16,
                   'double_probe': None if not dbl else {'phase': [str(x) for x in dbl[0]],
                                                         'point': [str(x) for x in dbl[1]], 'squares': dbl[2]}}
    json.dump(out, open('rdz_cm9x.json', 'w'), indent=1)
    print('RDZ_CM9X: done (exact values in rdz_cm9x.json)')

if __name__ == '__main__':
    main()
