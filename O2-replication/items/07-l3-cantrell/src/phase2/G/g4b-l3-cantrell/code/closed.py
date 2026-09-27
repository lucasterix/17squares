"""Closed forms of the new pocket-type mechanisms (hand-derived, see tex) and float checks against sub-word LPs. FLOAT."""
import sys, math
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell/code')
from words import *


def H_C2(tR, tL):
    """double arch with independent tilts: right pair 13,15 at tilt tR, left pair 14,16 at tilt tL (deg)."""
    a, b = tR * D2R, tL * D2R
    cR, sR, cL, sL = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
    omR, omL = cR + sR, cL + sL
    KR = cR * omR / 2 + sR * (2 + omR / 2) + 1 + (1 + omR) / 2
    KL = cL * omL / 2 + sL * (2 + omL / 2) + 1 + (1 + omL) / 2
    S = math.sin(a + b)
    al, be = cL / S, cR / S
    return (0.5 + al * KR + be * KL) / (1 + al * cR)


def H_L3(th, ga):
    """L3 pocket mechanism (hand derivation): chains 11->0->6->14 (u), 11->5->16 (p2), 16->2->3 (u), 13->4->6->1->3 (v)."""
    t, g = th * D2R, ga * D2R
    c, s, cg, sg = math.cos(t), math.sin(t), math.cos(g), math.sin(g)
    rho = 0.5 * (1 + c + s)
    rhog = 0.5 * (1 + cg + sg)
    K = (c + s) / 2 + s * (c / 2 + rho + 1) + c * s * (c + s) / 2 + c * c / 2 + c * c * rho + 3 * c
    rhs = math.cos(t - g) / 2 + sg * (2 * rho + 1) + 2 * c * rhog + sg * (c / 2 + 1.5 * s) + c * sg / 2
    coefL = sg * (c + s) + c * cg * (1 + c * s) / (s * s)
    return (rhs + c * cg * K / (s * s)) / coefL


C_ARCH = ['3-9', '3-13', '13-15', '1-15', '4-10', '4-14', '14-16', '1-16']
L3_H = ['0-6', '0-11', '1-3', '1-6', '2-3', '2-16', '4-6', '4-13', '5-11', '5-16', '6-14', '8-14']
L3_F = ['0-6', '0-11', '1-7', '1-15', '5-7', '5-10', '5-11', '6-14', '8-14', '8-15']   # B4 tree (8-15, not the vertex-vertex 14-15)
L3_FULL = [l[0] for l in L3_WORD.LINKS if l[0] != '14-15']   # 14-15 is a vertex-vertex contact: cell margin 0, not forced


def sub(W, keep):
    return [l[0] for l in W.LINKS if l[0] not in keep]


if __name__ == "__main__":
    print('Cantrell: H_C2 vs arch sub-word LP (cells on)')
    for tR, tL in [(37.046, 37.046), (33, 33), (30, 40), (40, 30), (25, 45), (20, 20), (35, 39)]:
        g = C_WORD.G(c_angles(tR, tL), drop=sub(C_WORD, C_ARCH))
        g0 = C_WORD.G(c_angles(tR, tL), drop=sub(C_WORD, C_ARCH), cells=False)
        print('  tR=%6.3f tL=%6.3f H_C2=%.9f arch-LP=%.9f (no cells %.9f) H_C(common)=%s' % (tR, tL, H_C2(tR, tL), g, g0, '%.9f' % H_C(tR) if tR == tL else '-'))
    print('L3: H_L3 vs H-sub-word LP; F_L3 vs F-sub-word LP')
    for th, ga in [(L3_TH, L3_GA), (L3_TH, L3_GA + 0.5), (L3_TH + 1, L3_GA), (47, 37), (52, 37), (45, 30), (55, 45)]:
        a = l3_angles(th, ga)
        gh = L3_WORD.G(a, drop=sub(L3_WORD, L3_H))
        gh0 = L3_WORD.G(a, drop=sub(L3_WORD, L3_H), cells=False)
        gf = L3_WORD.G(a, drop=sub(L3_WORD, L3_F))
        print('  th=%6.3f ga=%6.3f H_L3=%.9f H-LP=%.9f (nocells %.9f) | F_L3=%.9f F-LP=%.9f | G=%.9f' % (th, ga, H_L3(th, ga), gh, gh0, F_L3(th, ga), gf, L3_WORD.G(a)))
