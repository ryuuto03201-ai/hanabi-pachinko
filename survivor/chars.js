// オリジナルアバターの立ち絵。足元が(0,0)、身長およそ270。上がマイナス
const INK='#33222f';
const sh=(g,d,f,s=INK,w=2.6)=>{const p=new Path2D(d);if(f){g.fillStyle=f;g.fill(p)}if(s){g.strokeStyle=s;g.lineWidth=w;g.stroke(p)}};
const clipIn=(g,d,fn)=>{g.save();g.clip(new Path2D(d));fn();g.restore()};
const both=(g,fn)=>{for(const s of[-1,1]){g.save();g.scale(s,1);fn(s);g.restore()}};
const lg=(g,x1,y1,x2,y2,...c)=>{const q=g.createLinearGradient(x1,y1,x2,y2);c.forEach((k,i)=>q.addColorStop(i/(c.length-1),k));return q};
const limb=(g,p,w,f,s=INK)=>{const d=new Path2D(p);g.lineCap='round';g.strokeStyle=s;g.lineWidth=w+5;g.stroke(d);g.strokeStyle=f;g.lineWidth=w;g.stroke(d)};
const FACE='M-41,-8 C-42,18 -24,36 0,45 C24,36 42,18 41,-8 C41,-54 -41,-54 -41,-8Z';
function eye(g,x,y,c1,c2,o={}){const h=o.h||13;g.save();g.translate(x,y);if(o.f)g.scale(-1,1);const w='M-11,'+(-h*.55)+' C-9,'+(-h)+' 8,'+(-h)+' 11,'+(-h*.3)+' C11,'+(h*.6)+' 6,'+h+' 0,'+h+' C-7,'+h+' -11,'+(h*.5)+' -11,'+(-h*.55)+'Z';
 g.fillStyle='#fff';g.fill(new Path2D(w));clipIn(g,w,()=>{el(g,0,1,8.6,h*.98,lg(g,0,-h,0,h,c1,c1,c2));el(g,0,0,4,h*.45,INK);el(g,0,h*.55,5,h*.28,'#ffffff55');g.fillStyle='#33222f40';g.fillRect(-12,-h,24,h*.45);if(o.lid){g.fillStyle=o.lid;g.fillRect(-13,-h-2,26,h*.95)}});
 el(g,-3,-h*.3+(o.lid?h*.45:0),2.9,3.4,'#fff');el(g,3.4,h*.45,1.6,1.9,'#fff');const t=o.lid?-h*.12:-h*.62;
 g.strokeStyle=INK;g.lineCap='round';g.lineWidth=4.2;g.stroke(new Path2D(`M-12,${t+4} C-7,${t-h*.4} 7,${t-h*.42} 12.5,${t+3}`));g.lineWidth=2.6;g.stroke(new Path2D(`M11,${t+1} L16,${t-3} M12,${t+4} L17,${t+3}`));g.restore()}
const blush=(g,y)=>both(g,()=>{el(g,26,y,7,3.6,'#ff7d7d66')});
const shine=(g,d,w=4)=>{g.strokeStyle='#ffffff99';g.lineWidth=w;g.lineCap='round';g.stroke(new Path2D(d))};

const CH={
nemuri:{n:'ネムリ',r:'寝落ち常連のひつじ',wp:'pillow',b:'最大HP +20',st:{hp:20},draw(g){
 const W='#fff4de',W2='#ecd4b4',P='#7fc9cf',P2='#5aa9b4',SK='#ffe3cf';
 const wool=(l,f)=>{for(const[x,y,r]of l){el(g,x,y,r+2.6,r+2.6,INK)}for(const[x,y,r]of l)el(g,x,y,r,r,f)};
 wool([[-42,-196,24],[42,-196,24],[-46,-170,22],[46,-170,22],[-32,-150,20],[32,-150,20],[0,-160,30]],W2);
 both(g,()=>{sh(g,'M4,-92 L30,-92 C31,-60 30,-36 29,-18 L6,-18 C5,-40 4,-60 4,-92Z',P);sh(g,'M6,-28 L30,-28 L30,-15 L5,-15Z','#fff4de');sh(g,'M3,-14 C3,-24 32,-25 36,-10 C38,0 34,2 20,2 C6,2 2,0 3,-14Z','#ffb0a0');el(g,24,-12,5,4,'#fff')});
 const B='M-26,-160 C-34,-130 -38,-104 -37,-82 L37,-82 C38,-104 34,-130 26,-160Z';sh(g,B,P);clipIn(g,B,()=>{g.fillStyle=P2;g.fillRect(12,-170,40,100);g.fillStyle='#fff6d8';for(const[x,y]of[[-24,-100],[-14,-140],[6,-92],[24,-108],[28,-140]]){el(g,x,y,5,5,'#ffe98f');el(g,x+2.4,y-1.6,4.2,4.2,x>12?P2:P)}});sh(g,'M-20,-160 L0,-142 L20,-160 L12,-168 L-12,-168Z','#fff4de');
 // まくらを抱える
 sh(g,'M-46,-134 C-34,-144 32,-146 44,-136 C50,-120 50,-100 44,-88 C30,-82 -32,-80 -46,-88 C-52,-102 -52,-120 -46,-134Z','#fff');sh(g,'M-36,-126 C-20,-132 20,-133 35,-127 C38,-116 38,-104 35,-97 C20,-92 -22,-91 -36,-97 C-40,-106 -40,-118 -36,-126Z',null,'#a9d8ff',2.4);g.strokeStyle='#6aa9e8';g.lineWidth=4;g.stroke(new Path2D('M-8,-120 L8,-120 L-8,-104 L8,-104'));
 both(g,()=>{sh(g,'M24,-157 C42,-150 54,-130 52,-112 C50,-102 34,-98 22,-102 L20,-120 C30,-122 32,-130 26,-138Z',P);sh(g,'M24,-120 C14,-121 9,-116 9,-111 C9,-105 15,-102 24,-102Z',SK)});
 g.save();g.translate(0,-204);g.rotate(-.05);both(g,()=>{sh(g,'M38,-2 C54,-8 68,2 66,12 C58,18 46,14 38,10Z',W);sh(g,'M44,3 C52,0 60,5 60,10 C54,12 48,10 44,8Z','#ffb9ab',null)});
 sh(g,FACE,SK);clipIn(g,FACE,()=>{g.fillStyle='#fbd0b8';g.beginPath();g.ellipse(0,-32,44,19,0,0,TAU);g.fill()});
 eye(g,-18,6,'#4a6fa8','#8fd6e8',{lid:SK,f:1});eye(g,18,6,'#4a6fa8','#8fd6e8',{lid:SK});blush(g,20);g.strokeStyle=INK;g.lineWidth=2.4;g.stroke(new Path2D('M-5,25 C-4,31 5,31 6,25'));g.stroke(new Path2D('M-26,-14 L-12,-17 M12,-17 L26,-14'));
 wool([[-38,-22,15],[38,-22,15],[-26,-40,18],[26,-40,18],[0,-48,21],[-14,-30,13],[14,-30,13],[1,-29,12]],W);for(const[x,y]of[[-26,-42],[0,-50],[26,-42]]){g.strokeStyle=W2;g.lineWidth=2.6;g.beginPath();g.arc(x,y,8,.4,4.4);g.stroke()}
 both(g,()=>{const d='M30,-48 C48,-66 74,-52 70,-28 C67,-10 46,-10 45,-24 C45,-34 56,-36 58,-28';g.lineCap='round';limb(g,d,13,'#c98f5a');g.strokeStyle='#8f5d33';g.lineWidth=2;for(const[a,b,c,e]of[[44,-62,49,-50],[60,-59,59,-46],[73,-44,62,-38],[72,-24,61,-27],[58,-11,56,-20]]){g.beginPath();g.moveTo(a,b);g.lineTo(c,e);g.stroke()}});
 g.restore()}},
ritsu:{n:'リツ',r:'爆音クラブのレッサーパンダDJ',wp:'beat',b:'攻撃範囲 +10%',st:{area:.1},draw(g){
 const R1='#d9622f',R2='#a9431f',D='#4a2a2c',C='#fff0dc',Y='#ffd84f',Y2='#e5ae26';
 const T='M26,-76 C70,-70 92,-104 84,-142 C80,-164 104,-172 114,-150 C126,-112 108,-46 48,-42 C30,-42 20,-54 26,-76Z';sh(g,T,R1);clipIn(g,T,()=>{for(const[x,y,r]of[[54,-58,.2],[84,-74,-.5],[98,-106,-1.1],[100,-138,-1.5]]){g.save();g.translate(x,y);g.rotate(r);g.fillStyle='#f6b98a';g.fillRect(-6,-34,12,68);g.restore()}g.fillStyle=D;g.beginPath();g.arc(104,-160,16,0,TAU);g.fill()});sh(g,T,null);
 both(g,()=>{sh(g,'M4,-88 L30,-88 L30,-40 C31,-20 28,-14 28,-10 L7,-10 C7,-30 4,-60 4,-88Z','#3c5a66');sh(g,'M7,-34 L30,-34 L29,-20 L7,-20Z','#5f8794');sh(g,'M3,-10 C4,-22 30,-23 36,-10 C40,1 34,3 20,3 C6,3 2,1 3,-10Z',D);el(g,24,-5,3,3,'#7d4b4a');el(g,31,-5,3,3,'#7d4b4a')});
 const B='M-30,-160 C-42,-132 -44,-100 -40,-78 L40,-78 C44,-100 42,-132 30,-160Z';sh(g,B,Y);clipIn(g,B,()=>{g.fillStyle=Y2;g.fillRect(16,-170,40,100);g.fillStyle='#ff6f5e';g.fillRect(-60,-96,120,8)});sh(g,'M-18,-122 L18,-122 L22,-102 L-22,-102Z',Y2);g.strokeStyle='#fff';g.lineWidth=3.4;g.lineCap='round';for(let i=0;i<7;i++){const h=[3,8,5,11,6,9,3][i];g.beginPath();g.moveTo(-15+i*5,-136-h/2);g.lineTo(-15+i*5,-136+h/2);g.stroke()}
 // 左手は腰、右手は上げる
 sh(g,'M-26,-156 C-50,-148 -62,-124 -58,-108 C-54,-96 -40,-92 -30,-94 L-32,-108 C-40,-110 -40,-120 -28,-130Z',Y);sh(g,'M-32,-110 C-22,-112 -16,-104 -20,-97 C-24,-90 -34,-90 -40,-96Z',D);
 sh(g,'M26,-156 C44,-150 58,-156 64,-176 L82,-170 C80,-142 58,-122 30,-130Z',Y);sh(g,'M62,-174 C58,-192 66,-202 76,-200 C90,-198 92,-182 83,-168Z',D);sh(g,'M66,-196 L62,-212 L70,-213 L73,-199Z',D);sh(g,'M79,-198 L82,-213 L89,-210 L86,-195Z',D);
 sh(g,'M-26,-164 C-14,-150 14,-150 26,-164 C22,-172 -22,-172 -26,-164Z',Y2);
 g.save();g.translate(0,-204);g.rotate(.05);both(g,()=>{sh(g,'M22,-40 C28,-68 56,-74 62,-54 C66,-38 56,-18 42,-14Z',R1);sh(g,'M32,-40 C36,-56 50,-60 53,-50 C55,-38 48,-28 41,-24Z',C,null)});
 const F='M-54,2 C-56,-34 -32,-52 0,-52 C32,-52 56,-34 54,2 C54,28 32,44 0,44 C-32,44 -54,28 -54,2Z';sh(g,F,lg(g,0,-50,0,40,'#ea7a3f',R1));clipIn(g,F,()=>{both(g,()=>{sh(g,'M30,10 C46,2 60,8 62,20 L50,46 L22,46 C34,36 36,22 30,10Z',C,null);sh(g,'M14,16 C24,18 28,30 24,46 L10,46Z',R2,null);el(g,17,-24,9,5.5,C,-.25)});el(g,0,28,21,17,C)});sh(g,F,null);
 eye(g,-21,3,'#3b1c12','#c9752a',{f:1,h:13});eye(g,21,3,'#3b1c12','#c9752a',{h:13});sh(g,'M-7,16 C-4,12 4,12 7,16 C6,22 2,24 0,24 C-2,24 -6,22 -7,16Z',INK,null);el(g,-2,16.5,2,1.3,'#fff');sh(g,'M-11,28 C-5,31 5,31 13,26 C12,38 -6,40 -11,28Z','#8c1f2b',INK,2.2);sh(g,'M5,29 L8,34 L11,28Z','#fff',null);
 limb(g,'M-52,0 C-58,-74 58,-74 52,0',7,'#2d3a44');both(g,()=>{sh(g,'M46,-14 C58,-18 68,-8 68,4 C68,18 58,26 46,22Z','#2d3a44');sh(g,'M58,-8 C64,-6 66,0 66,5 C66,11 62,16 58,17Z','#4fe3d8',null)});g.restore()}},
piko:{n:'ピコ',r:'画面に感情が出るロボ',wp:'laser',b:'攻撃力 +10%',st:{pow:.1},draw(g){
 const A1='#f4f1ea',A2='#cfd3d2',K='#33454c',O='#ff7a4d';
 both(g,()=>{limb(g,'M15,-92 L17,-52',9,K);sh(g,'M5,-56 L29,-56 C35,-36 35,-20 34,-10 L4,-10 C2,-24 2,-40 5,-56Z',A1);sh(g,'M20,-56 L29,-56 C35,-36 35,-20 34,-10 L24,-10Z',A2,null);sh(g,'M5,-56 L29,-56 C35,-36 35,-20 34,-10 L4,-10 C2,-24 2,-40 5,-56Z',null);el(g,17,-54,8,8,INK);el(g,17,-54,5.6,5.6,O);sh(g,'M1,-10 L37,-10 L40,2 L-1,2Z',K)});
 sh(g,'M-24,-100 L24,-100 L20,-82 L-20,-82Z',K);const B='M-32,-160 L32,-160 C38,-140 34,-112 26,-96 L-26,-96 C-34,-112 -38,-140 -32,-160Z';sh(g,B,A1);clipIn(g,B,()=>{g.fillStyle=A2;g.fillRect(16,-170,30,90);g.fillStyle=O;g.fillRect(-50,-160,100,9)});sh(g,B,null);el(g,0,-128,14,14,INK);el(g,0,-128,11,11,'#0f3f46');el(g,0,-128,7.5,7.5,'#6ff0e0');el(g,-2,-130,3,3,'#fff');
 limb(g,'M-36,-150 L-54,-122',9,K);sh(g,'M-66,-128 L-46,-122 L-52,-88 L-72,-94Z',A1);sh(g,'M-72,-92 L-52,-86 L-54,-74 C-62,-70 -74,-76 -76,-82Z',K);limb(g,'M36,-150 L58,-140',9,K);sh(g,'M52,-150 L68,-134 L84,-164 L70,-174Z',A1);sh(g,'M68,-172 L86,-162 L92,-174 C90,-184 78,-188 72,-184Z',K);sh(g,'M80,-186 L88,-204 L95,-200 L90,-180Z',K);el(g,-40,-152,10,10,INK);el(g,-40,-152,7.4,7.4,O);el(g,40,-152,10,10,INK);el(g,40,-152,7.4,7.4,O);
 sh(g,'M-10,-172 L10,-172 L12,-158 L-12,-158Z',K);
 g.save();g.translate(0,-210);g.rotate(-.04);limb(g,'M-20,-44 L-32,-70',4,K);limb(g,'M20,-44 L36,-66',4,K);el(g,-33,-72,8.5,8.5,INK);el(g,-33,-72,6,6,O);el(g,37,-68,8.5,8.5,INK);el(g,37,-68,6,6,'#6ff0e0');
 const H='M-50,-46 L50,-46 C62,-46 66,-38 66,-28 L62,28 C61,38 56,42 46,42 L-46,42 C-56,42 -61,38 -62,28 L-66,-28 C-66,-38 -62,-46 -50,-46Z';sh(g,H,A1);clipIn(g,H,()=>{g.fillStyle=A2;g.fillRect(-70,32,140,14)});sh(g,H,null);const M='M-46,-36 L46,-36 C52,-36 55,-32 55,-26 L51,20 C50,28 47,31 40,31 L-40,31 C-47,31 -50,28 -51,20 L-55,-26 C-55,-32 -52,-36 -46,-36Z';sh(g,M,lg(g,0,-36,0,30,'#0b3038','#14606a'));
 clipIn(g,M,()=>{g.fillStyle='#ffffff14';for(let i=0;i<12;i++)g.fillRect(-60,-36+i*6,120,2);g.shadowColor='#6ff0e0';g.shadowBlur=9;g.strokeStyle='#8ffcee';g.lineWidth=7;g.lineCap='round';g.stroke(new Path2D('M-32,-2 C-30,-16 -16,-16 -14,-2 M14,-2 C16,-16 30,-16 32,-2'));g.lineWidth=5;g.stroke(new Path2D('M-9,11 C-7,19 0,19 0,12 C0,19 7,19 9,11'));g.shadowBlur=0;el(g,-36,11,7,3.5,'#ff8fa8');el(g,36,11,7,3.5,'#ff8fa8');sh(g,'M-46,-40 L-20,-40 L-44,16 L-60,16Z','#ffffff1c',null)});
 both(g,()=>{sh(g,'M62,-14 L72,-12 L70,14 L60,14Z',O)});g.restore()}},
minamo:{n:'ミナモ',r:'水中ワールドに住むクラゲ',wp:'mirror',b:'移動速度 +8%',st:{spd:.08},draw(g){
 const SK='#ffe9dd',H1='#2f8fb8',H2='#9ff0e6',N='#28406f',L='#ffd84f';
 // 触手リボン
 for(const[d,c,w]of[['M-38,-228 C-74,-190 -46,-150 -72,-104 C-80,-84 -66,-70 -76,-54','#ffb3c7',8],['M38,-228 C78,-192 48,-150 76,-108 C86,-88 70,-72 82,-58','#ffb3c7',8],['M-26,-228 C-60,-176 -34,-130 -56,-86','#c9fbf4',6],['M26,-228 C62,-176 36,-130 60,-88','#c9fbf4',6]])limb(g,d,w,c);
 sh(g,'M-42,-214 C-54,-186 -52,-162 -40,-152 L40,-152 C52,-162 54,-186 42,-214Z',lg(g,0,-215,0,-152,H1,H2));
 both(g,()=>{sh(g,'M6,-88 L23,-88 L22,-36 L8,-36Z',SK);sh(g,'M4,-46 L28,-46 L29,-14 C36,-12 38,-4 37,2 L4,2 C2,-14 3,-30 4,-46Z',L);sh(g,'M4,-46 L28,-46 L28,-38 L4,-38Z','#fff0a8');sh(g,'M4,-3 L37,-3 L37,2 L4,2Z',N,null)});
 const D='M-20,-162 C-26,-130 -34,-104 -40,-80 C-20,-72 20,-72 40,-80 C34,-104 26,-130 20,-162Z';sh(g,D,N);clipIn(g,D,()=>{g.strokeStyle='#8fe6ff';g.lineWidth=3;for(let i=0;i<2;i++){g.beginPath();for(let x=-50;x<=50;x+=4)g.lineTo(x,-88-i*9+Math.sin(x*.35)*2.5);g.stroke()}});
 sh(g,'M-22,-160 L0,-146 L22,-160 L14,-168 L-14,-168Z','#fff');sh(g,'M0,-148 L-13,-155 L-13,-141Z',L);sh(g,'M0,-148 L13,-155 L13,-141Z',L);el(g,0,-148,3.6,3.6,INK);el(g,0,-148,2,2,'#fff');
 limb(g,'M-24,-152 C-40,-136 -44,-120 -40,-106',11,SK);limb(g,'M24,-152 C40,-140 52,-142 62,-158',11,SK);
 // 透明レインコート
 const C='M-24,-164 C-42,-152 -58,-120 -58,-104 L-40,-100 L-54,-66 C-24,-54 24,-54 54,-66 L38,-124 C52,-124 66,-134 76,-150 L58,-164 C48,-150 36,-152 24,-164 L12,-150 L10,-62 L-10,-62 L-12,-150Z';g.globalAlpha=.42;sh(g,C,'#c9fbff',null);g.globalAlpha=1;sh(g,C,null,'#7fd8e6',2.4);shine(g,'M-44,-136 C-50,-124 -52,-116 -52,-110',3.4);shine(g,'M34,-104 L42,-74',3.4);
 sh(g,'M58,-160 C56,-172 64,-178 71,-174 C78,-170 76,-158 68,-153Z',SK);el(g,86,-184,9,9,'#c9fbffaa');el(g,83,-187,2.6,2.6,'#fff');el(g,98,-204,5.5,5.5,'#c9fbffaa');
 g.save();g.translate(0,-204);g.rotate(.03);sh(g,FACE,SK);clipIn(g,FACE,()=>{g.fillStyle='#e9b8b4';g.beginPath();g.ellipse(0,-32,44,24,0,0,TAU);g.fill()});
 eye(g,-18,5,'#c98a12','#ffe98a',{f:1,h:14});eye(g,18,5,'#c98a12','#ffe98a',{h:14});blush(g,21);sh(g,'M-6,25 C-2,28 3,28 7,25 C6,34 -4,35 -6,25Z','#b23a4b',INK,2);g.strokeStyle=H1;g.lineWidth=2.8;g.stroke(new Path2D('M-27,-15 C-22,-19 -16,-19 -12,-17 M12,-17 C16,-19 22,-19 27,-15'));
 const hr=lg(g,0,-40,0,34,H1,'#52c1cf',H2);sh(g,'M-44,-20 C-52,4 -48,26 -40,38 C-34,24 -34,6 -32,-8 C-28,-2 -26,2 -25,6 C-20,-4 -16,-12 -14,-20 C-10,-10 -6,-2 -2,2 C2,-8 5,-14 6,-22 C12,-10 18,-4 24,4 C26,-4 28,-8 31,-12 C34,8 34,24 40,38 C48,26 52,4 44,-20 C30,-46 -30,-46 -44,-20Z',hr);shine(g,'M-30,-18 C-24,-24 -18,-26 -12,-27',4);
 const J='M-62,-24 C-66,-78 -34,-100 0,-100 C34,-100 66,-78 62,-24 C54,-14 46,-14 40,-24 C34,-12 24,-12 18,-23 C12,-11 -10,-11 -16,-23 C-24,-12 -34,-12 -40,-24 C-46,-14 -54,-14 -62,-24Z';g.globalAlpha=.9;sh(g,J,lg(g,0,-100,0,-14,'#ffd3df','#ff9db8','#d9fbf6'));g.globalAlpha=1;clipIn(g,J,()=>{for(const[x,y]of[[-22,-68],[22,-68],[0,-54],[0,-82]]){g.strokeStyle='#fff0f4';g.lineWidth=5;g.beginPath();g.ellipse(x,y,9,7,0,0,TAU);g.stroke()}});shine(g,'M-48,-52 C-46,-68 -38,-78 -28,-84',6);g.restore()}}};
// 一度だけ画像にして使い回す（中心下が足元）
const CHI={};for(const k in CH){const c=document.createElement('canvas');c.width=720;c.height=900;const g=c.getContext('2d');g.scale(2.7,2.7);g.translate(133,325);g.lineJoin=g.lineCap='round';CH[k].draw(g);CHI[k]=c}
// 小さく表示する用の縮小版
const CHS={};for(const k in CHI){let a=CHI[k];for(const w of[360,190]){const c=document.createElement('canvas');c.width=w;c.height=w*1.25;const g=c.getContext('2d');g.imageSmoothingQuality='high';g.drawImage(a,0,0,c.width,c.height);a=c}CHS[k]=a}
