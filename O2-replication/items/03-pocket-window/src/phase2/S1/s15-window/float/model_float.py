"""p2-s15-window: own FLOAT model of the NON-TIGHT relaxed pocket at L = U (pocket_theorem_v2.tex,
Lemma relax + Remarks clamp/yqgen + Lemma monoL), written from the tex definitions (no code shared with
b3's pocket_bnb.py/model.py or with the reviewer's rev_relax_search.py).

Variables: block angle th; pose of S7 (phi, cx, cy); chain slacks in ORDERED form
    a = u3 - u3t,  b = u8 - u3t - 1,  d = u0 - u3t - 2,   0 <= a <= b <= d <= Sigma(th) = (U - f(th))(c+s),
u3t = u.(1,2) + 1/2.  (a = s1, b = s1+s2, d = s1+s2+s3 in terms of the three chain slacks.)
Obstacles at L = U: O1 = [0,1]x[L-1,L]; O15 = [0,1]x(-inf, Yq_gen(u3)]; O10 = [Xr_cl(u0), inf)x[L-1, inf);
H_k = {|u.z - u_k| <= 1/2, v.z <= P_k + 1/2} (k = 3, 8, 0); BL = {u.z <= u3 - 1/2}; BH = {u.z >= u0 + 1/2};
container [0,L]^2.
margin = min(container margin, min over obstacles of the SAT gap) ; margin >= 0  <=>  relaxed-feasible.
(For convex polygons the SAT gap over the 4 candidate axes is exact; negative gap = -(penetration depth).)
All obstacles are handled as rectangles in their own frame; unbounded ones truncated at BIG (subsets), which
is harmless here since S7 lies in [0, L]^2.
"""
import math
import numpy as np

U = 4.675530093604550951634          # Bidwell's side (float)
BIG = 30.0

def f_chain(th):
    c, s = np.cos(th), np.sin(th)
    return (3 + 2*c + 3*s)/(c + s)

def Sigma(th):
    c, s = math.cos(th), math.sin(th)
    return max(0.0, (U - f_chain(th))*(c + s))

PZ = 0.0     # negative controls only: shift of the strut bounds P3, P8, P0

def pocket_params(th, a, b, d, L=U):
    """obstacle data (vectorised over the slack arrays a, b, d) at block angle th (scalar)."""
    c, s = math.cos(th), math.sin(th)
    a = np.asarray(a, float); b = np.asarray(b, float); d = np.asarray(d, float)
    u3t = c + 2*s + 0.5
    u3 = u3t + a; u8 = u3t + 1 + b; u0 = u3t + 2 + d
    P3 = -s*(L - 2) + c + 1.5 + PZ
    P8 = -s*(L - 1) + 2*c + 1.5 + PZ
    P0 = -s*L + 2*c + 0.5*(c + s)**2 + 1 + PZ
    Yq_face = 1 + (P3 + 0.5 + s)/c
    Xr_face = (c*(L - 1) - P0 - 0.5)/s - 1
    # general Y_q (Remark yqgen)
    offQ = c + s*(Yq_face - 1) - u3
    tq = offQ + 0.5
    yV1 = s*u3 + c*P3 + 0.5*(c - s)            # y of V1(S3(P3)) = u3 u + P3 v + (-u+v)/2
    ym = yV1 + np.minimum(1.0, tq)*s
    Yq = np.where(tq > 0, np.maximum(3.0, 1 + ym), 3.0)
    # clamped X_r (Remark clamp), valid when offR <= 1/2
    offR = c*(Xr_face + 1) + s*(L - 1) - u0
    xV1 = c*u0 - s*P0 - 0.5*(c + s)             # x of V1(S0(P0)) = u0 u + P0 v + (-u+v)/2
    Xr = xV1 + np.maximum(0.0, offR + 0.5)*c - 1
    return dict(c=c, s=s, L=L, u3=u3, u8=u8, u0=u0, P3=P3, P8=P8, P0=P0, Yq=Yq, Xr=Xr,
                Yq_face=Yq_face, Xr_face=Xr_face, offQ=offQ, offR=offR)

def rects(p):
    """list of (name, frame, a1, a2, b1, b2); frame 'xy' or 'uv'. Arrays broadcast over slack samples."""
    L = p['L']
    out = [('O1', 'xy', 0.0, 1.0, L - 1, L),
           ('O15', 'xy', 0.0, 1.0, p['Yq'] - BIG, p['Yq']),
           ('O10', 'xy', p['Xr'], p['Xr'] + BIG, L - 1, L - 1 + BIG)]
    for k in ('3', '8', '0'):
        uk = p['u' + k]; top = p['P' + k] + 0.5
        out.append(('H' + k, 'uv', uk - 0.5, uk + 0.5, top - BIG, top))
    out.append(('BL', 'uv', p['u3'] - 0.5 - BIG, p['u3'] - 0.5, -BIG, BIG))
    out.append(('BH', 'uv', p['u0'] + 0.5, p['u0'] + 0.5 + BIG, -BIG, BIG))
    return out

def rect_gap(frame, a1, a2, b1, b2, phi, cx, cy, c, s):
    """SAT gap between S7(phi, cx, cy) and the rectangle [a1,a2]x[b1,b2] in frame (n1, n2)."""
    cp, sp = np.cos(phi), np.sin(phi)
    if frame == 'xy':
        n1 = (1.0, 0.0); n2 = (0.0, 1.0)
    else:
        n1 = (c, s); n2 = (-s, c)
    e1 = (cp, sp); e2 = (-sp, cp)
    dot = lambda p, q: p[0]*q[0] + p[1]*q[1]
    g = np.full(np.broadcast(phi, cx, cy, a1, b1).shape, -np.inf)
    for (n, lo, hi) in ((n1, a1, a2), (n2, b1, b2)):
        pc = n[0]*cx + n[1]*cy
        h = 0.5*(np.abs(dot(n, e1)) + np.abs(dot(n, e2)))
        g = np.maximum(g, np.maximum(lo - (pc + h), (pc - h) - hi))
    # S7's own axes
    for e in (e1, e2):
        pc = e[0]*cx + e[1]*cy
        ne1 = dot(n1, e); ne2 = dot(n2, e)
        cor = [al*ne1 + be*ne2 for al in (a1, a2) for be in (b1, b2)]
        omin = np.minimum(np.minimum(cor[0], cor[1]), np.minimum(cor[2], cor[3]))
        omax = np.maximum(np.maximum(cor[0], cor[1]), np.maximum(cor[2], cor[3]))
        g = np.maximum(g, np.maximum(omin - (pc + 0.5), (pc - 0.5) - omax))
    return g

def margin(th, phi, cx, cy, a, b, d, L=U, detail=False):
    p = pocket_params(th, a, b, d, L)
    cp, sp = np.cos(phi), np.sin(phi)
    hx = 0.5*(np.abs(cp) + np.abs(sp))           # half extent of S7 in x and y
    cont = np.minimum(np.minimum(cx - hx, cy - hx), np.minimum(L - cx - hx, L - cy - hx))
    out = cont
    parts = {'C': cont}
    for (nm, fr, a1, a2, b1, b2) in rects(p):
        g = rect_gap(fr, a1, a2, b1, b2, phi, cx, cy, p['c'], p['s'])
        parts[nm] = g
        out = np.minimum(out, g)
    return (out, parts, p) if detail else out
