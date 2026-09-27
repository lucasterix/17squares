"""Closed forms of the new pocket-type mechanisms (hand-derived, see tex) and float checks against sub-word LPs. FLOAT."""
import sys, math
D2R = math.pi / 180   # O1: reduced copy (see CHANGES.md); was 'from words import *' (wlib.py line 15: D2R = math.pi / 180)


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
