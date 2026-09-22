from fractions import Fraction as F

V   = F(11689,2500)
s   = F(3937,4000)
g   = V - 4*s          # gap length  = V-4s
h   = 5*s - V          # |I|
gam = V - 4            # gamma = L-4

def comp(k): return (g+k*s, s+k*s)      # open component C_k = I+ks
def gap(i):  return (i*s, i*s+g)        # closed gap G_i

def verts(sq):
    px,py,C,S = sq
    out=[]
    for a in (F(1,2),F(-1,2)):
        for b in (F(1,2),F(-1,2)):
            out.append((px + a*C - b*S, py + a*S + b*C))
    return out

def sat_disjoint_interiors(sq, box):
    """box=(x0,x1,y0,y1) axis aligned. True iff int(sq) cap int(box) empty."""
    px,py,C,S = sq
    P = verts(sq)
    x0,x1,y0,y1 = box
    B = [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    for n in [(F(1),F(0)),(F(0),F(1)),(C,S),(-S,C)]:
        pp=[n[0]*q[0]+n[1]*q[1] for q in P]
        bb=[n[0]*q[0]+n[1]*q[1] for q in B]
        if max(pp)<=min(bb) or max(bb)<=min(pp): return True
    return False

def sat_disjoint_sq(sq1,sq2):
    P=verts(sq1); Q=verts(sq2)
    axes=[(sq1[2],sq1[3]),(-sq1[3],sq1[2]),(sq2[2],sq2[3]),(-sq2[3],sq2[2])]
    for n in axes:
        pp=[n[0]*q[0]+n[1]*q[1] for q in P]
        qq=[n[0]*q[0]+n[1]*q[1] for q in Q]
        if max(pp)<=min(qq) or max(qq)<=min(pp): return True
    return False

def in_container(sq):
    return all(F(0)<=x<=V and F(0)<=y<=V for x,y in verts(sq))

def grid_hits(sq):
    """list of (k,l) with int(sq) cap R_kl nonempty"""
    out=[]
    for k in range(4):
        for l in range(4):
            a0,a1=comp(k); b0,b1=comp(l)
            if not sat_disjoint_interiors(sq,(a0,a1,b0,b1)): out.append((k,l))
    return out

print("V  =",V, float(V))
print("s  =",s, float(s))
print("g  =",g, float(g))
print("h  =",h, float(h))
print("gam=",gam,float(gam))
print("g+h==s:", g+h==s)
print("gam+g =",gam+g, float(gam+g))
print("2V-4-4s =",2*V-4-4*s)
# sqrt2 > 7071/5000 ?
print("2*5000^2 vs 7071^2:", 2*5000**2, 7071**2, 2*5000**2>7071**2)
# 1/sqrt2 < g ?  <=> 1 < 2 g^2
print("2*g^2 >1 :", 2*g*g, float(2*g*g), 2*g*g>1)
