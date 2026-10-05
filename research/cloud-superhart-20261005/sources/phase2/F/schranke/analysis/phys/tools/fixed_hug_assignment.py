"""NUMERISCHER ganzzahliger Pilot mit gemeinsamer Hug-Symmetrie.

Rationale Poseverengungen verwenden bewiesene Hilfssätze. Pairgraph und
HiGHS sind numerisch. Kein Floatstatus ist Ganzknoten-G2.
"""
import os,sys,json,time,math,argparse,hashlib
from pathlib import Path
from fractions import Fraction as F
from math import comb
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
import numpy as np,numba as nb,highspy
from scipy.sparse import csr_array
from class_pose_cover import T,H,IMAGES
from pose_cell_cover import trig_range
from pose_grid_assignment import edge_cliques

D=F(4,5);D1=F(6,5);SITE=F(999999999,10**9);R=F(1499,1000)
RH=SITE+F(2,5)

def qlower(lo,hi):
    co=[F(5),5-10*D1,F(20),-5-10*D1,F(5)]
    shifted=[sum((co[k]*comb(k,j)*lo**(k-j)*(hi-lo)**j for k in range(j,5)),F(0)) for j in range(5)]
    be=[sum((shifted[j]*F(comb(i,j),comb(4,j)) for j in range(i+1)),F(0)) for i in range(5)]
    q=min(be)/(10*(1-lo**4))-F(1,10**12)
    assert q>0
    return q

def extent(t): return (1+2*t-t*t)/(2*(1+t*t))

def avoid_markers(box,q):
    """Vollständige äußere Restüberdeckung; Grenzlagen dürfen mitbleiben."""
    if box[0][0]==box[0][1] or box[1][0]==box[1][1]:return [box]
    forbidden=[]
    for s in [SITE,T-SITE]:
        forbidden.extend([[s-q,s+q,F(0),D1], [s-q,s+q,T-D1,T],
                          [F(0),D1,s-q,s+q], [T-D1,T,s-q,s+q]])
    # Ist kein offenes Teilstück betroffen, bleibt die Box erhalten.
    if not any(max(box[0][0],f[0])<min(box[0][1],f[1]) and max(box[1][0],f[2])<min(box[1][1],f[3]) for f in forbidden):return [box]
    cuts=[sorted({box[axis][0],box[axis][1]}|{f[2*axis+j] for f in forbidden for j in [0,1] if box[axis][0]<f[2*axis+j]<box[axis][1]}) for axis in [0,1]]
    result=[]
    for x0,x1 in zip(cuts[0],cuts[0][1:]):
        for y0,y1 in zip(cuts[1],cuts[1][1:]):
            x,y=(x0+x1)/2,(y0+y1)/2
            if not any(f[0]<x<f[1] and f[2]<y<f[3] for f in forbidden):result.append([[x0,x1],[y0,y1],box[2]])
    # A degenerate tile/class intersection needs direct closed-set membership.
    if not result and (box[0][0]==box[0][1] or box[1][0]==box[1][1]):
        x,y=box[0][0],box[1][0]
        if not any(f[0]<=x<=f[1] and f[2]<=y<=f[3] for f in forbidden):result=[box]
    return result

def restrict(d,tile,fixed_hug_ci):
    ci,ab,ix,iy,_=tile;cl=d['classes'][ci];N=d['grid'];cb=list(map(F,cl['box']));angle=list(map(F,d['angle_bounds'][ab]))
    raw=[[T*ix/N,T*(ix+1)/N],[T*iy/N,T*(iy+1)/N],angle]
    al=min(abs(angle[0]),abs(angle[1])) if angle[0]*angle[1]>0 else F(0);ah=max(abs(x) for x in angle)
    h=min(extent(al),extent(ah));q=qlower(al,ah);parts=[];role=-1
    images=[IMAGES[0]] if ci==fixed_hug_ci else IMAGES
    # A common D4 map fixes the single Hug in its positive canonical class.
    if ci==fixed_hug_ci and ab<9:return [],None,None
    for matrix,bias,sg in images:
        b=[]
        for axis in [0,1]:
            vals=[F(bias[axis])*T+matrix[axis][0]*x+matrix[axis][1]*y for x in cb[:2] for y in cb[2:]]
            b.append([max(min(vals),raw[axis][0],h),min(max(vals),raw[axis][1],T-h)])
        b.append([max(raw[2][0],F(0) if sg==1 else -H),min(raw[2][1],H if sg==1 else F(0))])
        if any(a>z for a,z in b):continue
        if cl['name']=='corner':
            corner=0 if b[0][1]<=D and b[1][1]<=D else 1 if b[0][0]>=T-D and b[1][1]<=D else 2 if b[0][0]>=T-D and b[1][0]>=T-D else 3 if b[0][1]<=D and b[1][0]>=T-D else None
            assert corner is not None
            if corner==0:continue
            if role not in [-1,corner]:raise AssertionError('ambiguous physical corner')
            role=corner
        if cl['name']=='mid':
            wall=0 if b[1][1]<=D else 1 if b[0][0]>=T-D else 2 if b[1][0]>=T-D else 3 if b[0][1]<=D else None
            assert wall is not None
            if role not in [-1,wall]:raise AssertionError('ambiguous physical wall')
            role=wall; axis=wall%2
            lo=RH if wall in [0,3] else R;hi=T-R
            b[axis]=[max(b[axis][0],lo),min(b[axis][1],hi)]
            if b[axis][0]>b[axis][1]:continue
        rest=[b] if cl['name'].startswith(('corner','hug')) else avoid_markers(b,q)
        parts.extend(rest)
    if not parts:return [],None,None
    outer=[[min(b[k][0] for b in parts),max(b[k][1] for b in parts)] for k in range(3)]
    return parts,outer,role

@nb.njit(cache=True)
def conflicts(boxes,ab,normals,support):
    K=len(boxes);G=np.zeros((K,K),np.uint8)
    for i in range(K):
        for j in range(i+1,K):
            if boxes[j,0,0]-boxes[i,0,1]>1.42 or boxes[i,0,0]-boxes[j,0,1]>1.42 or boxes[j,1,0]-boxes[i,1,1]>1.42 or boxes[i,1,0]-boxes[j,1,1]>1.42:continue
            dx0=boxes[j,0,0]-boxes[i,0,1];dx1=boxes[j,0,1]-boxes[i,0,0]
            dy0=boxes[j,1,0]-boxes[i,1,1];dy1=boxes[j,1,1]-boxes[i,1,0]
            h=support[ab[i],ab[j]];overlap=True
            for owner in [ab[i],ab[j]]:
                for edge in range(4):
                    xl,xh=normals[owner,edge,0];yl,yh=normals[owner,edge,1]
                    bound=max(xl*dx0,xl*dx1,xh*dx0,xh*dx1)+max(yl*dy0,yl*dy1,yh*dy0,yh*dy1)
                    if bound>=h-1e-8:overlap=False;break
                if not overlap:break
            if overlap:G[i,j]=1;G[j,i]=1
    return G

def angular_data(bounds):
    intervals=[[2*math.atan(float(F(x))) for x in b] for b in bounds]
    count=len(bounds);normals=np.empty((count,4,2,2));support=np.empty((count,count))
    for i,(lo,hi) in enumerate(intervals):
        cr=trig_range(lo,hi,'cos');sr=trig_range(lo,hi,'sin')
        normals[i]=[[cr,sr],[[-cr[1],-cr[0]],[-sr[1],-sr[0]]],[[-sr[1],-sr[0]],cr],[sr,[-cr[1],-cr[0]]]]
        normals[i,:,:,0]-=1e-10;normals[i,:,:,1]+=1e-10
        for j,(bl,bh) in enumerate(intervals):
            l,r=lo-bh,hi-bl;vals=[l,r]+[k*math.pi/2 for k in range(-2,3) if l<=k*math.pi/2<=r]
            support[i,j]=.5*(1+min(abs(math.cos(v))+abs(math.sin(v)) for v in vals))-1e-10
    return normals,support

def main():
    ap=argparse.ArgumentParser();ap.add_argument('cover');ap.add_argument('--tag',required=True);ap.add_argument('--seconds',type=float,default=120)
    ap.add_argument('--cliques',type=int,default=4000);ap.add_argument('--rounds',type=int,default=12);ap.add_argument('--group-cut');ap.add_argument('--guide');ap.add_argument('--setup-only',action='store_true');a=ap.parse_args();start=time.process_time();p=Path(a.cover);d=json.loads(p.read_text())
    assert d['type']=='rational_charge_pose_grid_cover_v1' and d['full_angle_chain']
    assert d['profile'][next(i for i,c in enumerate(d['classes']) if c['name']=='corner')]==3
    hg=[i for i,c in enumerate(d['classes']) if c['name'].startswith('hug')];assert len(hg)==1 and d['profile'][hg[0]]==1 and d['classes'][hg[0]]['name']=='hugL'
    poses=[];outer=[];roles=[];pieces=[];mass=[]
    for tile in d['tiles']:
        ps,b,role=restrict(d,tile,hg[0])
        if ps:
            poses.append(tile[:4]);mass.append(int(tile[4]));outer.append(b);roles.append(role);pieces.append([[[str(x) for x in axis] for axis in piece] for piece in ps])
    pos=np.asarray(poses,np.int32);K=len(pos);excess=np.maximum(0,np.asarray(mass,np.int64)-np.asarray(d['gamma_units'],np.int64)[pos[:,0]])/1e9;gap=d['gap_units']/1e9
    lookup={tuple(v):i for i,v in enumerate(poses)}
    setup=dict(type='fixed_hug_pose_assignment_numerical_v1',evidence='NUMERISCH',source=str(p.resolve()),source_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),assignments=K,previous_assignments=len(d['tiles']),class_counts=d['profile'],pose_classes=poses,pose_roles=roles,pose_outer_bounds=[[[str(x) for x in ax] for ax in b] for b in outer],pose_pieces=pieces,whole_test_node_closed=False,whole_test_node_verified_exact=False)
    Path('data',a.tag+'_domains.json').write_text(json.dumps(setup))
    print('SETUP '+json.dumps(dict(assignments=K,old=len(d['tiles']),perclass=[int((pos[:,0]==i).sum()) for i in range(len(d['classes']))],cpu=time.process_time()-start)),flush=True)
    if a.setup_only:return
    boxes=np.array(outer,float);boxes[:,:,0]-=1e-10;boxes[:,:,1]+=1e-10
    normals,support=angular_data(d['angle_bounds']);G=conflicts(boxes,pos[:,1],normals,support);edges=int(G.sum())//2
    starts,members,covered=edge_cliques(G,a.cliques);print('GRAPH '+json.dumps(dict(edges=edges,cliques=len(starts)-1,covered_edges=int(covered),cpu=time.process_time()-start)),flush=True)
    h=highspy.Highs();h.setOptionValue('output_flag',False);h.setOptionValue('threads',1);h.addVars(K,np.zeros(K),np.ones(K));h.changeColsIntegrality(K,np.arange(K,dtype=np.int32),np.ones(K,dtype=np.uint8))
    rr=[];cc=[];vv=[];lb=[];ub=[]
    def row(cols,low,high,values=None):
        r=len(lb);lb.append(low);ub.append(high);rr.extend([r]*len(cols));cc.extend(cols);vv.extend([1.]*len(cols) if values is None else values)
    for ci,n in enumerate(d['profile']):row(np.nonzero(pos[:,0]==ci)[0].tolist(),float(n),float(n))
    cor=next(i for i,c in enumerate(d['classes']) if c['name']=='corner');mid=next(i for i,c in enumerate(d['classes']) if c['name']=='mid')
    for corner in [1,2,3]:row([i for i in range(K) if poses[i][0]==cor and roles[i]==corner],1.,1.)
    for wall in range(4):row([i for i in range(K) if poses[i][0]==mid and roles[i]==wall],-highspy.kHighsInf,2.)
    ids=np.nonzero(excess>0)[0];row(ids.tolist(),-highspy.kHighsInf,gap+1e-6,excess[ids].tolist())
    for tile in np.unique(pos[:,2:],axis=0):row(np.nonzero(np.all(pos[:,2:]==tile,axis=1))[0].tolist(),-highspy.kHighsInf,1.)
    for z in range(len(starts)-1):row(members[starts[z]:starts[z+1]].tolist(),-highspy.kHighsInf,1.)
    group_cuts=[];seed=[]
    if a.group_cut:
        chartpath=Path(a.group_cut)
        assert hashlib.sha256(chartpath.read_bytes()).hexdigest()=='3a8b74f21ca484fae43c8bddb79e5a6126208c68c9c93c3a0f6eb33f5a009ccd','registered independently verified closed chart'
        chart=json.loads(chartpath.read_text());guide=json.loads(Path(a.guide).read_text());assert chart['class_pose_cover'] and chart['labels']==list(range(17));N=d['grid']
        assert [c['n'] for c in chart['class_pose_cover']['classes']]==d['profile']
        assert [list(map(F,c['box'])) for c in chart['class_pose_cover']['classes']]==[list(map(F,c['box'])) for c in d['classes']]
        # D4 image 7: (x,y,t)->(T-y,T-x,-t), fixes the guide Hug at BL.
        transformed=[[ci,17-ab,N-1-iy,N-1-ix] for ci,ab,ix,iy in guide['selected_assignment']]
        # Check all transformed candidate tiles are contained in the transformed certified root.
        for label,pv in enumerate(transformed):
            ci,ab,ix,iy=pv;cb=list(map(F,chart['center'][3*label:3*label+3]));cr=list(map(F,chart['radii'][3*label:3*label+3]));certified=[[T-(cb[1]+cr[1]),T-(cb[1]-cr[1])],[T-(cb[0]+cr[0]),T-(cb[0]-cr[0])],[-(cb[2]+cr[2]),-(cb[2]-cr[2])]]
            proposed=[[T*ix/N,T*(ix+1)/N],[T*iy/N,T*(iy+1)/N],list(map(F,d['angle_bounds'][ab]))]
            assert all(x0<=y0<=y1<=x1 for (x0,x1),(y0,y1) in zip(certified,proposed)),('group image containment',label,pv)
            assert ci==chart['class_pose_cover']['slots'][label]['class']
        if all(tuple(pv) in lookup for pv in transformed):
            seed=[lookup[tuple(pv)] for pv in transformed];row(seed,-highspy.kHighsInf,16.);group_cuts.append(seed)
    mat=csr_array((vv,(rr,cc)),shape=(len(lb),K));h.addRows(len(lb),np.asarray(lb),np.asarray(ub),len(mat.data),mat.indptr[:-1].astype(np.int32),mat.indices.astype(np.int32),mat.data)
    if seed:h.setSolution(len(seed)-1,np.asarray(seed[:-1],np.int32),np.ones(len(seed)-1))
    # Kontinuierliche gemeinsame Belegung zuerst: Ein möglicher Farkaszeuge
    # braucht keine Integer-Baumsemantik. Nur der rational geprüfte Zeuge
    # dürfte später einen exakten Ausschluss liefern.
    h.changeColsIntegrality(K,np.arange(K,dtype=np.int32),np.zeros(K,dtype=np.uint8))
    h.changeColsCost(K,np.arange(K,dtype=np.int32),excess)
    h.setOptionValue('time_limit',h.getRunTime()+60);h.run()
    rootinfo=h.getInfo();rootsol=h.getSolution();rootstatus=h.modelStatusToString(h.getModelStatus())
    root=dict(status=rootstatus,objective=float(rootinfo.objective_function_value),gap=gap,cpu=time.process_time()-start)
    np.savez_compressed(Path('state',a.tag+'_root_lp.npz'),row_lower=np.array(lb),row_upper=np.array(ub),row_dual=np.array(rootsol.row_dual),column_dual=np.array(rootsol.col_dual),row_starts=mat.indptr,columns=mat.indices,values=mat.data,objective=excess)
    print('ROOT_LP '+json.dumps(root),flush=True)
    h.changeColsIntegrality(K,np.arange(K,dtype=np.int32),np.ones(K,dtype=np.uint8))
    h.changeColsCost(K,np.arange(K,dtype=np.int32),np.zeros(K))
    hist=[];lazy=[];selected=[];final='budget'
    for it in range(a.rounds):
        h.setOptionValue('time_limit',h.getRunTime()+a.seconds);h.run();status=h.modelStatusToString(h.getModelStatus());sol=h.getSolution();info=h.getInfo();x=np.asarray(sol.col_value);integral=bool(sol.value_valid and max(abs(x-np.rint(x)),default=0)<1e-6 and abs(x.sum()-17)<1e-6)
        rec=dict(iteration=it,status=status,integer_solution=integral,nodes=int(info.mip_node_count),cpu=time.process_time()-start);hist.append(rec);print('MIP '+json.dumps(rec),flush=True)
        if h.getModelStatus()==highspy.HighsModelStatus.kInfeasible:final='NUMERICAL_INFEASIBLE_RELAXATION';break
        if not integral:final=status;break
        ids=np.nonzero(x>.5)[0];bad=[[int(i),int(j)] for ii,i in enumerate(ids) for j in ids[ii+1:] if G[i,j]];selected=pos[ids].tolist()
        if not bad:final='OPEN_DISCRETE_ASSIGNMENT';break
        for i,j in bad:h.addRow(-highspy.kHighsInf,1.,2,np.array([i,j],np.int32),np.ones(2));lazy.append([i,j])
        rec['added_lazy_pairs']=len(bad)
    out=dict(type=setup['type'],evidence='NUMERISCH',source=setup['source'],source_sha256=setup['source_sha256'],assignments=K,rows=len(lb)+len(lazy),edges=edges,cliques=len(starts)-1,covered_edges=int(covered),group_cuts=group_cuts,root_lp=root,history=hist,status=final,selected_assignment=selected,lazy_pairs=lazy,cpu=time.process_time()-start,whole_test_node_numerically_infeasible=final=='NUMERICAL_INFEASIBLE_RELAXATION',whole_test_node_verified_exact=False)
    Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));np.savez_compressed(Path('state',a.tag+'_graph.npz'),poses=pos,graph=G,clique_starts=starts,clique_members=members)
    print('RESULT '+json.dumps({k:v for k,v in out.items() if k not in ['selected_assignment','lazy_pairs','group_cuts']}),flush=True)

if __name__=='__main__':main()
