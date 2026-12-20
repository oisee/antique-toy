import json,os,collections,glob,subprocess,shutil
B=os.environ.get('BENCH_DIR','./bench')+'/'
d=json.load(open(B+'work/results_i_full.json'))
cat={os.path.basename(f):f.split('/')[-2] for f in glob.glob(B+'icorpus/*/*')}
cats=['calgary','canterbury','graphics','mixedzx','music']
RAW=sum(r['raw'] for r in d['ZX0 standard'].values())
common=set.intersection(*[{f for f,r in v.items() if r.get('ok')} for v in d.values()])
print('raw',RAW,'files',len(cat),'common-ok files',len(common),'bytes',sum(d['ZX0 standard'][f]['raw'] for f in common))
print('not timed:',sorted((f,[k for k,v in d.items() if not v[f].get('ok')][:1]) for f in cat if f not in common))
print('bad verify:',[(k,f) for k,v in d.items() for f,r in v.items() if 'T' in r and not r.get('ok')])
for k,v in d.items():
    tot=sum(r['packed'] for r in v.values())
    ok=[r for r in v.values() if r.get('ok')]
    cm=[v[f] for f in common]
    percat=' '.join('%s=%.1f%%'%(c[:4],100*sum(r['packed'] for f,r in v.items() if cat[f]==c)/sum(r['raw'] for f,r in v.items() if cat[f]==c)) for c in cats)
    print('%-27s dep=%4d total=%7d %.2f%% | T/byte own-ok(%d)=%.1f common=%.1f | %s'%(k,list(v.values())[0]['depsize'],tot,100*tot/RAW,len(ok),sum(r['T'] for r in ok)/sum(r['raw'] for r in ok),sum(r['T'] for r in cm)/sum(r['raw'] for r in cm),percat))
z=d['ZX0 standard']
for name in ('Exomizer (deexo, -P0)','ApLib small (spke)','Shrinkler (recall 209)'):
    o=d[name]; w=collections.Counter()
    for f in z: w[cat[f],'zx0' if z[f]['packed']<o[f]['packed'] else 'other' if z[f]['packed']>o[f]['packed'] else 'tie']+=1
    print(name,'vs ZX0:',sorted(w.items()))
# RCS on the plain 6912-byte .scr files
os.makedirs(B+'work/rcs_i',exist_ok=True); a=b=e=n=0; sv=[]
for f in sorted(glob.glob(B+'icorpus/graphics/*.scr')):
    if os.path.getsize(f)!=6912: continue
    w=B+'work/rcs_i/'+os.path.basename(f); shutil.copy(f,w)
    subprocess.run([B+'bin/rcs','-f',w,w+'.rcs'],capture_output=True)
    if not os.path.exists(w+'.rcs'): subprocess.run([B+'bin/rcs',w,w+'.rcs'],capture_output=True)
    subprocess.run([B+'bin/zx0','-f',w+'.rcs',w+'.rcs.zx0'],capture_output=True)
    x=z[os.path.basename(f)]['packed']; y=os.path.getsize(w+'.rcs.zx0'); q=d['Exomizer (deexo, -P0)'][os.path.basename(f)]['packed']
    a+=x;b+=y;e+=q;n+=1;sv.append(x-y)
print('RCS: %d scr; zx0 %d, rcs+zx0 %d (%.1f%%), exo %d; savings min %d max %d; >100: %d; rcs+zx0<exo: n/a'%(n,a,b,100*(a-b)/a,e,min(sv),max(sv),sum(s>100 for s in sv)))
