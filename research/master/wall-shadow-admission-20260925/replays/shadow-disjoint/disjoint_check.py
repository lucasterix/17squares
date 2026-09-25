# Exact (Fraction) checks for A-20260925-025 lens 2 (shadow-disjoint). Non-author; imports nothing from the author.
from fractions import Fraction as F
import itertools, json, time, pathlib
t0 = time.process_time(); R = {}
def walls(p, L):  # distances to walls: bottom,left,top,right
    x, y = p; return {'B': y, 'Lw': x, 'T': L - y, 'R': L - x}
def assigned(p, L):
    d = walls(p, L); m = min(d.values()); ws = [k for k, v in d.items() if v == m]
    return (ws[0], m) if len(ws) == 1 else (None, m)
def tests(p, L, h, eta, A):  # unordered test pair, wall-intrinsic definition
    w, d = assigned(p, L)
    if w is None or d > h: return None
    beta = h / (A - h); e = beta * (h - d) + eta; x, y = p
    if w == 'B': pts = [(x - e, h), (x + e, h)]
    elif w == 'T': pts = [(x - e, L - h), (x + e, L - h)]
    elif w == 'Lw': pts = [(h, y - e), (h, y + e)]
    else: pts = [(L - h, y - e), (L - h, y + e)]
    return frozenset(pts)
# item 5: positive control
A, L, h, eta = F(1), F(3), F(1, 5), F(1, 100)
P = (F(1), F(2), F(1, 10), F(11, 10)); K = (F(101, 100), F(199, 100), F(11, 100), F(109, 100))
inbox = lambda q, B: B[0] <= q[0] <= B[1] and B[2] <= q[1] <= B[3]
strict = lambda q, B: B[0] < q[0] < B[1] and B[2] < q[1] < B[3]
p = (F(3, 2), F(0)); T = tests(p, L, h, eta, A)
R['item5'] = dict(K_strict_in_intP=P[0] < K[0] and K[1] < P[1] and P[2] < K[2] and K[3] < P[3],
    P_in_container=0 <= P[0] and P[1] <= L and 0 <= P[2] and P[3] <= L, beta=str(h / (A - h)),
    assigned=assigned(p, L)[0], e=str(h / (A - h) * h + eta), tests=sorted(str(q) for q in T),
    tests_in_K=all(inbox(q, K) for q in T), p_in_P=inbox(p, P), C_S=1 if all(inbox(q, K) for q in T) else 0, C_P=int(inbox(p, P)))
assert R['item5']['K_strict_in_intP'] and R['item5']['tests_in_K'] and not R['item5']['p_in_P'] and R['item5']['e'] == '3/50'
# item 3: D4 equivariance of the unordered test pair on an exact grid (illustration of the proof, not the proof)
def d4(L):
    return [lambda q: (q[0], q[1]), lambda q: (L - q[0], q[1]), lambda q: (q[0], L - q[1]), lambda q: (L - q[0], L - q[1]),
            lambda q: (q[1], q[0]), lambda q: (L - q[1], q[0]), lambda q: (q[1], L - q[0]), lambda q: (L - q[1], L - q[0])]
bad = 0; n = 0; ties = 0
G = [F(i, 40) * L for i in range(41)]
for x in G:
    for y in G:
        q = (x, y); Tq = tests(q, L, h, eta, A)
        if assigned(q, L)[0] is None: ties += 1
        for g in d4(L):
            n += 1; Tg = tests(g(q), L, h, eta, A)
            img = None if Tq is None else frozenset(g(v) for v in Tq)
            bad += (img != Tg)
R['item3'] = dict(grid_points=41 * 41, pairs=n, mismatches=bad, tie_points=ties)
assert bad == 0
# item 2 illustration: without tie omission, a corner-diagonal site could be charged by two squares.
# p=(y,y) on the bottom/left tie; bottom pair at height h, left pair at abscissa h: distinct point sets.
q = (F(1, 10), F(1, 10)); beta = h / (A - h); e = beta * (h - q[1]) + eta
R['item2_tie_example'] = dict(site=[str(c) for c in q], bottom_pair=[str((q[0] - e, h)), str((q[0] + e, h))],
                             left_pair=[str((h, q[1] - e)), str((h, q[1] + e))], assigned=assigned(q, L)[0])
# item 6: WALL-SHADOW-462-CEILING containment inequalities (all h in (0,A/2])
A = F(99853, 100000); L = F(23066043, 5000000); cx, cy = F(4113894, 10**6), F(499266, 10**6)
l, r, b, t = cx - A / 2, cx + A / 2, cy - A / 2, cy + A / 2
R['item6'] = dict(l=str(l), r=str(r), b=str(b), t=str(t), L=str(L),
    legal=0 <= l and r <= L and 0 <= b and t <= L,
    left_line_misses=A / 2 < l,            # h <= A/2 < l: left test line x=h misses P
    top_line_misses=L - A / 2 > t,         # L-h >= L-A/2 > t: top test line misses P
    bottom_height_ok=A / 2 < t,            # y <= h <= A/2 < t
    right_abscissa_ok=L - A / 2 > l,       # x >= L-h >= L-A/2 > l
    L_equals_A_231_50=L == A * F(231, 50), N_scaled=str(L * 10**8), l_scaled=str(l * 10**8), t_scaled=str(t * 10**8))
assert all(R['item6'][k] for k in ['legal', 'left_line_misses', 'top_line_misses', 'bottom_height_ok', 'right_abscissa_ok'])
R['cpu_seconds'] = round(time.process_time() - t0, 3); R['status'] = 'PASS'
pathlib.Path(__file__).with_name('disjoint_checks.json').write_text(json.dumps(R, indent=1) + '\n')
print(R['status'], R['item5']['e'], R['item5']['C_S'], R['item5']['C_P'], R['item3']['mismatches'], R['item6']['l'], R['item6']['t'], R['cpu_seconds'])
