"""Create a tied B&B root (tbnb.py) for the frame-profile family (f, c): 17-f interior squares,
c corner squares, f-c side squares (D = 4/5 at side T); every frame pattern with frame count f
and c occupied corners realises this profile.  The side squares are split by the corner-zone
rule (zone width W = 2/5): hL + hR <= 4 - c squares in the zone pieces (tbnb_certify.py checks
the case list and the zone lemma exactly).
Usage: python3 make_tied_roots.py f c [RUNDIR]"""
import sys, os, json
from fractions import Fraction as F

T = F(4675530093604551, 10**15); D = F(4, 5); W = F(2, 5)
f, c = int(sys.argv[1]), int(sys.argv[2])
rundir = sys.argv[3] if len(sys.argv) > 3 else 'tbnb_f%d_c%d' % (f, c)
nint, nside = 17 - f, f - c
assert 0 <= c <= 4 and nside >= 0


def cl(name, n, box):
    return dict(name=name, n=n, box=[str(v) for v in box], k0=0, k1=2486, signs=[1])


cases = []
hmax = 4 - c
for hL in range(hmax + 1):
    for hR in range(hmax + 1 - hL):
        h = hL + hR
        if h > nside:
            continue
        cs = [cl('int', nint, [D, T - D, D, T - D])]
        if c:
            cs.append(cl('corner', c, [0, D, 0, D]))
        if hL:
            cs.append(cl('hugL', hL, [D, D + W, 0, D]))
        if hR:
            cs.append(cl('hugR', hR, [T - D - W, T - D, 0, D]))
        if nside - h:
            cs.append(cl('mid', nside - h, [D + W, T - D - W, 0, D]))
        cases.append([x for x in cs if x['n'] > 0])
root = dict(description='tied profile f=%d with %d corner squares (%d interior, %d side squares, D=4/5 at side T): '
                        'covers every frame pattern with frame count %d and %d occupied corners' % (f, c, nint, nside, f, c),
            case_rule=dict(type='corner_zones', D=str(D), W=str(W), profile=dict(interior=nint, side=nside, corner=c),
                           lemma='at most one square with centre in the two zones of width W at each corner and none at '
                                 'an occupied corner; hL + hR <= 4 - c'),
            cases=cases, res_pos=0.05, res_deg=2.0)
os.makedirs(rundir, exist_ok=True)
json.dump(root, open(os.path.join(rundir, 'root.json'), 'w'), indent=1)
print(rundir, len(cases), 'cases')
