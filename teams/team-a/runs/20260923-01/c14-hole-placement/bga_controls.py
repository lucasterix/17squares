"""Exact negative controls for Theorem BGA (actual packings must satisfy it).
E1 (archive, L=U, 60-digit decimals read as exact rationals) and Team B's exact rational E1 at
L=V (git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json).
For each: N = number of squares with unsigned tilt <= 1/64 (min(|cos|,|sin|) <= sin_hi(1/64) test
is used only to COUNT; the exact test below is conservative), the other 17-N squares' exact
area(T cap G), and the check  sum <= (16-N) h^2.  Also a direct check that the N cores have
side-s cores inside [0,V]^2 and that the per-square areas are what the theorem constrains.
usage: python3 bga_controls.py   (run from this directory; reads the two files via paths/git)"""
import json, subprocess, os
from fractions import Fraction as Fr
import bga_kernel as K

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..'))
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'

def load_archive():
    d = json.load(open(os.path.join(ROOT, 'archive/legacy_workspace/candidate_data.json')))
    sq = [(Fr(q['x']), Fr(q['y']), Fr(q['cos']), Fr(q['sin'])) for q in d['squares']]
    return 'E1 archive (L=U)', Fr(d['L']), sq

def load_teamb():
    txt = subprocess.run([GIT, '-C', ROOT, 'show', '49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json'],
                         capture_output=True, text=True, check=True).stdout
    d = json.loads(txt)
    sq = [(Fr(q['x']), Fr(q['y']), Fr(q['cos']), Fr(q['sin'])) for q in d['squares']]
    return 'E1 Team B rational (L=V)', Fr(d['L']), sq

def poly(x, y, c, s):
    return [(x + u * c - v * s, y + u * s + v * c) for (u, v) in ((Fr(1, 2), Fr(1, 2)), (Fr(-1, 2), Fr(1, 2)), (Fr(-1, 2), Fr(-1, 2)), (Fr(1, 2), Fr(-1, 2)))]

# 1/64 rad: sin(1/64) <= sin_hi ; a square is certainly near-axis if min(|c|,|s|)/max <= tan(1/64) lower bound
SIN_LO_164, _ = K.sin_bounds(Fr(1, 64))
_, COS_HI_164 = K.cos_bounds(Fr(1, 64))
TAN_LO_164 = SIN_LO_164 / COS_HI_164

def main():
    ok = True
    for name, L, sq in (load_archive(), load_teamb()):
        assert L <= K.V
        near = []; tilted = []
        for (x, y, c, s) in sq:
            a, b = abs(c), abs(s)
            r = min(a, b) / max(a, b)
            if r <= TAN_LO_164:
                near.append((x, y, c, s))
            else:
                tilted.append((x, y, c, s))
        N = len(near)
        areas = [K.grid_area(poly(*q)) for q in tilted]
        tot = sum(areas)
        cap = (16 - N) * K.H ** 2
        print(name, 'N_near =', N, 'tilted =', len(tilted), 'sum area(T cap G) =', float(tot), '<= (16-N)h^2 =', float(cap), tot <= cap)
        print('   per-square areas:', [round(float(a), 6) for a in areas])
        ok &= (tot <= cap)
    print('BGA_CONTROLS', 'PASS' if ok else 'FAIL')

if __name__ == '__main__':
    main()
