import json,sys,urllib.request,urllib.parse,os,time
base=os.environ.get('BENCH_DIR','./bench')+'/dl/'
d=json.load(open(base+'zxart.json'))
n=0
for x in d['responseData']['zxPicture']:
    if n>=30: break
    u=x['originalUrl']
    if not u.lower().endswith('.scr'): continue
    p=urllib.parse.urlsplit(u)
    u2=urllib.parse.urlunsplit((p.scheme,p.netloc,urllib.parse.quote(p.path,safe="/:"),'',''))
    out=base+'scr/%02d_%d.scr'%(n,x['id'])
    if not os.path.exists(out):
        req=urllib.request.Request(u2,headers={'User-Agent':'bench-client'})
        try: data=urllib.request.urlopen(req,timeout=30).read()
        except Exception as e: print('fail',x['id'],e); continue
        if len(data)!=6912: print('size',x['id'],len(data)); continue
        open(out,'wb').write(data); time.sleep(0.3)
    n+=1
print(n,'screens')
