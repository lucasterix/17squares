"""Reduced pocket model of E1's type (b3-max-tilt).
Frame (global D4 normal form, fixed once): container [0,L]^2, square 2 at the bottom-left corner,
2-stack 2,6 on the left wall, 14 in the top-right corner; block angle th (signed, ccw, in (45,90) deg
for E1: th0 = 50.195...), u=(c,s), v=(-s,c). Square 7 at angle phi (ccw, representative in [0,90)).
All obstacle positions are explicit functions of (th, L); chain-tight means L = f(th).
Generic over a number type via 'M' (mpmath module or arb wrapper)."""
import mpmath as mp

def f_chain(c, s):
    return (3 + 2*c + 3*s)/(c + s)

def obstacles(c, s, L):
    """returns dict of pocket data given block direction (c,s) and side L.
    u3,u8,u0: chain u-centres (tight chain anchored at (1,2));
    P3,P8,P0: strut lower bounds for transverse offsets p_k = v.C_k;
    Yq: lowest possible top of 15 (= 1 + height of 3's +v face at x=1);
    Xr: rightmost possible left edge of 10 (= x where 0's +v face meets y=L-1, minus 1)."""
    u3 = c + 2*s + mp.mpf(1)/2
    u8 = u3 + 1
    u0 = u3 + 2
    P3 = -s*(L - 2) + c + mp.mpf(3)/2          # strut 13 on corner K12=(L-2,1)
    P8 = -s*(L - 1) + 2*c + mp.mpf(3)/2        # strut 4 on corner K16=(L-1,2)
    P0 = -s*L + 2*c + (c + s)**2/2 + 1         # 5 wedged on 16's top face and right wall
    Yq = 1 + (P3 + mp.mpf(1)/2 + s)/c          # top of 15 when resting on 3's +v face at x=1
    Xr = (c*(L - 1) - P0 - mp.mpf(1)/2)/s - 1  # left edge of 10 when resting on 0's +v face at y=L-1
    return dict(u3=u3, u8=u8, u0=u0, P3=P3, P8=P8, P0=P0, Yq=Yq, Xr=Xr, L=L)

def sq_verts(cx, cy, cp, sp):
    # vertex k: centre + (e1*(cp,sp) + e2*(-sp,cp))/2 for (e1,e2) in (1,1),(-1,1),(-1,-1),(1,-1)
    out = []
    for e1, e2 in [(1, 1), (-1, 1), (-1, -1), (1, -1)]:
        out.append((cx + (e1*cp - e2*sp)/2, cy + (e1*sp + e2*cp)/2))
    return out

def contact_g(c, s, L, cp, sp, cx, cy):
    """The four E1 pocket contact functions (>=0 = the E1 separating branch satisfied):
    gP: corner P=(1,L-1) of square 1 outside 7's e2' face
    gQ: corner Q=(1,Yq) (top-right of 15 at its lowest) outside 7's -e1' face
    gR: corner R=(Xr,L-1) (bottom-left of 10 at its rightmost) outside 7's e1' face
    g8: 7's vertex 3 on the +v side of 8's roof v = P8 + 1/2."""
    O = obstacles(c, s, L)
    half = mp.mpf(1)/2
    e1 = (cp, sp); e2 = (-sp, cp)
    P = (1, L - 1); Q = (1, O['Yq']); R = (O['Xr'], L - 1)
    gP = e2[0]*(P[0]-cx) + e2[1]*(P[1]-cy) - half
    gQ = -(e1[0]*(Q[0]-cx) + e1[1]*(Q[1]-cy)) - half
    gR = e1[0]*(R[0]-cx) + e1[1]*(R[1]-cy) - half
    V3 = (cx + (cp + sp)/2, cy + (sp - cp)/2)
    g8 = -s*V3[0] + c*V3[1] - (O['P8'] + half)
    return [gP, gQ, gR, g8], O
