import os
import json,collections
B=os.environ.get('BENCH_DIR','./bench')+'/'
d=json.load(open(B+'work/results_full.json'))
cats=['calgary','canterbury','zxgfx','zxmusic']
print('%-26s %5s | %s | %s'%('depacker','bytes',' '.join('%-17s'%c for c in cats),'ALL'))
for k,v in d.items():
    row=[]
    for c in cats+['']:
        rs=[r for f,r in v.items() if f.startswith(c)]
        raw=sum(r['raw'] for r in rs); row.append('%5.1f%% %6.1fT   '%(100*sum(r['packed'] for r in rs)/raw, sum(r['T'] for r in rs)/raw))
    print('%-26s %5d | %s'%(k,list(v.values())[0]['depsize'],' '.join(row)))
z=d['ZX0 standard']; e=d['Exomizer (deexo, -P0)']; a=d['ApLib small (spke)']
for name,o in (('Exomizer',e),('ApLib/apultra',a)):
    w=collections.Counter()
    for f in z:
        c=f.split('__')[0]; w[c,'zx0' if z[f]['packed']<o[f]['packed'] else ('tie' if z[f]['packed']==o[f]['packed'] else 'other')]+=1
    print(name,'vs ZX0 wins per file:',dict(w))
print('totals: raw',sum(r['raw'] for r in z.values()),{k:sum(r['packed'] for r in v.values()) for k,v in d.items() if k in ('ZX0 standard','ZX7 standard','ApLib small (spke)','LZ4 (spke)','Exomizer (deexo, -P0)')})
# per-file speed spread
for k in ('ZX0 standard','ZX0 turbo','Exomizer (deexo, -P0)','LZ4 (spke)','ZX7 standard'):
    t=sorted(r['T']/r['raw'] for r in d[k].values()); print(k,'T/byte min %.0f median %.0f max %.0f'%(t[0],t[len(t)//2],t[-1]))
