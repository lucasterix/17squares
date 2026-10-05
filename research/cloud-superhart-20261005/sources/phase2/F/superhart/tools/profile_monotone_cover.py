"""Exakter Ausschluss eines Profils durch einen größeren frischen Deck."""
import argparse,hashlib,json,time
from fractions import Fraction as Q
from pathlib import Path
from verify_tied_projection_cover import T,H,verify as verify_outer

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def expand(classes):
    copies=[]
    for k,c in enumerate(classes):
        assert type(c['n']) is int and c['n']>0 and c.get('signs',[1])==[1]
        assert type(c['k0']) is int and type(c['k1']) is int and 0<=c['k0']<c['k1']<=2486
        b=list(map(Q,c['box']));assert len(b)==4 and 0<=b[0]<=b[1]<=T and 0<=b[2]<=b[3]<=T
        for r in range(c['n']):copies.append((k,r,b,[Q(c['k0'],6000),min(Q(c['k1'],6000),H)]))
    assert len(copies)==17;return copies
def contains(a,b):
    return all(b[2][2*k]<=a[2][2*k]<=a[2][2*k+1]<=b[2][2*k+1] for k in range(2)) and b[3][0]<=a[3][0]<=a[3][1]<=b[3][1]
def mapping(target,outer):
    a,b=expand(target),expand(outer);candidates=[[j for j,v in enumerate(b) if contains(x,v)] for x in a];match={}
    def augment(i,seen):
        for j in candidates[i]:
            if j in seen:continue
            seen.add(j)
            if j not in match or augment(match[j],seen):match[j]=i;return True
        return False
    for i in sorted(range(17),key=lambda i:len(candidates[i])):assert augment(i,set()),('Profil nicht enthalten',i)
    result=[None]*17
    for j,i in match.items():result[i]=j
    return result

def verify(path,outer_cache=None):
    start=time.process_time();d=json.loads(Path(path).read_text());assert d['type']=='profile_monotone_cover_v1' and Q(d['T'])==T
    assert sha(d['original_source_snapshot'])==d['original_source_sha256'];s=json.loads(Path(d['original_source_snapshot']).read_text());assert s['nodes'][d['original_node_id']]['classes']==d['classes']
    outer=d['outer_cover'];digest=sha(outer);assert digest==d['outer_cover_sha256'];c=json.loads(Path(outer).read_text());assert c['type']=='tied_d4_projection_cover_v1';src=json.loads(Path(c['domains']).read_text());big=src.get('original_classes',src['classes']);smallcopies,bigcopies=expand(d['classes']),expand(big);m=d['copy_map'];assert len(m)==17 and all(type(x) is int for x in m) and set(m)==set(range(17));assert all(contains(smallcopies[i],bigcopies[m[i]]) for i in range(17))
    key=(str(outer),digest);reused=outer_cache is not None and key in outer_cache
    r=outer_cache[key] if reused else verify_outer(outer);assert r['certificate_sha256']==digest and r['whole_node_closed']
    if outer_cache is not None:outer_cache[key]=r
    out=dict(status='PASS_EXACT_CLOSED_PROFILE_MONOTONE_COVER',certificate_sha256=sha(path),original_node_id=d['original_node_id'],whole_node_closed=True,whole_root_closed=False,copy_bijection_size=17,outer_cover=outer,outer_cover_sha256=digest,outer_report=r,outer_replay_reused_within_fresh_batch=reused,cpu=time.process_time()-start);Path(path).with_name(Path(path).stem+'_python_verify.json').write_text(json.dumps(out,indent=2)+'\n');return out

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--verify');ap.add_argument('--census-file',default='data/focus_open_nodes_census.json');ap.add_argument('--index',type=int);ap.add_argument('--outer-cover');ap.add_argument('--tag');ap.add_argument('--produce-only',action='store_true');a=ap.parse_args()
    if a.verify:print(json.dumps(verify(a.verify)));return
    rec=json.loads(Path(a.census_file).read_text())[a.index];snapshot='data/focus_sources/'+rec['source_sha256']+'.json';assert sha(snapshot)==rec['source_sha256'];cover=json.loads(Path(a.outer_cover).read_text());src=json.loads(Path(cover['domains']).read_text());big=src.get('original_classes',src['classes']);d=dict(type='profile_monotone_cover_v1',T=str(T),classes=rec['classes'],original_node_id=rec['id'],original_source_snapshot=snapshot,original_source_sha256=rec['source_sha256'],outer_cover=a.outer_cover,outer_cover_sha256=sha(a.outer_cover),copy_map=mapping(rec['classes'],big),whole_root_closed=False);p=Path('data',a.tag+'.json');p.write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(dict(certificate=str(p),sha256=sha(p),status='UNVERIFIED_PROFILE_CONTAINMENT_CANDIDATE' if a.produce_only else verify(p))))
if __name__=='__main__':main()
