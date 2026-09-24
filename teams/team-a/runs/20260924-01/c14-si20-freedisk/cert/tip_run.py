import time, json, sys
from fractions import Fraction as F
import fd_run as R
b = sys.argv[1:5]
x0, x1, y0, y1 = [F(v) for v in b]
class L(list):
    def append(self, e):
        print(e, flush=True); super().append(e)
import fd_run
orig = fd_run.process3
t = time.time()
fd_run.DEADLINE[0] = time.time() + float(sys.argv[5])
log = L()
# replicate process3 with a streaming log
P = ((x0 + x1) / 2, (y0 + y1) / 2); rho = R.rho_for(x0, x1, y0, y1)
try:
    rec, lg = R._process4(x0, x1, y0, y1)
    print("RESULT", "OK" if rec else "FAIL", round(time.time() - t, 1), len(lg), flush=True)
    if rec:
        open(sys.argv[6], "a").write(json.dumps(rec) + "\n")
    from collections import Counter
    print(Counter(str(l[:2]) for l in lg).most_common(20))
except R.BoxTimeout:
    print("RESULT TIMEOUT", round(time.time() - t, 1), flush=True)
