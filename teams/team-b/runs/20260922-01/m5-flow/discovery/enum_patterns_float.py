"""DISCOVERY ONLY: enumerate incidence patterns of the 8-line two-grid abstraction
(F1 parameters, float geometry for the line positions only; capacity arithmetic exact).
Lines in merged order: 0:q0 1:r3 2:q1 3:r2 4:q2 5:r1 6:q3 7:r0 (q = even index)."""
from fractions import Fraction as F
from itertools import product

V = F(11689, 2500); H = F(1); R = V - 4 * H
NAMES = ['q0', 'r3', 'q1', 'r2', 'q2', 'r1', 'q3', 'r0']
# intervals of consecutive lines of size 2..3 (size>=4 spans > 1)
INTS = [tuple(range(i, i + k)) for k in (2, 3) for i in range(0, 9 - k)]
INTS = [I for I in INTS if any(j % 2 == 0 for j in I) and any(j % 2 == 1 for j in I)]


def cap(nH, nR):
    """max number of A chords (>=H) on a line that also carries nH chords >=H and nR chords >R"""
    best = -1
    for n in range(0, 6):
        tot = H * (n + nH) + R * nR
        ok = tot < V if nR > 0 else tot <= V
        if ok:
            best = n
    return best  # -1 means the T chords alone overflow


def maxA(caps):
    # path DP over size-2 intervals (dominating size-3)
    if min(caps) < 0:
        return -1
    best = {a: a for a in range(0, caps[0] + 1)}  # a_1 on pair (0,1)
    # constraint line0: a1<=caps0 ; line i (1..6): a_i + a_{i+1} <= caps_i ; line7: a7<=caps7
    for i in range(1, 7):
        nb = {}
        for a_prev, v in best.items():
            for a in range(0, caps[i] - a_prev + 1):
                nb[a] = max(nb.get(a, -1), v + a)
        best = nb
    return max(v for a, v in best.items() if a <= caps[7])


# pinned mandatory sets and H-incidences
PIN = {'P1': ({1, 2}, {2}), 'P2': ({3, 4}, {3, 4}), 'P3': ({5, 6}, {5})}
# geometric admissibility of pinned J (float, discovery): line positions
c = 0.87196; S = 0.934615436; b = 0.88215557; Vf = 4.6756
q = [c + j * S for j in range(4)]; r = [Vf - x for x in q]
pos = [q[0], r[3], q[1], r[2], q[2], r[1], q[3], r[0]]
pins = {'P1': (1 + b / 2, Vf - 1 - 5 * b / 2), 'P2': (1 + 3 * b / 2, Vf - 1 - 3 * b / 2), 'P3': (1 + 5 * b / 2, Vf - 1 - b / 2)}


def possible(P, I):
    lo, hi = pins[P]
    return all(min(abs(pos[j] - lo), abs(pos[j] - hi), 0 if lo <= pos[j] <= hi else 9) < 0.5 for j in I)


survivors = []
for m in (3, 4, 5):
    nA = 17 - m
    pinopts = {P: [I for I in INTS if PIN[P][0] <= set(I) and possible(P, I)] for P in PIN}
    extra_opts = list(product(INTS, repeat=m - 3))
    for J1, J2, J3 in product(pinopts['P1'], pinopts['P2'], pinopts['P3']):
        for ex in extra_opts:
            caps = []
            for L in range(8):
                nH = sum(1 for P, J in (('P1', J1), ('P2', J2), ('P3', J3)) if L in PIN[P][1])
                nR = sum(1 for P, J in (('P1', J1), ('P2', J2), ('P3', J3)) if L in J and L not in PIN[P][1])
                nR += sum(1 for J in ex if L in J)
                caps.append(cap(nH, nR))
            if maxA(caps) >= nA:
                survivors.append((m, J1, J2, J3, ex, caps))
print('pinned options', {P: [[NAMES[j] for j in I] for I in pinopts[P]] for P in PIN})
print('survivors:', len(survivors))
for s in survivors:
    m, J1, J2, J3, ex, caps = s
    print(m, [NAMES[j] for j in J1], [NAMES[j] for j in J2], [NAMES[j] for j in J3],
          [[NAMES[j] for j in J] for J in ex], caps)
