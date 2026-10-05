import os,json,subprocess,time,resource
from pathlib import Path
from conditional_core_capacity import sha
b=json.load(open('data/build_local_cadical.json'));assert b['status']=='PASS_BUILD' and sha(b['library'])==b['library_sha256'];path=Path('vendor/cadical-2.1.2/build-local/libcadical_s17_pb.dylib');cmd=['/usr/bin/clang++','-std=c++11','-O3','-fPIC','-dynamiclib','-Ivendor/cadical-2.1.2/src','tools/cadical_pb.cpp',str(Path(b['library']).resolve()),'-o',str(path)];start=time.process_time();u=resource.getrusage(resource.RUSAGE_CHILDREN)
with open('logs/build_pb_cadical.log','w') as f:p=subprocess.Popen(cmd,stdout=f,stderr=subprocess.STDOUT,env=dict(os.environ,CLANG_MODULE_CACHE_PATH=str(Path('clang-cache').resolve())));Path('data/build_pb_cadical_process.json').write_text(json.dumps({'own_pid':p.pid,'args':cmd}));code=p.wait()
v=resource.getrusage(resource.RUSAGE_CHILDREN);r=dict(status='PASS_BUILD' if code==0 else 'FAIL_BUILD',command=cmd,return_code=code,cpu=time.process_time()-start+v.ru_utime+v.ru_stime-u.ru_utime-u.ru_stime,base_library_sha256=b['library_sha256'],wrapper_sha256=sha('tools/cadical_pb.cpp'),library=str(path))
if code==0:r['library_sha256']=sha(path)
Path('data/build_pb_cadical.json').write_text(json.dumps(r,indent=2));print(json.dumps({k:v for k,v in r.items() if k!='command'}));raise SystemExit(code)
