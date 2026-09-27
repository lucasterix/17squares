import copy,hashlib,json,time
from pathlib import Path
from fractions import Fraction as F
import inclusion as k
ROOT=Path(__file__).resolve().parent

def main():
    wall=time.monotonic();cpu=time.process_time();ref,U=k.load_reference();(ROOT/'cases').mkdir(exist_ok=True)
    cases=[]
    def base(name,radius=F(1,100),tw=F(1,1000)):
        ss=[]
        for q in range(17):
            if q in k.CORE:
                x=[ref[q]['x'].a-radius,ref[q]['x'].b+radius];y=[ref[q]['y'].a-radius,ref[q]['y'].b+radius];t=[max(0,ref[q]['t'].a-tw),min(1,ref[q]['t'].b+tw)]
            else:x=y=[F(0),U.b];t=[F(0),F(1)]
            ss.append({'id':q,'x':list(map(str,x)),'y':list(map(str,y)),'t':list(map(str,t))})
        return {'id':name,'schema':'master-square17-halfangle-v1','origin':'synthetic-control','frame':'identity-anchored-no-rescale','reference_sha256':k.PINS['e1_exact.json'],'radius':'3/100','endgame':'SEMI-E1-C-3/100','L':[str(k.B),'U'],'squares':ss}
    for r in [F(1,100),F(29,1000),F(3,100),F(31,1000),F(1,20)]:
        for free in [False,True]:
            b=base('radius_'+str(r).replace('/','_')+('_free_angles' if free else '_narrow_angles'),r)
            if free:
                for q in k.CORE:b['squares'][q]['t']=['0','1']
            cases.append(b)
    b=base('free_single_core_position');b['squares'][8]['x']=['0',str(U.b)];cases.append(b)
    b=base('free_single_core_angle');b['squares'][8]['t']=['0','1'];cases.append(b)
    b=base('frame_halfangle_near_one')
    for q in k.CORE:
        if q not in k.BLOCK and q!=7:b['squares'][q]['t']=['999/1000','1']
    cases.append(b)
    b=base('complementary_block_angle_trap');t=ref[8]['t'];comp=(1-t)/(1+t);b['squares'][8]['t']=comp.list();cases.append(b)
    b=base('outside_chart_thin_position');z=ref[14]['x']+F(1,20);b['squares'][14]['x']=z.list();cases.append(b)
    b=base('lp_offset_trap');z=ref[14]['x']+F(1,20);b['squares'][14]['x']=z.list();b['producer_core']='0';b['lp_reference']=z.list();cases.append(b)
    # An exact chart boundary on a rational frame coordinate.
    exactq=next(q for q in k.CORE if ref[q]['x'].a==ref[q]['x'].b)
    b=base('closed_exact_position_boundary');z=ref[exactq]['x'].a+k.RHO;b['squares'][exactq]['x']=[str(z),str(z)];cases.append(b)
    b=base('closed_boundary_epsilon_outside');z=ref[exactq]['x'].a+k.RHO+F(1,10**9);b['squares'][exactq]['x']=[str(z),str(z)];cases.append(b)
    parent=base('closed_split_parent',F(29,1000));cases.append(parent)
    mid=sum(map(F,parent['squares'][0]['x']))/2
    left=copy.deepcopy(parent);left['id']='closed_split_left';left['squares'][0]['x'][1]=str(mid)
    right=copy.deepcopy(parent);right['id']='closed_split_right';right['squares'][0]['x'][0]=str(mid);cases.extend([left,right])
    results=[]
    for b in cases:
        (ROOT/'cases'/(b['id']+'.json')).write_text(json.dumps(b,indent=2))
        results.append(k.check_box(b,ref,U))
    by={x['id']:x for x in results}
    assert by['radius_1_100_narrow_angles']['status']=='ACCEPTED'
    assert by['radius_29_1000_narrow_angles']['status']=='ACCEPTED'
    assert by['radius_1_100_free_angles']['status']=='UNRESOLVED'
    assert by['frame_halfangle_near_one']['status']=='ACCEPTED'
    assert by['complementary_block_angle_trap']['status']=='REJECTED'
    assert by['closed_exact_position_boundary']['status']=='ACCEPTED'
    assert by['closed_boundary_epsilon_outside']['status']=='REJECTED'
    assert by['lp_offset_trap']['status']=='REJECTED'
    assert all(by[x]['status']=='ACCEPTED' for x in ['closed_split_parent','closed_split_left','closed_split_right'])
    assert left['squares'][0]['x'][0]==parent['squares'][0]['x'][0] and right['squares'][0]['x'][1]==parent['squares'][0]['x'][1] and left['squares'][0]['x'][1]==right['squares'][0]['x'][0]
    guards=[]
    mutations=[('missing_label',lambda b:b['squares'].pop()),('duplicate_label',lambda b:b['squares'][0].update(id=1)),('inverted',lambda b:b['squares'][0].update(x=['2','1'])),('radius034',lambda b:b.update(radius='17/500')),('referencehash',lambda b:b.update(reference_sha256='0'*64)),('L_over_U',lambda b:b.update(L=[str(k.B),'5'])),('frame_folding',lambda b:b.update(frame='individually-reflected')),('t_outside',lambda b:b['squares'][0].update(t=['-1/10','1/10']))]
    for name,fn in mutations:
        b=base('tamper_'+name);fn(b)
        try:k.check_box(b,ref,U)
        except (ValueError,KeyError) as e:guards.append({'name':name,'rejected':True,'reason':str(e)})
        else:raise AssertionError('guard failed '+name)
    # Rational non-overlap with transverse separation and no desired candidate separation.
    forcing=[{'name':'strict_inside','delta':[['1','1'],['0','999/1000']],'expected':True},{'name':'closed_transverse_boundary','delta':[['0','0'],['1','1']],'expected':False},{'name':'closed_straddling_boundary','delta':[['0','1'],['999/1000','1001/1000']],'expected':False}]
    for c in forcing:
        c['strict_cell_accepted']=k.forcing_parallel_at_zero(c['delta']);assert c['strict_cell_accepted']==c['expected']
    # Real inherited unresolved R034 LP envelope: no new LP computation.
    assert hashlib.sha256((ROOT/'inputs/R034_TRACE.json').read_bytes()).hexdigest()=='92896264d1add9b14be3a882cebda9890c0e04ca0c7cc0ad4e08c5a9ec44e822'
    assert hashlib.sha256((ROOT/'inputs/R034_HEADER.json').read_bytes()).hexdigest()=='55e806c72a70d496eb5dc9f686c47345dac887b3631be595db4334f4774cd8dc'
    tr=json.loads((ROOT/'inputs/R034_TRACE.json').read_text());h=json.loads((ROOT/'inputs/R034_HEADER.json').read_text());rr=[]
    for row in tr['ranked']:
        q=row['square'];axis=row['axis'];W=F(row['recomputed_W']);center=F(h['ref'][row['index']]);envelope=k.I(center-W,center+W);distance=(envelope-ref[q][axis]).abs()
        rr.append({'square':q,'axis':axis,'lp_envelope':envelope.list(),'true_e1_distance':distance.list(),'naive_W':str(W),'exact_max_bound_exceeds_0034':distance.b>F(17,500)})
    lim=max(rr,key=lambda x:F(x['true_e1_distance'][1]));naive=max(F(x['naive_W']) for x in rr)
    assert lim['square']==14 and lim['axis']=='x' and F(lim['true_e1_distance'][1])>F(17,500) and naive<F(17,500)
    witness_x=max(map(F,lim['lp_envelope']),key=lambda x:(k.I(x)-ref[14]['x']).abs().a);witness_dist=(k.I(witness_x)-ref[14]['x']).abs();assert witness_dist.a>F(17,500)
    real={'outer_envelope_counterexample':{'square':14,'axis':'x','endpoint':str(witness_x),'distance_from_true_E1':witness_dist.list(),'distance_strictly_gt_0034':True,'is_actual_packing_witness':False},'origin':'real-inherited-unresolved-R034-envelope','status':'UNRESOLVED','scope':'whole inherited LP outer envelope fails necessary chart-inclusion proof at both3/100 and17/500; no fresh LP replay; not proof no actual packing enters chart','prior_status':'OPEN_NO_NEW_EXCLUSION','limiting_coordinate':lim,'naive_W_max':str(naive),'imported_trace_sha256':hashlib.sha256((ROOT/'inputs/R034_TRACE.json').read_bytes()).hexdigest(),'new_closed_real_master_leaves':0,'rows':rr}
    cpu=time.process_time()-cpu;elapsed=time.monotonic()-wall
    metrics={'synthetic_counts':{s:sum(x['status']==s for x in results) for s in ['ACCEPTED','REJECTED','UNRESOLVED']},'synthetic_total':len(results),'real_prior_unresolved_probes':1,'real_prior_unresolved_closed':0,'actual_master_leaves_received':0,'actual_master_leaves_closed':0,'guards_rejected':len(guards),'forcing_controls':len(forcing),'cpu_seconds':cpu,'wall_seconds':elapsed,'bytes_before_results':sum(p.stat().st_size for p in ROOT.rglob('*') if p.is_file()),'no_full_lp_or_endgame_replay':True}
    (ROOT/'RESULT.json').write_text(json.dumps({'status':'PASS_INFRASTRUCTURE_REAL_R034_STILL_OPEN','metrics':metrics,'synthetic':results,'real_R034':real,'guards':guards,'forcing_controls':forcing,'inclusion_scope':'imported SEMI-E1 theorem chain, fixed identity gauge, no rescaling, thirteen core squares of seventeen full parents'},indent=2))
    metrics['artifact_bytes']=sum(p.stat().st_size for p in ROOT.rglob('*') if p.is_file());(ROOT/'metrics.json').write_text(json.dumps(metrics,indent=2))
    print(json.dumps(metrics,indent=2))
if __name__=='__main__':main()
