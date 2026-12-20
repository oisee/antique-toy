import os, subprocess, sys, json, glob
from concurrent.futures import ThreadPoolExecutor
B=os.environ.get('BENCH_DIR','./bench')+'/'
SJ=B+'bin/sjasmplus'; MZE=B+'bin/mze'
ZD=B+'src/z80depacker/'; ZX=B+'src/ZX0/z80/'
ORG=int(os.environ.get('BENCH_ORG','0x4000'),0); OVERHEAD=69
CORPUS=os.environ.get('BENCH_CORPUS',B+'corpus')
TAG=os.environ.get('BENCH_TAG','')
PACK={
 'zx0':  lambda i,o:[B+'bin/zx0','-f',i,o],
 'zx7':  lambda i,o:[os.environ.get('ZX7','z88dk-zx7'),'-f',i,o],
 'aplib':lambda i,o:[B+'bin/apultra',i,o],
 'lz4':  lambda i,o:['lz4','-16','--no-frame-crc','-f','-q',i,o],
 'shr':  lambda i,o:[B+'bin/shrinkler','-d','-9','-p',i,o],
 'shrb': lambda i,o:[B+'bin/shrinkler','-d','-b','-9','-p',i,o],
}
for name,fl in (('exoA',['-P0']),('exoB',['-P0','-b']),('exoC',['-P0','-c']),('exoD',['-c']),('exoE',[]),('exoF',['-P0','-b','-r']),('exoG',['-b'])):
    PACK[name]=(lambda fl:(lambda i,o:[B+'bin/exomizer','raw','-q']+fl+['-o',o,i]))(fl)
# depacker: (packer, asm file, entry, defines, extra asm after include)
DEP={
 'ZX0 standard':('zx0',ZX+'dzx0_standard.asm','dzx0_standard',[],''),
 'ZX0 turbo':   ('zx0',ZX+'dzx0_turbo.asm','dzx0_turbo',[],''),
 'ZX0 fast':    ('zx0',ZX+'dzx0_fast.asm','DecompressZX0',[],''),
 'ZX0 mega':    ('zx0',ZX+'dzx0_mega.asm','dzx0_mega',[],''),
 'ZX7 standard':('zx7',ZD+'dzx7_standard.asm','dzx7_standard',[],''),
 'ZX7 turbo':   ('zx7',ZD+'dzx7_turbo.asm','dzx7_turbo',[],''),
 'ApLib small (spke)':('aplib',ZD+'unaplib_small.asm','DecompressApLib',[],''),
 'ApLib fast (spke)': ('aplib',ZD+'unaplib_fast.asm','Decompress',[],''),
 'ApLib 156b (Metalbrain)':('aplib',ZD+'aplib156b.asm','depack',[],''),
 'Shrinkler (recall 209)':('shr',ZD+'shrinkler_recall_209.asm','shrinkler_decrunch',[],'        ds 0x1100\n'),
 'Shrinkler -b (deshrink_np)':('shrb',ZD+'deshrink_np.asm','shrinkler_decrunch',[],'        ds 0x1100\n'),
 'LZ4 (spke)':  ('lz4',ZD+'unlz4_spke.asm','DecompressLZ4',['DATA_HAS_HEADERS'],''),
}
DEP['Exomizer (deexo, -P0)']=('exoA',ZD+'deexo.asm','deexo',[],'        ds 156\n')
DEP['Exomizer (deexo, -P0 -c)']=('exoC',ZD+'deexo.asm','deexo',[],'        ds 156\n')

def run(cmd,**kw): return subprocess.run(cmd,capture_output=True,timeout=3000,**kw)

def pack(packer,src):
    out=B+'work/pk'+TAG+'/'+packer+'/'+os.path.basename(src)
    os.makedirs(os.path.dirname(out),exist_ok=True)
    if not os.path.exists(out):
        tmp=out+'.tmp'
        r=run(PACK[packer](src,tmp))
        if r.returncode!=0 or not os.path.exists(tmp) or os.path.getsize(tmp)==0: return None
        os.replace(tmp,out)
    return out

def measure(dep,src):
    packer,asm,entry,defs,extra=DEP[dep]
    raw=open(src,'rb').read(); pk=pack(packer,src)
    if not pk: return dict(err='pack')
    res=dict(raw=len(raw),packed=os.path.getsize(pk))
    DEST=(0x10000-len(raw))&0xFF00
    tag=''.join(c if c.isalnum() else '_' for c in dep)+'__'+os.path.basename(src)
    for mode in ('time','dump'):
        a=B+'work/h'+TAG+'/'+tag+'.'+mode+'.asm'; o=a[:-4]+'.bin'
        os.makedirs(os.path.dirname(a),exist_ok=True)
        dump='' if mode=='time' else '''        ld hl,%d
        ld bc,%d
bench__dl: ld a,(hl)
        out ($23),a
        inc hl
        dec bc
        ld a,b
        or c
        jr nz,bench__dl
'''%(DEST,len(raw))
        open(a,'w').write('''        org %d
        dw bench__dep_end-bench__dep_start
        ds 64
bench__start: ld sp,bench__start
        ld hl,bench__data
        ld ix,bench__data
        ld de,%d
        call %s
%s        di
        halt
bench__dep_start:
        include "%s"
bench__dep_end:
%sbench__data: incbin "%s"
bench__end:
'''%(ORG,DEST,entry,dump,asm,extra,pk))
        r=run([SJ,'--nologo','--msg=err','--raw='+o]+['-D'+d for d in defs]+[a])
        if r.returncode!=0 or not os.path.exists(o): return dict(res,err='asm: '+(r.stderr.decode(errors='replace')+r.stdout.decode(errors='replace'))[:300])
        img=open(o,'rb').read()
        res['depsize']=img[0]+256*img[1]
        if ORG+len(img)>DEST-16: return dict(res,err='too big for memory layout')
        cmd=[MZE,o]+(['-t','cpm'] if ORG<0x4000 else [])+['--load',str(ORG),'--start',str(ORG+66),'--timeout','3000000000']
        if mode=='time':
            r=run(cmd+['--cycles'])
            t=[l for l in (r.stdout+r.stderr).decode(errors='replace').splitlines() if 'Total execution' in l]
            if not t: return dict(res,err='no T')
            res['T']=int(t[0].split(':')[1].split()[0])-OVERHEAD
        else:
            r=run(cmd+['--console-io'])
            res['ok']= raw in r.stdout or r.stdout[-len(raw):]==raw
    return res

if __name__=='__main__':
    deps=sys.argv[1].split(',') if len(sys.argv)>1 and sys.argv[1]!='all' else list(DEP)
    files=sorted(f for f in glob.glob(CORPUS+'/**/*',recursive=True) if os.path.isfile(f))
    if len(sys.argv)>2: files=[f for f in files if any(s in f for s in sys.argv[2].split(','))]
    jobs=[(d,f) for d in deps for f in files]
    uniq=sorted({(DEP[d][0],f) for d,f in jobs})
    with ThreadPoolExecutor(8) as ex: list(ex.map(lambda j:pack(*j),uniq))
    with ThreadPoolExecutor(8) as ex: rs=list(ex.map(lambda j:measure(*j),jobs))
    out={}
    for (d,f),r in zip(jobs,rs): out.setdefault(d,{})[os.path.basename(f)]=r
    json.dump(out,open(B+'work/results'+TAG+'_%s.json'%(sys.argv[3] if len(sys.argv)>3 else 'run'),'w'),indent=1)
    for d in deps:
        v=out[d].values(); good=[r for r in v if r.get('ok')]
        errs=[r.get('err') for r in v if r.get('err')]
        print('%-26s files=%d ok=%d dep=%s'%(d,len(v),len(good),{r.get('depsize') for r in v}), end=' ')
        fit=[r for r in v if 'packed' in r]
        if fit: print('packed_all=%d/%d'%(sum(r['packed'] for r in fit),len(fit)),end=' ')
        if good: print('ratio=%.1f%% T/byte=%.1f'%(100*sum(r['packed'] for r in good)/sum(r['raw'] for r in good), sum(r['T'] for r in good)/sum(r['raw'] for r in good)),end=' ')
        print(('ERR: '+str(errs[0])[:200]) if errs else '')
