"""New bounded falsification question; floating point is not proof.

Do five disjoint unit squares admit a cycle of centre distances < sqrt(5)/2?
At most 40 starts, 400 SLSQP iterations each, 40 elapsed seconds; one process.
"""
import json
import math
import time
from pathlib import Path
import numpy as np
from scipy.optimize import minimize

started = time.monotonic()
rng = np.random.default_rng(250925)
ii, jj = np.triu_indices(5, 1)
cyc_i = np.arange(5)
cyc_j = (cyc_i + 1) % 5

def geom(z):
    p = np.zeros((5, 2))
    p[1, 0] = z[0]
    p[2:] = np.asarray(z[1:7]).reshape(3, 2)
    t = np.asarray(z[7:12])
    u = np.column_stack((np.cos(t), np.sin(t)))
    v = np.column_stack((-np.sin(t), np.cos(t)))
    return p, u, v

def constraints(z):
    p, u, v = geom(z)
    ns = np.stack((u[ii], v[ii], u[jj], v[jj]), axis=1)
    delta = p[jj] - p[ii]
    proj = abs(np.einsum('pkd,pd->pk', ns, delta))
    rad = sum(abs(np.einsum('pkd,pd->pk', ns, vec))
              for vec in (u[ii], v[ii], u[jj], v[jj])) / 2
    sat = np.max(proj - rad, axis=1)
    edges = np.sum((p[cyc_i]-p[cyc_j])**2, axis=1)
    return np.r_[sat, z[12]**2-edges]

phi = np.arange(5) * 2*math.pi/5
reference = np.column_stack((np.cos(phi), np.sin(phi)))
reference -= reference[0].copy()
ang = math.atan2(reference[1,1], reference[1,0])
reference = reference @ np.array([[math.cos(ang),-math.sin(ang)],
                                 [math.sin(ang), math.cos(ang)]])
reference *= 1.25 / np.linalg.norm(reference[1])
answers=[]
for run in range(40):
    z=np.r_[reference[1,0],reference[2:].ravel(),
            rng.uniform(-math.pi/4,math.pi/4,5) if run else np.zeros(5),1.3]
    ans=minimize(lambda q:q[12],z,method='SLSQP',
       bounds=[(1,1.5)]+[(-3,3)]*6+[(-math.pi/4,math.pi/4)]*5+[(1,1.5)],
       constraints=[dict(type='ineq',fun=constraints)],
       options=dict(maxiter=400,ftol=1e-11))
    margin=float(np.min(constraints(ans.x)))
    if margin>-1e-7:
        answers.append(dict(radius=float(ans.x[12]),minimum_constraint=margin,
                            success=bool(ans.success),z=ans.x.tolist()))
    if any(a['radius']<math.sqrt(5)/2-1e-5 for a in answers):break
    if time.monotonic()-started>40:break
out=dict(kind='numerical_falsification_only',attempts=run+1,
         elapsed_seconds=time.monotonic()-started,
         best=sorted(answers,key=lambda a:a['radius'])[:5])
Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
