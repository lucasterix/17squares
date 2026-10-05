"""Direkte, protokollierte Ladungsüberdeckungen im nativen Solverbetrieb."""
import ctypes as c,json
from pathlib import Path
from local_cadical import LocalSolver
from conditional_core_capacity import sha
class LocalPBSolver(LocalSolver):
    def __init__(self,path,source,journal):
        r=json.load(open('data/build_pb_cadical.json'));assert r['status']=='PASS_BUILD' and sha(r['library'])==r['library_sha256'];self.lib=c.CDLL(str(Path(r['library']).resolve()))
        for name in ['init','read','add','solve','values','free']:setattr(self.lib,'s17cad_'+name,getattr(self.lib,'s17pb_'+name))
        self.lib.s17cad_init.restype=c.c_void_p;self.lib.s17cad_read.argtypes=[c.c_void_p,c.c_char_p];self.lib.s17cad_read.restype=c.c_char_p;self.lib.s17cad_add.argtypes=[c.c_void_p,c.POINTER(c.c_int),c.c_int];self.lib.s17cad_solve.argtypes=[c.c_void_p,c.c_double];self.lib.s17cad_solve.restype=c.c_int;self.lib.s17cad_values.argtypes=[c.c_void_p,c.POINTER(c.c_int),c.c_int];self.lib.s17cad_free.argtypes=[c.c_void_p]
        self.lib.s17pb_install.argtypes=[c.c_void_p,c.c_char_p,c.c_char_p];self.lib.s17pb_covers.argtypes=[c.c_void_p];self.lib.s17pb_covers.restype=c.c_longlong
        self.handle=self.lib.s17cad_init();assert self.lib.s17cad_read(self.handle,str(path).encode())==b'';self.lib.s17pb_install(self.handle,str(source).encode(),str(journal).encode())
    def covers(self):return self.lib.s17pb_covers(self.handle)

def export_rows(model,path):
    b=json.load(open(model));K=b['pose_variables'];lines=[str(K)+' '+str(len(b['grouped_charge_rows']))]
    for r in b['grouped_charge_rows']:
        values={i+1:g['weight'] for g in r['groups'] for i in g['indices']};assert len(values)==sum(len(g['indices']) for g in r['groups'])
        for i in r['forced_false']:assert i+1 not in values;values[i+1]=r['integer_limit']+1
        lines.append(str(r['integer_limit'])+' '+str(len(values)));lines.extend(str(i)+' '+str(v) for i,v in sorted(values.items()))
    Path(path).write_text('\n'.join(lines)+'\n');return dict(source=model,source_sha256=sha(model),rows=str(path),rows_sha256=sha(path),rows_count=len(b['grouped_charge_rows']),pose_variables=K)
