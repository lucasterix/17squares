"""NUMERISCH: ganzer Poseknoten oder bedingtes Zehn-Gruppen-Fenster.

Die Restquadrate bleiben explizite geometrische Posevariablen. Bestehende
Float-Cliquen werden vollständig separiert; Integer-Kandidaten erhalten
alle tatsächlich verletzten gespeicherten Float-Paarkonflikte. Dieser
Suchpilot besitzt noch keine rationalen Graph-/Integer-Zertifikate.
"""
import argparse, hashlib, json, os, pickle, sys, time
from pathlib import Path
from fractions import Fraction as F
import numpy as np, highspy
from collections import Counter
from scipy.sparse import csr_array, vstack
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
from pose_resource_pilot import build_rows

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    p=argparse.ArgumentParser();p.add_argument('--tag',required=True)
    p.add_argument('--window',action='store_true')
    p.add_argument('--group-links',action='store_true')
    p.add_argument('--pose-charge',action='append',default=[])
    p.add_argument('--global-pose-charge',action='append',default=[])
    p.add_argument('--extra-pattern-report',action='append',default=[])
    p.add_argument('--refined-cover');p.add_argument('--rounds',type=int,default=12)
    p.add_argument('--domains',default='data/charge_grid_0_fixed_hug_domains.json')
    p.add_argument('--graph',default='state/charge_grid_0_fixed_hug_graph.npz')
    p.add_argument('--lp-seconds',type=float,default=15)
    p.add_argument('--mip-seconds',type=float,default=30)
    p.add_argument('--mip-cliques',action='store_true')
    p.add_argument('--fractional-cliques',type=int,default=0)
    p.add_argument('--conditional-wall-rows')
    p.add_argument('--mid-wall-counts',help='four exact physical Mid wall counts')
    p.add_argument('--cpu-budget',type=float,default=600)
    p.add_argument('--mip-rounds',type=int,default=8);a=p.parse_args();start=time.process_time()
    oldcover=json.load(open('data/charge_grid_0_exact_full.json'))
    originaldomains=json.load(open('data/charge_grid_0_fixed_hug_domains.json'))
    dom=json.load(open(a.domains));assert dom['pose_classes']==originaldomains['pose_classes'] and dom['class_counts']==originaldomains['class_counts']
    old=json.load(open('data/charge_grid_0_fixed_hug.json'))
    grid=oldcover if not a.refined_cover else json.load(open(a.refined_cover))
    for k in ['T','grid','angle_bounds','classes','profile','gamma_units','gap_units','source_certificate_sha256']:
        assert grid[k]==oldcover[k],('cover/model binding',k)
    assert grid['full_angle_chain'] and grid['type']=='rational_charge_pose_grid_cover_v1'
    z=np.load('state/charge_grid_0_fixed_hug_root_lp.npz')
    graph=np.load(a.graph)['graph']
    poses=dom['pose_classes'];lookup={tuple(v):i for i,v in enumerate(poses)};K=len(poses)
    raw=csr_array((z['values'],z['columns'],z['row_starts']),shape=(len(z['row_lower']),K))
    ncl=old['cliques'];first=len(z['row_lower'])-ncl-len(old['group_cuts'])
    lb=list(z['row_lower'][:first]);ub=list(z['row_upper'][:first])
    ii=[];jj=[];vv=[];elb=[];eub=[];colub=np.ones(K)
    def extra(ids,low,high,values=None):
        i=len(elb);elb.append(low);eub.append(high);ii.extend([i]*len(ids));jj.extend(ids)
        vv.extend([1.]*len(ids) if values is None else values)
    newtiles={tuple(t[:4]):int(t[4]) for t in grid['tiles']}
    assert len(newtiles)==len(grid['tiles'])
    objective=np.zeros(K)
    for i,pose in enumerate(poses):
        key=tuple(pose)
        if key not in newtiles:colub[i]=0
        else:objective[i]=max(0,newtiles[key]-grid['gamma_units'][pose[0]])/1e9
    colub[dom.get('empty_indices',[])]=0
    positive=np.flatnonzero(objective)
    extra(positive.tolist(),-highspy.kHighsInf,grid['gap_units']/1e9+1e-6,objective[positive].tolist())
    for row in build_rows(oldcover,dom):
        extra(row['indices'],-highspy.kHighsInf,float(F(row['upper'])),list(map(lambda x:float(F(x)),row['values'])))
    wallcounts=None;midwallsets=[]
    if a.mid_wall_counts:
        assert not a.window
        wallcounts=list(map(int,a.mid_wall_counts.split(',')))
        mid=next(i for i,c in enumerate(grid['classes']) if c['name']=='mid')
        assert len(wallcounts)==4 and all(0<=n<=2 for n in wallcounts) and sum(wallcounts)==grid['profile'][mid]
        for role,count in enumerate(wallcounts):
            ids=[i for i,pv in enumerate(poses) if pv[0]==mid and dom['pose_roles'][i]==role]
            midwallsets.append(ids);extra(ids,float(count),float(count))
            if count==0:colub[ids]=0
    wallstats=None
    if a.conditional_wall_rows:
        wallreport=json.load(open(a.conditional_wall_rows))
        assert wallreport['source_domains_sha256']==sha(a.domains) and wallreport['source_graph_sha256']==sha(a.graph)
        for row in wallreport['rows']:
            extra(row['indices'],-highspy.kHighsInf,row['upper'],row['values'])
            if wallcounts and wallcounts[row['wall']]>row['conditional_capacity']:colub[row['trigger']]=0
        wallstats=dict(source=a.conditional_wall_rows,rows=len(wallreport['rows']),stats=wallreport['stats'])
    globalcharges=[]
    for chargefile in a.global_pose_charge:
        charge=json.load(open(chargefile));gamma=charge['original_class_minima']
        if charge.get('domain_pieces'):assert charge['domains_sha256']==sha(a.domains),'piece charge/domain binding'
        weightstate=pickle.load(open(charge['weights_state'],'rb'))
        parent=pickle.load(open(weightstate['source'],'rb'))
        assert [(c['name'],c['box'],c['n']) for c in parent['classes']]==[(c['name'],c['box'],n) for c,n in zip(grid['classes'],grid['profile'])]
        assert len(gamma)==len(grid['classes']) and all(g is not None and g>=0 for g in gamma)
        profile=grid['profile'];budget=charge['cost']-sum(n*g for n,g in zip(profile,gamma))
        if 'original_class_profile' in charge:
            assert charge['original_class_profile']==profile
            assert [(c['name'],c['box']) for c in charge['original_classes']]==[(c['name'],c['box']) for c in grid['classes']]
        ids=[];values=[];seen=set()
        for record in charge['pose_minima']:
            pv=tuple(record['pose']);assert pv in lookup and pv not in seen;seen.add(pv)
            delta=max(0.,record['minimum']-gamma[pv[0]])
            if delta>0:ids.append(lookup[pv]);values.append(delta)
        extra(ids,-highspy.kHighsInf,budget+charge['cost']*1e-5,values)
        globalcharges.append(dict(source=chargefile,budget=budget,positive_pose_coefficients=len(ids)))
    guide=json.load(open('data/charge_grid_0_allneighbours_guide.json'))
    free=[1,6,7,8,9,15,16];fixed=[i for i in range(17) if i not in free]
    fixedsets={l:[lookup[tuple(p)] for p in guide['slot_choices'][l]] for l in fixed}
    assert sum(len(x) for x in fixedsets.values())==len(set(i for v in fixedsets.values() for i in v))
    for changed in fixed:
        ids=[]
        for label in fixed:
            ids.extend(fixedsets[label] if label==changed else [lookup[tuple(guide['selected_assignment'][label])]])
        extra(ids,-highspy.kHighsInf,9.)
    for reportfile in a.extra_pattern_report:
        proof=json.load(open(reportfile));assert proof['optimized']['full_float_excluded']
        assert proof['source']=='state/f10_c3_r.2.4.3_I0.pkl' and proof['free_labels']==free
        other=json.load(open(proof['guide']));ids=[]
        for label in fixed:
            options=other['slot_choices'][label]
            assert all(tuple(pv) in {tuple(q) for q in guide['slot_choices'][label]} for pv in options)
            ids.extend(lookup[tuple(pv)] for pv in options)
        assert len(set(ids))==len(ids);extra(ids,-highspy.kHighsInf,9.)
    if a.window:
        restclasses={guide['selected_assignment'][l][0] for l in free}
        union=set(i for v in fixedsets.values() for i in v)
        for i,pv in enumerate(poses):
            if pv[0] not in restclasses and i not in union:colub[i]=0
        for label in fixed:extra(fixedsets[label],1.,1.)
        charge=json.load(open('data/charge_grid_0_local_choices.json'))
        ids=[lookup[tuple(r['pose'])] for r in charge['pose_minima']]
        extra(ids,-highspy.kHighsInf,charge['fixed_budget']+charge['cost']*1e-5,
              [r['minimum'] for r in charge['pose_minima']])
        for chargefile in a.pose_charge:
            charge=json.load(open(chargefile));assert charge['fixed_labels']==fixed and charge['free_labels']==free
            # Each supplied list must be exactly the complete fixed window,
            # not a subset with silently unpriced poses.
            ids=[lookup[tuple(r['pose'])] for r in charge['pose_minima']]
            assert set(ids)==union and len(ids)==len(union)
            extra(ids,-highspy.kHighsInf,charge['fixed_budget']+charge['cost']*1e-5,
                  [r['minimum'] for r in charge['pose_minima']])
    linkstats=None
    if a.group_links:
        groups=list(fixedsets.values()) if a.window else []
        cor=next(i for i,c in enumerate(grid['classes']) if c['name']=='corner')
        assert grid['profile'][cor]==3
        groups.extend([[i for i,pv in enumerate(poses) if pv[0]==cor and
                        dom['pose_roles'][i]==role] for role in [1,2,3]])
        if wallcounts:groups.extend([ids for ids,n in zip(midwallsets,wallcounts) if n==1])
        if a.window:
            restcounts=Counter(guide['selected_assignment'][l][0] for l in free)
            fixedunion=set(i for v in fixedsets.values() for i in v)
            for ci,count in restcounts.items():
                if count==1:
                    ids=[i for i,pv in enumerate(poses) if pv[0]==ci and i not in fixedunion]
                    groups.append(ids);extra(ids,1.,1.)
        else:
            hg=[i for i,c in enumerate(grid['classes']) if c['name'].startswith('hug')]
            assert len(hg)==1 and grid['classes'][hg[0]]['name']=='hugL' and grid['profile'][hg[0]]==1
            groups.append([i for i,pv in enumerate(poses) if pv[0]==hg[0]])
        active=colub.astype(bool);removed=[];arcpasses=0
        while True:
            arcpasses+=1;reject=np.zeros(K,dtype=bool);live=np.flatnonzero(active)
            for group in groups:
                ids=np.asarray([i for i in group if active[i]],dtype=np.int32)
                if not len(ids):
                    reject[live]=True;break
                compatible=np.any(graph[np.ix_(live,ids)]==0,axis=1)
                reject[live[~compatible]]=True
            new=np.flatnonzero(active&reject)
            if not len(new):break
            active[new]=False;removed.extend(new.tolist())
        colub[~active]=0
        seen=set();links=0;entries=0
        for group in groups:
            ids=np.asarray([i for i in group if active[i]],dtype=np.int32)
            membership=set(ids.tolist())
            for j in np.flatnonzero(active):
                if int(j) in membership:continue
                blocked=ids[graph[j,ids].astype(bool)].tolist()
                if not blocked:continue
                key=tuple(sorted(blocked+[int(j)]))
                if key in seen:continue
                seen.add(key);extra(list(key),-highspy.kHighsInf,1.)
                links+=1;entries+=len(key)
        linkstats=dict(forced_groups=len(groups),arc_passes=arcpasses,
                       removed_variables=len(removed),link_rows=links,link_entries=entries)
        print('GROUP_LINKS '+json.dumps(dict(linkstats,cpu=time.process_time()-start)),flush=True)
    ext=csr_array((vv,(ii,jj)),shape=(len(elb),K))
    A=vstack([raw[:first],ext],format='csr');lower=np.r_[lb,elb];upper=np.r_[ub,eub]
    h=highspy.Highs();h.setOptionValue('output_flag',False);h.setOptionValue('threads',1)
    h.setOptionValue('solver','ipm');h.setOptionValue('run_crossover','off')
    h.addVars(K,np.zeros(K),colub)
    h.changeColsCost(K,np.arange(K,dtype=np.int32),objective)
    h.addRows(len(lower),lower,upper,len(A.data),A.indptr[:-1].astype(np.int32),A.indices.astype(np.int32),A.data)
    print('SETUP '+json.dumps(dict(variables=K,active_variables=int(np.count_nonzero(colub)),
          rows=h.getNumRow(),window=a.window,refined_cover=a.refined_cover,cpu=time.process_time()-start)),flush=True)
    added=set();history=[];infeasible=False;complete=False;fractional_keys=set();fractional_rows=[]
    for it in range(a.rounds):
        h.setOptionValue('time_limit',h.getRunTime()+a.lp_seconds);h.run();ms=h.getModelStatus()
        entry=dict(iteration=it,status=h.modelStatusToString(ms),objective=h.getObjectiveValue(),
                   rows=h.getNumRow(),cpu=time.process_time()-start);history.append(entry)
        if ms==highspy.HighsModelStatus.kInfeasible:
            infeasible=True;print('LP '+json.dumps(entry),flush=True);break
        if ms!=highspy.HighsModelStatus.kOptimal:
            print('LP '+json.dumps(entry),flush=True);break
        x=np.asarray(h.getSolution().col_value)
        violation=np.asarray(raw[first:first+ncl]@x).ravel()-1
        eligible=[int(i) for i in np.argsort(-violation) if violation[i]>1e-6 and int(i) not in added][:150]
        fractional=[]
        if a.fractional_cliques:
            # Greedy separation on positive LP support only. Every appended
            # vertex is adjacent to the entire current clique. This uses no
            # spatial-hull capacity assumption and no discarded pair option.
            support=np.flatnonzero((x>1e-8)&(colub>0));order=support[np.argsort(-x[support])]
            for seed in order[:a.fractional_cliques]:
                c=[int(seed)];available=order[graph[seed,order].astype(bool)]
                while len(available):
                    j=int(available[0]);c.append(j);available=available[graph[j,available].astype(bool)]
                key=tuple(sorted(c))
                if sum(x[j] for j in c)>1+1e-6 and key not in fractional_keys:
                    assert np.all(graph[np.ix_(c,c)]+np.eye(len(c),dtype=np.uint8))
                    fractional_keys.add(key);fractional.append(list(key));fractional_rows.append(list(key))
        entry.update(missing_clique_violation=float(max(violation,default=0)),new_cliques=len(eligible),new_fractional_cliques=len(fractional))
        print('LP '+json.dumps(entry),flush=True)
        if not eligible and not fractional:complete=True;break
        if eligible:
            block=raw[[first+i for i in eligible]]
            h.addRows(len(eligible),np.full(len(eligible),-highspy.kHighsInf),np.ones(len(eligible)),
              len(block.data),block.indptr[:-1].astype(np.int32),block.indices.astype(np.int32),block.data)
            added.update(eligible)
        if fractional:
            starts=np.r_[0,np.cumsum([len(c) for c in fractional])[:-1]].astype(np.int32)
            columns=np.asarray([j for c in fractional for j in c],dtype=np.int32)
            h.addRows(len(fractional),np.full(len(fractional),-highspy.kHighsInf),np.ones(len(fractional)),len(columns),starts,columns,np.ones(len(columns)))
    candidates=[];pairrows=0;mipstatus='not_run';mipcliques=[]
    if not infeasible and complete and a.mip_rounds:
        h.changeColsCost(K,np.arange(K,dtype=np.int32),np.zeros(K))
        h.changeColsIntegrality(K,np.arange(K,dtype=np.int32),np.full(K,highspy.HighsVarType.kInteger))
        h.setOptionValue('solver','choose');h.setOptionValue('run_crossover','on')
        if a.window:
            local=json.load(open('data/charge_grid_0_local_choices.json'))
            seed=[lookup[tuple(r['pose'])] for r in local['mip']['chosen_poses']]
            h.setSolution(len(seed),np.asarray(seed,dtype=np.int32),np.ones(len(seed)))
        for it in range(a.mip_rounds):
            if time.process_time()-start>a.cpu_budget:break
            h.setOptionValue('time_limit',h.getRunTime()+a.mip_seconds);h.run();ms=h.getModelStatus()
            mipstatus=h.modelStatusToString(ms)
            solution=h.getSolution();sx=np.asarray(solution.col_value);ids=np.flatnonzero(sx>.5).tolist()
            model=h.getLp();rv=np.asarray(solution.row_value)
            rowviol=max(float(np.max(np.asarray(model.row_lower_)-rv,initial=0)),float(np.max(rv-np.asarray(model.row_upper_),initial=0)))
            boundviol=max(float(np.max(-sx,initial=0)),float(np.max(sx-colub,initial=0)))
            integral=solution.value_valid and len(ids)==17 and np.max(np.abs(sx-np.round(sx)),initial=0)<1e-6 and rowviol<1e-6 and boundviol<1e-6
            entry=dict(iteration=it,status=mipstatus,integer_candidate=bool(integral),
              solution_value_valid=bool(solution.value_valid),maximum_row_violation=rowviol,maximum_bound_violation=boundviol,
              nodes=h.getInfo().mip_node_count,cpu=time.process_time()-start)
            if ms==highspy.HighsModelStatus.kInfeasible:
                infeasible=True;candidates.append(entry);print('MIP '+json.dumps(entry),flush=True);break
            if not integral:
                candidates.append(entry);print('MIP '+json.dumps(entry),flush=True);break
            ei,ej=np.nonzero(np.triu(graph[np.ix_(ids,ids)],1))
            entry.update(selected=ids,selected_assignment=[poses[i] for i in ids],pair_conflicts=len(ei),actual_packing=False)
            candidates.append(entry);print('MIP '+json.dumps(entry),flush=True)
            if not len(ei):break
            if a.mip_cliques:
                # Every extension is adjacent to every already selected
                # member. Thus each emitted row is a genuine Float graph
                # clique, not an assumed capacity of its spatial hull.
                priority=sx*10+x+graph.sum(axis=1)/1e7
                order=np.argsort(-priority);rank=np.empty(K,dtype=np.int32);rank[order]=np.arange(K)
                batch=[];seen=set()
                for u,v in zip(ei,ej):
                    c=[ids[u],ids[v]];available=graph[c[0]].astype(bool)&graph[c[1]].astype(bool)&(colub>0)
                    while np.any(available):
                        options=np.flatnonzero(available);j=int(options[np.argmin(rank[options])]);c.append(j)
                        available&=graph[j].astype(bool)
                    c=sorted(c);key=tuple(c)
                    if key in seen:continue
                    seen.add(key);assert np.all(graph[np.ix_(c,c)]+np.eye(len(c),dtype=np.uint8))
                    batch.append(c);mipcliques.append(c)
                starts=np.asarray([sum(len(c) for c in batch[:i]) for i in range(len(batch))],dtype=np.int32)
                columns=np.asarray([j for c in batch for j in c],dtype=np.int32)
                h.addRows(len(batch),np.full(len(batch),-highspy.kHighsInf),np.ones(len(batch)),
                          len(columns),starts,columns,np.ones(len(columns)))
                entry['new_graph_cliques']=len(batch);entry['new_graph_clique_entries']=len(columns)
                print('MIP_CLIQUES '+json.dumps(dict(iteration=it,rows=len(batch),entries=len(columns))),flush=True)
            else:
                starts=np.arange(len(ei),dtype=np.int32)*2
                columns=np.asarray([[ids[i],ids[j]] for i,j in zip(ei,ej)],dtype=np.int32).ravel()
                h.addRows(len(ei),np.full(len(ei),-highspy.kHighsInf),np.ones(len(ei)),len(columns),starts,columns,np.ones(len(columns)))
                pairrows+=len(ei)
    result=dict(type='common_pose_pool_pilot_v1',evidence='NUMERISCH',conditional_window=a.window,
      source_cover_sha256=sha(a.refined_cover or 'data/charge_grid_0_exact_full.json'),
      source_domains_sha256=sha(a.domains),source_graph_sha256=sha(a.graph),
      active_variables=int(np.count_nonzero(colub)),pool_cut_evidence='NUMERISCH; exact components separately queued',
      group_links=linkstats,
      conditional_wall_rows=wallstats,
      mid_wall_counts=wallcounts,
      extra_pattern_reports=a.extra_pattern_report,extra_pose_charges=a.pose_charge,
      global_pose_charges=globalcharges,
      history=history,clique_separation_complete=complete,added_cliques=len(added),
      added_pair_rows=pairrows,mip_status=mipstatus,integer_candidates=candidates,
      fractional_separated_graph_cliques=fractional_rows,
      integer_separated_graph_cliques=mipcliques,
      cpu=time.process_time()-start,conditional_window_numerically_excluded=bool(infeasible and a.window),
      whole_test_node_numerically_excluded=bool(infeasible and not a.window),whole_test_node_verified_exact=False)
    if not infeasible:
        for i in range(K):h.passColName(i,'p'+str(i))
        restart=str(Path('state',a.tag+'_restart.mps'))
        h.writeModel(restart);result['restart_model']=restart
        result['restart_model_sha256']=sha(restart)
        np.savez_compressed(Path('state',a.tag+'_solution.npz'),x=h.getSolution().col_value,column_upper=colub)
    Path('data',a.tag+'.json').write_text(json.dumps(result,indent=2))
    print('RESULT '+json.dumps({k:v for k,v in result.items() if k not in ['integer_separated_graph_cliques','fractional_separated_graph_cliques','integer_candidates']}),flush=True)

if __name__=='__main__':main()
