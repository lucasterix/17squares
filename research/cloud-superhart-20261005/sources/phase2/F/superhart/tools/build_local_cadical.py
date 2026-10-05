"""Lokaler Bibliotheksbau; keine Installation und kein Git-Aufruf."""
import json,os,resource,subprocess,time,hashlib
from pathlib import Path
root=Path('vendor/cadical-2.1.2');build=root/'build-local';build.mkdir(exist_ok=True)
sources=sorted(str(p) for p in (root/'src').glob('*.cpp') if p.name not in ['cadical.cpp','mobical.cpp'])
cmd=['/usr/bin/clang++','-std=c++11','-O3','-DNDEBUG','-DNBUILD','-DNCLOSEFROM','-fPIC','-dynamiclib','-I'+str(root/'src'),*sources,'tools/cadical_local.cpp','-o',str(build/'libcadical_s17.dylib')]
env=dict(os.environ,CLANG_MODULE_CACHE_PATH=str(Path('clang-cache').resolve()));start=time.process_time();u=resource.getrusage(resource.RUSAGE_CHILDREN)
with Path('logs/build_local_cadical.log').open('w') as log:p=subprocess.Popen(cmd,env=env,stdout=log,stderr=subprocess.STDOUT);Path('data/build_local_cadical_process.json').write_text(json.dumps({'own_pid':p.pid,'args':cmd}));code=p.wait()
v=resource.getrusage(resource.RUSAGE_CHILDREN);out=dict(status='PASS_BUILD' if code==0 else 'FAIL_BUILD',return_code=code,command=cmd,cpu=time.process_time()-start+v.ru_utime+v.ru_stime-u.ru_utime-u.ru_stime,source_manifest='data/cadical_2_1_2_download_manifest.json',no_system_installation=True)
if code==0:out.update(library=str(build/'libcadical_s17.dylib'),library_sha256=hashlib.sha256((build/'libcadical_s17.dylib').read_bytes()).hexdigest())
Path('data/build_local_cadical.json').write_text(json.dumps(out,indent=2));print(json.dumps(out));raise SystemExit(code)
