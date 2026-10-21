# HEURISTIC float: RS(m) feasibility for given tilts and one profile (DFS on y-grid), reuses flt_rslp_dfs.run
import sys
from flt_rslp_dfs import run
tdeg=[float(x) for x in sys.argv[1].split(',')]
for mm in sys.argv[2].split(';'):
    m=tuple(int(x) for x in mm.split(','))
    sols=run(tdeg,m,float(sys.argv[3]) if len(sys.argv)>3 else 0.02)
    print(tdeg,m,'FEASIBLE' if sols else 'none',[round(y,3) for y in sols[0]] if sols else '')
