import mpmath as mp
mp.mp.dps = 60
import e1_ref as E
from model import *
t = E.t; th = E.th; L = E.L
c, s = mp.cos(th), mp.sin(th)
print("th0 deg", mp.nstr(th*180/mp.pi, 20), " f(th0)-U", mp.nstr(f_chain(c, s) - L, 5))
O = obstacles(c, s, L)
SQ = E.SQ
def uv(i):
    x, y, a = SQ[i]
    return (c*x + s*y, -s*x + c*y)
for k, i in [('3', 3), ('8', 8), ('0', 0)]:
    uu, vv = uv(i)
    print("sq", k, "u-u_model", mp.nstr(uu - O['u'+k], 5), " p - P", mp.nstr(vv - O['P'+k], 5))
print("15 top - Yq", mp.nstr(SQ[15][1] + mp.mpf(1)/2 - O['Yq'], 5))
print("10 left - Xr", mp.nstr(SQ[10][0] - mp.mpf(1)/2 - O['Xr'], 5))
x7, y7, a7 = SQ[7]
g, _ = contact_g(c, s, L, mp.cos(a7), mp.sin(a7), x7, y7)
print("contacts gP gQ gR g8:", [mp.nstr(x, 5) for x in g])
# struts check
x4, y4, _ = SQ[4]; x13, y13, _ = SQ[13]; x5, y5, _ = SQ[5]
print("v4 - (vK16+1/2)", mp.nstr(-s*x4 + c*y4 - (-s*(L-1) + c*2 + mp.mpf(1)/2), 5))
print("v13 - (vK12+1/2)", mp.nstr(-s*x13 + c*y13 - (-s*(L-2) + c*1 + mp.mpf(1)/2), 5))
print("C5 - C5*", mp.nstr(x5 - (L - (c+s)/2), 5), mp.nstr(y5 - (2 + (c+s)/2), 5))
print("u4-u8", mp.nstr(c*x4+s*y4 - O['u8'], 10), " uK16-u4", mp.nstr(c*(L-1)+s*2 - (c*x4+s*y4), 10))
print("u13-u3", mp.nstr(c*x13+s*y13 - O['u3'], 10), " uK12-u13", mp.nstr(c*(L-2)+s*1 - (c*x13+s*y13), 10))
print("u5-u0", mp.nstr(c*x5+s*y5 - O['u0'], 10))
# tangential positions of pocket contacts
cp, sp = mp.cos(a7), mp.sin(a7)
print("P local", mp.nstr(cp*(1-x7)+sp*(L-1-y7), 10), mp.nstr(-sp*(1-x7)+cp*(L-1-y7), 10))
V = sq_verts(x7, y7, cp, sp)
print("V3 u - u8", mp.nstr(c*V[3][0]+s*V[3][1]-O['u8'], 10))
print("Q at x=1 on 3's face: u - u3", mp.nstr(c*1+s*(O['Yq']-1) - O['u3'], 10))
print("R+1 on 0's face: u - u0", mp.nstr(c*(O['Xr']+1)+s*(L-1) - O['u0'], 10))
print("phi0 deg", mp.nstr(a7*180/mp.pi, 20))
