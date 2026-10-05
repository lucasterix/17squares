"""NUMERISCHE Multiplikatorsuche mit gültigen lokalen Boxprodukten."""
from fractions import Fraction as F
import itertools,json,os
from poly_core import box_product_jet,aggregate_combination
from poly_aggregate_search import search as aggregate_search

product_jet=box_product_jet

def search(jets,center,radii,rounds=2,angle_only=True,max_order=1):
    if os.environ.get('POLY_PRODUCTS_POSITION')=='1':angle_only=False
    use_young=os.environ.get('POLY_PRODUCT_YOUNG')=='1'
    base,mt=aggregate_search(jets,radii)
    if base is None or F(mt['exact_upper'])<0:return base,[],mt
    m=len(jets);weights=base;recipes=[];seen=set();alljets=list(jets);stats=[]
    for _ in range(rounds):
        ids=sorted(range(m),key=lambda i:float(weights[i]),reverse=True)
        for i in ids[:32]:
            if weights[i]<F(1,10**7):continue
            for axis in jets[i].original_indices:
                if not radii[axis] or (angle_only and axis%3!=2):continue
                for sign in [-1,1]:
                    key=(i,axis,sign)
                    if key in seen:continue
                    seen.add(key);recipes.append(list(key));alljets.append(product_jet(key,jets,center,radii))
        # Produkte sind nur auf zulässigen Stellungen positiv. Eine reine
        # Produktkombination kann bereits ausschließen; deshalb alle Gewichte
        # normieren, sonst kann die Such-LP zu Recht unbeschränkt werden.
        weights,meta=aggregate_search(alljets,radii)
        if weights is None:return None,recipes,dict(status='no_product_solution',rounds=stats)
        stats.append(dict(products=len(recipes),upper=meta['exact_upper']))
        if F(meta['exact_upper'])<0:break
    if F(meta['exact_upper'])>=0 and max_order==2:
        ids=sorted(range(m),key=lambda i:float(base[i]),reverse=True)[:16]
        structured=set()
        for i in ids:
            if base[i]<F(1,10**7):continue
            axes=[axis for axis in jets[i].original_indices if radii[axis] and axis%3==2]
            factors=[[[axis,sign]] for axis in axes for sign in [-1,1]]
            factors += [[[i0,s0],[i1,s1]] for i0,i1 in itertools.combinations_with_replacement(axes,2) for s0,s1 in itertools.product([-1,1],repeat=2)]
            for ff in factors:
                ff=sorted(ff);recipe=dict(row=i,factors=ff,normalized=True);key=json.dumps(recipe,sort_keys=True)
                if key in structured:continue
                structured.add(key);recipes.append(recipe);alljets.append(product_jet(recipe,jets,center,radii))
        weights,meta=aggregate_search(alljets,radii)
        if weights is None:return None,recipes,dict(status='no_product_solution_order2',rounds=stats)
        stats.append(dict(order=2,products=len(recipes),upper=meta['exact_upper']))
    b=aggregate_combination(alljets,weights,radii)
    method='aggregate_monomials_v1'
    if use_young and b>=0:
        from concave_quadratic_bound import upper as young_upper
        y=young_upper(alljets,weights,radii,True)
        if y<b:b=y;method='young_quadratic_v1'
        if b>=0:
            from young_quadratic_search import search as young_search
            yw,ym=young_search(alljets,radii,max_iterations=8)
            if yw is not None:
                y=young_upper(alljets,yw,radii,True)
                if y<b:b=y;weights=yw;method='young_quadratic_v1'
    return weights,recipes,dict(status='candidate_rationally_checked',bound_method=method,exact_upper=str(b),base_exact_upper=mt['exact_upper'],rounds=stats)
