"""Exakter lokaler Kartenreplay und endliche Bindung des Klauseljournals.
Die Gültigkeit der Basis-Domänen/des Basis-Graphen wird separat benötigt.
"""
import argparse,json,time,subprocess,resource
from pathlib import Path
from fractions import Fraction as F
from conditional_core_capacity import sha
from verify_poly_chart import verify

def main():
    p=argparse.ArgumentParser();p.add_argument('loop');a=p.parse_args();start=time.process_time();u0=resource.getrusage(resource.RUSAGE_CHILDREN);r=json.load(open(a.loop));base=json.load(open(r['base_report']));assert r['type']=='geometry_card_sat_loop_pilot_v1' and r['whole_test_node_closed'] is False;assert sha(r['journal'])==r['journal_sha256'] and sha(r['working_cnf'])==r['working_cnf_sha256'] and sha(r['base_cnf'])==r['base_cnf_sha256'];dom=json.load(open(base['source_domains']));assert sha(base['source_domains'])==base['source_domains_sha256'];K=len(dom['pose_classes']);cuts=[json.loads(line) for line in open(r['journal'])];assert len(cuts)==r['cuts'];audits=[]
    for rec in cuts:
        path=Path(rec['card']);assert sha(path)==rec['card_sha256'];d=json.load(open(path));src=d['source'];assert src['pose_domains_sha256']==base['source_domains_sha256']
        if 'solver_log' in src:
            assert sha(src['solver_log'])==src['solver_log_sha256'];selected=set()
            for line in open(src['solver_log']):
                if line.startswith('v '):selected.update(int(v)-1 for v in line[2:].split() if 0<int(v)<=K)
            selected=sorted(selected);assert len(selected)==17
        else:
            origin=json.load(open(src['assignment']));selected=origin['selected'];assert len(selected)==17
        ids=[selected[i] for i in d['labels']];assert sorted(ids)==rec['poses'] and len(ids)==len(set(ids))==d['n']
        for slot,i in enumerate(ids):
            actual=[[F(d['center'][3*slot+k])-F(d['radii'][3*slot+k]),F(d['center'][3*slot+k])+F(d['radii'][3*slot+k])] for k in range(3)]
            assert actual==[[F(v) for v in axis] for axis in dom['pose_outer_bounds'][i]],'card is not the full assigned outer box'
            for piece in dom['pose_pieces'][i]:assert all(lo<=F(piece[k][0])<=F(piece[k][1])<=hi for k,(lo,hi) in enumerate(actual))
        py=verify(path);assert py['status']=='PASS_EXACT_CLOSED_LOCAL_CHART' and py['certificate_sha256']==rec['card_sha256'];cp=subprocess.run(['/opt/homebrew/bin/node','tools/verify_poly_chart.js',str(path)],capture_output=True,text=True);assert cp.returncode==0,cp.stderr;js=json.loads(cp.stdout);assert js['status']==py['status'] and js['certificate_sha256']==rec['card_sha256'];assert js['closed_leaves']==py['closed_leaves']
        expected=' '.join('-'+str(i+1) for i in sorted(ids))+' 0';assert expected==rec['clause'];audits.append(dict(card=str(path),sha256=rec['card_sha256'],n=d['n'],leaves=py['closed_leaves'],python=py,js=js));print('CARD '+json.dumps(dict(card=str(path),n=d['n'],leaves=py['closed_leaves'],status='PASS_EXACT_LOCAL_CARD_AND_POSE_BINDING')),flush=True)
    with open(r['base_cnf'],'rb') as source,open(r['working_cnf'],'rb') as target:
        source.readline();header=target.readline().decode().split();assert header==['p','cnf',str(r['variables']),str(r['clauses'])]
        while chunk:=source.read(8*1024*1024):assert chunk==target.read(len(chunk))
        for rec in cuts:assert target.readline().decode().strip()==rec['clause']
        assert target.read()==b''
    assert r['clauses']==base['clauses']+len(cuts);u=resource.getrusage(resource.RUSAGE_CHILDREN);out=dict(status='PASS_EXACT_LOCAL_CARDS_AND_FINITE_CNF_EXTENSION',loop=a.loop,loop_sha256=sha(a.loop),cards=len(audits),audits=audits,base_geometry_replayed=False,base_pose_cover_replayed=False,lrat_replayed=False,whole_test_node_closed=False,own_cpu=time.process_time()-start,js_child_cpu=u.ru_utime+u.ru_stime-u0.ru_utime-u0.ru_stime);Path(a.loop).with_name(Path(a.loop).stem+'_exact_journal_verify.json').write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps({k:v for k,v in out.items() if k!='audits'}),flush=True)

if __name__=='__main__':main()
