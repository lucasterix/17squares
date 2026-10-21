"""disc_min.py -- HEURISTIC float search for the minimum of I_W(z + R_t Q0) over z, t in a bin (guidance only)."""
import sys, math, random
from xa_kernel import Band, load_weight
def val(B, t, zx, zy):
    c, s = math.cos(t), math.sin(t); a = 0.5
    P = [(zx + a*c - a*s, zy + a*s + a*c), (zx - a*c - a*s, zy - a*s + a*c), (zx - a*c + a*s, zy - a*s - a*c), (zx + a*c + a*s, zy + a*s - a*c)]
    return B.integralf(P)
def main():
    X, _ = load_weight(sys.argv[1]); B = Band(X)
    a, b = float(sys.argv[2]), float(sys.argv[3]); N = int(sys.argv[4]) if len(sys.argv) > 4 else 40
    o = 0.8614250; s2 = 0.98425 / 2
    best = []
    for tdeg in [a + (b - a) * k / 8 for k in range(9)]:
        t = math.radians(tdeg)
        for i in range(N):
            for j in range(N):
                zx = o + s2 * (i + 0.5) / N; zy = o + s2 * (j + 0.5) / N
                best.append((val(B, t, zx, zy), tdeg, zx, zy))
    best.sort(); cand = best[:12]
    out = []
    for (v, tdeg, zx, zy) in cand:
        st = [0.3, 0.004, 0.004]
        cur = [tdeg, zx, zy]; cv = v
        for it in range(3000):
            k = it % 3; improved = False
            for sg in (1, -1):
                nx = list(cur); nx[k] += sg * st[k]
                if nx[0] < a or nx[0] > b: continue
                nv = val(B, math.radians(nx[0]), nx[1], nx[2])
                if nv < cv: cur, cv, improved = nx, nv, True; break
            if not improved and k == 2:
                st = [x * 0.7 for x in st]
                if st[1] < 1e-10: break
        out.append((cv, cur))
    out.sort()
    for cv, cur in out[:5]: print(f'{cv:.9f} t={cur[0]:.6f} z=({cur[1]:.8f},{cur[2]:.8f}) offset_from_o=({cur[1]-o:.5f},{cur[2]-o:.5f})')
main()
