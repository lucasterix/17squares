#!/usr/bin/env python3
"""Reproduce specific audit findings without external dependencies or downloads.

Loads only selected function definitions from the reviewed scripts. It never
executes their top-level symbolic computations or writes into their directory.
This is an audit artifact, not a verifier for the optimal packing theorem.
"""
import ast
from fractions import Fraction as F
from functools import reduce
import hashlib
import itertools
import json
from math import gcd, lcm
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent


def trim(p):
    p = list(p)
    while p and p[0] == 0:
        p.pop(0)
    return p


def primitive(p):
    p = trim(p)
    if not p:
        return []
    den = lcm(*(x.denominator for x in p))
    ints = [int(x*den) for x in p]
    common = reduce(gcd, (abs(x) for x in ints))
    return [F(x//common) for x in ints]


def remainder(p, q):
    p, q = trim(p), trim(q)
    while p and len(p) >= len(q):
        factor = p[0]/q[0]
        p = trim([p[i]-factor*q[i] if i < len(q) else p[i]
                  for i in range(len(p))])
    return p


def ev(p, x):
    result = F(0)
    for c in p:
        result = result*x+c
    return result


def sturm(p):
    p = primitive(p)
    degree = len(p)-1
    chain = [p, primitive([c*(degree-i) for i,c in enumerate(p[:-1])])]
    while chain[-1]:
        rem = remainder(chain[-2], chain[-1])
        if not rem:
            break
        chain.append(primitive([-c for c in rem]))
    return chain


def poly_add(p,q):
    size=max(len(p),len(q))
    return trim([x+y for x,y in zip([F(0)]*(size-len(p))+p,
                                    [F(0)]*(size-len(q))+q)])


def poly_mul(p,q):
    result=[F(0)]*(len(p)+len(q)-1)
    for i,x in enumerate(p):
        for j,y in enumerate(q):
            result[i+j]+=x*y
    return trim(result)


def variations(chain, x):
    vals = [ev(p,x) for p in chain]
    signs = [(v > 0)-(v < 0) for v in vals if v]
    return sum(a != b for a,b in zip(signs,signs[1:]))


def load_functions(filename, names, env):
    tree = ast.parse((ROOT/filename).read_text())
    selected = [n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
    assert {n.name for n in selected} == set(names)
    exec(compile(ast.Module(body=selected,type_ignores=[]),str(ROOT/filename),'exec'),env)
    return {n.name:n.lineno for n in selected}


class PolyStub:
    def __init__(self, coefficients):
        self.coefficients = coefficients
        self.is_zero = all(c == 0 for c in coefficients)
    def as_expr(self):
        return self


def main():
    tree = ast.parse((ROOT/'root_exact2.py').read_text())
    pt = next(ast.literal_eval(n.value) for n in tree.body
              if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='Pt_coeffs'
                                                  for t in n.targets))
    pt = list(map(F,pt))
    chain = sturm(pt)
    a,b = F(3,8),F(1,2)
    lo,hi = F(23,50),F(12,25)
    assert variations(chain,a)-variations(chain,b) == 1
    assert variations(chain,lo)-variations(chain,hi) == 1
    assert ev(pt,lo)*ev(pt,hi) < 0
    # Salvage the algebraic side-length identity independently of the broken
    # sign routines. Irreducibility and packing admissibility are NOT tested.
    tree3=ast.parse((ROOT/'root_exact3.py').read_text())
    pl=next(ast.literal_eval(n.value) for n in tree3.body
            if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='PL_c'
                                                for t in n.targets))
    pl=list(map(F,pl))
    numerator=[F(1),F(6),F(5)]
    denominator=[F(-1),F(2),F(1)]
    composed=[pl[0]]
    denpower=[F(1)]
    for coefficient in pl[1:]:
        denpower=poly_mul(denpower,denominator)
        composed=poly_add(poly_mul(composed,numerator),[coefficient*x for x in denpower])
    assert not remainder(composed,pt)
    pl_chain=sturm(pl)
    llo,lhi=F(46755,10000),F(46756,10000)
    assert variations(pl_chain,llo)-variations(pl_chain,lhi)==1
    rootlo,roothi=a,b
    for _ in range(80):
        mid=(rootlo+roothi)/2
        if ev(pt,rootlo)*ev(pt,mid)<0:
            roothi=mid
        else:
            rootlo=mid
    def side_at(x):
        return (x*x+6*x+5)/(1+2*x-x*x)
    assert llo<side_at(rootlo)<side_at(roothi)<lhi
    # N(t)=(t-2/5)(t-49/100). Its signs at a and b are both positive,
    # but its sign throughout [23/50,12/25] is strictly negative.
    N = [F(1),-F(89,100),F(49,250)]
    assert ev(N,a)>0 and ev(N,b)>0
    assert F(2,5)<lo<hi<F(49,100)
    fake = PolyStub(N)
    results = []
    env = {'Fraction':F,'PtF':pt,'_iso':[a,b],
           'coeffs_desc':lambda p:p.coefficients}
    lines = load_functions('root_exact2.py',['ev','refine','sign_at_t0'],env)
    answer = env['sign_at_t0'](fake)
    assert answer == 1
    results.append({'file':'root_exact2.py','function':'sign_at_t0',
                    'line':lines['sign_at_t0'],'returned':answer,'correct':-1})
    env = {'Fraction':F,'iso':[a,b],'PtF':pt,'cf':lambda p:p.coefficients}
    lines = load_functions('root_exact3.py',['ev','refine','sign_at'],env)
    answer = env['sign_at'](fake)
    assert answer == 1
    results.append({'file':'root_exact3.py','function':'sign_at',
                    'line':lines['sign_at'],'returned':answer,'correct':-1})
    env = {'F':F,'_iso':[a,b],'PTA':list(reversed(pt))}
    lines = load_functions('root_stress_exact.py',['kzero','polyval','_refine','ksign'],env)
    answer = env['ksign'](list(reversed(N))+[F(0)]*15)
    assert answer == 1
    results.append({'file':'root_stress_exact.py','function':'ksign',
                    'line':lines['ksign'],'returned':answer,'correct':-1})

    # A geometric obstruction invisible to pointwise fractional depth.
    centers = [(F(9,10),F(1,2)),(F(17,10),F(1,2)),
               (F(21,10),F(13,10)),(F(13,10),F(21,10)),(F(1,2),F(13,10))]
    side = F(13,5)
    assert all(F(1,2)<=x<=side-F(1,2) and F(1,2)<=y<=side-F(1,2) for x,y in centers)
    distances = {(i,j):max(abs(centers[i][0]-centers[j][0]),
                          abs(centers[i][1]-centers[j][1]))
                 for i,j in itertools.combinations(range(5),2)}
    edges = {p for p,d in distances.items() if d<1}
    expected = {(0,1),(1,2),(2,3),(3,4),(0,4)}
    assert edges == expected
    assert max(distances[p] for p in edges) == F(4,5)
    assert min(d for p,d in distances.items() if p not in edges) == F(6,5)
    independent = []
    for mask in range(32):
        selected = {i for i in range(5) if mask>>i&1}
        if not any(i in selected and j in selected for i,j in edges):
            independent.append(len(selected))
    assert max(independent) == 2
    assert not any(all(tuple(sorted(p)) in edges for p in itertools.combinations(triple,2))
                   for triple in itertools.combinations(range(5),3))

    cert = list(map(int,(ROOT/'certificates/lower_bound_4.5625.txt').read_text().split()))
    K,Lint,W0,n = cert[:4]
    assert len(cert)==4+3*n
    atoms = [tuple(cert[i:i+3]) for i in range(4,len(cert),3)]
    weights = {(x,y):w for x,y,w in atoms}
    assert len(weights)==n
    assert all(0<=x<=Lint and 0<=y<=Lint and w>0 for x,y,w in atoms)
    assert all(weights.get((Lint-x,y))==w and weights.get((y,x))==w for x,y,w in atoms)
    total = sum(w for x,y,w in atoms)
    assert total<17*W0

    files = ['SOLUTION.tex','root_exact2.py','root_exact3.py','root_stress_exact.py',
             'root_stress_solve.py','myverify.c','Square17/Geometry.lean',
             'Square17/Bounds.lean','certificates/lower_bound_4.5625.txt']
    report = {
      'scope':'Targeted master audit; not a proof of the optimum.',
      'sign_checker_counterexample':{
        'polynomial':'(t-2/5)(t-49/100)',
        'endpoint_values':[str(ev(N,a)),str(ev(N,b))],
        'unique_target_root_interval':[str(lo),str(hi)],
        'root_counts':{'[3/8,1/2]':1,'[23/50,12/25]':1},
        'actual_function_results':results},
      'algebraic_side_identity':{
        'polynomial_identity_remainder':'0',
        'unique_PL_root_in':['46755/10000','46756/10000'],
        't_root_interval':[str(rootlo),str(roothi)],
        'L_root_interval':[str(side_at(rootlo)),str(side_at(roothi))],
        'monotonicity_reason':'L prime = 4(2t^2+3t-1)/(1+2t-t^2)^2 > 0 on [3/8,1/2].',
        'not_established':['irreducibility','packing admissibility','global optimality','identification with the named Bidwell construction']},
      'five_cycle':{
        'container':str(side),'centers':[[str(x),str(y)] for x,y in centers],
        'conflict_edges':[list(p) for p in sorted(edges)],
        'max_independent_set_size':2,'fractional_mass_with_half_weights':'5/2',
        'fractional_depth_bound_reason':'No three closed squares meet, because every triple contains a strictly separated pair.',
        'adjacent_Linf_distance':'4/5','nonadjacent_Linf_distance_min':'6/5'},
      'lower45625_exact_preconditions':{
        'side':str(F(Lint,2**K)),'atom_count':n,'W0':W0,'total_weight':total,
        'normalized_total':str(F(total,W0)),
        'continuum_coverage':'not checked by this Python script'},
      'artifact_hashes':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in files}
    }
    output = HERE/'evidence/audit_repro.json'
    output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='artifact_hashes'},indent=2))


if __name__=='__main__':
    main()
