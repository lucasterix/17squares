"""xaudit-family-F: (1) exact witness that F1's STATEMENT omits the hypothesis sigma >= bmin that
Step 1 of its proof uses ("an interior A has h >= sigma > bmin"): with delta = 2 deg, b = 3 deg,
sigma = 94/100 (<= 1/w(2deg) = 0.9664), bmin = 9515/10000 (<= 1/w(3deg) = 0.95156) every stated
condition holds, yet 2 sigma + bmin < sigma + 2 bmin, so the written Step-1 bound is invalid for a
chain with two interior A's and one T.  (The CONCLUSION is still true there — FC1 universal
covers all tilts <= 7.45 deg — and all five certified instances have sigma > bmin by >= 0.09.)
(2) exact randomized test of the covering lemma (Step 4).  Fraction only."""
from fractions import Fraction as Fr
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from my_kernel import w_enc, sincos_enc
from replay_F1 import f1_window, L0

# (1) statement gap witness
delta, b = Fr(2), Fr(3)
wd_lo, wd_hi = w_enc(delta, 'deg'); wb_lo, wb_hi = w_enc(b, 'deg')
sigma = Fr(94, 100); bmin = Fr(9515, 10000)
assert sigma <= 1 / wd_hi and bmin <= 1 / wb_hi, "must be valid lower bounds"
sc_lo, sc_hi = sincos_enc(b, 'deg')
room = L0 - 4 * sigma
z = wb_lo / 2 - room * sc_hi
pmin = {2: 1 + bmin/2, 3: 1 + 3*bmin/2, 4: 1 + 5*bmin/2}
pmax = {2: L0-1-5*bmin/2, 3: L0-1-3*bmin/2, 4: L0-1-bmin/2}
lo = L0 - 1 - 3*sigma; hi = sigma
for k in (1,2,3):
    lo = max(lo, pmax[k+1] - z - k*sigma); hi = min(hi, pmin[k+1] + z - k*sigma)
conds = dict(C1=(2 + sigma + 2*bmin > L0), C4p=(5*sigma > L0), room_gt_half=(room > Fr(1,2)), window=(lo < hi))
print("(1) delta=2deg b=3deg sigma=%s (<=1/w(delta)=%.5f) bmin=%s (<=1/w(b)=%.5f): stated conditions %s; window=(%.5f,%.5f)"
      % (sigma, float(1/wd_hi), bmin, float(1/wb_hi), conds, float(lo), float(hi)))
print("    sigma >= bmin ? %s ;  2sigma+bmin = %.5f  <  sigma+2bmin = %.5f  -> Step-1 bound as written INVALID here"
      % (sigma >= bmin, float(2*sigma+bmin), float(sigma+2*bmin)))
print("    (true cost of any 5-chain there >= 2 + 3/w(3deg) = %.5f > L0: conclusion unaffected)" % float(2 + 3/wb_hi))
# check certified instances have sigma > bmin
for tag, d, du, bb, bu in (("F1-a",Fr(0),'deg',Fr(8),'deg'),("F1-b",Fr(1,2),'deg',Fr(8),'deg'),("F1-c",Fr(1,64),'rad',Fr(8),'deg'),
                           ("F1-d",Fr(1,2),'deg',Fr(81,10),'deg'),("F1-e",Fr(1,64),'rad',Fr(373,50),'deg')):
    ok, info = f1_window(d, du, bb, bu)
    print("    %s: sigma - bmin = %.5f > 0: %s" % (tag, float(info['sigma']-info['bmin']), info['sigma'] > info['bmin']))

# (2) covering lemma: for random rational alpha in [0, L0-1], h >= sigma, generic c in window,
# some q_k = c + k sigma, 0<=k<=3, lies in the OPEN interval (alpha, alpha+h)
random.seed(7)
total = 0; good = 0
for tag, d, du, bb, bu in (("F1-a",Fr(0),'deg',Fr(8),'deg'),("F1-c",Fr(1,64),'rad',Fr(8),'deg')):
    ok, info = f1_window(d, du, bb, bu)
    s = info['sigma']; wlo, whi = info['lo'], info['hi']
    for trial in range(1500):
        alpha = Fr(random.randint(0, 10**6), 10**6) * (L0 - 1)
        h = s + Fr(random.randint(0, 10**6), 10**6) * (1 - s) if s < 1 else Fr(1)
        # include the extreme cases alpha = 0, alpha = L0-1, h = sigma exactly
        r = trial % 4
        if r == 1: alpha = Fr(0)
        if r == 2: alpha = L0 - 1
        if r == 3: h = s
        c = wlo + Fr(random.randint(1, 10**6 - 1), 10**6) * (whi - wlo)
        if any(c + k*s == alpha or c + k*s == alpha + h for k in range(-1, 6)):
            continue  # non-generic phase: excluded by definition
        total += 1
        if any(alpha < c + k*s < alpha + h for k in range(4)): good += 1
        else: print("COVERING FAILURE", tag, alpha, h, c)
print("(2) covering lemma exact random test: %d/%d" % (good, total))
