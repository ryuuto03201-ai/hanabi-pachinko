"""Assets/ChillArcade を .unitypackage にまとめる。 python3 package.py"""
import os,hashlib,tarfile,io
H=os.path.dirname(os.path.abspath(__file__)); B=os.path.join(H,'..'); items=[]
for d,ds,fs in os.walk(os.path.join(B,'Assets','ChillArcade')):
    ds.sort(); items+= [d]+[os.path.join(d,f) for f in sorted(fs) if not f.endswith('.meta')]
with tarfile.open(os.path.join(B,'ChillArcade.unitypackage'),'w:gz') as t:
    def put(n,b): i=tarfile.TarInfo(n); i.size=len(b); i.mode=0o644; t.addfile(i,io.BytesIO(b))
    for p in items:
        rel=os.path.relpath(p,B).replace(os.sep,'/'); g=hashlib.md5(('chill-arcade:'+rel).encode()).hexdigest()
        meta='fileFormatVersion: 2\nguid: %s\n'%g
        if os.path.isdir(p): meta+='folderAsset: yes\nDefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n'
        m=p+'.meta'
        if not os.path.exists(m): open(m,'w').write(meta)
        meta=open(m).read(); g=meta.split('guid: ')[1].split()[0]
        put(g+'/asset.meta',meta.encode()); put(g+'/pathname',rel.encode())
        if os.path.isfile(p): put(g+'/asset',open(p,'rb').read())
print(len(items),'items')
