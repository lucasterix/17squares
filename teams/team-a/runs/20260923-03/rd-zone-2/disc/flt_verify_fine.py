import sys
from flt_cover_sa import contrib, h
pws = eval(sys.argv[1]); N = int(sys.argv[2])
pts = [(-h/2 + h*i/(N-1), -h/2 + h*j/(N-1)) for i in range(N) for j in range(N)]
C = [contrib(p, pts) for p in pws]
f = [sum(c[j] for c in C) for j in range(len(pts))]
bad = [pts[j] for j in range(len(pts)) if f[j] < 1]
print('N', N, 'bad', len(bad), 'min f', min(f), [(round(a,4),round(b,4)) for a,b in bad[:5]])
