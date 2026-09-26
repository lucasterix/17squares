"""a4-lemmas (FLOAT, random sampling) checks of the exact STRUT and SHELF inequalities of local_e1.tex,
with negative controls.  Generic frame: holder square H (=8 or 3) with face normal n = n_{H,3};
slider S (=4 or 13) with relative angle phi; corner point P (=v_{16,1} or v_{12,1}).
STRUT-a (branch H-line):  all vertices of S satisfy n.(v - a_H) >= 1/2  and  m.(P - a_S) >= 1/2 (m = n_{S,3})
   ==> h := n.(P - a_H) >= 1/2 + cos(phi) + (1/2 - |beta|)|sin(phi)|,  beta = Jm.(P - a_S).
STRUT-b (branch S-line):  8's edge-3 endpoints Q satisfy m.(a_S - Q) >= 1/2 (S's edge-1 line separates),
   m.(P - a_S) >= 1/2, foot of P on H's face line interior, P outside H  ==>  h >= 3/2.
SHELF: 2 above floor, (2,6) separated by 2's top-edge line (branch A) or 6's bottom-edge line (branch B),
   |x(m6) - x2| <= (cos phi2 - |sin phi2|)/2  ==>  y(m6) >= 1/cos(phi2)."""
import numpy as np
rng = np.random.default_rng(20260925)
def R(a): return np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
J = np.array([[0, -1], [1, 0]])
W = np.array([(1, 1), (-1, 1), (-1, -1), (1, -1)]) / 2
def verts(a, th): return a + W @ R(th).T
def nrm(th, m): return np.array([np.cos(th + m*np.pi/2), np.sin(th + m*np.pi/2)])
N = 200000; viol_a = viol_b = 0; tested_a = tested_b = 0; minslack_a = 9; minslack_b = 9
neg_a = neg_b = 0
for it in range(N):
    thH = rng.uniform(-np.pi/4, np.pi/4); aH = np.zeros(2); n = nrm(thH, 3)
    phi = rng.uniform(-0.6, 0.6); thS = thH + phi; m = nrm(thS, 3)      # S's edge-3 normal (towards P)
    # place S: its edge-1 normal is -m ; choose centre so that min_k n.(v_k - aH) = 1/2 + e1 (e1>=0 small)
    e1 = rng.exponential(0.01) * (rng.random() < 0.7)
    tS = rng.uniform(-0.6, 0.6)
    base = aH + n*1.0 + J @ n * tS
    V = verts(base, thS); shift = 0.5 + e1 - (V - aH) @ n
    aS = base + n * shift.max()
    # P: m.(P - aS) = 1/2 + e2, tangential offset beta
    e2 = rng.exponential(0.01) * (rng.random() < 0.7); beta = rng.uniform(-0.5, 0.5)
    P = aS + m*(0.5 + e2) + (J @ m)*beta
    h = n @ (P - aH)
    lhs_bound = 0.5 + np.cos(phi) + (0.5 - abs(beta))*abs(np.sin(phi))
    tested_a += 1; slack = h - lhs_bound; minslack_a = min(minslack_a, slack)
    if slack < -1e-12: viol_a += 1
    mu = 0.5 - abs(beta)
    if np.tan(abs(phi)/2) <= mu and h < 1.5 - 1e-12: viol_a += 1
    if np.tan(abs(phi)/2) > mu + 0.02 and e1 == 0 and e2 == 0 and h < 1.5 - 1e-9: neg_a += 1   # hypothesis violated -> strut can fail
    # STRUT-b: S-line branch. Put H's edge-3 endpoints beyond S's edge-1 line: m.(aS - Q) >= 1/2
    VH = verts(aH, thH); Q1, Q2 = VH[2], VH[3]     # edge 3 = vertices 2,3
    if min(m @ (aS - Q1), m @ (aS - Q2)) >= 0.5 - 1e-15:
        foot = (J @ n) @ (P - aH)
        if abs(foot) <= 0.5 and h > 0.5:
            tested_b += 1; minslack_b = min(minslack_b, h - 1.5)
            if h < 1.5 - 1e-12: viol_b += 1
# negative control for STRUT-b: foot outside the face -> h < 3/2 possible (explicit example)
thH = 0.0; aH = np.zeros(2); n = nrm(thH, 3); VH = verts(aH, thH)
P = VH[3] + np.array([0.8, -0.6])          # |P - Q2| = 1 but P is off the end of the face
neg_b = int(n @ (P - aH) < 1.5 and min(np.linalg.norm(P - VH[2]), np.linalg.norm(P - VH[3])) >= 1 - 1e-12)
print("STRUT-a tested %d  violations %d  min slack of exact bound %.3e ; negative-control hits (|phi|>2atan(mu)) %d" % (tested_a, viol_a, minslack_a, neg_a))
print("STRUT-b tested %d  violations %d  min slack h-3/2 %.3e ; negative control (foot outside) fails h>=3/2: %d" % (tested_b, viol_b, minslack_b, neg_b))
# SHELF
viol = 0; tested = 0; minsl = 9; negv = 0
for it in range(N):
    phi = rng.uniform(-0.3, 0.3); psi = rng.uniform(-0.3, 0.3)
    x2 = rng.uniform(0.3, 0.8); y2 = (np.cos(phi) + abs(np.sin(phi)))/2 + rng.exponential(0.01)*(rng.random() < 0.5)
    a2 = np.array([x2, y2]); V2 = verts(a2, phi)
    branch = rng.integers(2)
    x6 = rng.uniform(0.2, 0.9)
    if branch == 0:     # 2's top-edge line nA = n_{2,1}; place 6 with min_k nA.(v6_k - a2) = 1/2 + e
        nA = nrm(phi, 1); base = np.array([x6, 1.5]); V6 = verts(base, psi)
        sh = 0.5 + rng.exponential(0.005)*(rng.random() < 0.5) - ((V6 - a2) @ nA).min()
        a6 = base + nA*sh
    else:               # 6's bottom-edge line nB = n_{6,3}; all of 2 beyond it
        nB = nrm(psi, 3); base = np.array([x6, 1.5])
        sh = 0.5 + rng.exponential(0.005)*(rng.random() < 0.5) - ((V2 - base) @ nB).min()
        a6 = base - nB*sh
    m6 = a6 + R(psi) @ np.array([0.0, -0.5])
    ok_h = abs(m6[0] - x2) <= (np.cos(phi) - abs(np.sin(phi)))/2
    if ok_h:
        tested += 1; sl = m6[1] - 1/np.cos(phi); minsl = min(minsl, sl)
        if sl < -1e-12: viol += 1
    # negative control: the VERTEX version y(v_{6,2}) >= 1 fails for slid 2 (x2 > 1/2) with tilt
    v62 = a6 + R(psi) @ np.array([-0.5, -0.5])
    if v62[1] < 1 - 1e-6: negv += 1
print("SHELF tested %d  violations %d  min slack y(m6)-1/cos(phi2) %.3e ; negative control: vertex row y(v62)>=1 violated in %d samples" % (tested, viol, minsl, negv))
