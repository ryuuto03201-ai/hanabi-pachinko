// 奥行きのある床と空（WebGL）。使えない端末では単色の床になる
const CAM={s:.5,c:.866,D:800,oy:40}; // 画面への投影：遠いほど小さく、上へ
const proj=(dx,dy)=>{const w=Math.max(90,CAM.D-dy*CAM.s),k=CAM.D/w;return[dx*k,dy*CAM.c*k+CAM.oy,k]};
const WORLD={cv:document.getElementById('gl'),ok:false,w:0,to:0};
{
const g=WORLD.cv.getContext('webgl',{antialias:false,alpha:false,powerPreference:'high-performance'});
const VS='attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}';
const FS=`precision highp float;uniform vec2 R,C;uniform vec4 K;uniform float T,W,B,F,Z;
float h(vec2 p){p=fract(p*vec2(.1031,.1130));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*7.13);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
float ln(float x,float w){return smoothstep(w,0.,abs(x));}
vec3 lounge(vec2 p,float k){vec2 q=p/vec2(150.,38.);float r=floor(q.y);q.x+=h(vec2(r,3.))*3.;vec2 i=vec2(floor(q.x),r),f=fract(q);float gr=n(vec2(p.x*.03+h(i)*90.,p.y*.55));vec3 c=mix(vec3(.30,.12,.11),vec3(.56,.26,.17),h(i)*.55+gr*.45);float e=min(min(f.x*150.,(1.-f.x)*150.),min(f.y,1.-f.y)*38.);c*=.45+.55*smoothstep(0.,3.,e);c+=.16*ln(f.y*38.-3.,2.);
 vec2 u=mod(p+300.,1100.)-550.;float d=length(u);float rug=smoothstep(232.,228.,d);vec3 rc=mix(vec3(.10,.38,.42),vec3(.96,.43,.35),step(.5,fract(d/58.)));rc=mix(rc,vec3(1.,.86,.5),ln(mod(d,58.)-29.,3.));c=mix(c*(1.-.45*smoothstep(262.,232.,d)*(1.-rug)),rc*(.72+.28*n(p*.4)),rug);return c;}
vec3 sea(vec2 p){float a=n(p*.012),b=n(p*.045+7.);vec3 c=mix(vec3(.02,.24,.34),vec3(.13,.55,.56),a*.7+b*.3);c*=.82+.18*sin(p.y*.09+n(p*.02)*9.);vec2 q=p*.021;float v=0.;for(int i=0;i<3;i++){float t=T*.7*(1.+float(i)*.2);q+=vec2(cos(t+q.y*1.6),sin(t*.9+q.x*1.4))*.55;v+=abs(1./(sin(q.x+t)*7.+cos(q.y-t)*7.+.001));}c+=vec3(.55,1.,.9)*min(v*.13,.42);return c;}
vec3 club(vec2 p){vec2 q=p/70.,i=floor(q),f=fract(q);float e=min(min(f.x,1.-f.x),min(f.y,1.-f.y)),s=floor(T*2.4),r=h(i+s*vec2(3.7,1.3)),r2=h(i+(s+1.)*vec2(3.7,1.3));r=mix(r,r2,smoothstep(.6,1.,fract(T*2.4)));vec3 a=r<.33?vec3(1.,.25,.42):r<.66?vec3(.1,.85,.95):vec3(1.,.82,.2);float on=step(.52,h(i*1.7+floor(T*1.2)));vec3 c=vec3(.035,.03,.06)+a*on*(.20+.36*B)*(1.-length(f-.5)*.9);c+=a*.5*ln(e-.02,.03)*(.25+on);c*=.35+.65*smoothstep(0.,.05,e);return c;}
void main(){vec2 s=(gl_FragCoord.xy-.5*R)/Z;s.y=-s.y-K.w;float d=K.y*K.z+K.x*s.y;vec3 sk0=mix(vec3(1.,.55,.38),vec3(.16,.13,.30),clamp((-s.y-K.y*K.z/max(K.x,.01))/420.,0.,1.)),sk1=vec3(.05,.42,.52),sk2=vec3(.20,.03,.16);float w1=clamp(W,0.,1.),w2=clamp(W-1.,0.,1.);vec3 sky=mix(mix(sk0,sk1,w1),sk2,w2),c;
 float hz=-s.y-K.y*K.z/max(K.x,.01);
 if(d<=1.){vec2 q=vec2(s.x,hz);float sun=length(q-vec2(-90.,70.));c=sky+vec3(1.,.75,.4)*(1.-w1)*(smoothstep(46.,43.,sun)+.5*exp(-sun*.016));float cl=n(vec2(q.x*.011+T*.02,q.y*.035));c=mix(c,vec3(1.,.72,.62),smoothstep(.55,.85,cl)*.5*(1.-w1));for(int i=0;i<3;i++){float fi=float(i),x=s.x*.012*(1.+fi*.5)+fi*7.,b=floor(x*3.),ht=(12.+h(vec2(b,fi))*(46.-fi*12.));if(hz<ht){c=mix(vec3(.45,.25,.36),vec3(.10,.09,.18),(fi+1.)/3.);vec2 wd=fract(vec2(x*12.,hz*.11));c+=vec3(1.,.8,.4)*step(.35,wd.x)*step(.4,wd.y)*step(.6,h(vec2(floor(x*12.),floor(hz*.11))+fi))*.7;}}gl_FragColor=vec4(c,1.);return;}
 float y=s.y*K.z/d,k=(K.z-y*K.x)/K.z;vec2 r=vec2(s.x*k,y),p=r+C;
 c=vec3(0.);if(W<1.)c+=lounge(p,k)*(1.-w1);if(W>0.&&W<2.)c+=sea(p)*w1*(1.-w2);if(W>1.)c+=club(p)*w2;
 float g=n(p*.006+vec2(T*.03,0.)),dist=length(r*vec2(1.,1.15));
 vec3 warm=mix(mix(vec3(1.,.72,.45),vec3(.6,1.,.95),w1),vec3(1.,.45,.7),w2);
 c*=.42+.42*g+.75*exp(-dist*dist/90000.);c+=warm*.10*exp(-dist*dist/26000.);
 float gl=pow(clamp(1.-abs(s.x+90.*(1.-w1))/(150.+110.*n(p*.05)),0.,1.),2.)*smoothstep(120.,-420.,s.y);c+=sky*gl*.55*(.6+.4*n(p*vec2(.02,.4)));
 float rg=B*620.;c+=warm*F*.55*ln(mod(dist-T*330.,240.)-120.,26.);
 c=mix(c,sky*1.05,smoothstep(1.25,2.3,k)*.92);
 vec2 v=gl_FragCoord.xy/R-.5;c*=1.12-dot(v,v)*.95;gl_FragColor=vec4(pow(max(c,0.),vec3(.92)),1.);}`;
if(g){const S=(t,s)=>{const o=g.createShader(t);g.shaderSource(o,s);g.compileShader(o);if(!g.getShaderParameter(o,g.COMPILE_STATUS))console.warn(g.getShaderInfoLog(o));return o},P=g.createProgram();g.attachShader(P,S(g.VERTEX_SHADER,VS));g.attachShader(P,S(g.FRAGMENT_SHADER,FS));g.linkProgram(P);WORLD.ok=!!g.getProgramParameter(P,g.LINK_STATUS);
 if(WORLD.ok){g.useProgram(P);g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);const a=g.getAttribLocation(P,'a');g.enableVertexAttribArray(a);g.vertexAttribPointer(a,2,g.FLOAT,false,0,0);const u={};for(const n of'RCKTWBFZ')u[n]=g.getUniformLocation(P,n);let q=1,slow=0,lt=0;
 WORLD.draw=(x,y,t,beat,fever,Z)=>{const now=performance.now();slow=slow*.95+(now-lt>30?1:0)*.05;lt=now;if(slow>.75&&q>.5){q-=.25;slow=0}const w=Math.round(innerWidth*q),h=Math.round(innerHeight*q);if(WORLD.cv.width!==w||WORLD.cv.height!==h){WORLD.cv.width=w;WORLD.cv.height=h}g.viewport(0,0,w,h);g.uniform2f(u.R,w,h);g.uniform2f(u.C,x,y);g.uniform4f(u.K,CAM.s,CAM.c,CAM.D,CAM.oy);g.uniform1f(u.T,t%600);g.uniform1f(u.W,WORLD.w);g.uniform1f(u.B,beat);g.uniform1f(u.F,fever);g.uniform1f(u.Z,Z*q);g.drawArrays(g.TRIANGLES,0,3)}}}
if(!WORLD.ok){WORLD.draw=()=>{};WORLD.cv.style.background='linear-gradient(#ff8c61,#6b3a3a 30%,#3a1d24)'}}
// 立体感：光と影をのせる
function shade(cv,x0,y0,x1,y1,a=.34,b=.5){const g=cv.getContext('2d');g.save();g.setTransform(1,0,0,1,0,0);g.globalCompositeOperation='source-atop';const q=g.createLinearGradient(x0,y0,x1,y1);q.addColorStop(0,`rgba(255,246,214,${a})`);q.addColorStop(.38,'rgba(255,230,200,0)');q.addColorStop(.55,'rgba(40,10,50,0)');q.addColorStop(1,`rgba(34,8,52,${b})`);g.fillStyle=q;g.fillRect(0,0,cv.width,cv.height);g.restore();return cv}
// 輪郭の逆光
function rim(cv,off,col){const o=document.createElement('canvas');o.width=cv.width;o.height=cv.height;const g=o.getContext('2d');g.drawImage(cv,0,0);g.globalCompositeOperation='source-in';g.fillStyle=col;g.fillRect(0,0,o.width,o.height);g.globalCompositeOperation='destination-out';g.drawImage(cv,-off,off*.7);const d=cv.getContext('2d');d.save();d.setTransform(1,0,0,1,0,0);d.globalCompositeOperation='source-atop';d.globalAlpha=.75;d.drawImage(o,0,0);d.restore();return cv}
for(const k in A)if(A[k]){const c=A[k].a;shade(c,c.width*.2,c.height*.1,c.width*.8,c.height*.92,.42,.6);rim(c,c.width*.022,'#ffd9b0')}
for(const p of PROP){shade(p.a,p.a.width*.2,0,p.a.width*.8,p.a.height,.3,.55);rim(p.a,p.a.width*.016,'#ffd9b0')}
for(const k in CHI){const c=CHI[k];shade(c,c.width*.25,c.height*.05,c.width*.75,c.height,.26,.36);rim(c,7,'#fff0c9');for(const[w,o]of[[190,CHS]]){let a=c;for(const v of[360,w]){const t=document.createElement('canvas');t.width=v;t.height=v*1.25;const g=t.getContext('2d');g.imageSmoothingQuality='high';g.drawImage(a,0,0,t.width,t.height);a=t}o[k]=a}}
// 光のにじみ
const GL={};function glowOf(col){if(GL[col])return GL[col];const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d'),q=g.createRadialGradient(32,32,0,32,32,32);q.addColorStop(0,col);q.addColorStop(.25,col+'99');q.addColorStop(.6,col+'22');q.addColorStop(1,col+'00');g.fillStyle=q;g.fillRect(0,0,64,64);return GL[col]=c}
