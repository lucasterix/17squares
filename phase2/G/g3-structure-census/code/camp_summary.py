import json,collections,sys
best={}; cnt=collections.Counter(); inv=collections.Counter(); top=collections.defaultdict(list)
for fn in sys.argv[1:]:
    for l in open(fn):
        r=json.loads(l); s=r.get('spec')
        if r.get('kind')=='spec_done': print('DONE',s,r['chains'],r['best'],r['cpu_s']); continue
        cnt[s]+=1
        if r.get('L') is None: inv[s]+=1; continue
        top[s].append((r['L'],r.get('seed',r.get('kind'))[:28],r['tau_sorted'][:9]))
for s in cnt:
    t=sorted(top[s])[:3]
    print(s,'chains',cnt[s],'invalid',inv[s])
    for x in t: print('   %.6f (+%.4f) %s %s'%(x[0],x[0]-4.675530093604551,x[1],x[2]))
