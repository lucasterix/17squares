"""Inkrementelle Einzelprozess-Suche; geometrische Folgerungen bleiben separat."""
import ctypes as c,numpy as np,json
from pathlib import Path
from conditional_core_capacity import sha
class LocalSolver:
    def __init__(self,path):
        r=json.load(open('data/build_local_cadical.json'));assert r['status']=='PASS_BUILD' and sha(r['library'])==r['library_sha256']
        self.lib=c.CDLL(str(Path(r['library']).resolve()));self.lib.s17cad_init.restype=c.c_void_p
        self.lib.s17cad_read.argtypes=[c.c_void_p,c.c_char_p];self.lib.s17cad_read.restype=c.c_char_p
        self.lib.s17cad_add.argtypes=[c.c_void_p,c.POINTER(c.c_int),c.c_int]
        self.lib.s17cad_solve.argtypes=[c.c_void_p,c.c_double];self.lib.s17cad_solve.restype=c.c_int
        self.lib.s17cad_values.argtypes=[c.c_void_p,c.POINTER(c.c_int),c.c_int];self.lib.s17cad_free.argtypes=[c.c_void_p]
        self.lib.s17cad_version.restype=c.c_char_p;assert self.lib.s17cad_version()==b'2.1.2'
        self.handle=self.lib.s17cad_init();err=self.lib.s17cad_read(self.handle,str(path).encode());assert err==b'',err
    def add(self,lines):
        arr=np.asarray([int(t) for line in lines for t in line.split()],np.int32);assert len(arr) and arr[-1]==0
        self.lib.s17cad_add(self.handle,arr.ctypes.data_as(c.POINTER(c.c_int)),len(arr))
    def solve(self,seconds):return self.lib.s17cad_solve(self.handle,float(seconds))
    def values(self,n):
        v=np.zeros(n,np.int32);self.lib.s17cad_values(self.handle,v.ctypes.data_as(c.POINTER(c.c_int)),n);return v
    def close(self):
        if self.handle:self.lib.s17cad_free(self.handle);self.handle=None
