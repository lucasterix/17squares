"""NUMERISCH: geometrisch bewiesene Wandintervalle gegen physische Dualmasse.

Rationale Intervalluntergrenzen werden vor der Bepreisung aufgebaut.
Dies ist kein exakter Ladungsexport und kein ganzer Knotenausschluss.
"""
import argparse,json,os,sys,pickle,time,hashlib
from pathlib import Path
from fractions import Fraction as F
from math import comb
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
import tbnb,numpy as np
from corner_band_cert import bernstein_upper
T=F('4675530093604551/1000000000000000');D=F(4,5)
def qlower(a,b,D=F(4,5)):
    # Bernstein-Koeffizienten des Zählers N, geteilt durch Nennerobergrenze.
    co=[F(5),5-10*D,F(20),-5-10*D,F(5)];shift=[sum((co[k]*comb(k,j)*a**(k-j)*(b-a)**j for k in range(j,5)),F(0)) for j in range(5)];be=[sum((shift[j]*F(comb(i,j),comb(4,j)) for j in range(i+1)),F(0)) for i in range(5)]
    q=min(be)/(10*(1-a**4));assert q>=F(2,5);return q
def main():
    ap=argparse.ArgumentParser();ap.add_argument('state');ap.add_argument('--tag',default='wall_interval_probe');a=ap.parse_args();start=time.process_time();st=pickle.load(open(a.state,'rb'));source=pickle.load(open(st['source'],'rb'));tbnb.init_worker(str(S/'data'/('tbnb_'+source['meta']['fam'])));ivs=tbnb.fclass(source['classes'][0],source['width'])['intervals'];qs={round(float(iv['theta']),12):qlower(F(iv['a']),F(iv['tb'])) for iv in ivs};out=[]
    for wall in range(4):
        events=[]
        for mu,(ci,p,b) in zip(st['vertex']['mu'],st['placements']):
            if mu<1e-9:continue
            name=st['classes'][ci]['name'];assigned=[]
            if name.startswith('mid'):assigned=[int(name[3:])]
            if name.startswith('corner'):k=int(name[6:]);assigned=[k,(k-1)%4]
            if wall not in assigned:continue
            q=float(qs[round(abs(float(p[2])),12)]);x=[p[0],p[1],float(T)-p[0],float(T)-p[1]][wall];events.extend([(x-q,1,float(mu)),(x+q,-1,float(mu))])
        events.sort();mass=0.;best=(-1.,None)
        for k,(x,sg,v) in enumerate(events):
            mass+=sg*v
            if k+1<len(events) and events[k+1][0]>x and mass>best[0]:best=(mass,(x+events[k+1][0])/2)
        out.append(dict(wall=wall,max_dual_mass=best[0],site=best[1],excess=best[0]-1))
    d=dict(evidence='NUMERISCH',source=a.state,source_sha256=hashlib.sha256(Path(a.state).read_bytes()).hexdigest(),results=out,angle_intervals=len(ivs),q_min=float(min(qs.values())),cpu=time.process_time()-start,whole_test_node_closed=False);Path('data',a.tag+'.json').write_text(json.dumps(d,indent=2));print(json.dumps(d))
if __name__=='__main__':main()
