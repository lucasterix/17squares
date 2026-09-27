"""Run a frozen checker with repository-relative, read-only input relocation.

Original bytes and embedded source hashes remain unchanged. All output writes
are redirected to a separate temporary directory, never back into evidence.
This is path relocation, not a sandbox or a mathematical proof checker.
"""
from pathlib import Path
import os,sys,json,hashlib,tempfile,runpy,builtins,io,_io
P=Path(__file__).resolve().parent
manifest=json.loads((P/'EXPORT_MANIFEST.json').read_text())
if len(sys.argv)<2:raise SystemExit('Usage: python3 replay.py phase3-global/wave2-contact-20260927/reconcile.py [arguments]')
rel=sys.argv[1];script=(P/'workspace'/rel).resolve()
if not script.is_relative_to(P/'workspace') or not script.is_file():raise SystemExit('Checker must exist inside workspace')
if not __debug__:raise SystemExit('Do not use -O/-OO for assertion-based historical checks')
for rec in manifest['files']:
    f=P/rec['path']
    if hashlib.sha256(f.read_bytes()).hexdigest()!=rec['sha256']:raise SystemExit('Snapshot hash mismatch: '+rec['path'])
base=str(P);source=manifest['source_root'];external=manifest['external_inputs_map']
out=Path(tempfile.mkdtemp(prefix='astra-replay-'))
real_open=builtins.open;real_ioopen=io.open;real_code=_io.open_code;real_stat=os.stat;real_listdir=os.listdir;real_scandir=os.scandir
def relocated(path,write=False):
    if isinstance(path,int):return path
    raw=os.fsdecode(os.fspath(path));raw=os.path.abspath(raw)
    if raw==base or raw.startswith(base+'/'):mapped=raw
    elif raw==source or raw.startswith(source+'/'):mapped=base+'/workspace'+raw[len(source):]
    elif raw in external:mapped=base+'/'+external[raw]
    elif raw.startswith(str(Path(source).parent)+'/'):raise FileNotFoundError('Historical input is not exported: '+raw)
    else:mapped=raw
    if write:
        if mapped.startswith(base+'/workspace/') or mapped.startswith(base+'/extra-inputs/'):
            target=str(out)+mapped[len(base):];os.makedirs(os.path.dirname(target),exist_ok=True);return target
        raise PermissionError('Replay output outside evidence namespaces: '+raw)
    return mapped
def mode_write(mode):return any(c in str(mode) for c in 'wax+')
def fopen(file,mode='r',*args,**kwargs):return real_open(relocated(file,mode_write(mode)),mode,*args,**kwargs)
def iopen(file,mode='r',*args,**kwargs):return real_ioopen(relocated(file,mode_write(mode)),mode,*args,**kwargs)
def stat(path,*args,**kwargs):return real_stat(relocated(path),*args,**kwargs)
class Entry:
    def __init__(self,entry,parent):self.entry=entry;self.name=entry.name;self.path=os.path.join(os.fsdecode(parent),entry.name)
    def __fspath__(self):return self.path
    def __getattr__(self,name):return getattr(self.entry,name)
class Scan:
    def __init__(self,path):self.path=path;self.inner=real_scandir(relocated(path))
    def __iter__(self):return self
    def __next__(self):return Entry(next(self.inner),self.path)
    def __enter__(self):return self
    def __exit__(self,*args):self.close()
    def close(self):self.inner.close()
builtins.open=fopen;io.open=iopen;_io.open_code=lambda path:real_code(relocated(path));os.stat=stat
os.listdir=lambda path='.':real_listdir(relocated(path));os.scandir=lambda path='.':real_scandir(path) if isinstance(path,int) else Scan(path)
sys.dont_write_bytecode=True
virtual=source+'/'+rel
sys.argv=[virtual]+sys.argv[2:];sys.path.insert(0,str(Path(virtual).parent));os.chdir(script.parent)
print('Relocated read-only replay; outputs: '+str(out),flush=True)
runpy.run_path(virtual,run_name='__main__')
