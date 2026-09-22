"""Exact enclosure of 1 + 2*beta + 2*q on domain A (delta=1/2, a=6, b=7 deg), the uniform relaxation's
ATTTA-chain threshold, which family-D prints as 4.685238.  Also min over the five chain types."""
from fractions import Fraction as F
import importlib.util, sys
spec = importlib.util.spec_from_file_location("k", "/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/r2_20260922/xaudit-family-D/replay_xaudit.py")
# re-use only my own kernel functions by exec of the top part (avoid running main checks): copy definitions
src = open(spec.origin).read().split("results = []")[0]
ns = {}; exec(src, ns)
w_deg = ns["w_deg"]; V = ns["V"]
d, a, b = F(1,2), F(6), F(7)
wd = w_deg(d); wbd = w_deg(b-d); wb = w_deg(b); w2a = w_deg(2*a); wa = w_deg(a)
alpha = (1/wd[1], 1/wd[0]); beta = ((1+wbd[0])/(2*wb[1]), (1+wbd[1])/(2*wb[0])); q = (1/wb[1], 1/wb[0])
rho = ((1+w2a[0])/(2*wb[1]), (1+w2a[1])/(2*wb[0])); eps = ((wa[0]-1)/2, (wa[1]-1)/2)
thr = (1 + 2*beta[0] + 2*q[0], 1 + 2*beta[1] + 2*q[1])
print("beta in [%.9f, %.9f]  q in [%.9f, %.9f]" % (float(beta[0]), float(beta[1]), float(q[0]), float(q[1])))
print("1 + 2beta + 2q in [%.9f, %.9f]" % (float(thr[0]), float(thr[1])))
print("family-D printed 4.685238 : is it inside the enclosure?", thr[0] <= F(4685238,10**6) <= thr[1])
print("is 4.685138 inside?", thr[0] <= F(4685138,10**6) <= thr[1])
# other 5-chain types in the uniform relaxation (A inset 1/2, T inset 1/2+eps), same-sign T only
chains = {"ATTTA": 1 + 2*beta[0] + 2*q[0], "TTTTT": 1 + 2*eps[0] + 4*q[0], "AATTA": 1 + alpha[0] + beta[0] + q[0] + beta[0],
          "TATTA": 1 + eps[0] + 2*beta[0] + q[0] + beta[0], "ATATA": 1 + 4*beta[0], "AAAAA": 1 + 4*alpha[0], "TTTTA": 1 + eps[0] + 3*q[0] + beta[0]}
for k,v in sorted(chains.items(), key=lambda kv: kv[1]): print("   chain %s cost >= %.6f" % (k, float(v)))
print("min chain = ATTTA:", min(chains, key=chains.get) == "ATTTA")
