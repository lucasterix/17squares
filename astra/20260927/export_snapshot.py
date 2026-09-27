"""Export the authorized Astra checkpoint; exclude environments and active wave 3."""
from pathlib import Path
import json,hashlib,shutil,re,datetime
P=Path(__file__).resolve().parent
R=Path('/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927')
M=R.parent
roots=['phase3-global','experiments','reports','research','post-snapshot']
skip={'__pycache__','.git','.venv','venv','.lake','.tools','wave3-global-20260927'}
def good(p):return p.is_file() and not skip.intersection(p.relative_to(R).parts) and p.name!='.DS_Store' and not p.name.startswith('.env')
active={p for root in roots for p in (R/root).rglob('*') if good(p)}
active.update(p for p in R.iterdir() if p.is_file() and p.suffix in {'.md','.json','.tex'})
active.update(p for p in (R/'provenance').iterdir() if p.is_file() and p.suffix in {'.md','.json'} and p.name not in {'SESSION_EVIDENCE.json'})
refs=set();todo=list(active);seen=set()
while todo:
    p=todo.pop()
    if p in seen:continue
    seen.add(p)
    if p.suffix not in {'.py','.json','.md','.tex','.txt','.js','.mjs'} or p.stat().st_size>3000000:continue
    try:s=p.read_text()
    except UnicodeError:continue
    for name in re.findall(r'/Users/lucas/Documents/ChatGPT/maths/[^\s"\'`<>\)\]\}]+',s):
        q=Path(name.rstrip(',;:'))
        if q.is_file() and q not in active and not skip.intersection(q.parts) and not q.name.startswith('.env'):
            if q not in refs:refs.add(q);todo.append(q)
allfiles=active|refs
bad=[]
patterns=[rb'-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----',rb'\bghp_[A-Za-z0-9]{30,}',rb'\bgithub_pat_[A-Za-z0-9_]{30,}',rb'\bsk-proj-[A-Za-z0-9_-]{30,}']
records=[]
for p in sorted(allfiles):
    raw=p.read_bytes()
    if len(raw)>=100000000:raise ValueError('Oversized input '+str(p))
    if any(re.search(pattern,raw) for pattern in patterns):bad.append(str(p));continue
    target=P/'workspace'/p.relative_to(R) if p.is_relative_to(R) else P/'extra-inputs'/p.relative_to(M)
    target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
    records.append({'source':str(p),'path':str(target.relative_to(P)),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'kind':'active' if p in active else 'referenced_input'})
if bad:raise ValueError('Potential credentials in files (values hidden): '+repr(bad))
manifest={'created':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_root':str(R),'files':records,'files_count':len(records),'bytes':sum(x['bytes'] for x in records),'scope':'Astra checkpoint through completed wave2; current wave3 excluded. Referenced historical input files are included selectively. Full18GB baseline/context snapshots, environments, caches and raw session dumps are not exported.','portable_prefix':'workspace','external_inputs_map':{x['source']:x['path'] for x in records if not x['source'].startswith(str(R)+'/')}}
(P/'EXPORT_MANIFEST.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({'files':len(records),'bytes':manifest['bytes'],'referenced_inputs':len(refs),'secret_pattern_hits':len(bad)}))
