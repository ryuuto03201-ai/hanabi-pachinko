// 通信：中継サーバー（MQTT）で相手を見つけ、できれば端末どうしを直接つなぐ（WebRTC）
const PUB='https://ryuuto03201-ai.github.io/hanabi-pachinko/survivor/';
const M={on:false,room:'',id:'',peers:new Map(),host:null,term:0,st:'off',play:false,ms:[],z:0,cb:{},
 rand(n=10){return Array.from(crypto.getRandomValues(new Uint8Array(n)),v=>(v%36).toString(36)).join('')},
 isHost(){return M.host===M.id},guest(){return M.on&&M.host!==M.id},
 list(){return[...M.peers.values()]},mates(){return M.list().filter(p=>p.play&&p.seen)},
 slow(){return M.list().some(p=>!p.up)},
 hello(){const i=M.cb.info();return{k:'h',n:i.n,ch:i.ch,ho:M.host,te:M.term,pl:M.play}}};
{
const HUBS=['wss://broker.emqx.io:8084/mqtt','wss://broker.hivemq.com:8884/mqtt','wss://mqtt.eclipseprojects.io:443/mqtt'];
const base=()=>'insv-v1/'+M.room+'/';let timers=[],seen=new Map();
const load=l=>new Promise((ok,ng)=>{if(window.mqtt)return ok();const s=document.createElement('script');s.src=l[0];s.onload=ok;s.onerror=()=>{s.remove();l[1]?load(l.slice(1)).then(ok,ng):ng()};document.head.append(s)});
const setSt=s=>{if(M.st!==s){M.st=s;M.cb.ui()}};
const pub=s=>{for(const m of M.ms)if(m.connected)m.publish(base()+M.id,s)};
function get(id){let p=M.peers.get(id);if(!p){if(M.peers.size>=7)return null;p={id,n:'？',ch:'',t:performance.now(),lf:0,up:false,play:false,tries:0};M.peers.set(id,p);if(M.id<id)offer(p);setTimeout(()=>raw(M.hello(),true),60)}return p}
function gone(p,why){try{p.pc?.close()}catch{}M.peers.delete(p.id);M.cb.left(p,why);if(M.host===p.id)elect();M.cb.ui()}
function elect(){const ids=[M.id,...M.peers.keys()].sort();M.host=null;if(ids[0]===M.id)claim();else setTimeout(()=>{if(M.on&&!M.host)claim()},1500)}
function claim(){M.host=M.id;M.term++;raw(M.hello(),true);M.cb.host();M.cb.ui()}
// 送信：直接つながった相手へはそちらで、つながらない相手がいれば中継にも流す
function raw(o,viaHub,fast){o.z=++M.z;const s=JSON.stringify(o);for(const p of M.peers.values())if(p.up){const c=fast?p.cf:p.cr;if(c?.readyState==='open'&&(!fast||c.bufferedAmount<60000))try{c.send(s)}catch{}}if(viaHub||M.slow())pub(s)}
M.rel=o=>M.on&&raw(o,false,false);M.fast=o=>M.on&&raw(o,false,true);
function take(id,s){if(!M.on||id===M.id||s.length>24000)return;let o;try{o=JSON.parse(s)}catch{return}if(!o||typeof o!=='object')return;const z=+o.z||0;let q=seen.get(id);if(!q)seen.set(id,q=new Set());if(q.has(z))return;q.add(z);if(q.size>600)for(const v of q){q.delete(v);if(q.size<=400)break}
 if(o.k==='x'){const p=M.peers.get(id);if(p)gone(p,'bye');return}
 const p=get(id);if(!p)return;p.t=performance.now();
 if(o.k==='h'){const nw=!p.seen;p.seen=true;p.n=String(o.n||'？').slice(0,10);p.ch=String(o.ch||'').slice(0,12);p.play=!!o.pl;const te=Math.min(1e6,+o.te||0),ho=typeof o.ho==='string'?o.ho.slice(0,16):null;if(ho&&(te>M.term||te===M.term&&(!M.host||ho<M.host))&&(ho===id||M.peers.has(ho)||!M.host)&&ho!==M.id){const was=M.isHost();M.host=ho;M.term=te;if(was)M.cb.host()}if(nw)M.cb.joined(p);M.cb.ui();return}
 if(o.k==='s'){if(o.to===M.id)sig(p,o.d);return}
 if((o.k==='p'||o.k==='e')){const key='z'+o.k;if(z<(p[key]||0))return;p[key]=z}
 M.cb.msg(p,o)}
/* 直接接続 */
function pc(p){try{p.pc?.close()}catch{}const c=p.pc=new RTCPeerConnection({iceServers:[{urls:['stun:stun.l.google.com:19302','stun:stun.cloudflare.com:3478']}]});p.up=false;c.onconnectionstatechange=()=>{if(p.pc!==c)return;if(/failed|closed/.test(c.connectionState)){p.up=false;M.cb.ui();if(M.id<p.id&&p.tries<3&&M.peers.has(p.id))setTimeout(()=>offer(p),1500)}};c.ondatachannel=e=>wire(p,e.channel);return c}
function wire(p,ch){p[ch.label==='f'?'cf':'cr']=ch;const chk=()=>{if(p.cf?.readyState==='open'&&p.cr?.readyState==='open'){p.up=true;M.cb.ui()}};ch.onopen=chk;ch.onclose=()=>{p.up=false};ch.onmessage=e=>typeof e.data==='string'&&take(p.id,e.data);chk()}
const gathered=c=>new Promise(r=>{if(c.iceGatheringState==='complete')return r();const t=setTimeout(r,1800);c.onicegatheringstatechange=()=>{if(c.iceGatheringState==='complete'){clearTimeout(t);r()}}});
async function offer(p){if(!window.RTCPeerConnection||M.noRtc)return;p.tries++;try{const c=pc(p);wire(p,c.createDataChannel('f',{ordered:false,maxRetransmits:0}));wire(p,c.createDataChannel('r'));await c.setLocalDescription(await c.createOffer());await gathered(c);if(p.pc===c)raw({k:'s',to:p.id,d:{type:'offer',sdp:c.localDescription.sdp}},true);setTimeout(()=>{if(p.pc===c&&!p.up&&p.tries<3&&M.peers.has(p.id))offer(p)},12000)}catch{}}
async function sig(p,d){if(!d||typeof d.sdp!=='string'||M.noRtc||!window.RTCPeerConnection)return;try{if(d.type==='offer'){const c=pc(p);await c.setRemoteDescription({type:'offer',sdp:d.sdp});await c.setLocalDescription(await c.createAnswer());await gathered(c);raw({k:'s',to:p.id,d:{type:'answer',sdp:c.localDescription.sdp}},true)}else if(d.type==='answer'&&p.pc?.signalingState==='have-local-offer')await p.pc.setRemoteDescription({type:'answer',sdp:d.sdp})}catch{}}
M.open=async(room,create)=>{M.close();Object.assign(M,{on:true,room,id:M.rand(8),host:null,term:0,play:false,z:0});seen=new Map();setSt('wait');if(create)claim();
 try{await load(['mqtt.min.js','../mqtt.min.js','https://cdn.jsdelivr.net/npm/mqtt@5.10.1/dist/mqtt.min.js'])}catch{setSt('lost');return}if(!M.on||M.room!==room)return;
 M.ms=HUBS.map((u,i)=>{const m=mqtt.connect(u,{clientId:'is'+M.id+i,reconnectPeriod:4000,connectTimeout:10000}),st=()=>M.on&&setSt(M.ms.some(x=>x.connected)||M.list().some(p=>p.up)?'ok':'lost');m.on('connect',()=>{m.subscribe(base()+'+');setSt('ok');raw(M.hello(),true)});m.on('close',()=>setTimeout(st));m.on('error',()=>{});m.on('message',(t,b)=>take(t.slice(base().length),b.toString()));return m});
 timers=[setInterval(()=>raw(M.hello(),true),2000),setInterval(()=>{const n=performance.now();for(const p of M.list())if(n-p.t>(p.id===M.host&&M.play?5000:8000))gone(p,'time')},1000),setTimeout(()=>{if(M.on&&!M.host)elect()},create?0:5000)]};
M.close=()=>{if(!M.on)return;try{raw({k:'x'},true)}catch{}M.on=false;M.play=false;timers.forEach(t=>{clearInterval(t);clearTimeout(t)});for(const p of M.list())setTimeout(()=>{try{p.pc?.close()}catch{}},200);M.peers.clear();const o=M.ms;M.ms=[];setTimeout(()=>o.forEach(m=>{try{m.end(true)}catch{}}),300);M.host=null;setSt('off')};
M.yield=()=>{if(M.on&&M.isHost()&&M.mates().length)raw({k:'x'},true)};
addEventListener('pagehide',()=>M.on&&raw({k:'x'},true));
}
