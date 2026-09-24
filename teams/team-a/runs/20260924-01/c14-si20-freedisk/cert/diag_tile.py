import time, sys
from fractions import Fraction as F
import fd_core as C, fd_run as R
x0, x1, y0, y1 = [F(v) for v in sys.argv[1:5]]
i = int(sys.argv[5]); a, b = F(sys.argv[6]), F(sys.argv[7])
P = ((x0 + x1) / 2, (y0 + y1) / 2); rho = R.rho_for(x0, x1, y0, y1)
cells = sorted(set(R.near_cells(P)) | set(R.NB_T1 if i == 1 else R.NB_T2))
class L(list):
    def append(self, e):
        print(e[2:], flush=True); super().append(e)
log = L(); t = time.time()
c, f = R.tile_from(P, rho, cells, i, 1, a, b, 4, 1500, (C.MMAX - C.MMIN) / 256, log)
print('time', round(time.time() - t, 1), 'certs', len(c), 'fails', [(float(u), float(v)) for u, v in f], flush=True)
