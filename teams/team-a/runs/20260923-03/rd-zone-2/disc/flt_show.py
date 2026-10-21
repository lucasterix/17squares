import sys, math
from flt_cover_sa import contrib, h
def show(pws, N=48, pad=0.0):
    pts = []
    L = h/2 + pad
    for j in range(N - 1, -1, -1):
        for i in range(N):
            pts.append((-L + 2*L*(i+0.5)/N, -L + 2*L*(j+0.5)/N))
    C = [contrib(p, pts) for p in pws]
    f = [sum(c[j] for c in C) for j in range(len(pts))]
    for j in range(N):
        print(''.join(str(max(0, min(9, x))) if x >= 1 else ('-' if x == 0 else 'X') for x in f[j*N:(j+1)*N]))
    print('min f', min(f))
if __name__ == '__main__':
    pws = eval(sys.argv[1]); show(pws)
