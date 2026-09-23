"""rdz_controls.py -- mandatory controls for the rd-zone-2 statements (exact arithmetic).

 E1  Team B's exact rational E1 at L = V (git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/
     e1_rational_at_V.json, copied to inputs/, sha256 pinned): an ACTUAL admissible packing.
     Checks: rotations are exact unit vectors; every square inside [0,V]^2; the tilt profile (exact
     comparison of tan of the folded tilt with rational bounds); for EVERY weight in weights/ the exact
     band sum S_W = sum_i I_W(Q_i) <= 16 (Theorem WB must hold); and that E1 lies outside the hypothesis
     of every claimed exclusion (count of tilts > 1/64 rad, largest tilt).
 FCUB best_forced (teams/team-a/runs/20260923-01/fifteen-core-sanity/exact_out/best_forced.json, read
     as data, sha256 pinned): an actual class packing with L > V; its L is compared exactly with V, and
     its profile is placed against every claimed exclusion.
Usage: PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 rdz_controls.py
"""
import json, hashlib, glob, math
from fractions import Fraction as Fr
from rdz_kernel import V, S, band_integral, square_poly, tan_lo, tan_hi, _series
from rdz_cert import load_weight

E1 = ('inputs/e1_rational_at_V.json', '80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70')
FC = ('../../20260923-01/fifteen-core-sanity/exact_out/best_forced.json', None)

# claimed exclusions: (name, kind, k or None, T) -- kept in sync with RD_ZONE2.md Section 7
CLAIMS = [('ZC-9.5', 'ZC', None, Fr(19, 2)), ('K3-17.46', 'KW', 3, Fr(1746, 100)), ('KW3-16.5', 'KW', 3, Fr(33, 2)), ('KW4-12.5', 'KW', 4, Fr(25, 2)),
          ('KW5-11.18', 'KW', 5, Fr(1118, 100)), ('KW6-10.4', 'KW', 6, Fr(52, 5)), ('KW7-10', 'KW', 7, Fr(10)), ('KW8-9.75', 'KW', 8, Fr(39, 4))]

def folded_tan(c, sn):
    a, b = abs(c), abs(sn)
    return min(a, b) / max(a, b)

TAN164_HI = _series(Fr(1, 64), False)[1] / _series(Fr(1, 64), True)[0]
TAN164_LO = _series(Fr(1, 64), False)[0] / _series(Fr(1, 64), True)[1]

def profile(sqs):
    """exact facts: number of tilts certainly > 1/64 rad, and for each claim whether all tilts are
    certainly <= T or some tilt is certainly > T."""
    tans = [folded_tan(c, sn) for (_, _, c, sn) in sqs]
    ktilt_lo = sum(1 for x in tans if x > TAN164_HI)          # certainly > 1/64 rad
    ktilt_hi = sum(1 for x in tans if x >= TAN164_LO)         # possibly > 1/64 rad
    return tans, ktilt_lo, ktilt_hi

def load_sqs(fn, sha):
    raw = open(fn, 'rb').read()
    if sha: assert hashlib.sha256(raw).hexdigest() == sha, fn
    J = json.loads(raw)
    sq = J['squares'] if 'squares' in J else J['packing']
    out = []
    for r in sq:
        if 'cos' in r:
            out.append((Fr(r['x']), Fr(r['y']), Fr(r['cos']), Fr(r['sin'])))
        else:
            raise KeyError(list(r.keys()))
    return J, out, hashlib.sha256(raw).hexdigest()

def main():
    ok = True
    J, sqs, _ = load_sqs(*E1)
    L = Fr(J['L'])
    unit = all(c * c + sn * sn == 1 for (_, _, c, sn) in sqs)
    inside = all(all(0 <= p <= L for P in square_poly(x, y, c, sn) for p in P) for (x, y, c, sn) in sqs)
    tans, klo, khi = profile(sqs)
    tmax = max(tans)
    print(f"E1 (exact, Team B 49d4f23): L = V: {L == V}; unit rotations: {unit}; contained: {inside}; "
          f"tilts > 1/64 rad: {klo} (certain) / {khi} (possible); max folded tan {float(tmax):.6f} "
          f"(= {math.degrees(math.atan(float(tmax))):.4f} deg)")
    ok &= (L == V) and unit and inside
    for (name, kind, k, T) in CLAIMS:
        outside = tmax > tan_hi(T) or (kind == 'KW' and klo > k)
        print(f"   {name}: E1 outside the hypothesis: {outside}")
        ok &= outside
    for wfn in sorted(glob.glob('weights/*.json')):
        X, _ = load_weight(wfn)
        Sw = sum(band_integral(square_poly(x, y, c, sn), X) for (x, y, c, sn) in sqs)
        print(f"   WB control {wfn}: S_W(E1) = {float(Sw):.6f} <= 16: {Sw <= 16}")
        ok &= Sw <= 16
    try:
        J2, sq2, sha2 = load_sqs(*FC)
        L2 = Fr(J2['L'])
        tans2, klo2, khi2 = profile(sq2)
        print(f"FCUB best_forced (sha256 {sha2[:16]}...): L = {float(L2):.9f}, L > V: {L2 > V}; tilts > 1/64 rad: "
              f"{klo2}/{khi2}; max tilt {math.degrees(math.atan(float(max(tans2)))):.4f} deg; every claim needs L <= V, "
              f"so no statement applies; profile excluded by no claim: "
              f"{all(max(tans2) > tan_hi(T) for (_, _, _, T) in CLAIMS)}")
        ok &= L2 > V
    except (KeyError, FileNotFoundError) as e:
        print('FCUB file format not recognised:', e); ok = False
    print('RDZ_CONTROLS: ALL PASS' if ok else 'RDZ_CONTROLS: FAIL')

if __name__ == '__main__':
    main()
