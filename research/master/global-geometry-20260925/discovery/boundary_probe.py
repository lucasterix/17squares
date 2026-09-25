"""Five-row gate for expanding EXT461's centre domain, not a global proof.

The original frozen site positions and A/core catalogue stay fixed. Only the
container side grows, symmetrically about the original centre. We reuse the
accepted independent exact sweep; do not treat partial rows as full coverage.
Budget: at most five named rows and 60 elapsed seconds (one process).
"""
import hashlib
import importlib.util
import json
import random
import time
from fractions import Fraction as F
from pathlib import Path

ROOT=Path(__file__).resolve().parents[4]
KERNEL=ROOT/'research/master/progress-review-20260924/inputs/a/ext461-indep/indep_sweep.py'
CERT=Path('/tmp/17squares-literature-20260924/global-certificate-n17.json')
assert hashlib.sha256(CERT.read_bytes()).hexdigest()=='0288aaac680131aa675adb63ea6a67e3d363fcca6061d4c788301da7c5d69cec'
spec=importlib.util.spec_from_file_location('ext_independent',KERNEL)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
old=module.load_cert(CERT)
target=F(231,50)
new=list(old);new[4]=target*old[5];new=tuple(new)
start=time.monotonic();records=[]
for k in [2474,0,6237,6512,7852]:
    row=module.check_row(k,new,random.Random(1925+k),nspot=0)
    row['adequate_for_17']=17*row['min_units']>old[1]['budget_units']
    records.append(row)
    print(k,row['min_units'],row['adequate_for_17'],flush=True)
    if not row['adequate_for_17'] or time.monotonic()-start>60:break
result=dict(kind='exact_partial_row_gate_not_global_proof',
            target_bound=str(target),original_L=str(old[4]),expanded_L=str(new[4]),
            A=str(old[5]),frozen_site_centre=str(old[4]/2),
            kernel_sha256=hashlib.sha256(KERNEL.read_bytes()).hexdigest(),
            note='argmin_centre_approx from inherited kernel is displayed shifted by expanded_L/2; physical site-centred X,Y and exact checks use the unchanged site origin N/2D.',
            rows=records,elapsed_seconds=time.monotonic()-start)
Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n')
