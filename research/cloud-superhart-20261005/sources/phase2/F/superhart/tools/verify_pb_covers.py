"""Exakter Ganzzahl-Replay eines abgeschlossenen Journalpräfixes."""
import argparse,json,time,hashlib,collections
from pathlib import Path
from conditional_core_capacity import sha
from local_pb_cadical import export_rows

def main():
    p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('rows');p.add_argument('journal');p.add_argument('--tag',required=True);a=p.parse_args();start=time.process_time();source=json.load(open(a.source));K=source['pose_variables'];tables=[];budgets=[]
    for r in source['grouped_charge_rows']:
        table={i+1:g['weight'] for g in r['groups'] for i in g['indices']};assert len(table)==sum(len(g['indices']) for g in r['groups']);assert all(type(i) is int and 1<=i<=K and type(v) is int and v>0 for i,v in table.items());B=r['integer_limit'];assert type(B) is int and B>=0
        for i in r['forced_false']:assert i+1 not in table;table[i+1]=B+1
        tables.append(table);budgets.append(B)
    expected=Path('data',a.tag+'_expected_rows.txt');export_rows(a.source,expected);assert expected.read_bytes()==Path(a.rows).read_bytes()
    raw=Path(a.journal).read_bytes();end=raw.rfind(b'\n')+1;assert end>0;raw=raw[:end];snapshot=Path('data',a.tag+'_snapshot.txt');snapshot.write_bytes(raw);counts=collections.Counter();minimum=None;total=0
    for line in raw.splitlines():
        row,*ids=map(int,line.split());assert ids[-1]==0;ids=ids[:-1];assert 0<=row<len(tables) and ids and ids==sorted(set(ids)) and all(1<=i<=K for i in ids);value=sum(tables[row].get(i,0) for i in ids);margin=value-budgets[row];assert margin>0;minimum=margin if minimum is None else min(minimum,margin);counts[row]+=1;total+=1
    out=dict(type='integer_charge_cover_prefix_verification_v1',status='PASS_EXACT_INTEGER_CHARGE_COVERS',source=a.source,source_sha256=sha(a.source),rows=a.rows,rows_sha256=sha(a.rows),mutable_source_journal=a.journal,source_prefix_bytes=end,snapshot=str(snapshot),snapshot_sha256=sha(snapshot),clauses=total,counts_by_row=dict(counts),minimum_integer_margin=minimum,cpu=time.process_time()-start,geometry_sources_verified_exact=False,whole_test_node_closed=False);Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))

if __name__=='__main__':main()
