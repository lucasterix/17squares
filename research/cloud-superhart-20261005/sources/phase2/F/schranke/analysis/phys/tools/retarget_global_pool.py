"""Eigene Kopie global gültiger Ladungsspalten für ein anderes Profil.

Kein Vorfahrenzustand und kein Beweis. node_init darf gültige Platzierungs-
zeilen nach Klassenenthaltenheit neu zuordnen; Endgewichte brauchen native
exakte Prüfung. Fremde Dateien werden nicht beschrieben.
"""
import argparse,hashlib,json,pickle
from pathlib import Path
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--source',required=True);ap.add_argument('--index',type=int,required=True);ap.add_argument('--tag',required=True);a=ap.parse_args()
    S=Path(__file__).resolve().parent.parent;src=(S/a.source).resolve();assert src.is_relative_to(S)
    c=json.loads((S/'data/focus_open_nodes_census.json').read_text())[a.index]
    st=pickle.loads(src.read_bytes());old_meta=dict(st['meta'])
    assert len(st['vertex']['w'])==st['nbase']+len(st['cg_orbits'])+len(st.get('new_points',[]))+len(st.get('rules',[]))
    st['meta']=dict(old_meta,fam=c['family'],id='global_pool_import',global_pool_source_meta=old_meta)
    out=S/'data/reuse_sources'/f'{a.tag}.pkl';out.write_bytes(pickle.dumps(st))
    cl=S/'data'/f'{a.tag}_classes.json';cl.write_text(json.dumps(c['classes'],indent=2)+'\n')
    r=dict(type='global_pool_retarget_search_input_v1',evidence='NUMERISCH',source=str(src.relative_to(S)),source_sha256=sha(src),
           census_index=a.index,family=c['family'],original_node_id=c['id'],original_source_sha256=c['source_sha256'],
           clone=str(out.relative_to(S)),clone_sha256=sha(out),classes=str(cl.relative_to(S)),classes_sha256=sha(cl),
           ancestral_relationship_claimed=False,scope='globale Spalten und neu zuzuordnende gültige Platzierungszeilen; keine Zertifizierung')
    (S/'data'/f'{a.tag}_provenance.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
if __name__=='__main__':main()
