from core import *
import itertools
susp=[(1,9),(2,16),(6,11),(6,12),(9,15),(9,16),(12,14)]
print("pair   max-over-branches margin (= true gap)   #tight branches   best branch")
for (i,j) in susp:
    best=(-9,None); ntight=0
    for (o,q) in ((i,j),(j,i)):
        for m in range(4):
            G=branchG(o,m,q)
            if G>best[0]: best=(G,(o,m,q))
            if abs(G)<EPS: ntight+=1
    print(f"  {i:2d}-{j:2d}   gap = {mp.nstr(best[0],8):>12}          {ntight}          {best[1]}")
print()
print("all 136 pairs, those with at least one TIGHT branch but POSITIVE gap (= spurious 'contacts'):")
n=0
for i,j in itertools.combinations(range(N),2):
    best=-9; ntight=0
    for (o,q) in ((i,j),(j,i)):
        for m in range(4):
            G=branchG(o,m,q); best=max(best,G)
            if abs(G)<EPS: ntight+=1
    if ntight>0 and best>EPS:
        n+=1; print(f"   {i:2d}-{j:2d} gap={mp.nstr(best,6):>11}  tight branches={ntight}")
print("count:",n)
