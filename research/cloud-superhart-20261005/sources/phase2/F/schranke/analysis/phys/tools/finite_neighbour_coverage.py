"""Endliche Selektorüberdeckung; ausdrücklich keine globale Poseüberdeckung."""
import argparse, hashlib, json
from pathlib import Path
from collections import Counter

FREE=[1,6,7,8,9,15,16]
FIXED=[i for i in range(17) if i not in FREE]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def cover(assignments,patterns,classes):
    counts=[c['n'] for c in classes];hits=[];seen=set()
    for assignment in assignments:
        assert len(assignment)==17
        assert all(len(p)==4 and all(type(x) is int for x in p) for p in assignment)
        assert [sum(p[0]==i for p in assignment) for i in range(len(counts))]==counts
        keys=[tuple(p) for p in assignment];assert len(set(keys))==17
        canonical=tuple(sorted(keys));assert canonical not in seen;seen.add(canonical)
        candidates=[]
        for i,pat in enumerate(patterns):
            selectors=set(map(tuple,pat['selectors']))
            if sum(k in selectors for k in keys)>pat['upper']:candidates.append(i)
        assert candidates,'listed assignment not covered'
        hits.append(candidates)
    return hits

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--exact',action='store_true');a=ap.parse_args()
    guidepath='data/charge_grid_0_allneighbours_guide.json'
    catalogpath='data/charge_grid_0_resource_neighbours.json'
    domainpath='data/charge_grid_0_fixed_hug_domains.json'
    guide=json.load(open(guidepath));catalog=json.load(open(catalogpath));dom=json.load(open(domainpath))
    baseline=guide['selected_assignment'];assignments=[baseline];metadata=[{'baseline':True}]
    for row in catalog['neighbours']:
        assert row['is_actual_packing'] is False
        derived=[dom['pose_classes'][i] for i in row['selected_variable_indices']]
        assert derived==row['selected_assignment']
        changed=row['changed_label'];assert 0<=changed<17
        assert all(derived[i]==baseline[i] for i in range(17) if i!=changed)
        assert derived[changed]!=baseline[changed]
        assignments.append(derived);metadata.append({'changed_label':changed})
    assert len(assignments)==catalog['count']+1
    sourcegrid=json.load(open('data/charge_grid_0_exact_full.json'))
    parentclasses=json.load(open('data/charge_grid_0_skeleton10_exact.json'))['classes']
    assert [c['n'] for c in parentclasses]==sourcegrid['profile']==dom['class_counts']
    assert [(c['name'],c['box']) for c in parentclasses]==[(c['name'],c['box']) for c in sourcegrid['classes']]
    patterns=[]
    for changed in [None]+FIXED:
        selectors=[]
        for label in FIXED:
            selectors.extend(guide['slot_choices'][label] if changed==label else [baseline[label]])
        record=dict(changed_label=changed,selectors=selectors,upper=9)
        if a.exact:
            cp=Path('data/charge_grid_0_skeleton10_exact.json' if changed is None
                    else f'data/charge_grid_0_grow{changed}_exact.json')
            cert=json.loads(cp.read_text())
            expected='charge_pose_pattern_exclusion_v1' if changed is None else 'charge_pose_band_pattern_exclusion_v1'
            status='PASS_EXACT_POSE_CHARGE_PATTERN_EXCLUSION' if changed is None else 'PASS_EXACT_POSE_CHARGE_BAND_PATTERN_EXCLUSION'
            assert cert['type']==expected and cert['cut_upper']==9 and cert['fixed_slot_count']==10
            assert cert['classes']==parentclasses and cert['T']==sourcegrid['T']
            assert cert['grid']==sourcegrid['grid'] and cert['angle_bounds']==sourcegrid['angle_bounds']
            actual=[p for slot in cert['slots'] for p in slot['pose_options']]
            assert set(map(tuple,actual))==set(map(tuple,selectors)) and len(actual)==len(selectors)
            reports={}
            for kind in ['python','js']:
                rp=cp.with_name(cp.stem+'_'+kind+'_verify.json');r=json.loads(rp.read_text())
                assert r['status']==status and r['sha256']==sha(cp)
                assert int(r['sum_slot_minima'])>int(r['budget_units'])
                assert r['weight_certificate_sha256']==cert['weight_certificate_sha256']==sha(cert['weight_certificate'])
                reports[kind]={'path':str(rp),'sha256':sha(rp)}
            record.update(certificate=str(cp),certificate_sha256=sha(cp),reports=reports)
        patterns.append(record)
    hits=cover(assignments,patterns,parentclasses)
    package=dict(type='listed_pose_selector_pool_v1',scope='ONLY_THE_EXPLICIT_FINITE_CATALOGUE',
       evidence='VERIFIZIERT-EXAKT, Komponenten separat vorgeprüft' if a.exact else 'NUMERISCH, geometrische Komponenten nicht alle exakt nachgeprüft',
       classes=parentclasses,grid=sourcegrid['grid'],T=sourcegrid['T'],angle_bounds=sourcegrid['angle_bounds'],
       source_catalogue=catalogpath,source_catalogue_sha256=sha(catalogpath),
       source_guide=guidepath,source_guide_sha256=sha(guidepath),
       source_domains=domainpath,source_domains_sha256=sha(domainpath),
       assignments=assignments,assignment_metadata=metadata,patterns=patterns,hits=hits,
       whole_test_node_closed=False,complete_global_pose_enumeration=False)
    tag='charge_grid_0_listed_pool_exact' if a.exact else 'charge_grid_0_listed_pool_numerical'
    dest=Path('data',tag+'.json');dest.write_text(json.dumps(package,indent=2))
    out=dict(status='PASS_EXACT_LISTED_SELECTOR_COVERAGE_COMPONENTS_PRECHECKED' if a.exact else 'PASS_NUMERICAL_LISTED_SELECTOR_COVERAGE',
             sha256=sha(dest),assignments=len(assignments),patterns=len(patterns),
             assigned_cover_counts=dict(Counter(h[0] for h in hits)),whole_test_node_closed=False)
    dest.with_name(dest.stem+'_python_verify.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))

if __name__=='__main__':main()
