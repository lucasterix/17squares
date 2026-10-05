"""NUMERISCHE Suche, exakte Python-Kontrolle allgemeiner lokaler Quadratkarten."""
import argparse,hashlib,itertools,json,math,os,time
from pathlib import Path
from fractions import Fraction as F
import numpy as np
import highspy
import adjacent_wall_tilt_caps as wall_caps
from contact_substitution import substitute
from poly_core import walls,pair_rows,Jet,combination,affine_jet,order_jets,wall_contact_jets
AGGREGATE=os.environ.get('CHART_AGGREGATE','0')=='1'
if AGGREGATE:
    from poly_core import aggregate_combination as combination
    from poly_aggregate_search import search as aggregate_search

S=Path(os.environ['S']);T=F('4675530093604551/1000000000000000')
SOURCE={0:'f10_c3_67f549ff85681529.jsonl',1:'f10_c3_a722874b6be63fa0.jsonl',2:'f9_c4_78e02f113951646a.jsonl',3:'f10_c3_5c857a54c675e531.jsonl',4:'f10_c2_6d02955ba36ef10a.jsonl'}

def source_ref(index):
    path=S.parent/'schranke/burns/tmp/census'/SOURCE[index]
    source=json.loads(path.read_text().splitlines()[-1]);conf=source['conf_T']
    ref=[[F(str(x)),F(str(y)),F(round(math.tan(math.radians(angle)/2)*10**8),10**8)] for x,y,angle in conf]
    return ref,dict(path=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),source_id=source['id'],best_L=source['best_L'],source_exact_ok=source['exact_ok'],role='NUMERISCH, Führung; die rationale Karte ist unabhängig davon definiert')

def search_weights(jets,radii,target=None):
    if AGGREGATE:return aggregate_search(jets,radii,target)
    m=len(jets);n=len(radii);C=np.array([float(j.c+j.error(radii)) for j in jets]);A=np.zeros((m,n))
    for row,j in enumerate(jets):
        for i,v in j.a.items():A[row,i]=float(v)
    h=highspy.Highs();h.setOptionValue('threads',1);h.setOptionValue('output_flag',False);h.setOptionValue('solver','simplex')
    h.addCols(m+n,np.r_[C,list(map(float,radii))],np.zeros(m+n),np.full(m+n,highspy.kHighsInf),0,np.zeros(m+n+1,dtype=np.int32),np.zeros(0,dtype=np.int32),np.zeros(0))
    if target is None:
        # Kontaktelimination und feste Koordinaten erzeugen identisch null
        # gewordene Zeilen. Sie liefern keine Suchrichtung. Die ausgegebenen
        # Multiplikatoren behalten trotzdem die vollständige Zeilenreihenfolge.
        active=np.array([k for k,j in enumerate(jets) if any(v and all(radii[i] for i,power in key) for key,v in j.p.items())],dtype=np.int32)
        if not len(active):return [F(0)]*m,dict(status='IDENTICALLY_ZERO_CONTEXT',float_objective=0,exact_upper='0')
        h.addRow(1,1,len(active),active,np.ones(len(active)))
    for i in range(n):
        ids=np.flatnonzero(A[:,i]);ids2=np.r_[ids,m+i].astype(np.int32)
        v=np.r_[A[ids,i],1.]
        extra=target if isinstance(target,dict) else ({target[0]:target[1]} if target is not None else {})
        e=float(extra.get(i,0))
        h.addRow(-e,highspy.kHighsInf,len(ids2),ids2,v)
        h.addRow(e,highspy.kHighsInf,len(ids2),ids2,np.r_[-A[ids,i],1.])
    h.run();status=h.getModelStatus()
    if status!=highspy.HighsModelStatus.kOptimal:return None,dict(status=str(status))
    values=h.getSolution().col_value[:m];den=2**40;weights=[F(max(0,round(x*den)),den) for x in values]
    bound=combination(jets,weights,radii,target)
    return weights,dict(status=str(status),float_objective=h.getObjectiveValue(),exact_upper=str(bound))

def cert_try(jets,rad,bootstrap):
    rr=list(rad);steps=[]
    for sweep in range(bootstrap+1):
        weights,meta=search_weights(jets,rr)
        if weights is not None and F(meta['exact_upper'])<0:
            return dict(kind='closed',steps=steps,weights=list(map(str,weights)),upper=meta['exact_upper'],search=meta)
        if sweep==bootstrap:break
        changed=False
        for i in range(len(rr)):
            if not rr[i]:continue
            duals=[];bounds=[]
            for sign in [-1,1]:
                w,mt=search_weights(jets,rr,(i,sign))
                if w is None:break
                duals.append(list(map(str,w)));bounds.append(F(mt['exact_upper']))
            if len(bounds)!=2:continue
            b=max(bounds)
            if b<0:return dict(kind='bootstrap_empty',steps=steps,target=i,weights=duals,upper=list(map(str,bounds)))
            den=2**40;rounded=F(-((-b.numerator*den)//b.denominator),den)
            if rounded<rr[i]:
                steps.append(dict(target=i,weights=duals,upper=list(map(str,bounds)),new_radius=str(rounded)))
                rr[i]=rounded;changed=True
        if not changed:break
    return None

def primal_point(jets,radii):
    n=len(radii);h=highspy.Highs();h.setOptionValue('threads',1);h.setOptionValue('output_flag',False);h.setOptionValue('solver','simplex')
    rr=np.array(list(map(float,radii)));h.addCols(n,np.zeros(n),-rr,rr,0,np.zeros(n+1,dtype=np.int32),np.zeros(0,dtype=np.int32),np.zeros(0))
    for row in jets:
        ids=np.array(list(row.a),dtype=np.int32);vals=np.array([float(row.a[i]) for i in ids]);h.addRow(-float(row.c+row.error(radii)),highspy.kHighsInf,len(ids),ids,vals)
    h.run()
    return np.array(h.getSolution().col_value) if h.getModelStatus()==highspy.HighsModelStatus.kOptimal else np.zeros(n)

def union_cuts(pairs,center,rad,context=None):
    records=[];rows=[]
    for i,j,opts,jets in pairs:
        if len(opts)<2:continue
        denom=(1+center[3*i+2]**2)*(1+center[3*j+2]**2)
        targets=[];nearest=[]
        for o in opts:
            nearest.append(min(jets[o],key=lambda r:r.c))
            for row in jets[o]:targets.append({k:-v/denom for k,v in row.a.items()})
        mean={}
        for row in nearest:
            for k,v in row.a.items():mean[k]=mean.get(k,F(0))-v/(denom*len(nearest))
        targets += [mean,{k:v for k,v in mean.items() if k%3!=2}]
        if context is not None:
            targets=[{3*j+k:F(sign),3*i+k:F(-sign)} for k in range(2) for sign in [-1,1]]+[mean,{k:v for k,v in mean.items() if k%3!=2}]
        seen=set()
        for target in targets:
            key=tuple(sorted(target.items()))
            if key in seen:continue
            seen.add(key);proofs=[]
            for o in opts:
                w,mt=search_weights((context or [])+jets[o],rad,target)
                if w is None:break
                proofs.append(dict(option=o,weights=list(map(str,w)),upper=mt['exact_upper']))
            if len(proofs)!=len(opts):continue
            bound=max(F(p['upper']) for p in proofs)
            records.append(dict(pair=[i,j],target=[[k,str(v)] for k,v in sorted(target.items())],options=proofs,upper=str(bound),context=context is not None))
            rows.append(affine_jet(bound,target,center,rad))
    return records,rows

def main():
    ap=argparse.ArgumentParser();ap.add_argument('index',type=int);ap.add_argument('--pos',default='1/20');ap.add_argument('--tilt',default='1/200');ap.add_argument('--bootstrap',type=int,default=1);ap.add_argument('--max_nodes',type=int,default=1000);ap.add_argument('--labels');ap.add_argument('--union-cuts',action='store_true');ap.add_argument('--context-cuts',action='store_true');ap.add_argument('--input');ap.add_argument('--tag');ap.add_argument('--all-pairs',action='store_true');ap.add_argument('--wall-tilt-caps',action='store_true');ap.add_argument('--contact-substitute',action='store_true');ap.add_argument('--near-pairs',action='store_true',help='Geometrisch weit getrennte Boxpaare aus der Relaxation auslassen');a=ap.parse_args()
    start=time.process_time()
    if a.input:
        inp=json.loads(Path(a.input).read_text());labels=inp['labels'];n=len(labels);center=list(map(F,inp['center']));rad=list(map(F,inp['radii']));origin=inp.get('source',{})
        assert len(center)==len(rad)==3*n and min(rad)>=0
        orders=inp.get('orders',[]);contacts=inp.get('wall_contacts',[])
        assert inp.get('type')==('geometric_contact_poly_input_v1' if contacts else 'geometric_local_poly_input_v1')
    else:
        ref,origin=source_ref(a.index)
        labels=list(range(17)) if a.labels is None else list(map(int,a.labels.split(',')))
        ref=[ref[i] for i in labels];n=len(ref);center=[v for row in ref for v in row];rad=[v for i in range(n) for v in [F(a.pos),F(a.pos),F(a.tilt)]];orders=[];contacts=[]
    assert not a.contact_substitute or contacts
    contactjets=wall_contact_jets(contacts,n,center,rad,T)
    for group in orders:
        signatures=[next(({k:v for k,v in rec.items() if k!='square'} for rec in contacts if rec['square']==i),None) for i in group['indices']]
        assert all(sig==signatures[0] for sig in signatures),'ordered copies must have identical contact hypotheses'
    transform=lambda p:substitute(p,contacts) if a.contact_substitute else p
    walljets=[Jet(transform(p),center,rad) for i in range(n) for p in walls(i,T)];pairs=[];allpairs=[]
    # Nur geometrisch relevante Paare auswählen; das Weglassen anderer ist eine Relaxation.
    for i,j in itertools.combinations(range(n),2):
        # Suchheuristik: eindeutig getrennte Paare weglassen ist stets eine
        # Relaxation. Die Zertifikatsprüfer akzeptieren beliebige Paarteilmengen.
        if os.environ.get('CHART_SKIP_UNIVERSAL_PAIRS')=='1':
            heights=[min(F(71,100),F(1,2)+max(abs(center[3*k+2]-rad[3*k+2]),abs(center[3*k+2]+rad[3*k+2]))) for k in [i,j]]
            if any(max(center[3*j+k]-rad[3*j+k]-center[3*i+k]-rad[3*i+k],center[3*i+k]-rad[3*i+k]-center[3*j+k]-rad[3*j+k])>=sum(heights) for k in [0,1]):continue
        if a.near_pairs:
            dx=max(F(0),center[3*j]-rad[3*j]-center[3*i]-rad[3*i],center[3*i]-rad[3*i]-center[3*j]-rad[3*j])
            dy=max(F(0),center[3*j+1]-rad[3*j+1]-center[3*i+1]-rad[3*i+1],center[3*i+1]-rad[3*i+1]-center[3*j+1]-rad[3*j+1])
            if dx*dx+dy*dy>2:continue
        optionjets=[[Jet(transform(p),center,rad) for p in pair_rows(i,j,o)] for o in range(8)]
        at_ref=max(min(float(k.c) for k in op) for op in optionjets)
        if at_ref>.15 and not a.all_pairs:continue
        allowed=[];excluded=[]
        for o,jets in enumerate(optionjets):
            rejected=next((k for k,r in enumerate(jets) if r.upper(rad)<0),None)
            if rejected is None:allowed.append(o)
            else:excluded.append(dict(option=o,vertex=rejected,upper=str(jets[rejected].upper(rad))))
        record=dict(pair=[i,j],allowed=list(allowed),excluded=excluded);allpairs.append(record)
        pairs.append((i,j,allowed,optionjets))
    cap_records=wall_caps.derive(center,rad,n,T) if a.wall_tilt_caps else []
    context=wall_caps.jets(cap_records,center,rad)+walljets+[Jet(transform(j.original),center,rad) for j in order_jets(orders,n,center,rad)]+([] if a.contact_substitute else contactjets);context_rejections=[]
    def forced_context():
        records=[dict(pair=[i,j],option=opts[0]) for i,j,opts,jj in pairs if len(opts)==1]
        rows=[r for i,j,opts,jj in pairs if len(opts)==1 for r in jj[opts[0]]]
        return records,rows
    if a.context_cuts:
        extend=os.environ.get('CHART_FORCED_CONTEXT','0')=='1'
        while True:
            changed=False
            for i,j,opts,jj in pairs:
                for o in list(opts):
                    refs,extra=forced_context() if extend else ([],[])
                    w,mt=search_weights(context+extra+jj[o],rad)
                    if w is not None and F(mt['exact_upper'])<0:
                        opts.remove(o);record=dict(pair=[i,j],option=o,weights=list(map(str,w)),upper=mt['exact_upper'])
                        if extend:record['context_forced_pairs']=refs
                        context_rejections.append(record);changed=True
                if any(not p[2] for p in pairs):break
            if not extend or not changed or any(not p[2] for p in pairs):break
        print('CONTEXT '+json.dumps(dict(rejected=len(context_rejections),cpu=time.process_time()-start)),flush=True)
    forced=[p for p in pairs if len(p[2])==1];choices=sorted([p for p in pairs if len(p[2])>1],key=lambda p:(len(p[2]),-len(p[3][p[2][0]])))
    refs,extra=forced_context() if a.context_cuts and os.environ.get('CHART_FORCED_CONTEXT','0')=='1' else ([],[])
    cut_records,cut_rows=union_cuts(pairs,center,rad,(context+extra) if a.context_cuts else None) if a.union_cuts else ([],[])
    if refs:
        for record in cut_records:record['context_forced_pairs']=refs
    initial=context+cut_rows+[r for i,j,opts,jj in forced for r in jj[opts[0]]]
    nodes={};counter=0;closed=0;opened=0
    def visit(path,jets,remaining):
        nonlocal counter,closed,opened
        counter+=1
        if counter>a.max_nodes or time.process_time()-start>float(os.environ.get('CHART_CPU_BUDGET','1e9')):nodes[path]=dict(kind='open_budget');opened+=1;return
        cert=cert_try(jets,rad,a.bootstrap if not remaining else 0)
        if cert:
            nodes[path]=cert;closed+=1
            print(json.dumps(dict(path=path,status=cert['kind'],nodes=counter,closed=closed,open=opened,cpu=time.process_time()-start)),flush=True);return
        if not remaining:
            nodes[path]=dict(kind='open');opened+=1
            if counter%50==0:print(json.dumps(dict(path=path,status='open',nodes=counter,closed=closed,open=opened,cpu=time.process_time()-start)),flush=True)
            return
        point=primal_point(jets,rad)
        def score(pair):
            i,j,opts,jj=pair
            return max(min(float(row.c+row.error(rad))+sum(float(v)*point[k] for k,v in row.a.items()) for row in jj[o]) for o in opts)
        pick=min(range(len(remaining)),key=lambda k:score(remaining[k]));i,j,opts,jj=remaining[pick];rest=remaining[:pick]+remaining[pick+1:]
        nodes[path]=dict(kind='option_split',pair=[i,j],options=opts,children=[path+'.'+str(o) for o in opts])
        for o in opts:visit(path+'.'+str(o),jets+jj[o],rest)
    if any(not p[2] for p in pairs):nodes['r']=dict(kind='empty_pair',pair=next([i,j] for i,j,opt,jj in pairs if not opt));closed=1
    else:visit('r',initial,choices)
    out=dict(type=('geometric_contact_poly_farkas_v1' if contacts else 'geometric_local_poly_farkas_v1'),evidence='NUMERISCH; rationale Multiplikatoren intern geprüft, unabhängiger Replay noch erforderlich',index=a.index,T=str(T),labels=labels,source=origin,center=list(map(str,center)),radii=list(map(str,rad)),orders=orders,selected_pairs=allpairs,context_rejections=context_rejections,union_cuts=cut_records,forced_pairs=[dict(pair=[i,j],option=opts[0]) for i,j,opts,jj in forced],nodes=nodes,n=n,closed_leaves=closed,open_leaves=opened,chart_closed=not opened,full_test_node_closed=False,cpu=time.process_time()-start)
    if contacts:out['wall_contacts']=contacts
    if a.contact_substitute:out['contact_substitution']=True
    if cap_records:out['adjacent_wall_caps']=cap_records
    if AGGREGATE:out['bound_method']='aggregate_monomials_v1'
    if a.tag:assert all(k.isalnum() or k in '_-' for k in a.tag)
    key=a.tag or f'poly_chart_{a.index}_p{a.pos.replace("/","_")}_t{a.tilt.replace("/","_")}_n{n}'+('_union' if a.union_cuts else '');path=S/'data'/(key+'.json');path.write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps({k:v for k,v in out.items() if k not in ['nodes','center','radii','source','selected_pairs','forced_pairs','union_cuts','context_rejections']}),flush=True)
if __name__=='__main__':main()
