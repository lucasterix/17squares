"""NUMERISCH: freie Vierer-Wandmuster mit zwei hohen Neigungen; kein Winkelbeweis."""
import argparse,itertools,json,time
from fractions import Fraction as Q
from pathlib import Path
import numpy as np,highspy
from scipy.sparse import csr_matrix
T=4675530093604551/10**15

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--budget',type=float,default=120);ap.add_argument('--tag',default='wall_four_fixed_scan');a=ap.parse_args();start=time.process_time();best=None;tested=0;freegrid=[Q(0),Q(1,50),Q(-1,50),Q(1,10),Q(-1,10)];halt=False
    for highslots in itertools.combinations(range(4),2):
        freeslots=[i for i in range(4) if i not in highslots]
        for ht in itertools.product([Q(2,5),Q(-2,5)],repeat=2):
            for ft in itertools.product(freegrid,repeat=2):
                tau=[None]*4
                for s,t in zip(highslots,ht):tau[s]=t
                for s,t in zip(freeslots,ft):tau[s]=t
                tf=np.array(list(map(float,tau)));co=(1-tf*tf)/(1+tf*tf);si=2*tf/(1+tf*tf);heights=(abs(co)+abs(si))/2;axes=[[(co[i],si[i]),(-si[i],co[i])] for i in range(4)];choices=[]
                for i in range(3):
                    opts=[]
                    for owner in [i,i+1]:
                        other=i+1 if owner==i else i
                        for wx,wy in axes[owner]:
                            if abs(wx)<1e-10:continue
                            if wx<0:wx,wy=-wx,-wy
                            support=.5+sum(abs(wx*x+wy*y) for x,y in axes[other])/2;opts.append((wx,wy,support))
                    choices.append(opts)
                for selected in itertools.product(*choices):
                    if time.process_time()-start>a.budget:halt=True;break
                    rows=[];lo=[];hi=[]
                    for i in range(4):
                        row=np.zeros(9);row[i]=-1;row[8]=1;rows.append(row);lo.append(heights[i]);hi.append(highspy.kHighsInf)
                    for i,(wx,wy,r) in enumerate(selected):
                        row=np.zeros(9);row[i]=-wx;row[i+1]=wx;row[4+i]=-wy;row[5+i]=wy;rows.append(row);lo.append(r);hi.append(highspy.kHighsInf)
                        row=np.zeros(9);row[i]=-1;row[i+1]=1;rows.append(row);lo.append(0);hi.append(highspy.kHighsInf)
                    A=csr_matrix(np.asarray(rows));lp=highspy.HighsLp();lp.num_col_=9;lp.num_row_=len(rows);lp.col_cost_=np.r_[np.zeros(8),1];lp.col_lower_=np.r_[heights,heights,0];lp.col_upper_=np.r_[np.full(4,5),np.full(4,.8),5];lp.row_lower_=np.asarray(lo);lp.row_upper_=np.asarray(hi);lp.a_matrix_.format_=highspy.MatrixFormat.kRowwise;lp.a_matrix_.start_=A.indptr;lp.a_matrix_.index_=A.indices;lp.a_matrix_.value_=A.data;h=highspy.Highs();h.setOptionValue('output_flag',False);h.setOptionValue('threads',1);h.passModel(lp);h.run();tested+=1
                    if h.getModelStatus()!=highspy.HighsModelStatus.kOptimal:continue
                    z=h.getSolution().col_value;L=z[8]
                    if best is not None and L>=best['L']-1e-12:continue
                    margins=[]
                    for j in range(4):
                        for i in range(j):
                            dx=z[j]-z[i];dy=z[4+j]-z[4+i];sep=[]
                            for owner,other in [(i,j),(j,i)]:
                                for wx,wy in axes[owner]:sep.append(abs(wx*dx+wy*dy)-(.5+sum(abs(wx*x+wy*y) for x,y in axes[other])/2))
                            margins.append(max(sep))
                    if min(margins)<-1e-7:continue
                    best=dict(L=L,margin_vs_T=L-T,half_t=list(map(str,tau)),poses=[[z[i],z[4+i],float(tau[i])] for i in range(4)],high_slots=list(highslots),minimum_pair_margin=min(margins));print(json.dumps(dict(tested=tested,cpu=time.process_time()-start,best=best)),flush=True)
                if halt:break
            if halt:break
        if halt:break
    out=dict(evidence='NUMERISCH',tested_LPs=tested,cpu=time.process_time()-start,best=best,complete_finite_grid=not halt,full_angle_cover=False,global_new_inequality_proved=False);Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2)+'\n');print('RESULT '+json.dumps(out))
if __name__=='__main__':main()
