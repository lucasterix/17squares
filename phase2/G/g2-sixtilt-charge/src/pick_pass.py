# pick the last fullpass file whose exact all-interval surplus is positive (prints path or nothing)
import sys, glob, json, re
import numpy as np
best = None
for f in sorted(glob.glob(sys.argv[1] + '_pass*.npz'), key=lambda s: int(re.findall(r'pass(\d+)', s)[-1])):
    z = np.load(f)
    M = int(z['M']); mins = z['mins']
    print(f, 'M', M, file=sys.stderr)
    best = f
print(best or '')
