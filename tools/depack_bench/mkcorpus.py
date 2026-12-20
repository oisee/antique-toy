import tarfile, os, glob, shutil, sys
B=os.environ.get('BENCH_DIR','./bench')+'/'
CAP=24576
out=B+'corpus/'
shutil.rmtree(out,ignore_errors=True); os.makedirs(out)
def put(cat,name,data):
    data=data[:CAP]
    open(out+cat+'__'+name.replace(' ','_'),'wb').write(data)
for cat,tgz in (('calgary',B+'dl/calg.tgz'),('canterbury',B+'dl/cant.tgz')):
    with tarfile.open(tgz) as t:
        for m in sorted(t.getmembers(),key=lambda m:m.name):
            if m.isfile(): put(cat,os.path.basename(m.name),t.extractfile(m).read())
for f in sorted(glob.glob(B+'dl/scr/*.scr')): put('zxgfx',os.path.basename(f),open(f,'rb').read())
mods=sorted(glob.glob(os.environ.get('PT3_DIR','./TestModules')+'/**/*.pt3',recursive=True))
n=0
for f in mods:
    d=open(f,'rb').read()
    if 1000<=len(d)<=CAP and n<24:
        put('zxmusic','%02d_'%n+''.join(c if c.isalnum() or c in '.-' else '_' for c in os.path.basename(f)),d); n+=1
import collections
c=collections.Counter(); s=collections.Counter()
for f in os.listdir(out):
    k=f.split('__')[0]; c[k]+=1; s[k]+=os.path.getsize(out+f)
for k in c: print(k,c[k],s[k])
print('total',sum(c.values()),sum(s.values()))
