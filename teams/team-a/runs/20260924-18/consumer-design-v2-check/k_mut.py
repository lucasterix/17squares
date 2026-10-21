"""k_mut.py -- exact check of the S1J mutation witnesses (NON-AUTHOR check, Team A run 20260924-18).

The author reports that dropping T0 or T1 leaves the S1J propagation NOT REFUTED at depth 7 (inconclusive), and
concludes that the mechanism needs both T.  An inconclusive propagation does not prove that.  Here the claim is
decided by exact model points: fourteen tilt-0 token centres (from disc_mut.py, floats, DISCOVERY) are read as exact
decimals, clamped into the si12 Fix boxes at L0 = 4675/1000, and every S1J row with only the kept T is verified
exactly, with the stronger tilt-0 requirement |p - z_i| >= (1 + w(t_i))/2 >= R_i.
Usage: PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 k_mut.py -> K MUT PASS / FAIL
"""
from fractions import Fraction as F

import k_geom as g

WM = [F(388093, 1000000), F(502689, 1280000)]
WZ = [(F(2143266, 10 ** 6), F(3105171, 10 ** 6)), (F(1408515, 10 ** 6), F(2392746, 10 ** 6))]
DATA = {
    'noT0 (T1 kept)': ([1], {(0, 0): ('0.784371', '0.811193'), (0, 2): ('0.508313', '3.199225'), (0, 3): ('0.964050', '4.096565'), (1, 0): ('1.944271', '0.527787'), (1, 1): ('2.214975', '1.492527'), (1, 3): ('1.950085', '3.918407'), (2, 0): ('3.019243', '0.773518'), (2, 1): ('3.007277', '2.110171'), (2, 2): ('3.099568', '3.107911'), (2, 3): ('2.949011', '4.098536'), (3, 0): ('4.102973', '0.757573'), (3, 1): ('3.940905', '1.746379'), (3, 2): ('4.084752', '2.818094'), (3, 3): ('3.921006', '3.806623')}),
    'noT1 (T0 kept)': ([0], {(0, 0): ('0.808048', '0.629515'), (0, 2): ('0.829637', '2.602346'), (0, 3): ('0.600912', '3.967462'), (1, 0): ('1.734584', '1.011005'), (1, 1): ('1.636472', '2.008190'), (1, 3): ('1.581417', '4.175000'), (2, 0): ('2.622218', '0.546127'), (2, 1): ('2.855667', '1.523911'), (2, 2): ('3.173766', '2.474078'), (2, 3): ('2.815744', '4.109154'), (3, 0): ('3.623986', '0.524573'), (3, 1): ('4.032697', '1.958091'), (3, 2): ('4.164482', '2.982478'), (3, 3): ('3.816020', '4.050402')}),
}
ok = True
for name, (keep, raw) in DATA.items():
    P = {}
    for t, (x, y) in raw.items():
        (x0, x1), (y0, y1) = g.fixbox(t, g.L0)
        P[t] = (min(max(F(x), x0), x1), min(max(F(y), y0), y1))
    assert sorted(P) == sorted(g.TOKS)
    d2 = lambda p, q: (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2
    mt = min(d2(P[a], P[b]) for a in P for b in P if a < b)
    ms = min(d2(P[t], WZ[i]) - ((1 + g.width(WM[i])) / 2) ** 2 for t in P for i in keep)
    weaker = all(g.R2_tok(WM[i]) <= ((1 + g.width(WM[i])) / 2) ** 2 for i in keep)
    good = mt >= 1 and ms >= 0 and weaker
    ok = ok and good
    print('%s mutation %s: 14 tilt-0 tokens in the L0 Fix boxes, token d^2 min %.6f >= 1, kept-T slack min %.6f >= 0'
          % ('PASS' if good else 'FAIL', name, float(mt), float(ms)))
print('K MUT PASS' if ok else 'K MUT FAIL')
