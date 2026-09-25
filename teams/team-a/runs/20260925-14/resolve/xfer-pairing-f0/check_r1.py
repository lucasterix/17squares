# Resolver xfer-pairing-f0: exact arithmetic for finding R1 (relevance of eq:hullonly).
# Fractions only. Replay: /opt/homebrew/bin/python3 <this file>
from fractions import Fraction as F
ok = True
def chk(name, cond):
    global ok
    ok = ok and bool(cond)
    print(("PASS " if cond else "FAIL ") + name)

Llow = F(23099, 5000); V = F(11689, 2500)
a = (Llow - 1) ** 2
chk("(23099/5000-1)^2 == 327573801/25000000", a == F(327573801, 25000000))
chk("(L-1)^2 > 13 at L=23099/5000 (elementary b>=6 threshold)", a > 13)
chk("(L-1)^2 > 23/2 at L=23099/5000 (isoperimetric b>=9 threshold)", a > F(23, 2))
# combination excludes class b iff 17 > (L-1)^2 + b/2 + 1  iff  b < 32 - 2(L-1)^2
thr = 32 - 2 * a
chk("threshold at 23099/5000 == 144852398/25000000", thr == F(144852398, 25000000))
chk("5 < threshold <= 6 : combination tests only b<=5 at L>=23099/5000", 5 < thr <= 6)
tV = 32 - 2 * (V - 1) ** 2
chk("4 < threshold(V) <= 5 : at L=V the combination tests exactly b<=4 (author sentence)", 4 < tV <= 5)
# L-free elementary fan bounds (short consecutive boundary distances <= sqrt2):
# b=3: |K|<=1 ; b=4: |K|<=1+1 ; b=5: |K|<=1+2+1 (middle fan triangle p1p3p4: |p1p3|<=2sqrt2, |p3p4|<=sqrt2)
fan = {3: F(1), 4: F(2), 5: F(4)}
for b, K in fan.items():
    nmax = K + F(b, 2) + 1
    chk(f"b={b}: eq:hullonly gives n <= {nmax} < 17", nmax < 17)
# middle-triangle bound: (1/2)*|p1p3|*|p3p4| <= (1/2)*sqrt(8)*sqrt(2) = (1/2)*sqrt(16) = 2
chk("middle fan triangle bound (1/2)*sqrt(8*2) == 2", F(1, 2) * 4 == 2 and 8 * 2 == 16)
# isoperimetric version: |K| <= p^2/(4pi) < p^2/12 <= 2b^2/12 = b^2/6 (pi>3); n < b^2/6+b/2+1
for b in range(3, 10):
    bound = F(b * b, 6) + F(b, 2) + 1
    if b <= 8:
        chk(f"b={b}: b^2/6+b/2+1 = {bound} <= 47/3 < 17", bound <= F(47, 3) < 17)
    else:
        chk(f"b=9: b^2/6+b/2+1 = {bound} >= 17 (not excluded by this bound; it yields only b>=9)", bound >= 17)
# combination vs b>=9: (L-1)^2 + 9/2 + 1 >= 17 iff (L-1)^2 >= 23/2
chk("(L-1)^2 + 9/2 + 1 > 17 at L=23099/5000", a + F(9, 2) + 1 > 17)
chk("(L-1)^2 + 6/2 + 1 > 17 at L=23099/5000", a + F(6, 2) + 1 > 17)
# control: 2x2 unit grid, b=4, |K|=1, n=4 <= 1+2+1 (equality) -- class nonempty for small n
chk("2x2 grid: 4 <= 1 + 2 + 1 (equality)", 4 == F(1) + 2 + 1)
print("ALL R1 CHECKS PASS" if ok else "SOME CHECK FAILED")
