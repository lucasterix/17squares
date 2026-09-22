"""DISCOVERY ONLY (floating point). Not a certificate.
Saturation test on E1: for axis-parallel unit squares H=[a,a+1]x[b,b+1] in [0,U]^2
(grid of positions), compute J(H) = squares whose interior meets int H (SAT with
tolerance). Report positions with |J|=0 (hole) or J={single tilted square}."""
import json, os, math
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *['..']*6))
d = json.load(open(os.path.join(ROOT, 'archive/legacy_workspace/candidate_data.json')))
L = float(d['L'])
SQ = []
for s in d['squares']:
    x, y, c, si = float(s['x']), float(s['y']), float(s['cos']), float(s['sin'])
    u = (c, si); v = (-si, c)
    P = [(x + a*u[0]/2 + b*v[0]/2, y + a*u[1]/2 + b*v[1]/2) for a, b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    t = abs(math.atan2(si, c)) % (math.pi/2); t = min(t, math.pi/2 - t)
    SQ.append((P, [u, v], t))
def overlap(P, A, Q, B, tol):
    for n in A + B:
        p = [t[0]*n[0] + t[1]*n[1] for t in P]; q = [t[0]*n[0] + t[1]*n[1] for t in Q]
        if min(q) - max(p) >= -tol or min(p) - max(q) >= -tol:
            return False
    return True
def run(theta, step, tol):
    c, s = math.cos(theta), math.sin(theta)
    w = c + s
    u = (c, s); v = (-s, c)
    res = []
    n = int((L - w) / step) + 1
    for i in range(n + 1):
        for j in range(n + 1):
            cx = w/2 + min(i*step, L - w); cy = w/2 + min(j*step, L - w)
            H = [(cx + a*u[0]/2 + b*v[0]/2, cy + a*u[1]/2 + b*v[1]/2) for a, b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            J = [k for k in range(17) if overlap(H, [u, v], SQ[k][0], SQ[k][1], tol)]
            if len(J) == 0 or (len(J) == 1 and SQ[J[0]][2] > abs(theta) + 1e-9):
                res.append((round(cx, 4), round(cy, 4), J))
    return res
for deg in [0.0, 5.0, 10.0, 20.0, 30.0, 35.0]:
    r = run(math.radians(deg), 0.01, 1e-9)
    print('H tilt', deg, 'deg: violating positions', len(r), r[:8])
