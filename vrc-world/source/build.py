"""部屋のモデルを組み立て、FBX と layout.json を書き出す。
   python3 build.py            … 書き出し
   python3 build.py --render D … D にプレビュー画像も出力
座標はメートル。Blender (x, y, z上) = Unity (x, z, y上)。"""
import bpy, bmesh, math, json, os, sys, random
from mathutils import Vector, Matrix, Euler, Quaternion
HERE=os.path.dirname(os.path.abspath(__file__)); A=os.path.join(HERE,'..','Assets','ChillArcade'); TEX=os.path.join(A,'Textures')
random.seed(11); pi=math.pi
bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------------------------------------------------------------- 寸法
X0,X1,Y0,Y1,H=-8.0,20.0,-5.5,5.5,3.6
PIT=(-6.4,0.4,-1.8,3.4); PD=0.42                 # サンクンリビング
SCREEN=dict(pos=(-3.0,5.36,1.95),scale=1.7)      # YamaPlayer (素の画面は 2.667 x 1.5)
MIRROR=dict(pos=(-2.6,-5.42,1.32),size=(4.0,2.3))
SLOT=(1.2,1.1,2.1)                               # 筐体1台ぶんの 幅・奥行・高さ

# ---------------------------------------------------------------- マテリアル
MATS={}
def mat(n,c,tex=None,tile=1.0,m=0.0,s=0.2,e=None,es=0.0,nrm=0.0,mode='opaque',alpha=1.0,tiley=None):
    MATS[n]=dict(name=n,color=list(c),tex=tex or '',normal=(tex+'_N') if (tex and nrm) else '',normalScale=nrm,tileX=tile,tileY=tiley or tile,
                 metallic=m,smoothness=s,emission=list(e or (0,0,0)),emissionStrength=es,mode=mode,alpha=alpha)
mat('FloorWood',(1,1,1),'WoodFloor',2.0,s=.45,nrm=.6)
mat('Carpet',(1,1,1),'ArcadeCarpet',3.2,s=.04,nrm=.7)
mat('WallWarm',(.50,.41,.34),'Plaster',2.0,s=.08,nrm=.5)
mat('WallNight',(.26,.25,.40),'Plaster',2.0,s=.12,nrm=.5)
mat('Ceiling',(.40,.34,.30),'Plaster',2.0,s=.05,nrm=.4)
mat('Wood',(.95,.85,.76),'Wood',1.2,s=.32)
mat('WoodDark',(.52,.45,.40),'Wood',1.2,s=.35)
mat('Sofa',(.60,.52,.43),'Fabric',.12,s=.05,nrm=.5)
mat('SofaBase',(.30,.25,.21),'Fabric',.12,s=.05,nrm=.5)
mat('FabTerra',(.60,.24,.13),'Fabric',.12,s=.05,nrm=.5)
mat('FabMustard',(.66,.42,.12),'Fabric',.12,s=.05,nrm=.5)
mat('FabTeal',(.08,.27,.30),'Fabric',.12,s=.05,nrm=.5)
mat('Rug',(.74,.67,.57),'Rug',.7,s=.02,nrm=1.0)
mat('Black',(.025,.025,.03),m=.3,s=.5)
mat('Brass',(.80,.55,.26),m=1,s=.68)
mat('Ceramic',(.74,.70,.64),s=.6)
mat('Pot',(.42,.24,.17),'Plaster',1,s=.15)
mat('Soil',(.05,.035,.025),s=.05)
mat('Leaf',(.065,.17,.07),s=.35)
mat('LeafPale',(.16,.27,.12),s=.35)
for i,c in enumerate([(.45,.16,.12),(.12,.22,.30),(.62,.54,.40),(.17,.24,.17),(.55,.36,.13)]): mat('Book%d'%i,c,s=.2)
mat('Paper',(.9,.8,.65),s=.05,e=(1,.62,.32),es=1.25)
mat('Bulb',(1,.9,.7),e=(1,.60,.27),es=9)
mat('Cove',(1,.9,.7),e=(1,.50,.20),es=16)
mat('LedNight',(.6,.6,1),e=(.40,.36,1),es=9)
mat('NeonMoon',(1,.9,.7),e=(1,.70,.34),es=5.0)
mat('NeonWave',(.6,.9,1),e=(.16,.62,1),es=4.0)
mat('NeonPink',(1,.7,.8),e=(1,.26,.50),es=4.0)
mat('VendLight',(.9,.95,1),e=(.72,.86,1),es=1.5)
mat('VendBody',(.62,.64,.68),m=.1,s=.55)
mat('Beacon',(1,.1,.1),e=(1,.06,.04),es=4)
mat('CityA',(1,1,1),'CityA',32,tiley=64,mode='unlit')
mat('CityB',(1,1,1),'CityB',32,tiley=64,mode='unlit')
mat('NightSky',(1,1,1),'NightSky',1,mode='unlit')
mat('WindowGlass',(.62,.70,.85),'RainGlass',1.6,s=.9,mode='fade')
BM={}
def lin(c): return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in c)
def bmat(n):
    """プレビュー用に Blender 側にも同じマテリアルを作る"""
    if n in BM: return BM[n]
    d=MATS[n]; m=bpy.data.materials.new(n); BM[n]=m; m.use_nodes=True; nt=m.node_tree; b=nt.nodes.get('Principled BSDF')
    col=lin(d['color'])+(1,); t=None
    if d['tex']:
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.join(TEX,d['tex']+'.png'),check_existing=True)
        mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1
        nt.links.new(t.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=col; src=mx.outputs[2]
        nt.links.new(src,b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value=col
    b.inputs['Metallic'].default_value=d['metallic']; b.inputs['Roughness'].default_value=1-d['smoothness']
    if d['normal']:
        i=nt.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(os.path.join(TEX,d['normal']+'.png'),check_existing=True); i.image.colorspace_settings.name='Non-Color'
        nm=nt.nodes.new('ShaderNodeNormalMap'); nm.inputs[0].default_value=d['normalScale']; nt.links.new(i.outputs[0],nm.inputs[1]); nt.links.new(nm.outputs[0],b.inputs['Normal'])
    if d['emissionStrength']:
        b.inputs['Emission Color'].default_value=lin(d['emission'])+(1,); b.inputs['Emission Strength'].default_value=d['emissionStrength']
    if d['mode']=='unlit':
        e=nt.nodes.new('ShaderNodeEmission'); nt.links.new(t.outputs[0],e.inputs[0]); nt.links.new(e.outputs[0],nt.nodes['Material Output'].inputs[0])
    if d['mode']=='fade': nt.links.new(t.outputs[1],b.inputs['Alpha'])
    return m

# ---------------------------------------------------------------- 形状
OBJ={}
class G:
    """1オブジェクトぶんの形を溜めていく"""
    def __init__(s,name): s.bm=bmesh.new(); s.uv=s.bm.loops.layers.uv.new('UVMap'); s.mats=[]; s.name=name; OBJ[name]=s
    def mi(s,m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def add(s,bm,m,M=Matrix(),smooth=False,uv='box'):
        d=MATS[m]; i=s.mi(m); bm.normal_update(); src=bm.loops.layers.uv.active; vm={}
        for v in bm.verts: vm[v]=s.bm.verts.new(M@v.co)
        for f in bm.faces:
            try: nf=s.bm.faces.new([vm[v] for v in f.verts])
            except ValueError: continue
            nf.material_index=i; nf.smooth=smooth; nf.normal_update(); n=nf.normal
            for l,ol in zip(nf.loops,f.loops):
                if uv=='keep' and src: l[s.uv].uv=ol[src].uv; continue
                p=l.vert.co; ax=max(range(3),key=lambda k:abs(n[k]))
                u,v=((p.y,p.z),(p.x,p.z),(p.x,p.y))[ax]
                if uv=='flip': u,v=v,u
                l[s.uv].uv=(u/d['tileX'],v/d['tileY'])
        bm.free(); return s
    def box(s,m,x0,x1,y0,y1,z0,z1,bev=0.0,seg=2,rot=None,uv='box'):
        c=Vector(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
        for v in bm.verts: v.co=Vector((v.co.x*(x1-x0),v.co.y*(y1-y0),v.co.z*(z1-z0)))
        if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=seg,profile=.6,affect='EDGES')
        M=Matrix.Translation(c)@(Euler(rot).to_matrix().to_4x4() if rot else Matrix()); return s.add(bm,m,M,smooth=bool(bev) and seg>1,uv=uv)
    def cyl(s,m,x,y,z0,z1,r,r2=None,n=20,smooth=True):
        bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=r,radius2=r if r2 is None else r2,depth=z1-z0)
        return s.add(bm,m,Matrix.Translation((x,y,(z0+z1)/2)),smooth)
    def ball(s,m,p,r,sz=1.0,u=20,v=12):
        bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=u,v_segments=v,radius=r)
        return s.add(bm,m,Matrix.Translation(p)@Matrix.Diagonal((1,1,sz,1)),True)
    def lathe(s,m,p,prof,n=24,M=Matrix()):
        bm=bmesh.new(); rings=[[bm.verts.new((r*math.cos(2*pi*k/n),r*math.sin(2*pi*k/n),z)) for k in range(n)] for r,z in prof]
        for a,b in zip(rings,rings[1:]):
            for k in range(n): bm.faces.new((a[k],a[(k+1)%n],b[(k+1)%n],b[k]))
        return s.add(bm,m,Matrix.Translation(p)@M,True)
    def tube(s,m,pts,r,n=8):
        bm=bmesh.new(); rings=[]
        for i,p in enumerate(pts):
            t=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(i-1,0)])).normalized(); q=t.to_track_quat('Z','Y')
            rings.append([bm.verts.new(Vector(p)+q@Vector((r*math.cos(2*pi*k/n),r*math.sin(2*pi*k/n),0))) for k in range(n)])
        for a,b in zip(rings,rings[1:]):
            for k in range(n): bm.faces.new((a[k],a[(k+1)%n],b[(k+1)%n],b[k]))
        bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1]); return s.add(bm,m,Matrix(),True)
    def cushion(s,m,p,w,d,t,rot=(0,0,0)):
        """ふっくらしたクッション (w x d、厚み t)"""
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=5,use_grid_fill=True)
        for v in bm.verts:
            x,y,z=v.co; e=max(abs(x),abs(y)); puff=(1-abs(x)**4)*(1-abs(y)**4)
            pin=1-.07*(1-abs(abs(x)-abs(y)))*e**3
            v.co=Vector((x*w/2*pin,y*d/2*pin,z*t/2*(.16+.84*puff**.5)))
        return s.add(bm,m,Matrix.Translation(p)@Euler(rot).to_matrix().to_4x4(),True)
    def quad(s,m,pts,uv=None):
        bm=bmesh.new(); l=bm.loops.layers.uv.new('u'); f=bm.faces.new([bm.verts.new(p) for p in pts])
        for a,q in zip(f.loops,uv or [(0,0),(1,0),(1,1),(0,1)]): a[l].uv=q
        return s.add(bm,m,uv='keep' if uv else 'box')
    def leaf(s,m,base,yaw,L,w,rise,droop):
        """反った葉。Standard シェーダー用に裏面も張る"""
        bm=bmesh.new(); N=5; row=[]; d=Vector((math.cos(yaw),math.sin(yaw),0)); q=Vector((-d.y,d.x,0))
        for i in range(N+1):
            t=i/N; c=Vector(base)+d*(L*t*math.cos(rise))+Vector((0,0,L*(t*math.sin(rise)-droop*t*t))); ww=w*math.sin(pi*min(1,.08+t*.92))**.8
            row.append((c-q*ww,c+Vector((0,0,-.12*ww)),c+q*ww))
        for side in (1,-1):
            vs=[[bm.verts.new(p+Vector((0,0,.0015*side))) for p in r] for r in row]
            for a,b in zip(vs,vs[1:]):
                for k in range(2):
                    f=[a[k],b[k],b[k+1],a[k+1]]; bm.faces.new(f if side<0 else f[::-1])
        return s.add(bm,m,Matrix(),True)
    def finish(s):
        me=bpy.data.meshes.new(s.name); s.bm.to_mesh(me); s.bm.free()
        for m in s.mats: me.materials.append(bmat(m))
        o=bpy.data.objects.new(s.name,me); bpy.context.scene.collection.objects.link(o); s.o=o; return o

COL=[]   # 当たり判定(箱)。床・壁・大きな家具だけ。植木鉢や小物には付けない
# x0,x1,y0,y1,z0,z1
def col(*b): COL.append(b)

# ---------------------------------------------------------------- 建物
s=G('Struct_Floor'); AX=1.7   # AX から右がゲームコーナー
a,b,c,d=PIT
HX=9.0       # HX から右は南の壁際までカーペット(ゲームホール)
for r in ((X0,a,Y0,Y1),(b,AX,Y0,Y1),(a,b,Y0,c),(a,b,d,Y1),(AX,HX,Y0,-3.0)): s.box('FloorWood',*r,-.2,0)
for r in ((X0,a,Y0,Y1),(b,X1,Y0,Y1),(a,b,Y0,c),(a,b,d,Y1)): col(*r,-.2,0)
s.box('FloorWood',a,b,c,d,-PD-.2,-PD); col(a,b,c,d,-PD-.2,-PD)
for r in ((a-.02,a+.008,c+.008,d-.008),(b-.008,b+.02,c+.008,d-.008),(a-.02,b+.02,c-.02,c+.008),(a-.02,b+.02,d-.008,d+.02)): s.box('WoodDark',*r,-PD-.01,-.004)
FA=(AX,X1,Y0,Y1)
g=G('Struct_FloorArcade'); g.box('Carpet',AX,HX,-3.0,Y1,-.2,0).box('Carpet',HX,X1,Y0,Y1,-.2,0)
g.box('Brass',AX+.012,HX-.012,-3.012,-2.988,-.01,.006).box('Brass',AX-.012,AX+.012,-3.012,Y1-.03,-.01,.006).box('Brass',HX-.012,HX+.012,Y0+.03,-2.988,-.01,.006)

w=G('Struct_Walls'); T=.2
Z=-.21      # 壁は床より下まで伸ばし、天井に食い込ませて端の面が重ならないようにする
w.box('WallWarm',X0,AX,Y1,Y1+T,Z,H+.05); w.box('WallNight',AX,X1+T,Y1,Y1+T,Z,H+.05)
w.box('WallNight',X1,X1+T,Y0,Y1,Z,H+.05); w.box('WallWarm',X0,3.4,Y0-T,Y0,Z,H+.05); w.box('WallNight',3.4,X1+T,Y0-T,Y0,Z,H+.05)
w.box('WallWarm',X0-T,X0,Y0-T,Y1+T,Z,.38); w.box('WallWarm',X0-T,X0,Y0-T,Y1+T,3.05,H+.05)
for y in (Y0,Y1): w.box('WallWarm',X0-T,X0,y-.2,y+.2,.38,3.05)
for r in ((X0,3.4,Y0,Y0+.02),(X0,AX,Y1-.02,Y1)): w.box('WoodDark',*r,0,.09)
for r in ((X0-T,X1+T,Y1,Y1+T),(X1,X1+T,Y0,Y1),(X0-T,X1+T,Y0-T,Y0),(X0-T,X0,Y0,Y1)): col(*r,-.2,H)
k=G('Struct_Ceiling'); k.box('Ceiling',X0-T+.02,X1+T-.02,Y0-T+.02,Y1+T-.02,H,H+.15); col(X0-T,X1+T,Y0-T,Y1+T,H,H+.15)
sx0,sx1,sy0,sy1=-6.7,.7,-2.1,3.7
k.box('Ceiling',sx0,sx1,sy0,sy1,3.36,3.42)                      # 間接照明の折り下げ天井
for i in range(9): x=sx0+.35+i*(sx1-sx0-.7)/8; k.box('WoodDark',x-.03,x+.03,sy0+.1,sy1-.1,3.31,3.36)
cv=G('Glow_Cove')
for r in ((sx0+.12,sx1-.12,sy0+.12,sy0+.16),(sx0+.12,sx1-.12,sy1-.16,sy1-.12),(sx0+.12,sx0+.16,sy0+.16,sy1-.16),(sx1-.16,sx1-.12,sy0+.16,sy1-.16)): cv.box('Cove',*r,3.42,3.46)

# ---- 窓と夜景
f=G('Window_Frame'); f.box('WoodDark',X0-.12,X0+.10,Y0+.201,Y1-.201,.37,.43)
f.box('Black',X0-.12,X0-.04,Y0+.201,Y1-.201,2.97,3.06)
for i in range(6): y=Y0+.235+i*(Y1-Y0-.47)/5; f.box('Black',X0-.118,X0-.042,y-.03,y+.03,.42,2.98)
G('Window_Glass').quad('WindowGlass',[(X0-.08,Y1,.4),(X0-.08,Y0,.4),(X0-.08,Y0,3.0),(X0-.08,Y1,3.0)],[(0,0),(6.9,0),(6.9,1.62),(0,1.62)])
ct=G('Outside_City'); ROOFS=[]; rnd=random.Random(5)
for row,(dist,n,lo,hi) in enumerate(((30,9,-26,-7),(52,12,-18,10),(82,15,-8,24))):
    for i in range(n):
        y=(i-(n-1)/2)*(12.5+row*2.2)+rnd.uniform(-2.5,2.5); x=-dist-rnd.uniform(0,13); wd,dp=rnd.uniform(8,13)+row,rnd.uniform(8,14); top=rnd.uniform(lo,hi)
        m=rnd.choice(('CityA','CityB')); q=lambda v,t:round(v/t)*t; wd,dp=q(wd,2)/2,q(dp,2)/2; top=q(top,2)+i*.45+row*.15; x,y=q(x,3)+i*.4,q(y,3)
        while any(abs(x-X)<dp+D_ and abs(y-Y)<wd+W_ and abs(top-Z)<.9 for X,Y,D_,W_,Z in ROOFS): top+=.45   # 重なるビルは屋上の高さをずらす
        ROOFS.append((x,y,dp,wd,top))
        bm=bmesh.new(); L=bm.loops.layers.uv.new('u'); ou=rnd.randrange(16)/16
        P=[(x+dp,y+wd),(x+dp,y-wd),(x-dp,y-wd),(x-dp,y+wd)]
        for (p,r) in ((0,1),(1,2),(3,0)):
            u0=ou; u1=ou+math.dist(P[p],P[r])/32; f_=bm.faces.new([bm.verts.new((*P[r],-60)),bm.verts.new((*P[p],-60)),bm.verts.new((*P[p],top)),bm.verts.new((*P[r],top))])
            for l,uv in zip(f_.loops,((u0,-60/64),(u1,-60/64),(u1,top/64),(u0,top/64))): l[L].uv=uv
        ct.add(bm,m,uv='keep'); ct.box('Black',x-dp,x+dp,y-wd,y+wd,top,top+.3)
        if top>2 and rnd.random()<.75: ct.box('Black',x-.1,x+.1,y-.1,y+.1,top-1,top+3.5); ct.ball('Beacon',(x,y,top+3.6),.28,u=8,v=6)
sk=bmesh.new(); L=sk.loops.layers.uv.new('u'); N=32; R=130
for i in range(N):
    t0,t1=[pi/2-.35+(pi+.7)*j/N for j in(i,i+1)]; P=[(R*math.cos(t),R*math.sin(t)) for t in(t0,t1)]
    fc=sk.faces.new([sk.verts.new((*P[1],-60)),sk.verts.new((*P[0],-60)),sk.verts.new((*P[0],75)),sk.verts.new((*P[1],75))])
    for l,uv in zip(fc.loops,(((i+1)/N,-.42),(i/N,-.42),(i/N,.98),((i+1)/N,.98))): l[L].uv=(uv[0],max(uv[1],.004))
G('Outside_Sky').add(sk,'NightSky',uv='keep')

# ---------------------------------------------------------------- サンクンリビング
sf=G('Lounge_Sofa'); D=1.0; BK=.26; st0=2.0   # st0 より奥(画面側)は出入り口の段差
sf.box('SofaBase',a,a+D,c,d-.0,-PD,-.14,.02); sf.box('SofaBase',b-D,b,c,st0,-PD,-.14,.02); sf.box('SofaBase',a+D,b-D,c,c+D,-PD,-.14,.02)
def seats(axis,fix0,fix1,p0,p1,n):
    for i in range(n):
        q0=p0+(p1-p0)*i/n+.008; q1=p0+(p1-p0)*(i+1)/n-.008
        sf.box('Sofa',*((fix0,fix1,q0,q1) if axis=='y' else (q0,q1,fix0,fix1)),-.15,.05,.055,3)
seats('y',a+.02,a+D,c+D,d-.02,4); seats('y',b-D,b-.02,c+D,st0-.02,3); seats('x',c+.02,c+D,a+.02,b-.02,7)
def backs(axis,q,s_,p0,p1,n):
    for i in range(n):
        q0=p0+(p1-p0)*i/n+.01; q1=p0+(p1-p0)*(i+1)/n-.01; r=.13*s_
        cx=(q+BK/2*s_,(q0+q1)/2) if axis=='y' else ((q0+q1)/2,q+BK/2*s_); hw=(q1-q0)/2
        e=(BK/2,hw) if axis=='y' else (hw,BK/2)
        sf.box('Sofa',cx[0]-e[0],cx[0]+e[0],cx[1]-e[1],cx[1]+e[1],.04,.47,.075,3,rot=(0,-r,0) if axis=='y' else (r,0,0))
backs('y',a+.02,1,c+.1,d-.02,5); backs('y',b-.02,-1,c+.1,st0-.02,4); backs('x',c+.02,1,a+.3,b-.3,6)
for m,p,sz,r in (('FabTerra',(-5.88,2.6),.46,(1.25,0,1.45)),('FabTeal',(-5.92,2.15),.42,(1.2,0,1.75)),('FabMustard',(-5.72,-1.14),.46,(1.2,0,.7+pi)),
                 ('FabTerra',(-2.35,-1.33),.44,(1.22,0,pi+.1)),('FabTeal',(-1.95,-1.28),.40,(1.15,0,pi-.2)),('FabMustard',(-.12,1.45),.46,(1.22,0,-1.5)),('FabTeal',(-.27,-1.13),.44,(1.2,0,-.75-pi))):
    sf.cushion(m,(*p,.05+sz*.46),sz,sz,.19,r)
# 膝掛け
for i in range(1): sf.box('FabTeal',-4.62,-3.98,c+.30,c+D+.012,.047,.062,.006,1).box('FabTeal',-4.62,-3.98,c+D+.002,c+D+.018,-.30,.055,.006,1)
stp=G('Lounge_Steps')
stp.box('FloorWood',b-.65,b-.009,st0+.012,d-.009,-PD-.01,-PD/2,.012,1); stp.box('SofaBase',b-1.0,b-.01,st0-.004,st0+.03,-PD-.01,.04,.01,1)
stp.box('FloorWood',a+D+.002,b-.645,d-.42,d-.009,-PD-.01,-PD/2-.003,.012,1)
stp.box('Brass',b-.66,b-.645,st0+.032,d-.445,-PD/2-.012,-PD/2+.003); stp.box('Brass',a+D+.004,b-.65,d-.43,d-.415,-PD/2-.012,-PD/2+.003)
col(a,a+D,c,d,-PD,.03); col(b-D,b,c,st0,-PD,.03); col(a,b,c,c+D,-PD,.03)
col(a,a+BK,c,d,0,.45); col(b-BK,b,c,st0,0,.45); col(a,b,c,c+BK,0,.45)
RAMP=[((b-.95,st0,-PD),(b+.02,d,0),'x'),((a+D,d-.80,-PD),(b,d+.02,0),'y')]
rg=G('Lounge_Rug')
bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
for v in bm.verts: v.co=Vector((v.co.x*3.7,v.co.y*2.55,v.co.z*.025))
bmesh.ops.bevel(bm,geom=[e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z)>.01],offset=.5,segments=8,profile=.5,affect='EDGES'); rg.add(bm,'Rug',Matrix.Translation((-3,.85,-PD+.0125)))
tb=G('Lounge_Table'); tx,ty=-3.0,.75; tz=-PD+.36
tb.lathe('Wood',(tx,ty,tz),[(0,-.045),(.62,-.045),(.66,-.03),(.67,-.012),(.655,0),(0,0)],40)
for i in range(3): t=i*2*pi/3+.4; tb.tube('WoodDark',[(tx+.42*math.cos(t),ty+.42*math.sin(t),tz-.03),(tx+.52*math.cos(t),ty+.52*math.sin(t),-PD+.02)],.028)
col(tx-.5,tx+.5,ty-.5,ty+.5,-PD,tz)
def mug(g,m,x,y,z,yaw=0):
    g.lathe(m,(x,y,z),[(0,.004),(.034,0),(.040,.012),(.041,.085),(.036,.085),(.034,.02),(0,.016)],16)
    g.tube(m,[(x+math.cos(yaw)*(.040+.026*math.sin(t)),y+math.sin(yaw)*(.040+.026*math.sin(t)),z+.045+.026*math.cos(t)) for t in [pi*i/6 for i in range(7)]],.0055,6)
mug(tb,'Ceramic',tx-.33,ty-.2,tz,2.4); mug(tb,'FabTeal',tx+.30,ty-.28,tz,-.6)
tb.lathe('Ceramic',(tx+.05,ty+.22,tz),[(0,.01),(.07,0),(.13,.05),(.135,.055),(.12,.05),(.06,.014),(0,.014)],20)
for i in range(6): tb.ball(('FabMustard','FabTerra','LeafPale')[i%3],(tx+.05+.055*math.cos(i*1.1),ty+.22+.055*math.sin(i*1.1),tz+.045),.034,u=10,v=7)
tb.box('Book1',tx-.16,tx+.08,ty-.42,ty-.25,tz,tz+.022,.003,1,rot=(0,0,.25)); tb.box('Book2',tx-.13,tx+.07,ty-.40,ty-.25,tz+.022,tz+.04,.003,1,rot=(0,0,.05))
def candle(g,x,y,z): g.lathe('Paper',(x,y,z),[(0,.0),(.036,0),(.038,.07),(.033,.07),(.03,.045),(0,.045)],16); g.ball('Bulb',(x,y,z+.06),.011,1.7,8,6)
candle(tb,tx+.36,ty+.12,tz); candle(tb,tx+.27,ty+.27,tz)

# ---- スクリーン壁
sc=G('Lounge_ScreenWall'); sw,sh=8/3*SCREEN['scale'],1.5*SCREEN['scale']; cx,_,cz=SCREEN['pos']; x0,x1=cx-sw/2,cx+sw/2; z0,z1=cz-sh/2,cz+sh/2
sc.box('Black',x0-.05,x1+.05,Y1-.115,Y1-.05,z0-.05,z1+.05,.008,1)
for sgn in(-1,1):
    e=x0-.05 if sgn<0 else x1+.05
    for i in range(9): x=e+sgn*(.19+i*.115); sc.box('Wood',x-.03,x+.03,Y1-.05,Y1,.09,H-.02,.004,1,uv='flip')
sc.box('Wood',cx-2.5,cx+2.5,Y1-.48,Y1-.06,.12,.46,.014,2)
for i in range(4): x=cx-2.46+i*1.235; sc.box('WoodDark',x,x+1.215,Y1-.492,Y1-.478,.15,.43,.004,1)
for x in(cx-2.2,cx+2.2): sc.box('Black',x-.03,x+.03,Y1-.40,Y1-.12,0,.12)
for x in(cx-2.05,cx+2.05): sc.box('Black',x-.11,x+.11,Y1-.36,Y1-.14,.46,.62,.012,2)
col(cx-2.5,cx+2.5,Y1-.48,Y1,0,.46)
gl=G('Glow_Screen')
for r in ((x0-.02,x0,z0,z1),(x1,x1+.02,z0,z1)): gl.box('Cove',r[0],r[1],Y1-.045,Y1-.01,r[2],r[3])

# ---------------------------------------------------------------- 窓辺
nk=G('Nook_Bench'); by0,by1=Y0+.02,-2.5
nk.box('Wood',X0+.10,X0+.82,by0,by1,.05,.36,.012,2).box('Black',X0+.14,X0+.74,by0+.04,by1-.04,0,.05)
for i in range(2): y=by0+.02+i*(by1-by0-.04)/2; nk.box('Sofa',X0+.11,X0+.81,y+.006,y+(by1-by0-.04)/2-.006,.36,.47,.04,3)
nk.cushion('FabMustard',(X0+.36,by0+.24,.70),.48,.48,.2,(1.2,0,pi-.1)); nk.cushion('FabTeal',(X0+.62,by0+.50,.66),.42,.42,.18,(1.05,0,pi+.35))
col(X0,X0+.82,by0,by1,0,.45)
def beanbag(n,m,x,y,yaw):
    """背もたれ側が高い、くたっとしたビーズソファ"""
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=20,radius=1)
    for v in bm.verts:
        X,Y,Z=v.co; wob=1+.025*math.sin(6*math.atan2(Y,X)+Z*3)
        flat=1-.35*max(0,Z)**2                                  # 上に行くほど細い
        px,py=X*.52*wob*flat,Y*.50*wob*flat; pz=.30+Z*(.30 if Z<0 else .24)
        bk=max(0,-X-.05)*max(0,Z+.25)
        pz+=bk*.50; px-=bk*.10                                  # 背もたれを立ち上げ
        pz-=.10*math.exp(-((X-.25)**2+Y*Y)*3.2)*max(0,Z)        # 座面のくぼみ
        v.co=Vector((px,py,max(pz,.006)))
    G(n).add(bm,m,Matrix.Translation((x,y,0))@Matrix.Rotation(yaw,4,'Z'),True); col(x-.36,x+.36,y-.36,y+.36,0,.30)
BEANS=[(-6.05,-3.45,2.75),(-5.65,-4.62,2.35)]
beanbag('Nook_BeanbagA','FabTerra',*BEANS[0]); beanbag('Nook_BeanbagB','FabTeal',*BEANS[1])
nt=G('Nook_Lamps')
for x,y,z,r in((-7.35,-4.6,2.62,.24),(-6.85,-4.95,2.25,.17),(-6.75,-4.25,2.88,.14)):
    nt.ball('Paper',(x,y,z),r,.88,24,14); nt.tube('Black',[(x,y,z+r*.86),(x,y,H)],.005,6); nt.cyl('Black',x,y,z+r*.83,z+r*.9,.03,n=12)
nt.lathe('WoodDark',(-6.72,-4.02,0),[(0,.40),(.20,.40),(.205,.41),(.20,.425),(0,.425)],24).cyl('Black',-6.72,-4.02,.02,.4,.014,n=8).cyl('Black',-6.72,-4.02,0,.02,.13,n=20)
mug(nt,'Ceramic',-6.78,-3.98,.425,1); candle(nt,-6.64,-4.07,.425)
# 窓上のストリングライト
sl=G('Glow_String'); pts=[]
for i in range(5):
    for j in range(12): t=j/12; pts.append((X0+.09,Y0+.2+(i+t)*(Y1-Y0-.4)/5,2.93-.32*math.sin(pi*t)))
pts.append((X0+.09,Y1-.2,2.93)); sl.tube('Black',pts,.006,5)
for i in range(3,len(pts)-1,4): p=pts[i]; sl.cyl('Black',p[0],p[1],p[2]-.04,p[2],.011,n=8); sl.ball('Bulb',(p[0],p[1],p[2]-.062),.025,1.25,10,8)

# ---------------------------------------------------------------- 南側: 棚・鏡・カウンター・扉
bs=G('South_Shelf'); bx0,bx1=X0+3.0,X0+3.0+.0
mf=G('South_MirrorFrame'); mx,my,mz=MIRROR['pos']; mw,mh=MIRROR['size']; fr=.06
for r in ((mx-mw/2-fr,mx+mw/2+fr,mz+mh/2,mz+mh/2+fr),(mx-mw/2-fr,mx+mw/2+fr,mz-mh/2-fr,mz-mh/2),(mx-mw/2-fr,mx-mw/2,mz-mh/2,mz+mh/2),(mx+mw/2,mx+mw/2+fr,mz-mh/2,mz+mh/2)):
    mf.box('Wood',r[0],r[1],Y0,Y0+.10,r[2],r[3],.008,1)
mf.box('WallWarm',mx-mw/2,mx+mw/2,Y0,Y0+.03,mz-mh/2,mz+mh/2)
q0,q1=.65,3.25      # カウンター
bs.box('Wood',q0,q1,Y0+.02,Y0+.50,.86,.90,.008,1).box('WoodDark',q0+.03,q1-.03,Y0+.02,Y0+.46,.08,.86,.006,1).box('Black',q0+.06,q1-.06,Y0+.05,Y0+.42,0,.08)
for i in range(4): x=q0+.05+i*(q1-q0-.1)/4; bs.box('Wood',x+.01,x+(q1-q0-.1)/4-.01,Y0+.455,Y0+.475,.11,.84,.005,1); bs.box('Brass',x+.27,x+.37,Y0+.475,Y0+.49,.76,.772)
col(q0,q1,Y0,Y0+.5,0,.9)
for z in(1.45,1.90,2.35):
    bs.box('Wood',q0,q1,Y0,Y0+.27,z,z+.03,.005,1)
    for x in(q0+.3,q1-.3): bs.box('Brass',x-.008,x+.008,Y0,Y0+.24,z-.012,z)
r=random.Random(3)
def books(x,z,n):
    for i in range(n):
        w_=r.uniform(.022,.045); h_=r.uniform(.19,.27); bs.box('Book%d'%r.randrange(5),x,x+w_-.002,Y0+.03,Y0+.03+r.uniform(.13,.18),z,z+h_,.003,1); x+=w_
    bs.box('Book%d'%r.randrange(5),x+.035,x+.06,Y0+.04,Y0+.19,z+.004,z+.225,.003,1,rot=(0,.22,0))
books(.72,1.93,13); books(2.3,1.93,17); books(1.55,2.38,15); books(2.62,1.48,9)
for i in range(5): mug(bs,('Ceramic','FabTerra','Ceramic','FabMustard','FabTeal')[i],.85+i*.15,Y0+.14,1.48,.5+i)
bs.lathe('Black',(1.0,Y0+.27,.90),[(0,0),(.085,0),(.10,.03),(.085,.13),(.05,.17),(.045,.175),(0,.185)],20).tube('Wood',[(1.0,Y0+.27-.09,1.03),(1.0,Y0+.27-.12,1.13),(1.0,Y0+.27+.0,1.17),(1.0,Y0+.27+.09,1.10)],.009)
bs.box('Wood',2.3,2.72,Y0+.08,Y0+.42,.90,.99,.01,2).cyl('Black',2.47,Y0+.25,.99,1.005,.145,n=32).cyl('FabTerra',2.47,Y0+.25,1.005,1.008,.05,n=20).tube('Brass',[(2.66,Y0+.15,1.03),(2.63,Y0+.30,1.03),(2.54,Y0+.31,1.015)],.006)   # レコードプレーヤー
pn=G('South_Pendants')
for x in(1.3,2.6):
    pn.lathe('Brass',(x,Y0+.62,2.02),[(.16,0),(.155,.03),(.10,.12),(.03,.17),(.02,.2)],24).lathe('Paper',(x,Y0+.62,2.02),[(.02,.165),(.095,.115),(.15,.03),(.152,.004)],24)
    pn.ball('Bulb',(x,Y0+.62,2.07),.035,1,12,8).tube('Black',[(x,Y0+.62,2.2),(x,Y0+.62,H)],.005,6)
dr=G('South_Door'); dx=5.4
dr.box('WoodDark',dx-.53,dx-.45,Y0-.02,Y0+.07,-.01,2.15,.006,1).box('WoodDark',dx+.45,dx+.53,Y0-.02,Y0+.07,-.01,2.15,.006,1).box('WoodDark',dx-.54,dx+.54,Y0-.02,Y0+.08,2.12,2.21,.006,1)
dr.box('Wood',dx-.45,dx+.45,Y0-.01,Y0+.035,.01,2.13,.004,1,uv='flip'); dr.tube('Brass',[(dx+.36,Y0+.075,.85),(dx+.36,Y0+.075,1.25)],.011)
for z in(.88,1.22): dr.tube('Brass',[(dx+.36,Y0+.03,z),(dx+.36,Y0+.075,z)],.008)
dr.box('FabTerra',dx-.62,dx+.62,Y0+.12,Y0+.86,0,.014,.004,1)     # 玄関マット
# 操作ボタンの台座 (ボタン本体は Unity 側で置く)
PANELS=[dict(id='mirror',pos=(-.18,Y0+.03,1.25)),dict(id='light',pos=(4.35,Y0+.03,1.32)),dict(id='rain',pos=(4.35,Y0+.03,1.12))]
pl=G('South_Panels')
for p in PANELS: x,y,z=p['pos']; pl.box('WoodDark',x-.085,x+.085,Y0,Y0+.022,z-.085,z+.085,.008,2)

# ---------------------------------------------------------------- 仕切り格子とゲームコーナー
pt=G('Partition'); pz=.42; py0=.9
pt.box('WoodDark',AX-.16,AX+.16,py0,Y1,0,pz,.01,1).box('Soil',AX-.12,AX+.12,py0+.05,Y1-.05,pz-.02,pz+.004).box('Wood',AX-.05,AX+.05,py0,Y1,H-.07,H)
n=int((Y1-py0)/.155)
for i in range(n+1): y=py0+.03+i*(Y1-py0-.06)/n; pt.box('Wood',AX-.045,AX+.045,y-.018,y+.018,pz,H-.07,.004,1,uv='flip')
col(AX-.16,AX+.16,py0,Y1,0,pz); col(AX-.05,AX+.05,py0,Y1,pz,H)
pf=G('Partition_Leaves'); r=random.Random(9)
for i in range(13):
    y=py0+.2+i*.35; sgn=-1 if i%3 else 1
    for j in range(11): pf.leaf('Leaf' if i%2 else 'LeafPale',(AX+sgn*.075,y+r.uniform(-.07,.07),pz),r.uniform(0,2*pi),r.uniform(.24,.46),r.uniform(.016,.03),r.uniform(.8,1.4),r.uniform(.2,.65))
led=G('Glow_Arcade'); ar=G('Arcade_Trim'); SX=HX+.2    # 北・東・南の壁ぞいの間接照明
led.box('LedNight',AX+.35,X1-.09,Y1-.075,Y1-.045,3.20,3.235).box('LedNight',X1-.075,X1-.045,Y0+.09,Y1-.09,3.20,3.235).box('LedNight',SX+.05,X1-.09,Y0+.045,Y0+.075,3.20,3.235)
led.box('LedNight',AX+.35,X1-.04,Y1-.03,Y1-.01,.02,.045).box('LedNight',X1-.03,X1-.01,Y0+.04,Y1-.04,.02,.045).box('LedNight',SX+.05,X1-.04,Y0+.01,Y0+.03,.02,.045)
for y0_,y1_,l0,l1,xs in((Y1-.16,Y1+.01,Y1-.16,Y1-.14,AX+.3),(Y0-.01,Y0+.16,Y0+.14,Y0+.16,SX)):
    ar.box('Black',xs,X1+.01,y0_,y1_,3.10,3.12).box('Black',xs,X1-.15,l0,l1,3.12,3.26)
ar.box('Black',X1-.16,X1+.01,Y0+.16,Y1-.16,3.10,3.12).box('Black',X1-.16,X1-.14,Y0+.15,Y1-.15,3.12,3.255)
# 中央の島: 背中合わせに並べるための低い壁と、上に吊った光の枠
IX0,IX1=7.95,15.25
sp_=G('Arcade_Island'); sp_.box('WallNight',IX0,IX1,-.05,.05,0,2.15).box('Black',IX0-.03,IX1+.03,-.07,.07,2.13,2.19,.006,1).box('Black',IX0-.02,IX1+.02,-.062,.062,-.01,.08); col(IX0,IX1,-.05,.05,0,2.15)
led.box('LedNight',IX0,IX1,-.012,.012,2.185,2.21)
fx0,fx1,fy=IX0-.35,IX1+.35,1.55
for r in((fx0,fx1,fy-.03,fy+.03),(fx0,fx1,-fy-.03,-fy+.03),(fx0,fx0+.06,-fy+.03,fy-.03),(fx1-.06,fx1,-fy+.03,fy-.03)): sp_.box('Black',*r,3.05,3.11)
for r in((fx0+.02,fx1-.02,fy-.01,fy+.01),(fx0+.02,fx1-.02,-fy-.01,-fy+.01),(fx0+.02,fx0+.04,-fy+.015,fy-.015),(fx1-.04,fx1-.02,-fy+.015,fy-.015)): led.box('LedNight',*r,3.035,3.055)
for x in(fx0+.03,(fx0+fx1)/2,fx1-.03):
    for y in(-fy,fy): sp_.cyl('Black',x,y,3.10,H+.01,.008,n=6)
# 自動販売機
def vending(n,x,m,seed):
    g=G(n); q=random.Random(seed); y0_,y1_=Y0+.02,Y0+.72; f=y1_
    g.box(m,x-.48,x+.48,y0_,y1_,.05,1.86,.018,2).box('Black',x-.45,x+.45,y0_+.03,y1_-.03,-.01,.06)
    g.box('Black',x-.42,x+.42,f-.01,f+.012,.86,1.76,.006,1).box('VendLight',x-.39,x+.39,f+.005,f+.016,.89,1.73)
    for row in range(3):
        z=.92+row*.275; g.box('VendBody',x-.383,x+.383,f+.012,f+.075,z-.018,z-.002)
        for i in range(7):
            m2=q.choice(('FabTerra','FabMustard','FabTeal','Book1','Ceramic','LeafPale')); px=x-.33+i*.11
            g.cyl(m2,px,f+.045,z-.004,z+.135,.027,n=10).cyl('Ceramic',px,f+.045,z+.13,z+.155,.014,n=8); g.box('VendLight',px-.018,px+.018,f+.073,f+.079,z-.0145,z-.0055)
    g.box('Black',x-.30,x+.30,f-.01,f+.014,.22,.44,.006,1).box('Brass',x+.27,x+.33,f-.01,f+.016,.60,.72,.003,1).box('Black',x+.12,x+.22,f-.01,f+.015,.62,.70,.003,1)
    col(x-.48,x+.48,Y0,y1_,0,1.86)
vending('Arcade_VendingA',7.35,'FabTeal',1); vending('Arcade_VendingB',8.37,'VendBody',2)
# ひと休み用のスタンドテーブルとベンチ
hb=G('Arcade_Rest'); hx,hy=5.0,.1
hb.lathe('Wood',(hx,hy,.98),[(0,-.035),(.36,-.035),(.385,-.02),(.39,-.006),(.38,0),(0,0)],36).cyl('Black',hx,hy,.03,.95,.03,n=14).cyl('Black',hx,hy,-.005,.03,.25,n=28); col(hx-.24,hx+.24,hy-.24,hy+.24,0,.98)
candle(hb,hx+.08,hy+.10,.98); mug(hb,'FabTeal',hx-.14,hy-.08,.98,2)
STOOLS=[(hx+.72*math.cos(t),hy+.72*math.sin(t),t+pi) for t in(.6,2.5,4.5)]
for x,y,_ in STOOLS: hb.lathe('FabTerra',(x,y,.66),[(0,-.07),(.15,-.07),(.175,-.05),(.18,-.02),(.16,0),(0,.008)],24).cyl('Black',x,y,.02,.60,.022,n=10).cyl('Black',x,y,-.005,.02,.17,n=24)
hb.box('WoodDark',1.93,2.42,1.45,4.05,.06,.36,.01,1).box('Black',1.98,2.36,1.5,4.0,-.005,.07)
for i in range(3): hb.box('SofaBase',1.92,2.43,1.45+i*2.6/3+.006,1.45+(i+1)*2.6/3-.006,.35,.46,.035,3)
hb.cushion('FabMustard',(2.02,3.72,.68),.42,.42,.17,(1.2,0,1.75)); col(1.92,2.43,1.45,4.05,0,.44)
# 追加のネオン: 東の壁に環のある星、南の壁に流れ星と山なみ
n2=G('Glow_NeonHall'); px,pz=X1-.07,2.62
circ=lambda R,k,a0=0,a1=2*pi:[(R*math.cos(a0+(a1-a0)*i/k),R*math.sin(a0+(a1-a0)*i/k)) for i in range(k+1)]
n2.tube('NeonPink',[(px,.45+u,pz+v) for u,v in circ(.25,28)],.013)
n2.tube('NeonWave',[(px-.03,.45+.46*math.cos(t)*math.cos(.35)-.11*math.sin(t)*math.sin(.35),pz+.46*math.cos(t)*math.sin(.35)+.11*math.sin(t)*math.cos(.35)) for t in [pi-.42+(pi+.84)*i/28 for i in range(29)]],.012)
for u,v,q in((.72,.18,.06),(-.62,-.12,.045),(-.78,.20,.035)): n2.tube('NeonMoon',[(px,.45+u,pz+v-q),(px,.45+u,pz+v+q)],.010); n2.tube('NeonMoon',[(px,.45+u-q,pz+v),(px,.45+u+q,pz+v)],.0095)
sy_=Y0+.07; n2.tube('NeonWave',[(12.4+u,sy_,2.42+v) for u,v in((0,0),(.42,.40),(.62,.20),(.98,.52),(1.5,0))],.012); n2.tube('NeonMoon',[(14.35+u,sy_,2.86+v) for u,v in circ(.085,16)],.011)
n2.tube('NeonPink',[(14.55+i*.06,sy_,2.92+i*.022) for i in range(12)],.010)

ne=G('Glow_Neon'); nx,nz,ny=4.75,2.58,Y1-.07
R1=.30; arc=[]
for i in range(25): t=.62+(2*pi-1.24)*i/24; arc.append((nx-.75+R1*math.cos(t),ny,nz+R1*math.sin(t)))
e0,e1=Vector(arc[0]),Vector(arc[-1]); c2x=nx-.75+.11
rr=math.dist((e0.x,e0.z),(c2x,nz)); an=math.atan2(e0.z-nz,e0.x-c2x); inner=[(c2x+rr*math.cos(t),ny,nz+rr*math.sin(t)) for t in [2*pi-an+(an*2-2*pi)*i/16 for i in range(17)]]
ne.tube('NeonMoon',arc+inner[1:],.013)
for sx,sz_,q in((-.02,.20,.075),(.22,.02,.045)):
    ne.tube('NeonMoon',[(nx+sx,ny,nz+sz_-q),(nx+sx,ny,nz+sz_+q)],.010); ne.tube('NeonMoon',[(nx+sx-q,ny,nz+sz_),(nx+sx+q,ny,nz+sz_)],.010)
for j in range(2): ne.tube('NeonWave',[(nx-.35+i*.045,ny,nz-.20-.11*j+.035*math.sin(i*.045*2*pi/.36+j)) for i in range(31)],.011)
def plant(n,x,y,h,cnt,L,seed,m='Leaf'):
    g=G(n); q=random.Random(seed); g.lathe('Pot',(x,y,0),[(0,0),(.15,0),(.19,.03),(.215,.36),(.20,.37),(.19,.32),(0,.32)],24).lathe('Soil',(x,y,.325),[(.195,0),(.0,.012)],16)
    for i in range(cnt):
        t=i*2.4; hh=q.uniform(.25,1)*h; tip=(x+.10*math.cos(t)*(1.4-hh/h),y+.10*math.sin(t)*(1.4-hh/h),.33+hh)
        g.tube('Leaf',[(x+.03*math.cos(t),y+.03*math.sin(t),.3),tip],.006,5)
        g.leaf(m,tip,t,L*q.uniform(.75,1.1),L*q.uniform(.16,.22),q.uniform(.2,.9),q.uniform(.35,.8))
plant('Plant_Window',-7.45,4.75,1.05,26,.52,1); plant('Plant_Nook',-5.0,-5.12,.75,18,.40,2,'LeafPale'); plant('Plant_Door',6.45,-5.05,.95,24,.46,3); plant('Plant_Lounge',.95,4.95,.95,22,.46,4)

SLOTS=[]
# 1-8 は旧版と同じ並び(東5・北3)。並べ済みの筐体が同じ番号の場所へ付いていく
for i,y in enumerate((-2.55,-1.05,.45,1.95,3.45)): SLOTS.append(dict(pos=(X1-.09-SLOT[1]/2,y,0),dir=(-1,0)))
for i in range(10): SLOTS.append(dict(pos=(3.15+i*1.6,Y1-.09-SLOT[1]/2,0),dir=(0,-1)))
for i in range(6): SLOTS.append(dict(pos=(9.95+i*1.5,Y0+.09+SLOT[1]/2,0),dir=(0,1)))
for sg in(1,-1):
    for i in range(5): SLOTS.append(dict(pos=(8.6+i*1.5,sg*(.09+SLOT[1]/2),0),dir=(0,sg)))

# ---------------------------------------------------------------- ライト (W は Blender 値)
LIGHTS=[
 dict(name='Pit',type='Point',pos=(-3,.8,2.2),w=190,color=(1,.78,.58),range=8,radius=.35),
 dict(name='Table',type='Point',pos=(-2.7,.95,.35),w=13,color=(1,.68,.42),range=3.5,radius=.08,at=.7),
 dict(name='NookLantern',type='Point',pos=(-7.0,-4.55,2.15),w=90,color=(1,.75,.52),range=6,radius=.25),
 dict(name='CounterL',type='Point',pos=(1.3,Y0+.66,1.93),w=50,color=(1,.76,.54),range=5,radius=.08),
 dict(name='CounterR',type='Point',pos=(2.6,Y0+.66,1.93),w=50,color=(1,.76,.54),range=5,radius=.08),
 dict(name='Entrance',type='Point',pos=(5.2,-3.9,2.6),w=95,color=(1,.78,.60),range=7,radius=.25),
 *[dict(name='Arcade%d'%(k+1),type='Point',pos=(*p,2.45),w=w_,color=(.66,.60,1),range=8,radius=.4) for k,(p,w_) in enumerate((((4.9,2.6),145),((6.0,-1.3),110),((9.6,2.9),135),((14.0,2.9),135),((9.9,-2.9),135),((14.3,-2.9),135),((17.7,1.6),120),((17.7,-2.0),120)))],
 dict(name='WindowMoon',type='Point',pos=(-7.4,1.2,2.6),w=36,color=(.60,.72,1),range=6,radius=.5)]
SEATS=[]
def seat(x,y,z,dx,dy): SEATS.append(dict(pos=(x,y,z),dir=(dx,dy)))
for y in(-.2,.9,2.0): seat(a+.66,y,.05,1,0)
for x in(-4.3,-3.0,-1.7): seat(x,c+.66,.05,0,1)
for y in(-.2,.95): seat(b-.66,y,.05,-1,0)
for x,y,t in BEANS: seat(x+.05*math.cos(t),y+.05*math.sin(t),.36,math.cos(t),math.sin(t))
seat(X0+.5,-3.1,.47,1,0)
for x,y,t in STOOLS: seat(x,y,.68,math.cos(t),math.sin(t))
for y in(1.95,2.75): seat(2.2,y,.46,1,0)
SPAWN=dict(pos=(5.4,-4.1,.02),dir=(-.55,1))

# ================================================================ 書き出し
objs=[g.finish() for g in OBJ.values()]
cb=bmesh.new()
def cbox(r):
    x0,x1,y0,y1,z0,z1=r; v=[cb.verts.new(p) for p in((x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1))]
    for f_ in((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)): cb.faces.new([v[i] for i in f_])
for r in COL: cbox(r)
for (p,q,ax) in RAMP:   # 段差はスロープ判定にして引っかからないように
    lo,hi=[(p[0],p[1]),(p[0],q[1])],[(q[0],p[1]),(q[0],q[1])]
    if ax=='y': lo,hi=[(q[0],p[1]),(p[0],p[1])],[(q[0],q[1]),(p[0],q[1])]
    f_=cb.faces.new([cb.verts.new((*hi[0],q[2])),cb.verts.new((*hi[1],q[2])),cb.verts.new((*lo[1],p[2])),cb.verts.new((*lo[0],p[2]))]); f_.normal_update()
    if f_.normal.z<0: f_.normal_flip()
me=bpy.data.meshes.new('Collision'); cb.to_mesh(me); co=bpy.data.objects.new('Collision',me); bpy.context.scene.collection.objects.link(co)
for o in bpy.context.scene.objects: o.select_set(True)
bpy.ops.export_scene.fbx(filepath=os.path.join(A,'Models','ChillArcadeRoom.fbx'),use_selection=True,object_types={'MESH'},axis_forward='Z',axis_up='Y',
    bake_space_transform=True,apply_scale_options='FBX_SCALE_ALL',mesh_smooth_type='FACE',path_mode='STRIP',add_leaf_bones=False,bake_anim=False)
U=lambda p:dict(x=round(p[0],4),y=round(p[2],4),z=round(p[1],4)); yaw=lambda d:round(math.degrees(math.atan2(d[0],d[1])),2)
rgb=lambda c:dict(r=c[0],g=c[1],b=c[2],a=1)
layout=dict(
  materials=[dict(d,color=dict(rgb(d['color']),a=d['alpha']),emission=rgb(d['emission'])) for d in MATS.values()],
  # Unity の Point Light 減衰 1/(1+25 d^2/r^2) に合わせ、距離 at での明るさが揃うよう W を換算
  lights=[dict(name=l['name'],pos=U(l['pos']),color=rgb(l['color']),range=l['range'],intensity=round(l['w']/(4*pi**3*l.get('at',2.2)**2)*(1+25*l.get('at',2.2)**2/l['range']**2),3)) for l in LIGHTS],
  seats=[dict(pos=U(q['pos']),yaw=yaw(q['dir'])) for q in SEATS], slots=[dict(pos=U(q['pos']),yaw=yaw(q['dir'])) for q in SLOTS],
  slotSize=dict(x=SLOT[0],y=SLOT[2],z=SLOT[1]), spawn=dict(pos=U(SPAWN['pos']),yaw=yaw(SPAWN['dir'])),
  screen=dict(pos=U(SCREEN['pos']),yaw=0,scale=SCREEN['scale']), mirror=dict(pos=U(MIRROR['pos']),yaw=180,width=mw,height=mh),
  panels=[dict(id=p['id'],pos=U(p['pos']),yaw=0) for p in PANELS],
  roomMin=U((X0,Y0,-PD)),roomMax=U((X1,Y1,H)),pitMin=U((a,c,-PD)),pitMax=U((b,d,0)),arcadeMin=U((FA[0],FA[2],0)),arcadeMax=U((FA[1],FA[3],H)),arcadeProbe=U((6.6,0,1.7)))
json.dump(layout,open(os.path.join(A,'Editor','layout.json'),'w'),indent=1)
dg=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in objs); print('objects',len(objs),'tris',dg)

# ================================================================ プレビュー
if '--render' in sys.argv:
    out=sys.argv[sys.argv.index('--render')+1]; only=sys.argv[sys.argv.index('--render')+2:]
    co.hide_render=True; S=bpy.context.scene
    for l in LIGHTS:
        L_=bpy.data.lights.new(l['name'],'POINT'); L_.energy=l['w']; L_.color=lin(l['color']); L_.shadow_soft_size=l['radius']
        o=bpy.data.objects.new(l['name'],L_); o.location=l['pos']; o.visible_glossy=False; S.collection.objects.link(o)
    mm=bpy.data.materials.new('PV_Mirror'); mm.use_nodes=True; p=mm.node_tree.nodes['Principled BSDF']; p.inputs['Metallic'].default_value=1; p.inputs['Roughness'].default_value=0; p.inputs['Base Color'].default_value=(.95,.95,.95,1)
    BM['PV_Mirror']=mm; MATS['PV_Mirror']=dict(MATS['Black'])
    pv=G('PV_Mirror'); y=my-0.0; pv.quad('PV_Mirror',[(mx+mw/2,y,mz-mh/2),(mx-mw/2,y,mz-mh/2),(mx-mw/2,y,mz+mh/2),(mx+mw/2,y,mz+mh/2)]); pv.finish()
    mat('PV_Screen',(.02,.02,.02),e=(.30,.34,.62),es=.55); mat('PV_Cab',(.16,.16,.20),s=.4); mat('PV_Cab2',(.05,.05,.07),s=.5); mat('PV_Mon',(.02,.02,.02),e=(.25,.65,.9),es=1.6); mat('PV_Mon2',(.02,.02,.02),e=(.95,.4,.6),es=1.5)
    g=G('PV_Screen'); g.box('PV_Screen',x0,x1,SCREEN['pos'][1]-.01,SCREEN['pos'][1],z0,z1); g.finish()
    if 'nomachines' not in only:
        for i,q in enumerate(SLOTS):
            g=G('PV_Cab%d'%i); g.box('PV_Cab',-.34,.34,-.45,.40,.0,.85,.02,2).box('PV_Cab',-.34,.34,-.05,.40,.85,1.85,.02,2).box('PV_Cab2',-.32,.32,-.42,-.02,.86,.90,.01,1).box('PV_Mon' if i%2 else 'PV_Mon2',-.27,.27,-.06,-.045,1.02,1.45).box('PV_Mon2' if i%2 else 'PV_Mon',-.31,.31,-.14,-.05,1.62,1.80,.01,1)
            o=g.finish(); o.location=q['pos']; o.rotation_euler=(0,0,math.atan2(q['dir'][1],q['dir'][0])+pi/2)
    W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.004,.005,.010,1)
    S.render.engine='CYCLES'; S.cycles.samples=int(os.environ.get('SPP','96')); S.cycles.use_denoising=True; S.cycles.sample_clamp_indirect=4; S.cycles.max_bounces=7
    S.view_settings.view_transform='Standard'; S.view_settings.exposure=float(os.environ.get('EV','0'))
    S.render.resolution_x,S.render.resolution_y=[int(v) for v in os.environ.get('RES','960x540').split('x')]
    cams=dict(spawn=((5.6,-4.7,1.6),(1.2,1.6,1.25),20),lounge=((-3.0,-3.6,1.65),(-3.0,4.5,1.0),20),sofa=((-.35,2.9,1.15),(-7.0,-1.0,.7),19),
              arcade=((3.0,-2.5,1.65),(11.5,2.4,1.2),19),hall=((18.9,-3.6,1.7),(9,.9,1.1),19),aisle=((7.2,3.6,1.6),(17,2.3,1.35),20),south2=((16.8,2.9,1.65),(9,-5.2,1.2),20),south=((-1.4,.6,1.6),(.1,-5.5,1.35),20),nook=((-3.3,-2.6,1.45),(-7.8,-4.7,1.0),21),top=((6,-17,21),(6,-.6,0),34))
    cm=bpy.data.cameras.new('c'); co_=bpy.data.objects.new('c',cm); S.collection.objects.link(co_); S.camera=co_
    for n,(p,t,l) in cams.items():
        if [x for x in only if x!='nomachines'] and n not in only: continue
        co_.location=p; co_.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); cm.lens=l; cm.clip_end=400
        for o in S.objects:
            if o.name in('Struct_Ceiling','Glow_Cove'): o.hide_render=(n=='top')
        S.render.filepath=os.path.join(out,n+'.png'); bpy.ops.render.render(write_still=True)
