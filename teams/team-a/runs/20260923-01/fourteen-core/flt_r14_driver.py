"""DISCOVERY ONLY: run flt_r14_search over several constant (K, Lambda) and
append results to a log (floats; nothing here is a certificate).
Usage: /opt/homebrew/bin/python3 flt_r14_driver.py LOGFILE seed iters "k1 k2 l1 l2" ...
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flt_r14_search as m  # noqa: E402

if __name__ == "__main__":
    log, seed, iters = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    for cfg in sys.argv[4:]:
        k1, k2, l1, l2 = map(int, cfg.split())
        f, p = m.run((k1, k2), (l1, l2), seed, iters)
        with open(log, "a") as fh:
            fh.write("K=%s L=%s penalty=%.6g params=%s tilts=%s\n" % (
                (k1, k2), (l1, l2), f, [round(x, 6) for x in p],
                [round(math.degrees(m.tilt(p[3 * i + 2])), 3) for i in range(3)]))
