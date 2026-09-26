import numpy as np
f = lambda th: (3 + 2*np.cos(th) + 3*np.sin(th))/(np.cos(th) + np.sin(th))
for deg in [60, 55, 52, 50.195, 48, 46, 45, 44, 42, 40, 38, 35, 32, 30, 25, 20, 15]:
    th = np.radians(deg); c, s = np.cos(th), np.sin(th); L = f(th)
    u3 = c + 2*s + .5; u0 = u3 + 2; u8 = u3 + 1
    P3 = -s*(L-2) + c + 1.5; P8 = -s*(L-1) + 2*c + 1.5; P0 = -s*L + 2*c + (c+s)**2/2 + 1
    Yq = 1 + (P3 + .5 + s)/c; Xr = (c*(L-1) - P0 - .5)/s - 1
    offQ = c*1 + s*(Yq - 1) - u3
    offR = c*(Xr + 1) + s*(L - 1) - u0
    # strut feet: K12 on 13 (13's u-range free), K16 u-offset rel u8, C5* u-offset rel u0
    offK16 = c*(L-1) + s*2 - u8
    offK12 = c*(L-2) + s*1 - u3
    x5 = L - (c+s)/2; y5 = 2 + (c+s)/2
    off5 = c*x5 + s*y5 - u0
    print(f"th={deg:7.3f} L={L:.5f} Yq={Yq:.4f} Xr={Xr:.4f} gapcol={L-1-Yq:.4f} gaptop={Xr-1:.4f} offQ={offQ:+.4f} offR={offR:+.4f} offK16={offK16:+.4f} offK12={offK12:+.4f} off5={off5:+.4f}")
