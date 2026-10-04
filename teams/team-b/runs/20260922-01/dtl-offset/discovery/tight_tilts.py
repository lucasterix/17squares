# Pythagorean rational tilts within ~1e-9 deg of E1's signed tilts (used by dtight.py and make_witness2.py).
# The rational (cos, sin) are exact; the distance to E1 is bounded exactly in make_witness2.py.
import json, os
from fractions import Fraction as F
from decimal import Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..', '..'))
E1PATH = os.path.join(ROOT, 'archive', 'legacy_workspace', 'candidate_data.json')
NDEN = 10 ** 5


def e1_half_tangents():
    d = json.load(open(E1PATH, encoding='utf-8'))
    out = []
    for q in d['squares']:
        c, s = F(Decimal(q['cos'])), F(Decimal(q['sin']))
        out.append(s / (1 + c))          # tan(theta/2) of the 60-digit data (exact rational of the decimals)
    return out


def tight_tilts(nden=NDEN):
    res = []
    for t in e1_half_tangents():
        if t == 0:
            res.append((F(1), F(0), F(0), F(0)))
            continue
        tr = t.limit_denominator(nden)
        c = (1 - tr * tr) / (1 + tr * tr)
        s = 2 * tr / (1 + tr * tr)
        res.append((c, s, tr, t))
    return res


if __name__ == '__main__':
    for i, (c, s, tr, t) in enumerate(tight_tilts()):
        print(i, tr, float(abs(tr - t)))
