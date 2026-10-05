"""Kleine gültige C5-Untervereinigung und vier unabhängige Verwerfkontrollen."""
from pathlib import Path
import copy,json,os,subprocess,hashlib,time
from pose_graph_exact import verify

def main():
    start=time.process_time();p=Path('data/pose_capacity2_cells_0_capacity.json');d=json.loads(p.read_text());od=json.loads(Path('data/pose_capacity2_cells_0_odd_cycle.json').read_text());assert hashlib.sha256(p.read_bytes()).hexdigest()==od['capacity_certificate_sha256'];ids=od['complement_odd_cycle'];index={v:i for i,v in enumerate(ids)}
    pairs=[dict(r,pair=sorted([index[i],index[j]])) for r in d['pairs'] for i,j in [r['pair']] if i in index and j in index]
    # Die Geometriezeugen sind bei Umkehr der Paarreihenfolge neu zu berechnen.
    from fractions import Fraction as F
    from pose_union_exact import witness
    cells=[d['cells'][i] for i in ids]
    for r in pairs:
        i,j=r['pair'];H,U=witness([[F(x) for x in a] for a in cells[i]],[[F(x) for x in a] for a in cells[j]],d['center_matrix']);r['support_lower']=str(H);r['projection_upper']=list(map(str,U))
    control=dict(type=d['type'],capacity=2,center_matrix=d['center_matrix'],cells=cells,pairs=pairs,whole_test_node_closed=False);verify(control)
    base=Path('data/pose_capacity2_c5_control.json');base.write_text(json.dumps(control,indent=2))
    cmds=[([os.environ['PY'],'tools/pose_graph_exact.py'],['--verify']),(['node','tools/verify_pose_graph.js'],[])]
    result=[]
    for label in ['valid','missing_self','false_support','independent_triple','false_capacity']:
        z=copy.deepcopy(control)
        if label=='missing_self':z['pairs']=[r for r in z['pairs'] if r['pair']!=[0,0]]
        elif label=='false_support':z['pairs'][0]['support_lower']='999999'
        elif label=='independent_triple':z['pairs']=[r for r in z['pairs'] if r['pair'][0]==r['pair'][1] or not set(r['pair']).issubset({0,1,2})]
        elif label=='false_capacity':z['capacity']=1
        target=base if label=='valid' else Path('data/pose_capacity2_control_'+label+'.json');target.write_text(json.dumps(z,indent=2));out={'case':label}
        for name,(cmd,tail) in zip(['python','js'],cmds):
            r=subprocess.run(cmd+[str(target)]+tail,capture_output=True,text=True);out[name]={'exit_code':r.returncode,'passed_expected':(r.returncode==0)==(label=='valid')}
            Path('logs/pose_capacity2_control_'+label+'_'+name+'.log').write_text(r.stdout+r.stderr)
        assert all(out[name]['passed_expected'] for name in ['python','js']);result.append(out)
    # Unabhängige JS-Kontrolle des ungeraden Komplementzyklus der großen Vereinigung.
    js="const fs=require('fs'),c=require('crypto'),d=JSON.parse(fs.readFileSync(process.argv[1])),q=JSON.parse(fs.readFileSync(process.argv[2])),raw=fs.readFileSync(process.argv[1]),s=new Set(d.pairs.map(r=>r.pair.join(','))),v=q.complement_odd_cycle;if(c.createHash('sha256').update(raw).digest('hex')!==q.capacity_certificate_sha256||v.length<3||v.length%2!==1||new Set(v).size!==v.length)throw Error('cycle semantics');for(let i=0;i<v.length;i++){let a=v[i],b=v[(i+1)%v.length];if(!Number.isInteger(a)||a<0||a>=d.cells.length||s.has([Math.min(a,b),Math.max(a,b)].join(',')))throw Error('not complement edge')}console.log('PASS_EXACT_COMPLEMENT_ODD_CYCLE');"
    r=subprocess.run(['node','-e',js,str(p),'data/pose_capacity2_cells_0_odd_cycle.json'],capture_output=True,text=True);assert r.returncode==0;Path('logs/pose_capacity2_odd_cycle_js.log').write_text(r.stdout+r.stderr)
    report=dict(status='PASS_POSE_CAPACITY2_CONTROLS',cases=result,odd_cycle=ids,odd_cycle_js='PASS_EXACT_COMPLEMENT_ODD_CYCLE',main_certificate_sha256=od['capacity_certificate_sha256'],cpu=time.process_time()-start)
    Path('data/pose_capacity2_controls.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
if __name__=='__main__':main()
