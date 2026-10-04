"""ap3b.py -- rti-adv supplementary checks on the (B2) families (exact):
  * maximal centre displacement rate max_i |(dx_i, dy_i)| per family (claimed 10, 7.874, 3.235,
    27.57, 36.55);
  * the SLACK halves of E1's single fault lines that are not in fo_hier.caps, at unshifted heights:
      x=1 right   : horizontal lines, cut {x <= 1}, requirement 6 (squares 9,10,11,12,14,16);
      x=L-1 left  : horizontal lines, cut {x >= L-1}, requirement 7;
      above(2)    : vertical lines, cut {y <= 2}, requirement 4 (split 6|4 at the lowest height);
    along every family on its (0, TAU0].
  * Y15B <= L(tau) - 2 on the whole interval (the unshifted y15-bottom height stays admissible).
Replay: python teams/team-b/runs/20260923-01/rti-adv/ap3b.py   (last line AP3B: DONE)
"""
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ak import J, need, sign, bsign  # noqa: E402
from ae1 import e1, flexes, verts  # noqa: E402
from ap2 import T  # noqa: E402
from ap3 import family_A, load_rays, configure  # noqa: E402
from acap import cap_axis  # noqa: E402


def norm_rate(v):
    best = Fr(0)
    for i in T:
        dx, dy = v[i]
        n2 = dx * dx + dy * dy
        # compare sqrt(n2) via enclosure of n2
        val = n2.approx() if hasattr(n2, 'approx') else Fr(n2)
        best = max(best, val)
    return float(best) ** 0.5


def main():
    F = flexes()
    Y15B = e1()['sq'][15][1] - Fr(1, 2)
    fams = []
    vA, dLA = family_A()
    fams.append(('A E1', 'E1', vA, dLA, Fr(1, 2 ** 10)))
    fams.append(('A E1p', 'E1p', vA, dLA, Fr(1, 2 ** 10)))
    for key, (v, dL) in sorted(load_rays().items()):
        lvl = key.split(' ')[0]
        if lvl == 'H0':
            continue
        fams.append((key[:40], 'E1', v, dL, Fr(1, 2 ** 12) if lvl in ('H1', 'H2') else Fr(1, 2 ** 13)))
    for label, base, v, dL, T0 in fams:
        Lb, sq0 = F[base]
        L, sq = configure(sq0, Lb, v, dL, 'jet', T0)
        obs = [verts(sq[i]) for i in T]
        r1 = cap_axis('H', L, obs, None, 1, None)
        l1 = cap_axis('H', L, obs, None, None, L - 1)
        a2 = cap_axis('V', L, obs, None, 2, None)
        adm = sign(L - 2 - Y15B) > 0
        print(f'{label:42s} rate {norm_rate(v):7.3f}  x=1 right {float(r1.p):.6f}{float(r1.q):+9.3f}t '
              f'{"ok" if sign(r1 - 6) >= 0 else "FAILS"};  x=L-1 left {float(l1.p):.6f}{float(l1.q):+9.3f}t '
              f'{"ok" if sign(l1 - 7) >= 0 else "FAILS"};  above(2) {float(a2.p):.6f}{float(a2.q):+9.3f}t '
              f'{"ok" if sign(a2 - 4) >= 0 else "FAILS"};  Y15B <= L-2: {adm}')
    print('AP3B: DONE')


if __name__ == '__main__':
    main()
