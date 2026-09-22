"""xaudit-family-F: EXACT check of F1 Step 3 (chord of a line perpendicular to e through a unit
square of tilt t at e-offset u from its centre), independent of the derivation: clip the exact
rational polygon (Pythagorean rotation (c,s) = ((m^2-n^2)/(m^2+n^2), 2mn/(m^2+n^2))) with the
vertical line x = u and measure the open chord, then compare with
   flat: 1/c                       for |u| <= (c-s)/2
   tip : (w/2 - |u|)/(s c)         for (c-s)/2 <= |u| <= w/2
Also checks the zone claim: for every u < z := w/2 - room*s*c the chord exceeds room, at a dense
set of rational u including u just below z, and that the chord at u = z equals room exactly, and
that the chord for u slightly above z is < room (so the zone bound is sharp, not merely valid).
Everything is Fraction; done/total printed.
"""
from fractions import Fraction as Fr
import sys

def rot(c, s, x, y):
    return (c * x - s * y, s * x + c * y)

def vertical_chord(c, s, u):
    """length of the open chord of the line x = u in the interior of the square R_t Q."""
    V = [rot(c, s, Fr(1, 2), Fr(1, 2)), rot(c, s, -Fr(1, 2), Fr(1, 2)),
         rot(c, s, -Fr(1, 2), -Fr(1, 2)), rot(c, s, Fr(1, 2), -Fr(1, 2))]
    ys = []
    for i in range(4):
        (x1, y1), (x2, y2) = V[i], V[(i + 1) % 4]
        if x1 == x2:
            if x1 == u: ys += [y1, y2]
            continue
        lo, hi = min(x1, x2), max(x1, x2)
        if lo <= u <= hi:
            tpar = (u - x1) / (x2 - x1)
            ys.append(y1 + tpar * (y2 - y1))
    if len(ys) < 2: return Fr(0)
    return max(ys) - min(ys)

def formula(c, s, u):
    w = c + s; u = abs(u)
    if u <= (c - s) / 2: return 1 / c
    if u <= w / 2: return (w / 2 - u) / (s * c)
    return Fr(0)

def main():
    L0 = Fr(11689, 2500)
    total = 0; good = 0
    # Pythagorean rotations with angle between ~2 deg and ~13 deg
    for (m, n) in ((30, 1), (20, 1), (15, 1), (12, 1), (10, 1), (9, 1), (8, 1), (7, 1), (13, 2), (11, 2)):
        c = Fr(m * m - n * n, m * m + n * n); s = Fr(2 * m * n, m * m + n * n)
        assert c * c + s * s == 1 and 0 < s < c
        w = c + s
        # formula vs clipping on a dense rational grid of u in [-w/2 - 1/10, w/2 + 1/10]
        for k in range(-70, 71):
            u = k * (w / 2 + Fr(1, 10)) / 70
            total += 1
            if vertical_chord(c, s, u) == formula(c, s, u): good += 1
            else:
                print("MISMATCH at c=%s s=%s u=%s: clip=%s formula=%s" % (c, s, u, vertical_chord(c, s, u), formula(c, s, u)))
        # zone claim with room for sigma in {1, 1/w(1/2deg)-ish, 1/w(1/64)-ish}: use three rational rooms
        for room in (L0 - 4, L0 - 4 * Fr(991386381, 10 ** 9), L0 - 4 * Fr(984734356, 10 ** 9)):
            z = w / 2 - room * s * c
            total += 1
            ok = True
            # sharpness: chord at u=z equals room exactly (z lies on the tip part since z >= (c-s)/2)
            if not (z >= (c - s) / 2 and vertical_chord(c, s, z) == room): ok = False
            # every u < z gives chord > room (check at 200 points incl. very near z) and u slightly > z gives < room
            for j in range(1, 201):
                u = z * (1 - Fr(1, j * j * 50))
                if not vertical_chord(c, s, u) > room: ok = False
            for j in range(1, 6):
                u = z + (w / 2 - z) / (10 ** j)
                if not vertical_chord(c, s, u) < room: ok = False
            good += ok
            if not ok: print("ZONE FAILURE c=%s s=%s room=%s" % (c, s, room))
    print("DONE %d/%d exact checks passed (chord formula vs polygon clipping; zone lemma sharp)." % (good, total))
    return good == total

if __name__ == "__main__":
    sys.exit(0 if main() else 1)
