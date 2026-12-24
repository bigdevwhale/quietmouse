// The family on its feet. A pursuit is one picture (life.js, house.js); between pursuits every mouse is a figure of its own
// that gets up, walks through the rooms, stops at the window or the shelf, and sits down again. Coordinates are in room pixels.
'use strict';
const FOLK={mama:{home:'bedroom',h:.97,v:.36},papa:{home:'bedroom',h:1,v:.36},girl:{home:'nursery',h:.66,v:.55},boy:{home:'nursery',h:.6,v:.58},grandma:{home:'attic',h:.93,v:.27},grandpa:{home:'attic',h:.95,v:.28}};
const folk={};for(const k in FOLK)folk[k]={who:k,room:null,x:0,y:0,a:0,pose:null,todo:[],leg:0,dir:1,fr:4,wait:0,near:1};
// who is in the picture of a pursuit; the first one is whose pursuit it is
const CREW={kids_boat:['boy','girl'],kids_ride:['boy','girl'],grandpa_chess:['papa','grandpa'],grandma_tale:['grandma','girl','boy'],family_dinner:['papa','mama','girl','boy','grandma'],parents_bed:['papa','mama'],elders_bed:['grandma','grandpa']};
const OWN={mama:['mama'],papa:['papa'],kids:['girl','boy'],grandma:['grandma'],grandpa:['grandpa']};
const base=id=>id.split(':')[0],crewOf=(k,id)=>CREW[base(id)]||OWN[k]||[];
// the way from room to room: next room, and how one gets there: l r through the doorway in the side wall, u d by the ladder, door is the front door
const WAYS={street:{room:'door'},room:{street:'l',kitchen:'r',nursery:'u',workshop:'d'},kitchen:{room:'l'},nursery:{bedroom:'r',room:'d',attic:'u'},bedroom:{nursery:'l'},attic:{nursery:'d'},workshop:{pantry:'r',room:'u'},pantry:{workshop:'l'}};
// one ladder goes through the whole house: where it stands in a room, and the hatch in front of it that leads down
const LADDER={workshop:{x:700,up:1},room:{x:700,up:1,down:1},nursery:{x:700,up:1,down:1},attic:{x:161,down:1}},FOOT_Y=958,HOLE_Y=1024;
const NEXT={};for(const from in WAYS)for(const to in WAYS){if(from===to)continue;const seen={[from]:1};let q=Object.keys(WAYS[from]).map(n=>[n,n]);for(const[n]of q)seen[n]=1;while(q.length){const[n,first]=q.shift();if(n===to){NEXT[from+to]=first;break}for(const m in WAYS[n])if(!seen[m]){seen[m]=1;q.push([m,first])}}}
const gate=(from,to,lane)=>{const s=WAYS[from][to];return s==='door'?{x:845,y:1012}:s==='u'?{x:LADDER[from].x,y:FOOT_Y+8}:s==='d'?{x:LADDER[from].x,y:HOLE_Y}:{x:s==='l'?-45:1069,y:lane}};
const tallAt=(room,y)=>room==='street'&&y<1110?TALL(1110)*(1-(1110-y)*.0024):TALL(y);
/* where one stops for a moment: x, y, frame (5 from behind, 6 reaches up, 7 warms the paws, 4 stands), side, sound, words with the name in front */
const STOP={
 room:[[345,1015,7,-1,'embers','греет лапы у камина.'],[500,985,5,1,'curtain','смотрит, что там на улице.'],[885,1010,5,1,'cup','ищет чашку.'],[620,1000,6,1,'bench','что-то берёт с верстака.'],[290,1010,6,-1,'herbs','трогает лаванду.']],
 kitchen:[[420,1060,7,-1,'embers','греется у печки.'],[525,1000,5,1,'curtain','выглядывает в окошко.'],[715,1030,6,1,'plate','достаёт тарелку.'],[720,1040,6,1,'jar','проверяет варенье.']],
 nursery:[[540,985,5,1,'curtain','смотрит в окно.'],[880,1010,5,1,'drawer','ищет что-то в комоде.'],[255,1000,6,-1,'toyhorse','гладит Бурана.'],[330,1000,6,-1,'book','выбирает книжку.']],
 bedroom:[[350,1010,6,-1,'wardrobe','заглядывает в шкаф.'],[530,985,5,1,'curtain','смотрит в окно.'],[700,1010,6,1,'drawer','ищет платок в ящике.']],
 attic:[[400,1000,6,-1,'suitcase','открывает старый чемодан.'],[525,985,5,1,'floor','смотрит на крыши.'],[745,1000,6,1,'paper','разворачивает карту.']],
 workshop:[[440,1040,6,-1,'tools','выбирает стамеску.'],[790,1005,5,1,'planks','перебирает дощечки.'],[790,1050,7,1,'embers','греется у печурки.'],[540,985,5,1,'stone','смотрит в окошко под потолком.']],
 pantry:[[385,1000,6,-1,'jar','считает банки.'],[590,960,5,1,'barrel','заглядывает в бочку.'],[745,1000,6,1,'apple','выбирает яблоко.']],
 street:[[560,1125,6,1,'mailbox','проверяет, нет ли писем.'],[340,1110,5,1,'fence','смотрит за забор.'],[250,1190,4,-1,'branch','слушает птиц.'],[700,1160,4,1,'branch','дышит воздухом.']]};
const NAME={mama:'Мама',papa:'Папа',girl:'Мышка с бантиком',boy:'Мышонок',grandma:'Бабушка',grandpa:'Дедушка'},TO={room:'в гостиную',kitchen:'на кухню',nursery:'в детскую',bedroom:'в спальню',attic:'на чердак',workshop:'в мастерскую',pantry:'в кладовую',street:'на улицу'};
// things that stay when their mouse gets up: pictures left_<pursuit> of the same size and place
/* two of them meet for a moment: one picture for both, the first one stands on the left */
const MEET=[{n:'meet_0',who:['mama','boy'],say:'Мама поправляет мышонку воротник.',ok:()=>!scarfOn()},{n:'meet_1',who:['papa','grandma'],say:'Папа принёс бабушке чай.'},{n:'meet_2',who:['grandpa','girl'],say:'Дедушка нашёл орешек. Самый лучший.'},{n:'meet_3',who:['papa','mama'],say:'Папа и мама просто постояли рядом.'}];
let meets=[],metAt=0;const keyOf=b=>Object.keys(OWN).find(k=>OWN[k].includes(b));
function meet(R){const L=MEET.filter(m=>(!m.ok||m.ok())&&m.who.every(b=>free1(keyOf(b)))&&m.who.some(b=>castNow[keyOf(b)].room===R));if(!L.length||R==='street')return false;const m=L[Math.random()*L.length|0],O=solids(R),r=R_(R),half=Math.min(330,vw/2/cam.z-190),mid=R===here.id&&!whole?Math.max(230,Math.min(794,cam.x-r.x)):512;
 let best=null,bs=-1;for(let i=0;i<24;i++){const x=Math.max(220,Math.min(804,mid+(Math.random()*2-1)*Math.max(60,half))),y=1030+Math.random()*330;let q=9;for(const o of O)q=Math.min(q,Math.hypot((x-o.x)/(o.w/2+190),(y-o.y)/85));if(q>bs){bs=q;best=[x,y]}}
 if(bs<.8)return false;const M={m,room:R,x:best[0],y:best[1],a:0,t0:0,born:prev};meets.push(M);
 m.who.forEach((b,i)=>{folk[b].todo=[{room:R,x:M.x+(i?88:-88),y:M.y,s:[0,0,4,i?-1:1],M}];folk[b].wait=prev+i*300});
 if(m.who.some(b=>keyOf(b)==='kids')){const o=m.who.includes('girl')?'boy':'girl',S0=stopsIn(castNow.kids.room,o);if(S0.length){folk[o].todo=[stopFor(castNow.kids.room,o,S0[Math.random()*S0.length|0],false)];folk[o].again=1}}
 return true}
/* ---------- what stands in the way ---------- */
const solidAt={};
function solids(R){const c=solidAt[R];if(c&&prev-c.t<400&&prev>=c.t)return c.L;const r=R_(R),L=[],add=(n,x,y,h,who)=>{const i=IMG[n];if(i&&y>945&&y<1480&&h>75)L.push({x,y,w:i.width/i.height*h*.72,who})};
 for(const f of r.things||[])add(f.n,...f.at);for(const k in act){const a=act[k];if(a.id&&a.room===R){const n=base(a.id);add(n+'_0',...spot(R,n),k);for(const w of WITH[R+'/'+n]||[])add(w.n,...w.at)}}
 for(const q of leftThings(r))add(q.n,q.x,q.y,q.h);for(const q of[...feasts(now()),...storyThings(),...traces()])if(q.room===R&&(!q.when||q.when(about())))add(q.n==='vase'?vaseOf(about()):q.n,...q.at);
 if(LADDER[R]&&LADDER[R].down)L.push({x:LADDER[R].x,y:HOLE_Y,w:150});solidAt[R]={t:prev,L};return L}
const inside=(o,x,y,p)=>((x-o.x)/(o.w/2+p))**2+((y-o.y)/38)**2<1;
const KEPT=new Set(['grandma_spin','grandma_peas','kids_paint','kids_lessons','kids_book','kids_blocks','mama_dough','mama_wash','mama_water','grandpa_chess','family_dinner','kids_snow','kids_boat','mama_berries','kids_ride']);
const STAY=/_bed$|chess|dinner|tale|guest_tea|grandpa_nap|grandpa_bird|post_|cricket/;   // nobody gets up in the middle of these
let walkOn=true,errAt=0,errElse=0;
const place=(room,id,i,n)=>{const[x,y]=spot(room,id);return{room,x:Math.max(90,Math.min(934,x+(i-(n-1)/2)*(n>2?130:120))),y:y+(n>1?(i%2)*8:0)}};
// which picture each mouse belongs to now: its own pursuit first, then somebody else's it takes part in
function seats(want){const out={};for(const own of[1,0])for(const k in want){const w=want[k];if(!w)continue;const c=crewOf(k,w.id);c.forEach((b,i)=>{if(!out[b]&&(own?(OWN[k]||[]).includes(b):true))out[b]={k,room:w.room,id:w.id,...place(w.room,w.id,i,c.length)}})}return out}
function settleFolk(){const s=seats(castNow=cast());for(const b in folk){const f=folk[b],q=s[b];f.todo=[];f.at=0;f.a=0;f.climb=null;f.stand=null;f.wait=0;f.pose=q?q.k:null;f.room=q?q.room:null;if(q){f.x=q.x;f.y=q.y}}meets=[];errAt=prev+3500;errElse=prev+6000}
const floorOf=R=>R==='street'?(view()==='winter'?'snow':'grass'):FLOOR[R][1];
/* the shortest way over the floor, in cells of 32 by 20; through a thing it is long, never impossible, so nobody can be stuck */
const CEX=32,CEY=20,CNX=33,CNY=25,FTOP=985;
function route(O,x,y,p,pad){const hit=(X,Y)=>O.some(o=>inside(o,X,Y,pad)),cx=X=>Math.max(0,Math.min(CNX-1,Math.round(X/CEX))),cy=Y=>Math.max(0,Math.min(CNY-1,Math.round((Y-FTOP)/CEY))),N=CNX*CNY,cost=new Float32Array(N),D=new Float32Array(N).fill(1e9),from=new Int16Array(N).fill(-1),on=new Uint8Array(N);
 const clear=(a,b)=>{const n=Math.ceil(Math.hypot(b.x-a.x,(b.y-a.y)*1.6)/14);for(let i=1;i<n;i++)if(hit(a.x+(b.x-a.x)*i/n,a.y+(b.y-a.y)*i/n))return false;return true};
 const A={x,y};if(clear(A,p))return[p];
 for(let i=0;i<N;i++)cost[i]=hit(i%CNX*CEX,FTOP+(i/CNX|0)*CEY)?14:1;
 // from the goal back to the mouse, so that the links already lead forward
 const s=cy(p.y)*CNX+cx(p.x),e=cy(y)*CNX+cx(x),q=[s];D[s]=0;
 for(let h=0;h<q.length;h++){const i=q[h],X=i%CNX,Y=i/CNX|0;on[i]=0;for(let a=-1;a<2;a++)for(let b=-1;b<2;b++){const u=X+a,w=Y+b;if(!a&&!b||u<0||w<0||u>=CNX||w>=CNY)continue;const j=w*CNX+u,d=D[i]+cost[i]*(a&&b?1.414:1);if(d<D[j]-1e-3){D[j]=d;from[j]=i;if(!on[j]){on[j]=1;q.push(j)}}}}
 const P=[];for(let i=e,n=0;i>=0&&n<N;i=from[i],n++)P.push({x:i%CNX*CEX,y:FTOP+(i/CNX|0)*CEY});P.push(p);
 // straight lines instead of steps from cell to cell
 const W2=[];let at=A,i=0;while(i<P.length){let j=P.length-1;while(j>i&&!clear(at,P[j]))j--;W2.push(at=P[j]);i=j+1}return W2}
/* ---------- one step ---------- */
/* on the ladder. up: from the floor through the ceiling, rise: out of the hatch above; sink: into the hatch, down: from the ceiling to the floor */
function climb(f,dt,t){const c=f.climb,H=tallAt(f.room,1000)*FOLK[f.who].h,v=H*(FOLK[f.who].v*.8)*(f.hurry||1)*dt/1000,up=c.k==='up'||c.k==='rise';c.y+=up?-v:v;
 const w=f.leg|0;f.leg=(f.leg+v/(H*.13))%4;f.fr=8+((f.leg|0)>>1);if(w!==(f.leg|0)&&f.leg%2<1&&f.room===here.id&&!whole&&!sleep&&!ground)snd('planks',.05,((f.x+here.x-cam.x)*cam.z)/vw);
 if(c.k==='up'&&c.y<20){f.room=c.to;f.x=LADDER[c.to].x;c.k='rise';c.y=HOLE_Y+H*1.02}
 else if(c.k==='rise'&&c.y<=HOLE_Y){f.y=HOLE_Y+14;f.climb=null;f.fr=4;f.wait=t+250}
 else if(c.k==='sink'&&c.y>HOLE_Y+H*1.02){f.room=c.to;f.x=LADDER[c.to].x;c.k='down';c.y=20}
 else if(c.k==='down'&&c.y>=FOOT_Y+8){f.y=FOOT_Y+30;f.climb=null;f.fr=4;f.wait=t+250}}
function step1(f,to,dt,t){ // true when there
 if(f.climb){climb(f,dt,t);return false}
 if(!f.room){const home=FOLK[f.who].home,n=Object.keys(WAYS[home])[0],q=gate(home,n,1100);f.room=home;f.x=q.x;f.y=q.y;if(WAYS[home][n]==='d')f.climb={k:'rise',to:home,y:HOLE_Y+tallAt(home,1000)*FOLK[f.who].h}}
 if(f.wait>t)return false;
 const legKey=f.room+'>'+to.room+(to.x|0)+','+(to.y|0);if(f.legKey!==legKey){f.legKey=legKey;f.legT=t}
 const far=f.room!==to.room,nx=far?NEXT[f.room+to.room]:null,p=far?gate(f.room,nx,FOLK[f.who].h<.7?1230:1120):to,v=tallAt(f.room,f.y)*FOLK[f.who].v*(f.hurry||1)*dt/1000;
 let L=Math.hypot(p.x-f.x,(p.y-f.y)*1.6);
 if(L<=v+.5){f.x=p.x;f.y=p.y;f.way=null;if(!far)return true;const s=WAYS[f.room][nx];if(s==='u'||s==='d'){f.climb={k:s==='u'?'up':'sink',to:nx,y:s==='u'?FOOT_Y+8:HOLE_Y};f.leg=0;return false}const q=gate(nx,f.room,p.y);const old=f.room;f.room=nx;f.x=q.x;f.y=q.y;f.wait=t+250;return false}
 // the whole way round the furniture and whoever stands still is known before the first step; a new one only when something has moved
 let c=p;if(t-f.legT<40000){const pad=tallAt(f.room,f.y)*FOLK[f.who].h*.15,O=solids(f.room).concat(Object.values(folk).filter(o=>o!==f&&o.room===f.room&&!o.pose&&o.fr>3&&!o.climb&&o.a>.5&&(o.at||o.here)).map(o=>({x:o.x,y:o.y,w:tallAt(o.room,o.y)*FOLK[o.who].h*.25}))).filter(o=>!inside(o,p.x,p.y,pad)),
   key=legKey+'|'+(p.x|0)+','+(p.y|0)+O.map(o=>(o.x/8|0)+'.'+(o.y/8|0)).join();
  if(!f.way||f.wayKey!==key){f.wayKey=key;f.way=route(O,f.x,f.y,p,pad)}
  while(f.way.length>1&&Math.hypot(f.way[0].x-f.x,(f.way[0].y-f.y)*1.6)<=v+.5)f.way.shift();
  c=f.way[0]||p}
 const dx=c.x-f.x,dy=c.y-f.y;L=Math.hypot(dx,dy*1.6)||1;const k=Math.min(1,v/L),sx=dx*k,sy=dy*k;
 f.x+=sx;f.y+=sy;if(Math.abs(dx)>3)f.dir=dx<0?-1:1;
 const w=f.leg;f.leg=(f.leg+v/(tallAt(f.room,f.y)*FOLK[f.who].h*.15))%4;f.fr=Math.floor(f.leg);
 if((w|0)!==(f.leg|0)&&f.fr%2===0&&f.room===here.id&&!whole&&!sleep&&!ground&&f.a>.5)snd(floorOf(f.room),.07,((f.x+here.x-cam.x)*cam.z)/vw);
 return false}
// the stops of a room that are not taken, not right behind somebody, and, in the room we look at, on the screen
function stopsIn(R,b){const at=Object.values(act).filter(a=>a.id&&a.room===R&&!a.out&&!crewOf('',a.id).includes(b)&&!(folk[b].pose&&act[folk[b].pose]===a)).map(a=>spot(R,a.id)[0]),
 free=STOP[R].filter(s=>!Object.values(folk).some(f=>f.who!==b&&f.todo.some(q=>q.room===R&&Math.abs(q.x-s[0])<150))&&!at.some(x=>Math.abs(x-s[0])<125)),r=R_(R),half=vw/2/cam.z-70,seen=free.filter(s=>Math.abs(r.x+s[0]-cam.x)<half);
 return R===here.id&&!whole&&seen.length?seen:free}
const stopFor=(R,b,s,say)=>({room:R,x:s[0],y:s[1]+(FOLK[b].h<.7?30:0),s,ms:3500+Math.random()*4500,say});
function errand(k,room){const w=castNow[k],c=crewOf(k,w.id),R=room||w.room;let said=false;
 c.forEach((b,i)=>{const L=stopsIn(R,b),out=[];let n=1+(Math.random()<.45);while(n--&&L.length){out.push(stopFor(R,b,L.splice(Math.random()*L.length|0,1)[0],!i&&!said));said=true}
  folk[b].todo=out;folk[b].wait=prev+i*700;folk[b].again=1});return c.some(b=>folk[b].todo.length)}
const free1=k=>{const w=castNow[k],a=act[k];return w&&OWN[k]&&a&&a.id===w.id&&a.room===w.room&&a.a>=1&&prev-(a.since||0)>15000&&!STAY.test(base(w.id))&&!w.id.includes(':')&&!(S.craft&&!S.craft.paused&&WORK[S.craft.id].who===k)&&!crewOf(k,w.id).some(b=>folk[b].todo.length)};
const busy=()=>Object.values(folk).filter(f=>f.todo.length).length;
function errands(t){if(sleep||ground||!walkOn)return;const pick=L=>L[Math.random()*L.length|0];
 // in the room we look at somebody always gets up before long; into an empty one somebody comes
 if(!whole&&t>errAt){const mine=Object.keys(OWN).filter(k=>free1(k)&&castNow[k].room===here.id),others=Object.keys(OWN).filter(k=>free1(k)&&castNow[k].room!==here.id);const k=mine.length&&(Math.random()<.75||!others.length)?pick(mine):busy()<3?pick(others):null;
  const met=t>metAt&&Math.random()<.5&&meet(here.id);if(met)metAt=t+45000;errAt=t+(met||k&&errand(k,here.id)?11000+Math.random()*9000:2500)}
 if(t>errElse){const L=Object.keys(OWN).filter(k=>free1(k)&&(whole||castNow[k].room!==here.id));if(L.length&&busy()<4){const k=pick(L),near=Object.keys(WAYS[castNow[k].room]);if(Math.random()<.25&&meet(castNow[k].room));else errand(k,Math.random()<.35?pick(near):null)}errElse=t+(whole?5000:9000)+Math.random()*7000}}
/* ---------- everybody, every frame ---------- */
function direct(t){let dt=t-was;was=t;if(dt>2e4&&walkOn){settleAll();return}dt=Math.max(0,Math.min(100,dt));
 if(t-castAt>400||t<castAt){castAt=t;castNow=cast()}const want=castNow,seat=seats(want);errands(t);
 for(const k in DAY){const a=act[k]||(act[k]={id:null,room:null,a:0,f:0,n:0,t:1,next:0}),w=want[k]||null,crew=w?crewOf(k,w.id).filter(b=>seat[b]&&seat[b].k===k):[];
  if(a.id&&w&&a.id!==w.id&&a.room===w.room&&base(a.id)===base(w.id)&&!a.out){a.id=w.id;if(w.id.includes(':')){a.f=a.n;a.n=+w.id.split(':')[1];a.t=0}a.next=t+2500}
  const going=a.id&&(a.out||!w||a.id!==w.id||a.room!==w.room||crew.some(b=>folk[b].todo.length));
  if(going){if(!a.out){a.out=1;const c=crewOf(k,a.id);c.forEach((b,i)=>{const f=folk[b];if(f.pose!==k)return;Object.assign(f,place(a.room,a.id,i,c.length));f.pose=null;f.fr=4;f.wait=Math.max(f.wait,t+350)})}
   a.a-=dt/420;if(a.a<=0){a.id=a.room=null;a.a=0;a.out=0}}
  else if(!a.id&&w){if(crew.every(b=>folk[b].here===k&&!folk[b].todo.length)){a.id=w.id;a.room=w.room;a.a=0;a.out=0;a.f=a.n=w.id.includes(':')?+w.id.split(':')[1]:0;a.t=1;a.next=t+2500;a.since=t;for(const b of crew)folk[b].pose=k}}
  else if(w){a.a=Math.min(1,a.a+dt/420);
   if(a.t<1)a.t=Math.min(1,a.t+dt/280);
   else if(t>a.next&&!w.id.includes(':')){a.f=a.n;const id=w.id,P=PACE[id]||[3000,4500];let n;
    if(/_bed$/.test(id)){n=a.f===0?1:0;a.next=t+3200;if(Math.random()<.06)n=2}
    else{const rest=REST[id]??-1,night=hour()>=20.5;do n=Math.floor(Math.random()*4);while(n===a.f||(n===rest&&Math.random()>(night?.5:.14)));
     a.next=t+(n===rest?7000:P[0]+Math.random()*P[1]);if(a.room===here.id&&!whole)foley(id,n)}
    a.n=n;a.t=0}}}
 for(const M of meets){const F=M.m.who.map(b=>folk[b]),here2=F.every(f=>f.todo[0]&&f.todo[0].M===M&&f.at);if(here2&&!M.t0){M.t0=t;if(M.room===here.id&&!whole&&!ground&&!sleep)say(Tr(M.m.say))}
  const on=M.t0&&t-M.t0<7500;M.a=Math.max(0,Math.min(1,M.a+(on?dt:-dt)/420));if((M.t0&&!on)||t-M.born>50000||!F.some(f=>f.todo[0]&&f.todo[0].M===M)){M.end=1;for(const f of F)if(f.todo[0]&&f.todo[0].M===M){f.todo.shift();f.at=0;f.fr=4;f.wait=t+600}}}
 meets=meets.filter(M=>!M.end||M.a>0);
 for(const b in folk){const f=folk[b],q=seat[b];f.here=null;
  if(f.pose){f.a=Math.max(0,f.a-dt/420);continue}
  const stop=f.todo[0];if(!f.room&&!q&&!stop){f.a=0;continue}
  const home=FOLK[b].home,exit=()=>({room:home,...gate(home,Object.keys(WAYS[home])[0],1120)}),to=stop||q||exit();
  f.hurry=f.room&&f.room!==here.id&&!whole?3:1;           // nobody sees them: no need to dawdle
  const there=step1(f,to,dt,t),two=stop&&stop.M&&stop.M.t0;f.a=Math.max(0,Math.min(1,f.a+(two?-dt:dt)/420));
  if(!there){f.at=0;if(!f.climb&&f.wait>t&&f.fr<4&&f.x>0&&f.x<1024)f.fr=4;continue}
  if(stop){if(!f.at){f.at=t;f.fr=stop.s[2];f.dir=stop.s[3];if(!stop.M&&f.room===here.id&&!whole&&!ground&&!sleep){snd(stop.s[4],.22,((f.x+here.x-cam.x)*cam.z)/vw);if(stop.say&&Math.random()<.4&&Math.abs(f.x+here.x-cam.x)*cam.z<vw/2)say(Tr(NAME[b])+' '+Tr(stop.s[5]))}}
   else if(!stop.M&&t-f.at>stop.ms){f.todo.shift();f.at=0;f.fr=4;f.wait=t+300}}
  else if(q){if(!f.at)f.at=t;
   // the other one is still away: no use standing here
   if((f.again&&t-f.at>2600||t-f.at>7000)&&crewOf(q.k,q.id).some(o=>o!==b&&seat[o]&&seat[o].k===q.k&&folk[o].here!==q.k)){const L=stopsIn(q.room,b);f.again=0;if(L.length){f.todo=[stopFor(q.room,b,L[Math.random()*L.length|0],false)];f.at=0;continue}}
   f.here=q.k;f.fr=4;f.dir=q.x<=spot(q.room,q.id)[0]?1:-1}
  else{f.room=null;f.a=0}}}
/* ---------- on the screen ---------- */
const OUTFIT=b=>b==='boy'&&scarfOn()?'scarf':b;
function walkers(r){const L=[];for(const M of meets)if(M.a>0&&M.room===r.id){const q=Math.max(0,Math.min(1,(prev-M.t0-3300)/350)),o={x:M.x,y:M.y,h:TALL(M.y)*.98,ns:1,M};if(q<1)L.push({...o,ns:0,n:M.m.n+'_0',a:M.a*(1-Math.max(0,q-.4)/.6)});if(q>0)L.push({...o,y:M.y+.1,n:M.m.n+'_1',a:M.a*Math.min(1,q/.6)})}
 for(const b in folk){const f=folk[b];if(f.room!==r.id||f.a<=0)continue;if(f.climb){const c=f.climb,low=c.k==='up'||c.k==='down';L.push({n:'walk_'+OUTFIT(b)+'_'+f.fr,x:f.x,y:c.y,z:low?FOOT_Y+1:HOLE_Y,h:tallAt(r.id,1000)*FOLK[b].h*1.25,a:f.a,ns:1,w:f,clip:low?[CEIL,W+W]:[0,HOLE_Y+8]});continue}
  const edge=r.id==='street'?Math.min(1,(f.y-1000)/45):1;if(f.wait>prev&&(f.x<-40||f.x>1064||(r.id==='street'&&f.y<1015&&!f.at)))continue;
  L.push({n:'walk_'+OUTFIT(b)+'_'+f.fr,x:f.x,y:f.y+(f.fr<4?-Math.abs(Math.sin(f.leg*Math.PI/2))*3:0),h:tallAt(r.id,f.y)*FOLK[b].h*1.25,a:f.a*Math.max(.05,edge),ns:0,w:f,flip:f.dir<0})}return L}
const walkSay=f=>{const s=f.todo[0];if(s&&s.M)return Tr(NAME[f.who])+' '+Tr('кого-то ищет.');if(s&&f.at)return Tr(NAME[f.who])+' '+Tr(s.s[5]);const q=seats(castNow)[f.who],R=s?s.room:q&&q.room;return R&&R!==f.room?Tr(NAME[f.who])+' '+Tr('идёт '+TO[R]+'.'):Tr(NAME[f.who])+' '+Tr(f.who==='girl'||f.who==='boy'?'куда-то торопится.':'никуда не торопится.')};
function touchWalker(f,sx){if(f.climb){snd('planks',.4,sx);say(walkSay(f));return}
 const v={girl:'kids',boy:'kids',grandma:'old',grandpa:'old'}[f.who]||f.who;snd(SND[v]?v:'mama',.6,sx);say(walkSay(f));if(f.fr<4){f.fr=4;f.wait=prev+1700}}
// the ladder, the hatches and the doorways of a room
function passages(r){const L=[],q=LADDER[r.id],w=WAYS[r.id];if(q){if(q.up){L.push({n:'ladder',x:q.x,y:FOOT_Y,h:FOOT_Y+30,a:1,ns:1,clip:[CEIL,W+W]});L.push({n:'hatch_up',x:q.x,y:78,h:84,a:1,ns:1,z:FOOT_Y-1})}if(q.down)L.push({n:'hatch',x:q.x,y:HOLE_Y+26,h:HATCH_H,a:1,ns:1,z:HOLE_Y-1})}
 for(const to in w)if(w[to]==='l'||w[to]==='r')L.push({n:'doorway',x:w[to]==='r'?W-DOOR_W/2:DOOR_W/2,y:1236,h:DOOR_H,a:1,ns:1,z:1001,flip:w[to]==='l'});return L}
const CEIL=40,HATCH_H=128,DOOR_W=96,DOOR_H=600;
// things without their mouse
function leftThings(r){const L=[];for(const k in castNow||{}){const w=castNow[k];if(!w||w.room!==r.id||!walkOn)continue;const id=base(w.id),a=act[k],on=a&&a.id&&a.room===r.id&&base(a.id)===id?a.a:0;if(!KEPT.has(id)||on>=1||!crewOf(k,id).length)continue;
  const[x,y,h]=spot(r.id,id);L.push({n:'left_'+id,x,y:y-.5,h,a:1,ns:1,flip:FLIP[id]})}return L}
