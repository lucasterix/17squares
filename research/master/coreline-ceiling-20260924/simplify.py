"""Exact change of scale and rounding, followed by direct replay."""
from fractions import Fraction as F
from pathlib import Path
import json
from check import replay
here=Path(__file__).resolve().parent
d=json.loads((here/'WITNESS.json').read_text());factor=F(2337,500)/F(d['L'])
for o in d['squares']:
 for k in ('x','y'):o[k]=str(F(round(F(o[k])*factor*10**9),10**9))
d['L']='2337/500';replay(d)
(here/'WITNESS_SIMPLE.json').write_text(json.dumps(d,indent=2)+'\n')
print('Exact simplified witness PASS at L=2337/500.')
