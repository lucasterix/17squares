"""FLOAT census: which catalogued KKT basins (phase-1 catalogue, 194 items) contain a Cantrell double arch
(up to the 8 elements of D4 applied to the whole packing)?  Pattern (arch pointing to the top wall):
  S1 axis-parallel at the top wall; S15, S16 tilted, S1 resting on the nR-face of S15 (S15 below-right) and on the
  nL-face of S16 (S16 below-left); S13 || S15 face contact along nR, S13 at the right wall; S3 axis-parallel with the
  vertex of S13 on its top face; S9 axis-parallel under S3 (face contact) on the floor; mirror for S14, S4, S10.
Contacts: separation gap < TOL along the relevant normal (vertex projections).  Also reports H_C(tau_R, tau_L)."""
import sys, json, math
import numpy as np
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell/code')
from wlib import verts, DIR
from closed import H_C2
TOL = 1e-6
B = json.load(open(DIR + '/data/basins_all_copy.json'))
B.sort(key=lambda r: r['L'])


def norm(P):
    V = verts(P)
    mn = V.reshape(-1, 2).min(0); mx = V.reshape(-1, 2).max(0)
    P = P.copy(); P[:, 0] -= mn[0]; P[:, 1] -= mn[1]
    return P, float(max(mx - mn))


def d4(P, L, k):
    """apply the k-th element of D4 (rotation by k%4 quarter turns, reflection if k>=4) to the whole packing."""
    Q = P.copy()
    if k >= 4:
        Q[:, 0] = L - Q[:, 0]; Q[:, 2] = -Q[:, 2]
    for _ in range(k % 4):
        x, y = Q[:, 0].copy(), Q[:, 1].copy()
        Q[:, 0], Q[:, 1] = L - y, x; Q[:, 2] = Q[:, 2] + math.pi / 2
    return Q


def gap(V, j, i, d):
    return float((V[i] @ d).min() - (V[j] @ d).max())


def tilt(a):
    """orientation mod 90 in [0, 90)."""
    return math.degrees(a) % 90.0


def find_arch(P, L):
    V = verts(P)
    n = len(P)
    t = [tilt(P[i, 2]) for i in range(n)]
    axis = [min(x, 90 - x) < 0.5 for x in t]
    w = lambda i: 0.5 * (math.cos(math.radians(t[i])) + math.sin(math.radians(t[i])))
    top = [i for i in range(n) if axis[i] and L - V[i][:, 1].max() < TOL]
    out = []
    for s1 in top:
        for s15 in range(n):
            if axis[s15]:
                continue
            tR = 90 - t[s15]                    # orientation 90 - tR
            nR = np.array([-math.cos(math.radians(tR)), math.sin(math.radians(tR))])
            if gap(V, s15, s1, nR) > TOL:
                continue
            for s16 in range(n):
                if axis[s16] or s16 == s15:
                    continue
                tL = t[s16]
                nL = np.array([math.cos(math.radians(tL)), math.sin(math.radians(tL))])
                if gap(V, s16, s1, nL) > TOL:
                    continue
                # right chain
                for s13 in range(n):
                    if s13 in (s1, s15, s16) or abs(t[s13] - t[s15]) > 0.5 or gap(V, s13, s15, nR) > TOL:
                        continue
                    if L - V[s13][:, 0].max() > TOL:
                        continue
                    for s3 in range(n):
                        if not axis[s3] or s3 in (s1,) or gap(V, s3, s13, np.array([0.0, 1.0])) > TOL:
                            continue
                        for s9 in range(n):
                            if not axis[s9] or s9 in (s1, s3) or gap(V, s9, s3, np.array([0.0, 1.0])) > TOL or V[s9][:, 1].min() > TOL:
                                continue
                            # left chain
                            for s14 in range(n):
                                if s14 in (s1, s15, s16, s13) or abs(t[s14] - t[s16]) > 0.5 or gap(V, s14, s16, nL) > TOL:
                                    continue
                                if V[s14][:, 0].min() > TOL:
                                    continue
                                for s4 in range(n):
                                    if not axis[s4] or s4 in (s1, s3, s9) or gap(V, s4, s14, np.array([0.0, 1.0])) > TOL:
                                        continue
                                    for s10 in range(n):
                                        if not axis[s10] or s10 in (s1, s3, s9, s4) or gap(V, s10, s4, np.array([0.0, 1.0])) > TOL \
                                                or V[s10][:, 1].min() > TOL:
                                            continue
                                        out.append(dict(sq=(s9, s3, s13, s15, s1, s16, s14, s4, s10), tR=tR, tL=tL))
    return out


res = []
for k, r in enumerate(B):
    P, L = norm(np.array(r['sq'], float))
    hits = []
    for g in range(8):
        Q = d4(P, L, g)
        for h in find_arch(Q, L):
            h['d4'] = g; h['HC'] = H_C2(h['tR'], h['tL']); hits.append(h)
    if hits:
        res.append(dict(idx=k, L=r['L'], hits=hits, nhits=len(hits)))
        print('basin %3d L=%.6f  arch x%d  tilts (%.3f, %.3f)  H_C=%.6f  L-H_C=%.2e' % (k, r['L'], len(hits), hits[0]['tR'], hits[0]['tL'],
                                                                                   hits[0]['HC'], r['L'] - hits[0]['HC']), flush=True)
print('basins with a double arch: %d of %d' % (len(res), len(B)))
json.dump(res, open(DIR + '/runs/arch_census.json', 'w'), indent=1)
