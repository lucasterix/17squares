import sys, math
from flt_cover_sa import contrib, h
pws = eval(sys.argv[1]); N = int(sys.argv[2]) if len(sys.argv) > 2 else 60
pts = []
for j in range(N - 1, -1, -1):
    for i in range(N):
        pts.append((-h/2 + h*i/(N-1), -h/2 + h*j/(N-1)))
C = [contrib(p, pts) for p in pws]
f = [sum(c[j] for c in C) for j in range(len(pts))]
nh = [sum(1 for c in C if c[j] == 1) for j in range(len(pts))]
ns = [sum(1 for c in C if c[j] == -1) for j in range(len(pts))]
print('f (digits), X = f<1')
for j in range(N):
    print(''.join((str(min(9,x)) if x >= 1 else 'X') for x in f[j*N:(j+1)*N]))
print('slivers count (., 1, 2...)')
for j in range(N):
    print(''.join(('.' if x == 0 else str(x)) for x in ns[j*N:(j+1)*N]))
