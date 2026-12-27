// 絵はすべてコードで描く。sprite() は一度だけ描いて使い回す
const TAU=Math.PI*2;
function sprite(s,fn,q=2){const mk=()=>{const c=document.createElement('canvas');c.width=c.height=s*q;const g=c.getContext('2d');g.scale(q,q);g.translate(s/2,s/2);g.lineJoin=g.lineCap='round';fn(g,s);return[c,g]};const[a]=mk(),[w,g]=mk();g.globalCompositeOperation='source-atop';g.fillStyle='#fff';g.fillRect(-s,-s,s*2,s*2);return{a,w,s}}
const el=(g,x,y,a,b,f,r=0)=>{g.fillStyle=f;g.beginPath();g.ellipse(x,y,a,b,r,0,TAU);g.fill()};
const po=(g,p,f,st,w=2)=>{g.beginPath();p.forEach((q,i)=>i?g.lineTo(q[0],q[1]):g.moveTo(q[0],q[1]));g.closePath();if(f){g.fillStyle=f;g.fill()}if(st){g.strokeStyle=st;g.lineWidth=w;g.stroke()}};
const ln=(g,p,c,w)=>{g.strokeStyle=c;g.lineWidth=w;g.beginPath();p.forEach((q,i)=>i?g.lineTo(q[0],q[1]):g.moveTo(q[0],q[1]));g.stroke()};
const bx=(g,x,y,w,h,r,f,st,lw=2)=>{g.beginPath();g.roundRect(x,y,w,h,r);if(f){g.fillStyle=f;g.fill()}if(st){g.strokeStyle=st;g.lineWidth=lw;g.stroke()}};
function mannequin(g,c1,c2,arm=0,red){ // Tポーズの素体
 for(const s of[-1,1]){ln(g,[[s*5,8],[s*6,25]],c2,7);ln(g,[[s*6,-6],[s*24,-6+arm]],c2,6);el(g,s*25,-6+arm,4,4,c1)}
 po(g,[[-10,-10],[10,-10],[7,10],[-7,10]],c1);el(g,0,-22,10,11.5,c1);el(g,3,-20,7,9,c2+'66');
 if(red)for(const s of[-1,1])el(g,s*4,-22,2.2,2.8,red);else{ln(g,[[-5,-22],[5,-22]],c2,2);ln(g,[[0,-27],[0,-15]],c2,1.5)}}
const A={
 me:sprite(80,g=>{g.scale(1.25,1.25);g.translate(0,1);mannequin(g,'#fff1da','#d9b58c',6);po(g,[[-9,-12],[9,-12],[7,-6],[-7,-6]],'#ff6f5e');po(g,[[5,-8],[13,6],[7,7],[2,-6]],'#ff6f5e')},3),
 pink:sprite(40,g=>{g.beginPath();g.roundRect(-13,-13,26,26,5);g.save();g.clip();for(let i=0;i<4;i++)for(let j=0;j<4;j++){g.fillStyle=(i+j)%2?'#ff2bd6':'#1a0616';g.fillRect(-13+i*6.5,-13+j*6.5,6.6,6.6)}g.restore();for(const s of[-1,1]){el(g,s*5,-1,4,5,'#fff');el(g,s*5,1,2,2.6,'#1a0616')}}),
 lag:sprite(48,g=>{for(const[o,a]of[[-9,.25],[-4,.45],[2,.95]]){g.globalAlpha=a;g.fillStyle='#8cf3ff';g.beginPath();g.arc(o,-4,11,Math.PI,0);g.lineTo(o+11,13);for(let i=0;i<4;i++)g.quadraticCurveTo(o+11-i*5.5-2.7,i%2?14:7,o+5.5-i*5.5,13);g.fill()}g.globalAlpha=1;for(const s of[-1,1])el(g,2+s*4,-4,2.2,3.4,'#0d2f33');ln(g,[[-1,4],[5,4]],'#0d2f33',2)}),
 man:sprite(64,g=>mannequin(g,'#8f9aa3','#59646d',0,'#ff4338')),
 poly:sprite(96,g=>{let r=1;const R=()=>(r=r*16807%2147483647)/2147483647,c=['#8f6bff','#5e3fd1','#b79bff','#ff9de0','#4a2ea8'];for(let i=0;i<34;i++){const a=R()*TAU,d=R()*22,x=Math.cos(a)*d,y=Math.sin(a)*d,q=9+R()*13,t=R()*TAU;po(g,[0,2.1,4.2].map(k=>[x+Math.cos(t+k)*q,y+Math.sin(t+k)*q]),c[i%5],'#2a1760',1)}for(const s of[-1,1]){el(g,s*9,-3,7,8,'#fff');el(g,s*9,-1,3,4,'#2a1760')}po(g,[[-10,10],[-4,14],[0,10],[4,14],[10,10],[6,19],[-6,19]],'#2a1760')}),
 mic:sprite(56,g=>{bx(g,-5,0,10,22,4,'#3a4650');el(g,0,-7,12,12,'#ff5b49');for(let i=-2;i<3;i++){ln(g,[[-10,-7+i*4],[10,-7+i*4]],'#b52d22',1.2);ln(g,[[i*4,-17],[i*4,3]],'#b52d22',1.2)}el(g,-4,-8,2.4,3.2,'#fff');el(g,4,-8,2.4,3.2,'#fff');ln(g,[[-17,-14],[-20,-7],[-17,0]],'#ffe663',2.5);ln(g,[[17,-14],[20,-7],[17,0]],'#ffe663',2.5)}),
 mirror:sprite(180,g=>{bx(g,-46,-74,92,142,46,'#b9803a','#5b3510',4);bx(g,-37,-65,74,124,37,'#a9eef2');const q=g.createLinearGradient(-30,-60,30,60);q.addColorStop(0,'#e9ffff');q.addColorStop(1,'#4d9db0');bx(g,-37,-65,74,124,37,q);po(g,[[-20,-50],[-6,-58],[-30,20],[-36,4]],'#ffffff88');el(g,0,-8,24,15,'#fff');el(g,0,-8,12,14,'#d6283d');el(g,0,-8,4,10,'#1c0509');el(g,-4,-13,3,3,'#fff');ln(g,[[-30,-30],[-8,-24]],'#5b3510',6);ln(g,[[30,-30],[8,-24]],'#5b3510',6);ln(g,[[-14,28],[-5,24],[5,30],[14,25]],'#5b3510',4);for(const s of[-1,1])po(g,[[s*42,40],[s*66,76],[s*26,68]],'#b9803a','#5b3510',4)}),
 king:sprite(200,g=>{for(const[o,a]of[[-26,.2],[-13,.4],[0,1]]){g.globalAlpha=a;g.fillStyle='#59d9ec';g.beginPath();g.arc(o,-10,50,Math.PI,0);g.lineTo(o+50,60);for(let i=0;i<5;i++)g.quadraticCurveTo(o+40-i*20,i%2?72:40,o+30-i*20,60);g.fill()}g.globalAlpha=1;for(const s of[-1,1]){el(g,s*18,-10,13,16,'#0d2f33');for(let i=0;i<8;i++){g.globalAlpha=(i+1)/8;el(g,s*18+Math.cos(i/8*TAU)*7,-10+Math.sin(i/8*TAU)*7,2,2,'#fff')}g.globalAlpha=1}po(g,[[-34,-52],[-38,-82],[-18,-66],[0,-90],[18,-66],[38,-82],[34,-52]],'#ffe663','#a87900',3);bx(g,-24,20,48,12,6,'#0d2f33');bx(g,-21,23,17,6,3,'#fff')}),
 crash:sprite(240,g=>{bx(g,-88,-70,176,136,10,'#1456d9','#0a2a70',6);bx(g,-88,-70,176,24,8,'#e8eef8');for(let i=0;i<3;i++)el(g,54+i*13,-58,4,4,['#ffe663','#5fd38a','#ff5b49'][i]);for(const s of[-1,1]){po(g,[[s*14,-26],[s*58,-38],[s*54,-2],[s*20,-4]],'#fff');el(g,s*34,-15,8,9,'#e01b2f');ln(g,[[s*8,-28],[s*62,-44]],'#fff',7)}po(g,[[-54,18],[54,18],[42,50],[-42,50]],'#081c4d');for(let i=0;i<7;i++)po(g,[[-50+i*14.5,18],[-37+i*14.5,18],[-43+i*14.5,32]],'#fff');ln(g,[[-88,-10],[-66,-4],[-74,12],[-50,10]],'#0a2a70',4);ln(g,[[88,30],[68,26],[72,8]],'#0a2a70',4);for(const s of[-1,1]){ln(g,[[s*88,20],[s*108,44]],'#0a2a70',12);el(g,s*108,46,11,11,'#e8eef8')}}),
 tile:null};
// ワールドの置き物
const PROP=[
 sprite(120,g=>{el(g,0,46,46,9,'#0003');bx(g,-34,-50,68,94,8,'#e8c48a','#7a4f22',3);const q=g.createLinearGradient(-20,-40,20,40);q.addColorStop(0,'#d9fbff');q.addColorStop(1,'#73bcc4');bx(g,-28,-44,56,82,5,q);po(g,[[-18,-38],[-4,-38],[-24,24],[-28,20]],'#ffffff77')}),
 sprite(130,g=>{el(g,0,30,54,9,'#0003');bx(g,-52,-14,104,40,14,'#e2604f');bx(g,-46,-28,92,28,12,'#ff7c69');bx(g,-58,-10,18,36,9,'#c94c3d');bx(g,40,-10,18,36,9,'#c94c3d');bx(g,-34,-2,32,14,6,'#ff9384');bx(g,2,-2,32,14,6,'#ff9384')}),
 sprite(130,g=>{el(g,0,40,50,8,'#0003');bx(g,-56,-38,112,66,6,'#15292e');bx(g,-51,-33,102,56,3,'#3aa0ad');po(g,[[-9,-17],[13,-5],[-9,7]],'#fff');bx(g,-45,16,90,4,2,'#ffffff55');bx(g,-45,16,34,4,2,'#ff6f5e');bx(g,-6,28,12,12,2,'#15292e')}),
 sprite(90,g=>{el(g,0,32,24,6,'#0003');bx(g,-12,10,24,22,5,'#c2703d');for(let i=0;i<7;i++){const a=-2.8+i*.42;el(g,Math.cos(a)*16,4+Math.sin(a)*20,7,17,i%2?'#4fa36b':'#3b8a58',a+1.57)}}),
 sprite(90,g=>{el(g,0,30,22,6,'#0003');ln(g,[[0,28],[0,-14]],'#7a4f22',4);const q=g.createRadialGradient(0,-24,2,0,-24,26);q.addColorStop(0,'#fff7c2');q.addColorStop(1,'#ffd76300');el(g,0,-24,26,26,q);el(g,0,-24,12,13,'#ffe08a')}),
 sprite(80,g=>{el(g,0,12,28,8,'#0003');el(g,0,4,28,13,'#ffe08a');el(g,0,0,28,12,'#fff0b8');el(g,0,0,3,2,'#d6a43e')})];
function ground(){const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d');g.fillStyle='#2b6a6d';g.fillRect(0,0,256,256);for(let r=0;r<4;r++)for(let i=-1;i<3;i++){const x=i*128+(r%2)*64,y=r*64;g.fillStyle=['#2f7073','#2b696d','#317477','#2d6c70'][(r*3+i+4)%4];g.fillRect(x+1,y+1,126,62);g.strokeStyle='#235a5e';g.lineWidth=1;for(let k=1;k<3;k++){g.beginPath();g.moveTo(x+10,y+k*20);g.bezierCurveTo(x+40,y+k*20-5,x+80,y+k*20+6,x+118,y+k*20);g.stroke()}}return c}
// 武器・強化のアイコン（-24..24）
const ICON={
 pen(g){po(g,[[-16,16],[-12,4],[10,-18],[18,-10],[-4,12]],'#ff6f5e');po(g,[[-16,16],[-12,4],[-4,12]],'#ffe663');ln(g,[[-20,20],[-8,21],[4,17],[18,20]],'#7fe3e6',3)},
 pillow(g){bx(g,-19,-13,38,27,10,'#fff');bx(g,-15,-9,30,19,7,null,'#9cc7ff',2);ln(g,[[-5,-3],[4,-3],[-5,5],[4,5]],'#6aa2ef',2.5)},
 beat(g){bx(g,-14,-20,28,40,5,'#26343a');el(g,0,-10,6,6,'#7fe3e6');el(g,0,7,10,10,'#7fe3e6');el(g,0,7,4,4,'#26343a')},
 laser(g){bx(g,-20,-4,26,14,4,'#e8eef2');ln(g,[[6,2],[21,2]],'#ff4fa0',5);bx(g,-14,8,8,10,2,'#9bb0b8')},
 drone(g){bx(g,-15,-9,30,21,5,'#26343a');el(g,0,2,8,8,'#7fe3e6');el(g,-2,0,3,3,'#fff');ln(g,[[-20,-15],[-8,-15]],'#ffe663',3);ln(g,[[8,-15],[20,-15]],'#ffe663',3)},
 mirror(g){po(g,[[0,-20],[13,-4],[4,20],[-12,4]],'#c9f8ff','#fff',2);po(g,[[0,-20],[4,20],[-12,4]],'#7ecbda')},
 portal(g){el(g,0,0,14,20,'#8f6bff');el(g,0,0,9,14,'#2a1760');el(g,0,0,4,7,'#ff9de0')},
 spark(g){for(let i=0;i<8;i++){const a=i/8*TAU;ln(g,[[Math.cos(a)*7,Math.sin(a)*7],[Math.cos(a)*18,Math.sin(a)*18]],['#ffe663','#ff6f5e','#7fe3e6','#ff9de0'][i%4],4)}},
 track(g){for(const[x,y]of[[0,-15],[-14,12],[14,12]]){el(g,x,y,7,7,'#26343a');el(g,x,y,3,3,'#7dff9a')}ln(g,[[0,-15],[-14,12],[14,12],[0,-15]],'#7dff9a',1.5)},
 opt(g){ln(g,[[-16,14],[-4,2],[4,8],[17,-13]],'#7dff9a',5);po(g,[[18,-19],[19,-6],[7,-12]],'#7dff9a')},
 gpu(g){bx(g,-20,-12,40,24,4,'#26343a');for(const s of[-1,1]){el(g,s*9,0,8,8,'#7fe3e6');el(g,s*9,0,3,3,'#26343a')}},
 hd(g){bx(g,-20,-14,40,28,4,'#ffe663');g.fillStyle='#0d2f33';g.font='900 18px sans-serif';g.textAlign='center';g.fillText('4K',0,7)},
 friend(g){for(const s of[1,-1]){el(g,s*8,-7,7,7,s>0?'#7fe3e6':'#ffe663');bx(g,s*8-10,2,20,15,8,s>0?'#7fe3e6':'#ffe663')}},
 batt(g){bx(g,-17,-10,32,20,4,'#fff');bx(g,-14,-7,20,14,2,'#7dff9a');bx(g,15,-4,5,8,2,'#fff')},
 mag(g){g.strokeStyle='#ff6f5e';g.lineWidth=9;g.beginPath();g.arc(0,2,12,Math.PI,0);g.stroke();for(const s of[-1,1]){bx(g,s*12-4.5,2,9,8,0,'#ff6f5e');bx(g,s*12-4.5,10,9,7,0,'#fff')}},
 snack(g){el(g,0,2,17,15,'#e8a04c');el(g,0,0,17,13,'#ff9de0');el(g,0,0,5,4,'#0d2f33');for(const[x,y]of[[-10,-3],[8,-7],[10,4],[-5,7]])el(g,x,y,2,2,'#ffe663')},
 heal(g){bx(g,-5,-16,10,32,3,'#7dff9a');bx(g,-16,-5,32,10,3,'#7dff9a')},coin(g){el(g,0,0,16,16,'#d99a1e');el(g,0,0,13,13,'#ffe663');ln(g,[[0,-6],[0,6]],'#d99a1e',4)}};
function icon(k,s=58){const c=document.createElement('canvas');c.width=c.height=s*2;const g=c.getContext('2d');g.scale(s/25,s/25);g.translate(25,25);g.lineCap=g.lineJoin='round';ICON[k](g);c.style.width=c.style.height=s+'px';return c}
