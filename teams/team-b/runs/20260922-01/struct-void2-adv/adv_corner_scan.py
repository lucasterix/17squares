"""A8 (exact): all 'clean corners' of E1V / E1R in the LITERAL sense of VOID2.tex Corollary 8
(R1, R2 contained in obstacles -- squares of ANY tilt or the container complement; p, q >= 4/5,
w1, w2 >= 1/2, alpha, beta <= 1/64; K' inside [0,L]^2; every square meeting the box (1/64, 4/5)^2 of
the frame has tilt >= t0), and the same with the REPAIRED definition (the obstacles holding R1, R2 do
not meet the box).  Frames: x -> c + (sx x, sy y), sx, sy in {1,-1} (the x<->y swap gives the same
corner with R1, R2 exchanged; all conditions are symmetric).

For each frame and each pair of obstacles (A holds R1, B holds R2) the set of admissible corner
points c is computed exactly as a union of convex polygons:
    D1(A) = {c : c + R1 in A},  D2(B) = {c : c + R2 in B},  Cdom = {c : c + K' in [0,L]^2},
minus the closed sets F (+) (-box) of every square F of tilt < t0 (F meets the open box iff c lies in
the interior of F (+) (-box)).  Pieces of positive area are reported (an open set of corners).
Replay: python teams/team-b/runs/20260922-01/struct-void2-adv/adv_corner_scan.py
"""
from fractions import Fraction as F
import sys
from adv_kernel import (load_e1v, load_e1r, verts, tan_tilt, inter, inter_area, diff_many, area, rect,
                        ccw, cross, V, fl, clip_hp)

EPS = F(1, 64)
S0, C0 = F(3, 5), F(4, 5)
R1L = rect(F(-1, 2), F(0), EPS, F(4, 5))       # smallest admissible R1 (beta = eps0, w1 = 1/2, p = 4/5)
R2L = rect(EPS, F(4, 5), F(-1, 2), F(0))
BOXL = rect(EPS, F(4, 5), EPS, F(4, 5))
PP = S0 * C0 / (S0 + C0)
KPL = clip_hp(clip_hp([(F(0), F(0)), (S0, F(0)), (PP, PP), (F(0), S0)], F(-1), F(0), -EPS), F(0), F(-1), -EPS)
BIG = F(20)


def hull(pts):
    pts = sorted(set(pts))
    if len(pts) <= 2:
        return pts
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def fr(p, sx, sy):
    return (sx * p[0], sy * p[1])


def contain_set(P, RL, sx, sy):
    """{c : c + frame(RL) subset of convex P}"""
    D = None
    for r in RL:
        g = fr(r, sx, sy)
        T = [(p[0] - g[0], p[1] - g[1]) for p in P]
        D = T if D is None else inter(D, T)
        if not D or len(D) < 3:
            return []
    return D


def wall_sets(RL, sx, sy, L):
    """convex pieces of {c : c + frame(RL) outside (0,L)^2} (one per closed half-plane), clipped to a
    big box."""
    out = []
    xs = [fr(r, sx, sy)[0] for r in RL]
    ys = [fr(r, sx, sy)[1] for r in RL]
    big = rect(-BIG, BIG, -BIG, BIG)
    out.append(clip_hp(big, F(1), F(0), -max(xs)))            # c_x + max <= 0
    out.append(clip_hp(big, F(-1), F(0), -(L - min(xs))))     # c_x + min >= L
    out.append(clip_hp(big, F(0), F(1), -max(ys)))
    out.append(clip_hp(big, F(0), F(-1), -(L - min(ys))))
    return [o for o in out if len(o) >= 3]


def cdom(sx, sy, L):
    xs = [fr(v, sx, sy)[0] for v in KPL]
    ys = [fr(v, sx, sy)[1] for v in KPL]
    return rect(-min(xs), L - max(xs), -min(ys), L - max(ys))


def forbidden(Fq, sx, sy):
    """closure of {c : F meets the open box c + frame(BOXL)} = F (+) (-frame(BOXL))"""
    bx = [fr(b, sx, sy) for b in BOXL]
    return ccw(hull([(p[0] - b[0], p[1] - b[1]) for p in verts(Fq) for b in bx]))


def scan(sq, L, label, verbose=True):
    t0 = F(3, 4)
    flat = [q for q in sq if tan_tilt(q) < t0]
    found = []
    for sx in (1, -1):
        for sy in (1, -1):
            Cd = cdom(sx, sy, L)
            forb = [(q, forbidden(q, sx, sy)) for q in flat]
            # candidate holders of R1 and R2
            H1 = [(q['i'], contain_set(verts(q), R1L, sx, sy)) for q in sq]
            H1 = [(n, [D]) for n, D in H1 if D] + [('wall', wall_sets(R1L, sx, sy, L))]
            H2 = [(q['i'], contain_set(verts(q), R2L, sx, sy)) for q in sq]
            H2 = [(n, [D]) for n, D in H2 if D] + [('wall', wall_sets(R2L, sx, sy, L))]
            for (n1, D1s) in H1:
                for (n2, D2s) in H2:
                    if n1 == n2 and n1 != 'wall':
                        continue
                    for D1 in D1s:
                        for D2 in D2s:
                            D = inter(D1, D2)
                            if not D or len(D) < 3:
                                continue
                            D = inter(D, Cd)
                            if not D or len(D) < 3 or area(D) == 0:
                                continue
                            rel = [G for (q, G) in forb if inter_area(D, G) > 0]
                            pieces = [p for p in diff_many(D, rel) if area(p) > 0]
                            if not pieces:
                                continue
                            tot = sum(area(p) for p in pieces)
                            # which squares meet the box for a sample corner (centroid of the largest piece)
                            pc = max(pieces, key=area)
                            c = (sum(p[0] for p in pc) / len(pc), sum(p[1] for p in pc) / len(pc))
                            boxg = [(c[0] + fr(b, sx, sy)[0], c[1] + fr(b, sx, sy)[1]) for b in BOXL]
                            meet = [q['i'] for q in sq if inter_area(verts(q), boxg) > 0]
                            holders_meet = [n for n in (n1, n2) if n in meet]
                            found.append(dict(sx=sx, sy=sy, A=n1, B=n2, area=tot, c=c, meet=meet,
                                              legit=not holders_meet, pieces=pieces))
                            if verbose:
                                print(f'    {label} frame ({sx:+d},{sy:+d}) R1 in {n1!s:>4}, R2 in {n2!s:>4}: corner set'
                                      f' area {float(tot):.3e}, sample c=({float(c[0]):.4f},{float(c[1]):.4f}),'
                                      f' box met by {meet}; holders meeting the box {holders_meet}'
                                      f' -> {"REPAIRED-CLEAN" if not holders_meet else "literal only"}')
    return found


if __name__ == '__main__':
    for label, loader in (('E1V', load_e1v), ('E1R', load_e1r)):
        sq = loader()
        print(f'A8  {label}: clean corners in the literal sense of Cor. 8 (exact corner sets)')
        res = scan(sq, V, label)
        print(f'    {label}: {len(res)} (frame, R1-holder, R2-holder) classes, '
              f'{sum(1 for r in res if r["legit"])} with holders off the box')
        sys.stdout.flush()
