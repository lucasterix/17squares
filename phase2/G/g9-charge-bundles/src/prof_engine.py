import sys, os, time, cProfile, pstats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as Fr
from design import kleddamag_design
from common import chain, D_SITES, T_U, edges, quadrant_cells
from exact import ExactCells
des, wK = kleddamag_design(T_U, D_SITES, mode='split')
rows = chain()
for n in (6, 16):
    E = edges(T_U, n)
    boxes = [(E[i], E[i + 1], E[j], E[j + 1]) for (i, j) in quadrant_cells(n)]
    ex = ExactCells(des, wK, region=(0, T_U / 2, 0, T_U / 2))
    print('n', n, 'images kept', ex.n_img, 'of', ex.n_img_total)
    ex.cell_mins(rows[5], boxes)
    ts = time.time()
    pr = cProfile.Profile(); pr.enable()
    for k in (100, 700, 1300, 1900):
        m, p = ex.cell_mins(rows[k], boxes)
    pr.disable()
    print('n', n, 'per interval', round((time.time() - ts) / 4, 3), 's; min/M*17', round(min(m) * 17 / ex.M, 4))
    st = pstats.Stats(pr); st.sort_stats('cumulative').print_stats(8)
