"""burns_check.py -- re-check of the Burns numbers quoted in chain_lemma_v2.tex Section 5.2:
q = cos(psi_B) root of P_q = 5q^5+5q^4+3q^3-3q^2-3q+1 near 0.6378526, W = 4 + 2/q - 1/q^2,
W is a root of W^5-11W^4+41W^3-37W^2-81W+19 near 4.6776, and W(c+s) = 3+2c+3s with c=q, s=sqrt(1-q^2).
Also: the direction forced by the chain identity at L = W, i.e. the root t of (W+1)t^2+(6-2W)t+(5-W) (t = tan(psi/2)).
And the DP (mychain) on b1's rational Burns data if the file is available."""
import sys, os, json, math, glob
import mpmath as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mychain as mc
mp.mp.dps = 60
Pq = lambda q: 5 * q ** 5 + 5 * q ** 4 + 3 * q ** 3 - 3 * q ** 2 - 3 * q + 1
q = mp.findroot(Pq, mp.mpf('0.6378526'))
W = 4 + 2 / q - 1 / q ** 2
PW = W ** 5 - 11 * W ** 4 + 41 * W ** 3 - 37 * W ** 2 - 81 * W + 19
c = q; s = mp.sqrt(1 - q ** 2)
ident = W * (c + s) - (3 + 2 * c + 3 * s)
psiB = mp.degrees(mp.acos(q))
print('q =', mp.nstr(q, 25), ' W =', mp.nstr(W, 25), ' P_W(W) =', mp.nstr(PW, 5))
print('psi_B =', mp.nstr(psiB, 22), 'deg  (tex 50.3681187724468378772)')
print('W(c+s) - (3+2c+3s) =', mp.nstr(ident, 5))
# direction forced by the identity at L = W
tt = mp.findroot(lambda t: (W + 1) * t ** 2 + (6 - 2 * W) * t + (5 - W), mp.mpf('0.47'))
print('t from quadratic:', mp.nstr(tt, 20), ' -> psi =', mp.nstr(mp.degrees(2 * mp.atan(tt)), 20), 'deg')
# other root of the quadratic (the mirror direction?)
tt2 = mp.findroot(lambda t: (W + 1) * t ** 2 + (6 - 2 * W) * t + (5 - W), mp.mpf('-5'))
print('second root t2 =', mp.nstr(tt2, 12), ' psi2 =', mp.nstr(mp.degrees(2 * mp.atan(tt2)), 12), 'deg')
# rational Burns data of b1?
cands = glob.glob('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma/**/burns_F2_exact.json', recursive=True) + \
        glob.glob('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/**/burns_F2_exact.json', recursive=True)
print('burns files:', cands[:3])
if cands:
    d = json.load(open(cands[0]))
    print('keys', list(d.keys())[:20] if isinstance(d, dict) else type(d))
