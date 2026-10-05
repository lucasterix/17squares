"""NUMERISCHE adaptive Kartenverfeinerung mit exakten rationalen Zeugen."""
import argparse,hashlib,json,os,time
from pathlib import Path
from fractions import Fraction as F
import numpy as np
from contact_substitution import substitute
from poly_core import Jet,local_jets,combination,pair_rows
from poly_chart import search_weights,primal_point,AGGREGATE
from poly_aggregate_search import search as aggregate_search
from poly_product_search import search as product_search
from verify_poly_chart import verify
assert not AGGREGATE,'CHART_AGGREGATE=0: beide Suchmethoden werden ausdrücklich gewählt'

def down(x,den=2**36):return F(x.numerator*den//x.denominator,den)
def up(x,den=2**36):return -down(-x,den)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('source');ap.add_argument('--tag',required=True);ap.add_argument('--budget',type=float,default=600);ap.add_argument('--max-nodes',type=int,default=2000);ap.add_argument('--max-depth',type=int,default=22);ap.add_argument('--contract-targets',type=int,default=8);ap.add_argument('--options-first',action='store_true');ap.add_argument('--products',action='store_true');ap.add_argument('--products-root-only',action='store_true');ap.add_argument('--product-order',type=int,choices=[1,2],default=1);ap.add_argument('--angle-contracts',type=int,default=0);a=ap.parse_args();start=time.process_time();source=Path(a.source);d=json.loads(source.read_text());tasks=[]
    transform=lambda p:substitute(p,d.get('wall_contacts',[])) if d.get('contact_substitution',False) else p
    v=verify(source,on_open=lambda name,rows,used,c,r,pairs:tasks.append((name,list(rows),set(used),list(c),list(r),pairs)))
    jsv=json.loads(source.with_name(source.stem+'_js_verify.json').read_text());assert jsv['certificate_sha256']==v['certificate_sha256']
    nodes=d['nodes'];count=0;closed=0;opened=0;contracts=0;boxsplits=0;optsplits=0
    def timed():return count>=a.max_nodes or time.process_time()-start>a.budget
    def refine(name,rows,used,c,r,pairs,depth):
        nonlocal count,closed,opened,contracts,boxsplits,optsplits
        count+=1
        if timed() or depth>a.max_depth:
            if depth>a.max_depth and not Path('data/refine_diagnostic_leaf.json').exists():
                loc=local_jets(rows,c,r);fr=list(r)
                for i in range(2,len(r),3):fr[i]=F(0)
                fw,fm=search_weights(loc,fr)
                info=dict(name=name,depth=depth,center=list(map(str,c)),radii=list(map(str,r)),frozen_search=fm,used=[list(k) for k in used],remaining=[list(k) for k,(jj,opts) in pairs.items() if k not in used and len(opts)>1],rows=[[[[i,n] for i,n in key],str(v)] for row in rows for key,v in []])
                info['polynomials']=[[[[[i,n] for i,n in key],str(v)] for key,v in row.original.items()] for row in rows]
                Path('data/refine_diagnostic_leaf.json').write_text(json.dumps(info,indent=2)+'\n')
            nodes[name]=dict(kind='open_budget');opened+=1;return
        local=local_jets(rows,c,r)
        w,mt=search_weights(local,r)
        if w is not None and F(mt['exact_upper'])<0:
            nodes[name]=dict(kind='local_closed',bound_method='separate_taylor_v1',weights=list(map(str,w)),upper=mt['exact_upper']);closed+=1
            if closed%10==0:print('CLOSED '+json.dumps(dict(nodes=count,closed=closed,open=opened,contracts=contracts,cpu=time.process_time()-start)),flush=True)
            return
        if w is not None and os.environ.get('CHART_YOUNG')=='1':
            from concave_quadratic_bound import upper as young_upper
            yu=young_upper(local,w,r,True)
            if yu<0:
                nodes[name]=dict(kind='local_closed',bound_method='young_quadratic_v1',weights=list(map(str,w)),upper=str(yu));closed+=1
                if closed%10==0:print('YOUNG_CLOSED '+json.dumps(dict(nodes=count,closed=closed,open=opened,contracts=contracts,cpu=time.process_time()-start)),flush=True)
                return
        use_products=a.products and (not a.products_root_only or depth==0)
        if use_products or (w is not None and float(mt.get('float_objective',1))<.006):
            aw,am=aggregate_search(local,r)
            if aw is not None and F(am['exact_upper'])<0:
                nodes[name]=dict(kind='local_closed',bound_method='aggregate_monomials_v1',weights=list(map(str,aw)),upper=am['exact_upper']);closed+=1;return
        if use_products:
            pw,products,pm=product_search(local,c,r,max_order=a.product_order)
            if pw is not None and F(pm['exact_upper'])<0:
                if products:nodes[name]=dict(kind='local_product_closed',bound_method=pm.get('bound_method','aggregate_monomials_v1'),products=products,weights=list(map(str,pw)),upper=pm['exact_upper'])
                else:nodes[name]=dict(kind='local_closed',bound_method=pm.get('bound_method','aggregate_monomials_v1'),weights=list(map(str,pw)),upper=pm['exact_upper'])
                closed+=1;return
        # Einseitige Schranken verschieben die Kartenmitte. Rundung nach außen
        # begrenzt die Nenner, ohne eine zulässige Stellung zu entfernen.
        targets=sorted((i for i in range(len(r)) if i%3!=2 and r[i]),key=lambda i:min(float(c[i]),4.675530093604551-float(c[i])))[:a.contract_targets]
        if a.angle_contracts:
            grad={}
            if w is not None:
                for row,weight in zip(local,w):
                    for i,v in row.a.items():grad[i]=grad.get(i,F(0))+weight*v
            angles=sorted((i for i in range(2,len(r),3) if r[i]),key=lambda i:float(abs(grad.get(i,F(0)))*r[i]),reverse=True)[:a.angle_contracts]
            targets=angles+targets
        for axis in targets:
            weights=[];bs=[]
            for sign in [-1,1]:
                ww,mm=search_weights(local,r,(axis,sign))
                if ww is None:break
                weights.append(list(map(str,ww)));bs.append(F(mm['exact_upper']))
            if len(bs)!=2:continue
            lo=max(c[axis]-r[axis],c[axis]-bs[0]);hi=min(c[axis]+r[axis],c[axis]+bs[1])
            if lo>hi:nodes[name]=dict(kind='coordinate_empty',axis=axis,bound_method='separate_taylor_v1',weights=weights,upper=list(map(str,bs)));closed+=1;return
            nl=max(c[axis]-r[axis],down(lo));nh=min(c[axis]+r[axis],up(hi))
            if nh-nl<F(4,5)*2*r[axis]:
                child=name+'.k';nodes[name]=dict(kind='coordinate_contract',axis=axis,bound_method='separate_taylor_v1',weights=weights,upper=list(map(str,bs)),new_bounds=list(map(str,[nl,nh])),child=child);contracts+=1
                nc=list(c);nr=list(r);nc[axis]=(nl+nh)/2;nr[axis]=(nh-nl)/2;refine(child,rows,used,nc,nr,pairs,depth);return
        frozen=list(r)
        for i in range(2,len(r),3):frozen[i]=F(0)
        fw,fm=search_weights(local,frozen)
        remaining=[(key,jj,opts) for key,(jj,opts) in pairs.items() if key not in used and len(opts)>1]
        if remaining and (a.options_first or fw is None or F(fm['exact_upper'])>=0):
            point=primal_point(local,r if a.options_first else frozen)
            def score(item):
                key,jj,opts=item
                return max(min(float(row.c)+sum(float(v)*point[k] for k,v in row.a.items()) for row in local_jets(jj[o],c,r)) for o in opts)
            key,jj,opts=min(remaining,key=score);children=[name+'.o'+str(o) for o in opts];nodes[name]=dict(kind='option_split',pair=list(key),options=list(opts),children=children);optsplits+=1
            for o,child in zip(opts,children):refine(child,rows+jj[o],used|{key},c,r,pairs,depth+1)
            return
        if (fw is None or F(fm['exact_upper'])>=0) and not remaining:
            # Fehlende notwendige Paare am kontinuierlichen Primalpunkt suchen.
            # Nur die Suche ist Float; der Baum verzweigt über alle acht Optionen.
            point=primal_point(local,frozen);pose=np.array([float(x) for x in c])+point
            import geomlib as gl
            Q=np.c_[pose.reshape(-1,3)[:,:2],2*np.arctan(pose.reshape(-1,3)[:,2])];best=None
            for i in range(len(Q)):
                for j in range(i+1,len(Q)):
                    if (i,j) in pairs or (i,j) in used:continue
                    margin=float(gl.penetration(Q[i:i+1],Q[j:j+1],half=.5)[0])
                    if margin>1e-7 and (best is None or margin>best[0]):best=(margin,i,j)
            if best:
                _,i,j=best;children=[name+'.a'+str(o) for o in range(8)];nodes[name]=dict(kind='additional_pair_split',pair=[i,j],options=list(range(8)),children=children);optsplits+=1
                for o,child in enumerate(children):
                    extra=[Jet(transform(p),list(map(F,d['center'])),list(map(F,d['radii']))) for p in pair_rows(i,j,o)];refine(child,rows+extra,used|{(i,j)},c,r,pairs,depth+1)
                return
        # Bei bereits unmöglicher eingefrorener Neigung nur die Neigungen teilen.
        candidates=[i for i in range(len(r)) if r[i] and (i%3==2 if fw is not None and F(fm['exact_upper'])<0 else True)]
        if not candidates:nodes[name]=dict(kind='open');opened+=1;return
        scores={i:float(r[i])*(2 if i%3==2 else 1) for i in candidates}
        if fw is not None:
            grad={};curv={}
            for row,weight in zip(local,fw):
                if not weight:continue
                for i,v in row.a.items():grad[i]=grad.get(i,F(0))+weight*v
                for i,j,h in row.h:
                    z=float(weight*h*r[i]*r[j]);curv[i]=curv.get(i,0.)+z;curv[j]=curv.get(j,0.)+z
            scores={i:float(abs(grad.get(i,F(0)))*r[i])+curv.get(i,0.) for i in candidates}
        axis=max(candidates,key=lambda i:scores[i]);cut=c[axis];children=[name+'.b0',name+'.b1'];nodes[name]=dict(kind='pose_box_split',axis=axis,cut=str(cut),children=children);boxsplits+=1
        lo,hi=c[axis]-r[axis],c[axis]+r[axis]
        for (low,high),child in zip([(lo,cut),(cut,hi)],children):
            nc=list(c);nr=list(r);nc[axis]=(low+high)/2;nr[axis]=(high-low)/2;refine(child,rows,used,nc,nr,pairs,depth+1)
    tasks.sort(key=lambda z:-z[0].count('.'))
    for task in tasks:refine(*task,0)
    nc=sum(node['kind'] in ['closed','bootstrap_empty','empty_pair','local_closed','local_product_closed','coordinate_empty','class_pose_empty'] for node in nodes.values());no=sum(node['kind'] in ['open','open_budget'] for node in nodes.values())
    d.update(closed_leaves=nc,open_leaves=no,chart_closed=no==0,cpu=time.process_time()-start,refinement_source_sha256=v['certificate_sha256'],refinement_statistics=dict(new_nodes=count,new_closed=closed,new_open=opened,contracts=contracts,box_splits=boxsplits,option_splits=optsplits),full_test_node_closed=False)
    assert all(x.isalnum() or x in '_-' for x in a.tag);dest=Path('data')/(a.tag+'.json');dest.write_text(json.dumps(d,indent=2));print('RESULT '+json.dumps(dict(certificate=str(dest),closed=nc,open=no,cpu=d['cpu'],statistics=d['refinement_statistics'])),flush=True)
if __name__=='__main__':main()
