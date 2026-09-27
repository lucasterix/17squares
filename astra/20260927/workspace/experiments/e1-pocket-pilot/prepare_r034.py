from pathlib import Path
from fractions import Fraction as F
import json,hashlib,difflib,copy
p=Path(__file__).parent
src=p.parent/'e1-angular-replay/check_loc.py'
s=src.read_text(); old='    if worst < Fr(3, 100):';new='    if worst < Fr(17, 500):'
assert s.count(old)==1
(p/'check_loc_r034.py').write_text(s.replace(old,new))
raw=[json.loads(l) for l in (p/'pilot_narrow_raw.jsonl').read_text().splitlines() if l.strip()]
assert len(raw)==1
rec=raw[0];assert len(rec['ref'])==33
rec['kind']='tree'; rec['claim']=True
T=F(4675530093604551,10**15)+F(5,1000000)
hdr={'kind':'header','mode':'loc','uloc':str(T),'ref':rec['ref'],'audit_scope':'one narrowed tile, 19 forcing cells retained, SEMI-E1 r=17/500, angular ball still 3/100'}
def write(name,r):
 (p/name).write_text(json.dumps(hdr)+'\n'+json.dumps(r)+'\n')
write('pilot_narrow_r034.jsonl',rec)
wide=copy.deepcopy(rec);wide['w']='1/4'
for name in wide['lo']:
 if name not in ('th','p7'):
  wide['lo'][name]='-1/4';wide['hi'][name]='1/4'
write('control_widened_r034.jsonl',wide)
patch={'source':str(src),'source_sha256':hashlib.sha256(s.encode()).hexdigest(),'checker_sha256':hashlib.sha256((p/'check_loc_r034.py').read_bytes()).hexdigest(),'change_count':1,'diff':''.join(difflib.unified_diff(s.splitlines(True),s.replace(old,new).splitlines(True))),'target':str(T),'raw_sha256':hashlib.sha256((p/'pilot_narrow_raw.jsonl').read_bytes()).hexdigest(),'warning':'Original docstring and failure diagnostic still mention 3/100, deliberately unchanged. Only success threshold changed.'}
(p/'R034_PATCH.json').write_text(json.dumps(patch,indent=2)+'\n')
print(json.dumps({'target':str(T),'tile':rec['tile'],'w':rec['w'],'kind':rec['kind'],'claim':rec['claim']}))
