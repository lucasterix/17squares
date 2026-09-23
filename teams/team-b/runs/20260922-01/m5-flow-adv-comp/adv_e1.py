"""E1 negative control with the independent kernel: for every row, count E1 squares whose folded
tilt is CERTAINLY > delta_k and CERTAINLY > beta_k (tan(folded tilt) = min(|c|,|s|)/max(|c|,|s|)
compared with the kernel's enclosure of tan), for the 60-digit data (archive, as exact decimals)
and for the exact rational packing lp-branch/e1_rational_at_V.json.  An excluded domain of the
candidate requires ALL tilts <= beta_k, so E1 lies outside iff at least one tilt > beta_k.
Usage: python adv_e1.py
"""
import json
from fractions import Fraction as F
import adv_kernel as AK

root = AK.HERE.parents[4]
srcs = {'E1 (60-digit)': json.loads((root / 'archive/legacy_workspace/candidate_data.json').read_text()),
        'E1 rational at V': json.loads((AK.HERE.parent / 'lp-branch/e1_rational_at_V.json').read_text())}
ok = True
for nm, d in srcs.items():
    out = []
    for row in AK.ROWS:
        dl, un, be, _, _ = AK.ROW_CHOICES[row]
        dcl, dch, dsl, dsh = AK.angle_enc(dl, un)
        bcl, bch, bsl, bsh = AK.angle_enc(be, 'deg')
        nd = nb = 0
        for q in d['squares']:
            c, s = abs(F(q['cos'])), abs(F(q['sin']))
            lo, hi = min(c, s), max(c, s)
            if lo * dcl > hi * dsh:      # tan(tilt) > sin_hi/cos_lo >= tan(delta)
                nd += 1
            if lo * bcl > hi * bsh:
                nb += 1
        out.append('%s:%d/%d' % (row, nd, nb))
        ok &= nb > 0
    print(nm, '(tilts > delta / > beta):', ' '.join(out))
print('E1 CONTROL', 'OK: outside every domain (some tilt > beta_k)' if ok else 'FAIL')
