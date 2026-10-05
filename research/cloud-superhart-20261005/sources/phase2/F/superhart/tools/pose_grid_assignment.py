"""NUMERISCH: gemeinsame ganzzahlige Zuordnung neigungsabhängiger Posekacheln.

Nur HiGHS. Unvollständige Kanten-/Cliquenmengen sind Relaxationen. Ein
Float-Infeasible ist noch kein unabhängig geprüftes Ganzknotenzertifikat.
"""
import os,sys,json,time,argparse,math
from pathlib import Path
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
import numpy as np,numba as nb,highspy
from scipy.sparse import csr_array
from pose_cell_cover import trig_range

@nb.njit(cache=True)
def graph(poses,step,normals,support):
    N=len(poses);A=np.zeros((N,N),np.uint8);radius=(math.sqrt(2)+math.sqrt(2)*step)**2
    for i in range(N):
        ai,xi,yi=poses[i]
        for j in range(i+1,N):
            aj,xj,yj=poses[j];dx=(xj-xi)*step;dy=(yj-yi)*step
            if dx*dx+dy*dy>radius:continue
            dx0=dx-step;dx1=dx+step;dy0=dy-step;dy1=dy+step;H=support[ai,aj];ok=True
            for owner in [ai,aj]:
                for edge in range(4):
                    xlo,xhi=normals[owner,edge,0];ylo,yhi=normals[owner,edge,1]
                    bound=max(xlo*dx0,xlo*dx1,xhi*dx0,xhi*dx1)+max(ylo*dy0,ylo*dy1,yhi*dy0,yhi*dy1)
                    if bound>=H-1e-7:ok=False;break
                if not ok:break
            if ok:A[i,j]=1;A[j,i]=1
    return A

@nb.njit(cache=True)
def edge_cliques(A,limit):
    rem=A.copy();degrees=np.sum(rem,axis=1);static=degrees.copy();starts=[0];members=[];covered=0
    for it in range(limit):
        v=int(np.argmax(degrees))
        if degrees[v]==0:break
        cl=[v];common=rem[v].copy()
        while True:
            choice=-1;best=-1
            for u in range(len(A)):
                if common[u] and static[u]>best:choice=u;best=static[u]
            if choice<0:break
            cl.append(choice)
            for u in range(len(A)):common[u]=common[u]&A[choice,u]
        for i in range(len(cl)):
            for j in range(i+1,len(cl)):
                v,u=cl[i],cl[j]
                if rem[v,u]:rem[v,u]=0;rem[u,v]=0;degrees[v]-=1;degrees[u]-=1;covered+=1
        members.extend(cl);starts.append(len(members))
    return np.array(starts,np.int64),np.array(members,np.int64),covered

def main():
    ap=argparse.ArgumentParser();ap.add_argument('grid');ap.add_argument('--max-cliques',type=int,default=3500);ap.add_argument('--solver-seconds',type=float,default=120);ap.add_argument('--budget',type=float,default=900);ap.add_argument('--rounds',type=int,default=12);a=ap.parse_args();start=time.process_time();wall=time.monotonic();p=Path(a.grid);d=np.load(p);lower=d['charge_lower'];counts=d['counts'];gamma=d['gamma'];edges=d['angle_edges'];gap=float(d['gap']);L=float(d['L']);N=lower.shape[-1];step=L/N;assign=np.array(np.nonzero(lower<1e299)).T.astype(np.int32);poses,inv=np.unique(assign[:,1:],axis=0,return_inverse=True);groups=[[] for _ in poses]
    for col,g in enumerate(inv):groups[g].append(col)
    normals=np.empty((len(edges)-1,4,2,2));support=np.empty((len(edges)-1,len(edges)-1))
    for i,(lo,hi) in enumerate(zip(edges,edges[1:])):
        cr=trig_range(lo,hi,'cos');sr=trig_range(lo,hi,'sin')
        normals[i]=[[cr,sr],[[-cr[1],-cr[0]],[-sr[1],-sr[0]]],[[-sr[1],-sr[0]],cr],[sr,[-cr[1],-cr[0]]]]
        normals[i,:,:,0]-=1e-10;normals[i,:,:,1]+=1e-10
        for j,(bl,bh) in enumerate(zip(edges,edges[1:])):
            a0,b0=lo-bh,hi-bl;candidates=[a0,b0]
            for k in range(-2,3):
                v=k*math.pi/2
                if a0<=v<=b0:candidates.append(v)
            support[i,j]=.5*(1+min(abs(math.cos(v))+abs(math.sin(v)) for v in candidates))-1e-10
    print('SETUP '+json.dumps(dict(assignments=len(assign),geometric_poses=len(poses),class_counts=counts.tolist(),gap=gap,cpu=time.process_time()-start)),flush=True)
    A=graph(poses,step,normals,support);total_edges=int(A.sum())//2;starts,members,covered=edge_cliques(A,a.max_cliques);cliques=[members[starts[i]:starts[i+1]].tolist() for i in range(len(starts)-1)];print('GRAPH '+json.dumps(dict(edges=total_edges,cliques=len(cliques),covered_edges=int(covered),cpu=time.process_time()-start)),flush=True)
    h=highspy.Highs();h.setOptionValue('output_flag',False);h.setOptionValue('threads',1);K=len(assign);h.addVars(K,np.zeros(K),np.ones(K));h.changeColsIntegrality(K,np.arange(K,dtype=np.int32),np.ones(K,dtype=np.uint8));rr=[];cc=[];vv=[];lb=[];ub=[]
    def row(cols,low,high,values=None):
        r=len(lb);lb.append(low);ub.append(high);rr.extend([r]*len(cols));cc.extend(cols);vv.extend([1.]*len(cols) if values is None else values)
    for ci,n in enumerate(counts):row(np.nonzero(assign[:,0]==ci)[0].tolist(),float(n),float(n))
    excess=np.maximum(0,lower[tuple(assign.T)]-gamma[assign[:,0]]);row(np.nonzero(excess>1e-12)[0].tolist(),-highspy.kHighsInf,gap+.0005,excess[excess>1e-12].tolist())
    # Alle Neigungen / Klassen innerhalb derselben kleinen physischen Kachel.
    for tile in np.unique(assign[:,2:],axis=0):
        cols=np.nonzero(np.all(assign[:,2:]==tile,axis=1))[0].tolist();row(cols,-highspy.kHighsInf,1.)
    for cl in cliques:row([col for g in cl for col in groups[g]],-highspy.kHighsInf,1.)
    mat=csr_array((vv,(rr,cc)),shape=(len(lb),K));h.addRows(len(lb),np.asarray(lb),np.asarray(ub),len(mat.data),mat.indptr[:-1].astype(np.int32),mat.indices.astype(np.int32),mat.data);h.changeColsCost(K,np.arange(K,dtype=np.int32),excess)
    hist=[];selected=[];final='budget';lazy=[]
    for iteration in range(a.rounds):
        remain=a.budget-(time.monotonic()-wall)
        if remain<=0:break
        h.setOptionValue('time_limit',h.getRunTime()+min(a.solver_seconds,remain));h.run();status=h.modelStatusToString(h.getModelStatus());info=h.getInfo();sol=h.getSolution();x=np.asarray(sol.col_value);integral=bool(sol.value_valid and max(abs(x-np.rint(x)),default=0)<1e-5 and abs(x.sum()-sum(counts))<1e-5);r=dict(it=iteration,status=status,integral_solution=integral,nodes=int(info.mip_node_count),cpu=time.process_time()-start);hist.append(r);print('MIP '+json.dumps(r),flush=True)
        if h.getModelStatus()==highspy.HighsModelStatus.kInfeasible:final='NUMERICAL_INFEASIBLE_RELAXATION';break
        if not integral:final=status;break
        ids=np.nonzero(x>.5)[0];chosen=inv[ids];bad=[(int(chosen[i]),int(chosen[j])) for i in range(len(chosen)) for j in range(i+1,len(chosen)) if chosen[i]==chosen[j] or A[chosen[i],chosen[j]]]
        selected=assign[ids].tolist()
        if not bad:final='OPEN_DISCRETE_ASSIGNMENT';break
        for g1,g2 in bad:
            cols=sorted(set(groups[g1]+groups[g2]));h.addRow(-highspy.kHighsInf,1.,len(cols),np.asarray(cols,np.int32),np.ones(len(cols)));lazy.append([g1,g2])
        r['lazy_conflicts_added']=len(bad)
    tag=p.stem+'_assignment';out=dict(type='pose_grid_assignment_numerical_pilot_v1',evidence='NUMERISCH',source=str(p.resolve()),status=final,assignments=K,geometric_poses=len(poses),edges=total_edges,clique_count=len(cliques),covered_edges=int(covered),lazy_edges=lazy,history=hist,selected_assignment=selected,cpu=time.process_time()-start,whole_test_node_verified_exact=False,whole_test_node_numerically_infeasible=final=='NUMERICAL_INFEASIBLE_RELAXATION');(S/'data'/(tag+'.json')).write_text(json.dumps(out,indent=2));np.savez_compressed(S/'state'/(tag+'_graph.npz'),poses=poses,assignments=assign,assignment_pose=inv,clique_starts=starts,clique_members=members);print('RESULT '+json.dumps({k:v for k,v in out.items() if k not in ['selected_assignment','lazy_edges']}),flush=True)
if __name__=='__main__':main()
