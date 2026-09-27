"""Full-contact words of L3 (B004) and Cantrell (B006) with independent angles; closed forms. FLOAT scouting.

Frames = the data frames of basins_all_copy.json (normalised to the container [0,L]^2).
Cantrell: squares 13,15 at angle 90deg - tR (data 52.954 = -37.046 mod 90), 14,16 at tL (data -52.954 = 37.046 mod 90),
          45-deg squares 2,7,8, axis squares 1,3,4,9,10,11,12 (5, 6 rattlers/unstressed, 0 rattler at 43.7 deg).
L3:       block squares 0,1,2,3,4,6,7 at theta - 90deg (data -40.406), pocket square 5 at gamma (data 36.139),
          axis squares 8,10,11,13,14,15,16 (9, 12 not in contact with other squares).
"""
import sys, math
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell/code')
from wlib import *

S2 = math.sqrt(2)


def make_word(idx, tol=1e-9, exclude=()):
    P, L, rec = load_basin(idx)
    pc, wc = contacts(P, L, tol=1e-6)
    links = []
    for c in pc:
        if c['gap'] > tol or (c['A'], c['B']) in exclude:
            continue
        links.append(('%d-%d' % (c['A'], c['B']), c['A'], c['B'], c['kind'], c['psi']))
    sq = sorted(set([l[1] for l in links] + [l[2] for l in links]))
    return Word(sq, links), P, L, wc


# ---------------- Cantrell ----------------
C_WORD, C_P, C_L, C_WC = make_word(IDX_C)
C_TAU = 90.0 - math.degrees(C_P[13, 2]) % 90.0          # 37.046 deg (tilt of 13, 15)
C_TAU_L = math.degrees(C_P[14, 2]) % 90.0                # 37.046 deg (tilt of 14, 16)
C_AXIS = [1, 3, 4, 9, 10, 11, 12, 5, 6]
C_45 = [2, 7, 8]


def c_angles(tR=None, tL=None, dev=None, d45=0.0):
    """angles (rad) in the data frame: 13,15 -> (90 - tR) deg, 14,16 -> tL deg, 45-group -> 45 + d45 deg,
    axis -> 0 (mod 90), plus per-square deviations dev (deg)."""
    tR = C_TAU if tR is None else tR
    tL = C_TAU_L if tL is None else tL
    ang = {}
    for q in C_WORD.SQ:
        if q in (13, 15):
            a = 90.0 - tR
        elif q in (14, 16):
            a = tL
        elif q in C_45:
            a = 45.0 + d45
        else:
            a = 0.0
        if dev and q in dev:
            a += dev[q]
        ang[q] = a * D2R
    return ang


def F_C(phi):
    """Cantrell word bound (forcing_v2 Prop cantrell), phi = 90 - tilt in [45, 90) deg."""
    ph = phi * D2R
    c, s = math.cos(ph), math.sin(ph)
    return 2 * (S2 * s * s * math.sin(ph + math.pi / 4) + 2 * s * s + 2 * s + 2 * math.sin(2 * ph) - c + 2 * S2 + 2) / (3 - S2 * math.cos(2 * ph + math.pi / 4))


def H_C(tau):
    """double-arch bound (this strand), common tilt tau of 13,14,15,16."""
    t = tau * D2R
    c, s = math.cos(t), math.sin(t)
    return (4 + c + 6 * s + 2 * c * s) / (c + 2 * s)


# ---------------- L3 ----------------
L3_WORD, L3_P, L3_L, L3_WC = make_word(IDX_L3)
L3_TH = math.degrees(L3_P[1, 2]) % 90.0                  # 49.594
L3_GA = math.degrees(L3_P[5, 2]) % 90.0                  # 36.139
L3_BLOCK = [0, 1, 2, 3, 4, 6, 7]


def l3_angles(th=None, ga=None, dev=None):
    th = L3_TH if th is None else th
    ga = L3_GA if ga is None else ga
    ang = {}
    for q in L3_WORD.SQ:
        if q in L3_BLOCK:
            a = th - 90.0
        elif q == 5:
            a = ga
        else:
            a = 0.0
        if dev and q in dev:
            a += dev[q]
        ang[q] = a * D2R
    return ang


def F_L3(theta, gamma):
    t, g_ = theta * D2R, gamma * D2R
    c, s, cg, sg = math.cos(t), math.sin(t), math.cos(g_), math.sin(g_)
    d = t - g_
    num = math.sin(d) * ((cg + sg) ** 2 / cg + sg * (1 + 3 * math.tan(t) + 2 / c)) + c * (cg + sg) / cg + math.cos(d) + math.sin(d) + 2 * c + s + 2
    return num / (c + s + sg * math.sin(d) * (1 + math.tan(t)))


if __name__ == "__main__":
    print('Cantrell links:', [l[0] + ':' + l[3] for l in C_WORD.LINKS])
    print('tau_R, tau_L =', C_TAU, C_TAU_L, ' G =', C_WORD.G(c_angles()), ' L =', C_L)
    print('F_C(90-tau) =', F_C(90 - C_TAU), ' H_C(tau) =', H_C(C_TAU))
    print('L3 links:', [l[0] + ':' + l[3] for l in L3_WORD.LINKS])
    print('theta, gamma =', L3_TH, L3_GA, ' G =', L3_WORD.G(l3_angles()), ' L =', L3_L, ' F_L3 =', F_L3(L3_TH, L3_GA))
