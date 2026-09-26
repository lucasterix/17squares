import os
os.environ.setdefault('OMP_NUM_THREADS','2')
import highspy, numpy as np, time
n=17; L=4.6735
h=highspy.Highs(); h.silent()
h.setOptionValue('presolve','off'); h.setOptionValue('threads',1)
h.setOptionValue('solver','simplex')
inf=highspy.kHighsInf
lo=np.full(2*n,0.5); hi=np.full(2*n,L-0.5)
h.addCols(2*n, np.zeros(2*n), lo, hi, 0, np.array([],dtype=np.int32), np.array([],dtype=np.int32), np.array([]))
rng=np.random.default_rng(1)
# random rows x_j - x_i >= 1 style
for k in range(60):
    i,j=rng.choice(n,2,replace=False)
    a=rng.uniform(0,2*np.pi); nx,ny=np.cos(a),np.sin(a)
    idx=np.array([i,n+i,j,n+j],dtype=np.int32); val=np.array([-nx,-ny,nx,ny])
    h.addRow(0.3, inf, 4, idx, val)
t=time.perf_counter(); h.run(); t1=time.perf_counter()-t
print('status',h.modelStatusToString(h.getModelStatus()), 'first solve ms',t1*1e3)
T=time.perf_counter(); cnt=0
for rep in range(5):
  for v in range(2*n):
    h.changeColCost(v,1.0); h.run(); lo_v=h.getInfo().objective_function_value
    h.changeColCost(v,-1.0); h.run(); hi_v=-h.getInfo().objective_function_value
    h.changeColCost(v,0.0); cnt+=2
dt=time.perf_counter()-T
print('box LPs',cnt,'ms per LP',dt/cnt*1e3, 'status', h.modelStatusToString(h.getModelStatus()))
# row add/delete cost
T=time.perf_counter()
for rep in range(1000):
    h.addRow(0.3, inf, 4, np.array([0,n,1,n+1],dtype=np.int32), np.array([-1.,0,1.,0]))
    h.run()
    nr=h.getNumRow(); h.deleteRows(1, np.array([nr-1],dtype=np.int32))
dt=time.perf_counter()-T
print('add+run+del ms', dt/1000*1e3)
