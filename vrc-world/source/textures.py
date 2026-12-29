"""タイル可能なテクスチャと環境音を生成する。 python3 textures.py"""
import numpy as np, os, wave, subprocess
from PIL import Image
from scipy.ndimage import gaussian_filter
A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','Assets','ChillArcade')
T=os.path.join(A,'Textures'); rng=np.random.default_rng(7)
def save(n,a): Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).save(os.path.join(T,n+'.png'))
def noise(h,w,sy,sx):
    n=gaussian_filter(rng.standard_normal((h,w)),(sy,sx),mode='wrap'); return n/n.std()
def normal(n,h,s):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s; dy=(np.roll(h,1,0)-np.roll(h,-1,0))*s   # +Y up (OpenGL/Unity)
    v=np.dstack([-dx,-dy,np.ones_like(h)]); v/=np.linalg.norm(v,axis=2,keepdims=True); save(n+'_N',v*.5+.5)
def tint(g,c0,c1): return np.array(c0)*(1-g[...,None])+np.array(c1)*g[...,None]
S=1024
# 床板: 2m角に10枚、継ぎ目をずらす
planks=8; pw=S//planks; tone=np.zeros((S,S)); gap=np.ones((S,S))
for i in range(planks):
    off=int(rng.integers(0,S)); a,b=rng.uniform(.2,.9,2)
    row=np.where(((np.arange(S)+off)%S)<S//2,a,b); tone[i*pw:(i+1)*pw]=row
    gap[i*pw:i*pw+3]=0
    for e in (off,off+S//2): gap[i*pw:(i+1)*pw,[(-e+k)%S for k in range(2)]]=0
grain=noise(S,S,1.2,60)*.5+noise(S,S,5,160)*.5
g=np.clip(tone*.6+.2+grain*.1,0,1)
save('WoodFloor',tint(g,(.20,.115,.065),(.46,.29,.175))*(.35+.65*gap)[...,None])
normal('WoodFloor',gaussian_filter(gap,1,mode='wrap')*1.0+grain*.03,1.6)
g=np.clip(.5+grain*.17,0,1); save('Wood',tint(g,(.24,.14,.08),(.50,.32,.19)))
# 布: 綾織り
y,x=np.mgrid[0:512,0:512]
w=(np.sin(2*np.pi*(x+y)/8)*.5+.5)*.6+(np.sin(2*np.pi*(x-y)/16)*.5+.5)*.4
n=noise(512,512,1,1)*.06+noise(512,512,14,14)*.05
save('Fabric',np.repeat((.72+.2*w+n)[...,None],3,2)); normal('Fabric',w+n,1.0)
# 塗り壁
p=noise(S,S,3,3)*.25+noise(S,S,14,14)*.4+noise(S,S,50,50)*.5
save('Plaster',np.repeat((.86+p*.03)[...,None],3,2)); normal('Plaster',p,.35)
# ラグ
r=noise(512,512,1.5,1.5); save('Rug',np.repeat(np.clip(.78+r*.1+noise(512,512,30,30)*.04,0,1)[...,None],3,2)); normal('Rug',gaussian_filter(r,.8,mode='wrap'),.9)
# 夜のビル窓: 16x32窓 / 48m x 96m
def city(name,p_on,seed):
    r=np.random.default_rng(seed); im=np.zeros((1024,512,3)); im[:]=(.045,.052,.085)
    cols=[(1,.72,.38),(1,.84,.6),(.75,.88,1),(1,.6,.3)]
    for j in range(32):
        band=r.random()<.12
        for i in range(16):
            on=r.random()<(p_on*2.2 if band else p_on); c=np.array(cols[r.choice(4,p=[.45,.3,.15,.1])])
            v=c*r.uniform(.25,1) if on else np.array((.085,.10,.15))
            im[j*32+9:j*32+25,i*32+5:i*32+27]=v*np.linspace(1,.7,16)[:,None,None]
    save(name,im)
city('CityA',.42,1); city('CityB',.27,2)
# 夜空
h,w=512,2048; yy=np.linspace(1,0,h)[:,None]
g=np.exp(-yy*4.2); sky=np.array((.040,.055,.115))+g[...,None]*np.array((.26,.19,.28))
sky=np.repeat(sky,w,1); cl=gaussian_filter(rng.standard_normal((h,w)),(18,70),mode=('nearest','wrap')); cl=np.clip(cl/cl.std()*.5+.3,0,1.6)
sky*= (1+cl*.7*np.exp(-yy*1.5))[...,None]; save('NightSky',sky+rng.uniform(-.5,.5,sky.shape)/255)
# 窓ガラスの雨粒 (RGBA)
R=1024; a=np.zeros((R,R)); yy,xx=np.mgrid[0:R,0:R]
def drop(cx,cy,rx,ry,s):
    x0=int(rx)+2;y0=int(ry)+2
    ys=np.arange(cy-y0,cy+y0+1);xs=np.arange(cx-x0,cx+x0+1)
    d=((xs[None]-cx)/rx)**2+((ys[:,None]-cy)/ry)**2
    v=np.where(d<1,(.25+.75*np.clip(d,0,1))*s*(1-(ys[:,None]-cy)/ry*-.4),0)
    ix=np.ix_(ys%R,xs%R); a[ix]=np.maximum(a[ix],v)
for _ in range(2600): s=rng.uniform(1,3.2); drop(int(rng.integers(R)),int(rng.integers(R)),s,s*1.15,rng.uniform(.15,.5))
for _ in range(150): s=rng.uniform(3,6); drop(int(rng.integers(R)),int(rng.integers(R)),s,s*1.3,rng.uniform(.3,.6))
for _ in range(34):
    cx=float(rng.integers(R)); cy=int(rng.integers(R)); L=int(rng.integers(120,420))
    for k in range(L):
        cx+=rng.normal(0,.25); c=int(cx); a[(cy-k)%R,[(c+d)%R for d in(-1,0,1)]]=np.maximum(a[(cy-k)%R,[(c+d)%R for d in(-1,0,1)]],.20*(1-k/L))
    drop(int(cx),cy,4,6,.6)
a=gaussian_filter(a,.6,mode='wrap'); rgba=np.dstack([np.full((R,R),.62),np.full((R,R),.70),np.full((R,R),.85),np.clip(a,0,1)]); save('RainGlass',rgba)
# 雨音(室内で聞く、こもった雨)。端をクロスフェードして継ぎ目なしループ
sr=32000; n=sr*24; f=sr*2
def bandnoise(lo,hi,sl,m):
    X=np.fft.rfft(rng.standard_normal(m)); fr=np.fft.rfftfreq(m,1/sr); X*=((fr>lo)&(fr<hi))/np.maximum(fr,lo)**sl
    v=np.fft.irfft(X,m); return v/v.std()
m=n+f; ch=[]
for c in range(2):
    s=bandnoise(60,900,.7,m)*.55+bandnoise(900,7000,.6,m)*.16
    s*=1+.12*bandnoise(.03,.3,0.5,m)
    for t in rng.integers(0,m-2000,900):
        q=np.arange(700); s[t:t+700]+=np.sin(2*np.pi*rng.uniform(700,2600)*q/sr)*np.exp(-q/rng.uniform(40,130))*rng.uniform(.05,.35)
    k=np.linspace(0,1,f); out=s[:n].copy(); out[:f]=s[:f]*np.sqrt(k)+s[n:]*np.sqrt(1-k); ch.append(out)
d=np.stack(ch,1); d=d/np.abs(d).max()*.7
p=os.path.join(A,'Audio','RainLoop.wav')
with wave.open(p,'wb') as o: o.setnchannels(2);o.setsampwidth(2);o.setframerate(sr);o.writeframes((d*32767).astype('<i2').tobytes())
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',p,'-q:a','4',p[:-3]+'ogg'],check=True); os.remove(p)
# ゲームコーナーのカーペット: 昔のゲーセン風の柄を、暗めの色で控えめに
import math
from PIL import ImageDraw
def carpet():
    N=2048; im=Image.new('RGB',(N,N),(47,43,74)); d=ImageDraw.Draw(im); r=np.random.default_rng(21)
    pal=[(92,66,142),(44,98,128),(136,74,104),(134,108,66),(66,72,134)]; placed=[]
    def rot(pts,x,y,s,a): return [(x+s*(p*math.cos(a)-q*math.sin(a)),y+s*(p*math.sin(a)+q*math.cos(a))) for p,q in pts]
    for _ in range(4000):
        if len(placed)>=74: break
        x,y=r.uniform(0,N,2); s=r.uniform(38,74)
        if any(min(abs(x-a),N-abs(x-a))**2+min(abs(y-b),N-abs(y-b))**2<(s+t+26)**2 for a,b,t in placed): continue
        placed.append((x,y,s)); c=pal[r.integers(len(pal))]; a=r.uniform(0,6.28); k=r.integers(5)
        for ox in(-N,0,N):
            for oy in(-N,0,N):
                X,Y=x+ox,y+oy
                if k==0: d.polygon(rot([((1 if i%2==0 else .36)*math.cos(i*math.pi/4),(1 if i%2==0 else .36)*math.sin(i*math.pi/4)) for i in range(8)],X,Y,s*.8,a),fill=c)
                elif k==1: d.ellipse((X-s*.6,Y-s*.6,X+s*.6,Y+s*.6),outline=c,width=13)
                elif k==2: d.line(rot([(-1+i/12,.28*math.sin(i*math.pi/6)) for i in range(25)],X,Y,s,a),fill=c,width=14,joint='curve')
                elif k==3: d.line(rot([(math.cos(i*2.0944),math.sin(i*2.0944)) for i in range(5)],X,Y,s*.7,a),fill=c,width=13,joint='curve')
                else:
                    for q in(-.6,0,.6): d.ellipse([v for p in [rot([(q,0)],X,Y,s,a)[0]] for v in(p[0]-10,p[1]-10,p[0]+10,p[1]+10)],fill=c)
    v=np.asarray(im.resize((1024,1024),Image.LANCZOS)).astype(float)/255; f=noise(1024,1024,1.2,1.2)
    save('ArcadeCarpet',v*(1+.09*f)[...,None]); normal('ArcadeCarpet',gaussian_filter(f,.7,mode='wrap'),.6)
carpet()
