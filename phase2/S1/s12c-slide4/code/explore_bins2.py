import numpy as np, math, sys
sys.path.insert(0, "code")
from e1float import E
z = np.load("/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12b-types/data/final_bins_r0.03_L4.npz")
thB = E[8][2]
def fold(p): return (p + math.pi/4) % (math.pi/2) - math.pi/4
for lab in ("13", "4"):
    b = z["b"+lab]
    tlo = b[:,2]/128 - 1; thi = tlo + 1/128
    c = fold(0.5*(tlo+thi) - thB)  # centre folded
    lo = c - 1/256; hi = c + 1/256
    print(lab, "folded phi range deg [%.3f, %.3f]" % (math.degrees(lo.min()), math.degrees(hi.max())))
    for a in (8, 10, 12, 14, 16, 18, 20.28, 20.40, 22):
        print("   bins with phi > %.2f: %d, phi < -%.2f: %d" % (a, (np.degrees(hi) > a).sum(), a, (np.degrees(lo) < -a).sum()))
