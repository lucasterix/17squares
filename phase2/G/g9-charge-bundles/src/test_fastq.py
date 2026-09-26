# test_fastq.py -- g9: FastEngine.queries must equal S8 Engine.queries exactly (all polygons, many intervals,
# all three tilings, two bundles incl. the Kleddamag frozen bundle).  Exit 0 = identical everywhere.
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as Fr
import numpy as np
from design import load_bundle_design, kleddamag_design
from common import chain, edges, quadrant_cells, T_U, D_SITES
import exact
from exact import ExactCells, FastEngine
from engine_a import Engine

stats = dict(calls=0, queries=0, t_slow=0.0, t_fast=0.0)


class CheckEngine(Engine):
    def queries(self, G, xg, yg, pids):
        t0 = time.process_time(); a = Engine.queries(self, G, xg, yg, pids); t1 = time.process_time()
        b = FastEngine.queries(self, G, xg, yg, pids); t2 = time.process_time()
        stats['t_slow'] += t1 - t0; stats['t_fast'] += t2 - t1
        stats['calls'] += 1; stats['queries'] += len(a)
        if a != b:
            print('MISMATCH', len(a), len(b)); sys.exit(1)
        return a


def run(des, w, T, Is, ns):
    ex = ExactCells(des, w, region=(Fr(0), T / 2, Fr(0), T / 2))
    ex.eng.__class__ = CheckEngine
    rows = chain()
    for n in ns:
        E = edges(T, n)
        boxes = [(E[i], E[i + 1], E[j], E[j + 1]) for (i, j) in quadrant_cells(n)]
        for I in Is:
            ex.cell_mins(rows[I], boxes, want_points=False)


des, w, cert = load_bundle_design(sys.argv[1])
run(des, w, des.T, [0, 1, 2, 511, 1024, 1500, 2046, 2047], [6, 8, 16])
desK, wK = kleddamag_design(T_U, D_SITES, mode='split')
run(desK, wK, T_U, [0, 700, 2047], [16])
print('identical', stats, 'fallbacks', getattr(CheckEngine, 'n_fallback', 'n/a'))
