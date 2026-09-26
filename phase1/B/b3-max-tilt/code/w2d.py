"""2D reduction of the E1-branch pocket: W1(th,phi,L) >= 0 and W2(th,phi,L) >= 0 (FLOAT exploration)."""
import mpmath as mp
mp.mp.dps = 40
import e1_ref as E
from model import obstacles, f_chain

def W(th, phi, L=None):
    c, s = mp.cos(th), mp.sin(th)
    if L is None: L = f_chain(c, s)
    O = obstacles(c, s, L)
    cp, sp = mp.cos(phi), mp.sin(phi)
    Yq, Xr, P8 = O['Yq'], O['Xr'], O['P8']
    alo = cp*1 + sp*Yq + mp.mpf(1)/2
    ahi = cp*Xr + sp*(L-1) - mp.mpf(1)/2
    bhi = -sp*1 + cp*(L-1) - mp.mpf(1)/2
    sig = mp.sin(phi - th); kap = mp.cos(phi - th)
    W1 = ahi - alo
    W2 = sig*(alo + mp.mpf(1)/2) + kap*(bhi - mp.mpf(1)/2) - P8 - mp.mpf(1)/2
    return W1, W2

th0 = E.th; phi0 = E.SQ[7][2]
if __name__ == "__main__":
  print("W at E1:", [mp.nstr(x, 5) for x in W(th0, phi0)])
  g = lambda i, j: mp.diff(lambda a, b: W(a, b)[i], (th0, phi0), tuple(1 if k == j else 0 for k in range(2)))
  a1, b1, a2, b2 = g(0, 0), g(0, 1), g(1, 0), g(1, 1)
  print("dW1/dth, dW1/dphi =", mp.nstr(a1, 10), mp.nstr(b1, 10))
  print("dW2/dth, dW2/dphi =", mp.nstr(a2, 10), mp.nstr(b2, 10))
  print("det a1 b2 - a2 b1 =", mp.nstr(a1*b2 - a2*b1, 10))
  # L-derivatives
  gl = [mp.diff(lambda LL: W(th0, phi0, LL)[i], E.L) for i in range(2)]
  print("dW/dL:", [mp.nstr(x, 10) for x in gl])
  # scan: for th below th0, max over phi of min(W1,W2)
  import numpy as np
  for dth in [0.3, 0.1, 0.0, -0.1, -0.3, -1, -2, -3, -4, -5, -6, -8, -10]:
      th = th0 + mp.radians(dth)
      best = max((min(W(th, mp.radians(p))), p) for p in np.linspace(0, 90, 1801))
      # refine
      p = best[1]
      r = mp.findroot(lambda x: W(th, x)[0] - W(th, x)[1], mp.radians(p)) if True else None
      val = min(W(th, r))
      print(f"th={float(mp.degrees(th)):.4f}: max_phi min(W1,W2) ~ {float(best[0]):+.6e} at phi~{best[1]:.3f}; crossing phi={float(mp.degrees(r)):.4f} val={float(val):+.6e}")
