"""NUMERISCH: gemeinsame Wandpaarwahl mit vollständiger Kompatibilität."""
import argparse,json,time,hashlib
from pathlib import Path
import numpy as np,highspy

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser();ap.add_argument('model');ap.add_argument('--tag',required=True)
    ap.add_argument('--wall-counts',required=True);ap.add_argument('--rounds',type=int,default=8)
    ap.add_argument('--seconds',type=float,default=60);ap.add_argument('--cuts-per-round',type=int,default=75)
    ap.add_argument('--resume-report',help='reconstruct already separated compatibility rows')
    ap.add_argument('--conditional-charge',action='append',default=[])
    a=ap.parse_args();start=time.process_time()
    dp='data/charge_grid_0_angle_ends_domains.json';gp='state/charge_grid_0_angle_ends_graph.npz'
    dom=json.load(open(dp));G=np.load(gp)['graph'];poses=dom['pose_classes'];K=len(poses)
    counts=list(map(int,a.wall_counts.split(',')));assert len(counts)==4 and sum(counts)==6 and all(0<=n<=2 for n in counts)
    h=highspy.Highs();h.setOptionValue('output_flag',False);h.setOptionValue('threads',1);h.readModel(a.model)
    lp=h.getLp();assert lp.num_col_==K and lp.col_names_==['p'+str(i) for i in range(K)]
    upper=np.asarray(lp.col_upper_);classmid=2;assert dom['class_counts'][classmid]==6
    wallsets=[[i for i,pv in enumerate(poses) if pv[0]==classmid and dom['pose_roles'][i]==role and upper[i]>.5] for role in range(4)]
    # Explicitly impose the stated profile, independent of source metadata.
    for role,ids in enumerate(wallsets):h.addRow(float(counts[role]),float(counts[role]),len(ids),np.asarray(ids,np.int32),np.ones(len(ids)))
    groups=[];offset=K;allpairs=[]
    for role,n in enumerate(counts):
        if n!=2:continue
        ids=np.asarray(wallsets[role],np.int32)
        ei,ej=np.nonzero(np.triu(G[np.ix_(ids,ids)]==0,1));pairs=np.column_stack([ids[ei],ids[ej]])
        q=len(pairs);groups.append(dict(wall=role,poses=ids,pairs=pairs,start=offset,count=q));offset+=q;allpairs.extend(pairs.tolist())
    P=offset-K;h.addVars(P,np.zeros(P),np.ones(P))
    chargestats=[]
    for file in a.conditional_charge:
        report=json.load(open(file));assert report['source_model_sha256']==sha(a.model) and report['source_domains_sha256']==sha(dp) and report['source_graph_sha256']==sha(gp)
        source_pairs=np.load(report['source_pairs']);assert np.array_equal(source_pairs['pairs'],np.asarray(allpairs,np.int32)) and sha(report['source_pairs'])==report['source_pairs_sha256']
        for e in report['impossible_pairs']:h.changeColBounds(K+e,0.,0.)
        for row in report['rows']:
            cols=np.r_[row['x_indices'],np.arange(K+row['pair_start'],K+row['pair_end'])].astype(np.int32)
            values=np.r_[row['x_values'],row['pair_values']]
            h.addRow(-highspy.kHighsInf,row['upper']+row['upper']*1e-5,len(cols),cols,values)
        chargestats.append(dict(source=file,rows=len(report['rows']),impossible_pairs=len(report['impossible_pairs'])))
    # Incidence equalities. Original class counts remain on original x only.
    for group in groups:
        ids,pairs,b=group['poses'],group['pairs'],group['start'];q=group['count']
        h.addRow(1.,1.,q,np.arange(b,b+q,dtype=np.int32),np.ones(q))
        for v in ids:
            incident=np.flatnonzero(np.any(pairs==v,axis=1));cols=np.r_[int(v),b+incident].astype(np.int32)
            h.addRow(0.,0.,len(cols),cols,np.r_[1.,-np.ones(len(incident))])
    h.changeColsIntegrality(offset,np.arange(offset,dtype=np.int32),np.full(offset,highspy.HighsVarType.kContinuous))
    h.setOptionValue('solver','ipm');h.setOptionValue('run_crossover','off')
    print('SETUP '+json.dumps(dict(original_variables=K,pair_variables=P,groups=[dict(wall=g['wall'],poses=len(g['poses']),pairs=g['count']) for g in groups],rows=h.getNumRow(),cpu=time.process_time()-start)),flush=True)
    history=[];seen=set();cuts=[];excluded=False;complete=False
    if a.resume_report:
        old=json.load(open(a.resume_report));assert old['source_model_sha256']==sha(a.model) and old['source_domains_sha256']==sha(dp) and old['source_graph_sha256']==sha(gp)
        assert old['wall_counts']==counts and old['pair_variables']==P
        for cut in old['compatibility_rows']:
            gi=next(i for i,g in enumerate(groups) if g['wall']==cut['wall']);group=groups[gi]
            pair=group['pairs'];j=cut['trigger'];blocked=(G[j,pair[:,0]]|G[j,pair[:,1]]).astype(bool)
            chosen=np.flatnonzero(~blocked if cut['compatible_form'] else blocked)
            assert chosen.tolist()==cut['pair_indices'],'resumed compatibility differs from reconstruction'
            cols=np.r_[j,group['start']+chosen].astype(np.int32);sg=-1. if cut['compatible_form'] else 1.
            h.addRow(-highspy.kHighsInf,0. if cut['compatible_form'] else 1.,len(cols),cols,np.r_[1.,np.full(len(chosen),sg)])
            cuts.append(cut);seen.add((gi,j))
    live=np.flatnonzero(upper>.5)
    for iteration in range(a.rounds):
        h.setOptionValue('time_limit',h.getRunTime()+a.seconds);h.run();status=h.getModelStatus()
        entry=dict(iteration=iteration,status=h.modelStatusToString(status),objective=h.getObjectiveValue(),cpu=time.process_time()-start,rows=h.getNumRow());history.append(entry)
        if status==highspy.HighsModelStatus.kInfeasible:excluded=True;print('LP '+json.dumps(entry),flush=True);break
        if status!=highspy.HighsModelStatus.kOptimal:print('LP '+json.dumps(entry),flush=True);break
        x=np.asarray(h.getSolution().col_value);candidates=[]
        for gi,group in enumerate(groups):
            pair=group['pairs'];b=group['start'];q=group['count'];y=x[b:b+q];members=set(group['poses'].tolist())
            for j in live[x[live]>1e-7]:
                if int(j) in members or (gi,int(j)) in seen:continue
                blocked=(G[j,pair[:,0]]|G[j,pair[:,1]]).astype(bool)
                violation=float(y[blocked].sum()+x[j]-1)
                if violation>1e-6:candidates.append((violation,gi,int(j),blocked))
        candidates.sort(key=lambda z:-z[0]);batch=candidates[:a.cuts_per_round]
        entry.update(new_compatibility_rows=len(batch),largest_missing_violation=max((c[0] for c in candidates),default=0.))
        print('LP '+json.dumps(entry),flush=True)
        if not batch:complete=True;break
        for violation,gi,j,blocked in batch:
            group=groups[gi];b=group['start'];q=group['count'];B=np.flatnonzero(blocked);C=np.flatnonzero(~blocked)
            use_compatible=len(C)<len(B);chosen=C if use_compatible else B;cols=np.r_[j,b+chosen].astype(np.int32)
            values=np.r_[1.,np.full(len(chosen),-1. if use_compatible else 1.)]
            h.addRow(-highspy.kHighsInf,0. if use_compatible else 1.,len(cols),cols,values)
            seen.add((gi,j));cuts.append(dict(wall=group['wall'],trigger=j,compatible_form=use_compatible,pair_indices=chosen.tolist(),violation_at_generation=violation))
    np.savez_compressed(Path('state',a.tag+'_pair_choices.npz'),pairs=np.asarray(allpairs,np.int32),wall_starts=np.asarray([g['start']-K for g in groups]+[P]),walls=np.asarray([g['wall'] for g in groups]),x=h.getSolution().col_value)
    out=dict(type='wall_pair_correlation_numerical_pilot_v1',evidence='NUMERISCH',source_model=a.model,source_model_sha256=sha(a.model),source_domains_sha256=sha(dp),source_graph_sha256=sha(gp),wall_counts=counts,pair_variables=P,resume_report=a.resume_report,conditional_charge_reports=chargestats,history=history,compatibility_rows=cuts,compatibility_separation_complete=complete,cpu=time.process_time()-start,whole_wall_count_case_numerically_excluded=excluded,whole_test_node_numerically_excluded=False,whole_test_node_verified_exact=False)
    Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps({k:v for k,v in out.items() if k not in ['history','compatibility_rows']}),flush=True)

if __name__=='__main__':main()
