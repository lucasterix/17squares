import cProfile, pstats, sys, time
from fractions import Fraction as F
import fd_core as C, fd_run as R, fd_bnb as B
P = (F('1.5951'), F('2.1264')); rho = F('0.4779')
near = R.near_cells(P); cells = sorted(set(near) | set(R.NB_T1))
m0, m1 = F('0.36'), F('0.38')
def go():
    cert, st, n = R.run_job(P, rho, cells, (1,), {1: C.Tilt(m0, m1, 1)}, 1500)
    print(st, n)
t = time.time()
cProfile.run("go()", "/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/prof.out")
print("time", time.time() - t)
p = pstats.Stats("/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/prof.out")
p.sort_stats("cumulative").print_stats(14)
