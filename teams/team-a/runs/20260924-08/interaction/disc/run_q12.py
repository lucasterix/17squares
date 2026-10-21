"""run_q12.py -- FLOAT discovery: si 12 same-cell pair 0102-0102 realised by actual unit squares?"""
import json, math, random, sys
from fractions import Fraction as F
from geo import *
from opt16 import Problem, minimise
EX = 172481/64000; EY = 147339/40000
def rows_0102():
    return [(s, 2*s, 0, -1), (s+d, EX, 0, +1), (2*s, 3*s, 1, -1), (2*s+d, EY, 1, +1)]
def rows_0001():
    # x: label 0 (meets C_0, misses C_1): x+f/2 <= s+d ; x-f/2 < s (meets C_0), x+f/2 > d
    # y: label 1 (meets C_1, misses C_2): y+f/2 <= 2s+d ; y-f/2 >= ? component lower end 7937/8000 ; meets C_1: y-f/2<2s, y+f/2>s+d
    return [(0, s, 0, -1), (d, s+d, 0, +1), (7937/8000, 2*s, 1, -1), (s+d, 2*s+d, 1, +1)]
holes = [(0,1),(1,2)]
def start_from_witness():
    w=json.load(open('../../../20260923-03/c14r2-shards/const12/witness/wit_12_c_0102-0102_mm.json'))
    c=[float(F(x)) for x in w['centres']]
    m=[float(F(x)) for x in w['m']]; sg=w['signs']
    cells=['00','02','03','10','11','13','20','21','22','23','30','31','32','33']
    pos={ (int(cl[0]),int(cl[1])):(c[4+2*i],c[5+2*i]) for i,cl in enumerate(cells)}
    return pos, [(c[0],c[1],sg[0]*2*math.atan(m[0])),(c[2],c[3],sg[1]*2*math.atan(m[1]))]
mode = sys.argv[1] if len(sys.argv)>1 else 'wit'
seed = int(sys.argv[2]) if len(sys.argv)>2 else 0
signs = (-1,-1)
if len(sys.argv)>3: signs = tuple(int(x) for x in sys.argv[3].split(','))
cellname = sys.argv[4] if len(sys.argv)>4 else '0102'
random.seed(seed)
rows = rows_0102() if cellname=='0102' else rows_0001()
tc=[{'rows':rows,'sign':signs[0]},{'rows':rows,'sign':signs[1]}]
prob=Problem(holes, tc, disk=False, atilt=True)
v=[]
if mode=='wit':
    pos,T=start_from_witness()
    for (k,l) in prob.cells:
        v += [pos[(k,l)][0], pos[(k,l)][1], 0.0]
    for t in T: v += list(t)
else:
    for (k,l) in prob.cells:
        v += [k*s+s/2+random.random()*d, l*s+s/2+random.random()*d, 0.0]
    for i in range(2):
        th = signs[i]*random.uniform(0.05, math.pi/4)
        # random centre satisfying rough typing
        if cellname=='0102':
            v += [random.uniform(1.3,2.4), random.uniform(2.3,3.4), th]
        else:
            v += [random.uniform(0.4,1.4), random.uniform(1.3,2.4), th]
v,E=minimise(prob,v,iters=4000,lr=0.02)
Ed, rep = prob.energy(v, detail=True)
A,T,_=prob.unpack(v)
print('mode',mode,'seed',seed,'signs',signs,'cell',cellname,'E=%.3e'%E)
print('T', [(round(x,4),round(y,4),round(math.degrees(t),3)) for x,y,t in T])
worst = sorted(rep, key=lambda r: -r[-1])[:8]
names = ['A%d%d'%c for c in prob.cells] + ['T0','T1']
print('worst', [(r[0], names[r[1]] if r[0] in ('pair','wall','disk') else r[1], names[r[2]] if r[0]=='pair' else '', round(r[-1],5)) for r in worst])
json.dump({'v':v,'E':E}, open('q12_%s_%d_%s_%s.json'%(mode,seed,''.join('p' if x>0 else 'm' for x in signs),cellname),'w'))
