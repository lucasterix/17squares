import numpy as np, math, sys
sys.path.insert(0, "code")
from e1float import E
z = np.load("/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12b-types/data/final_bins_r0.03_L4.npz")
thB = E[8][2]; uB = np.array([math.cos(thB), math.sin(thB)]); vB = np.array([-math.sin(thB), math.cos(thB)])
def rng(b, ref, h=1/128):
    x0 = b[:,0]*h; y0 = b[:,1]*h; t0 = b[:,2]/128 - 1
    # u over the bin box: min over corners
    us = []; vs = []
    for dx in (0,h):
        for dy in (0,h):
            us.append(uB[0]*(x0+dx-ref[0]) + uB[1]*(y0+dy-ref[1]))
            vs.append(vB[0]*(x0+dx-ref[0]) + vB[1]*(y0+dy-ref[1]))
    us = np.array(us); vs = np.array(vs)
    return us.min(0), us.max(0), vs.min(0), vs.max(0), t0, t0 + 1/128
for lab, ref in (("13", E[3]), ("4", E[8])):
    b = z["b"+lab]
    umin, umax, vmin, vmax, tlo, thi = rng(b, ref)
    phl = tlo - (thB - math.pi/2); phh = thi - (thB - math.pi/2)
    print(lab, "n", len(b), "u range [%.5f, %.5f]" % (umin.min(), umax.max()), "v range [%.5f,%.5f]" % (vmin.min(), vmax.max()))
    print("   theta rep range [%.4f, %.4f]; phi (deg, rel thB-pi/2) [%.3f, %.3f]" % (tlo.min(), thi.max(), math.degrees(phl.min()), math.degrees(phh.max())))
    # distribution of umin
    for c in (-0.20,-0.19,-0.18,-0.17,-0.16,-0.15,-0.14,-0.13):
        print("   bins with umin < %.2f: %d" % (c, (umin < c).sum()))
    # angle distribution
    for a in (10,12,15,18,20.3,22):
        print("   bins with |phi| > %.1f deg: %d" % (a, ((np.degrees(phh) > a) | (np.degrees(phl) < -a)).sum()))
