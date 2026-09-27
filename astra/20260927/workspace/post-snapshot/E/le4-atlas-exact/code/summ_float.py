import json, collections, sys
d=json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le4-atlas-exact/runs/scan_float.json'))
lev=collections.OrderedDict()
for v in d['variants']:
  lev.setdefault(v['level'],[]).append(v)
for L,vs in lev.items():
  s=[]
  for tn in ('E1OPEN','BURNS11','POCKET8','ARCH','L3P'):
    doms=collections.OrderedDict()
    for v in vs:
      for e in v['emb']:
        if e['type']!=tn: continue
        for dd in e['domains']:
          m=min(dd['T1'],dd['T2'],dd['T3'],dd['T4'])
          k=dd['name'][:14]
          doms.setdefault(k,{})
          doms[k][v['key']]=max(doms[k].get(v['key'],-9),m)
    for k,mm in doms.items():
      nin=sum(1 for x in mm.values() if x>0)
      s.append('%s[%s] %d/%d %.3g'%(tn,k.replace(' ','').replace('g4bThm','').replace('h-word',''),nin,len(vs),max(mm.values())))
  print(L, len(vs), ' | '.join(s))
