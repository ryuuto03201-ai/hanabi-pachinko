"""Assets/ChillArcade を Unity 本体の書き出しと同じ構造の .unitypackage と、予備の zip にまとめる。
   python3 package.py"""
import os,hashlib,tarfile,io,gzip,struct,time,zipfile
H=os.path.dirname(os.path.abspath(__file__)); B=os.path.dirname(H); T=int(time.time())
TAIL='  userData: \n  assetBundleName: \n  assetBundleVariant: \n'
def tpl(n): return open(os.path.join(H,'meta',n+'.txt')).read()
def importer(p):
    e=os.path.splitext(p)[1]; n=os.path.splitext(os.path.basename(p))[0]
    if os.path.isdir(p): return 'folderAsset: yes\nDefaultImporter:\n  externalObjects: {}\n'+TAIL
    if e=='.cs': return 'MonoImporter:\n  externalObjects: {}\n  serializedVersion: 2\n  defaultReferences: []\n  executionOrder: 0\n  icon: {instanceID: 0}\n'+TAIL
    if e=='.json': return 'TextScriptImporter:\n  externalObjects: {}\n'+TAIL
    if e=='.ogg': return ('AudioImporter:\n  externalObjects: {}\n  serializedVersion: 7\n  defaultSettings:\n    serializedVersion: 2\n    loadType: 1\n    sampleRateSetting: 0\n'
        '    sampleRateOverride: 44100\n    compressionFormat: 1\n    quality: 0.7\n    conversionMode: 0\n    preloadAudioData: 1\n  platformSettingOverrides: {}\n'
        '  forceToMono: 0\n  normalize: 1\n  loadInBackground: 0\n  ambisonic: 0\n  3D: 1\n'+TAIL)
    if e=='.fbx': return tpl('model')
    if e=='.png':
        nm=n.endswith('_N')
        return tpl('texture').replace('@ALPHA@','01'[n=='RainGlass']).replace('@TYPE@','01'[nm]).replace('@SRGB@','10'[nm])
    raise SystemExit('メタの雛形がない種類: '+p)
items=[]
for d,ds,fs in os.walk(os.path.join(B,'Assets','ChillArcade')):
    ds.sort(); items+=[d]+[os.path.join(d,f) for f in sorted(fs) if not f.endswith('.meta')]
ent=[]
for p in items:
    rel=os.path.relpath(p,B).replace(os.sep,'/'); m=p+'.meta'
    g=open(m).read().split('guid: ')[1].split()[0] if os.path.exists(m) else hashlib.md5(('chill-arcade:'+rel).encode()).hexdigest()
    meta='fileFormatVersion: 2\nguid: %s\n'%g+importer(p); open(m,'w',newline='\n').write(meta)
    ent.append((g,rel,meta.encode(),None if os.path.isdir(p) else open(p,'rb').read()))
buf=io.BytesIO()
with tarfile.open(fileobj=buf,mode='w',format=tarfile.USTAR_FORMAT) as t:
    def put(n,b=None):
        i=tarfile.TarInfo(n); i.mtime=T; i.mode=0o777
        if b is None: i.type=tarfile.DIRTYPE; t.addfile(i)
        else: i.size=len(b); t.addfile(i,io.BytesIO(b))
    for g,rel,meta,data in sorted(ent):
        put(g)
        if data is not None: put(g+'/asset',data)
        put(g+'/asset.meta',meta); put(g+'/pathname',rel.encode())
with open(os.path.join(B,'ChillArcade.unitypackage'),'wb') as f:
    with gzip.GzipFile('archtemp.tar','wb',9,f,T) as z: z.write(buf.getvalue())
with zipfile.ZipFile(os.path.join(B,'ChillArcade_manual.zip'),'w',zipfile.ZIP_DEFLATED) as z:   # Assets に直接入れる用
    top=os.path.join(B,'Assets'); 
    for p in items:
        if os.path.isfile(p): z.write(p,os.path.relpath(p,top))
        z.write(p+'.meta',os.path.relpath(p+'.meta',top))
print(len(ent),'items')
