// Stories that last several days. One chapter for every day the house is opened: nobody can miss anything, a story waits.
// When a story is over something of it stays in the house, and a page of it in the family album.
'use strict';
const th=(n,room,x,y,h,s,say,o)=>({id:'st_'+n+room,n,room,at:[x,y,h],s,say,...o});
/* news: what one hears on coming in; things: what stands about during the chapter; pose: who is busy with it, from hour to hour */
const STORY=[
 {id:'chair',name:'Стул для мышонка',pic:'chair_3',end:'Папа сделал стул. Мышонок неделю ел только сидя.',ch:[
  {news:'Папа принёс в мастерскую дощечки. Что-то задумал.',things:[th('chair_0','workshop',585,1272,215,'planks','Дощечки для чего-то важного.')],pose:['papa','workshop','papa_make',9,19]},
  {news:'Папа приклеил две ножки. Стул пока лежит вверх ногами.',things:[th('chair_1','workshop',585,1272,215,'planks','Две ножки есть, клей сохнет.')],pose:['papa','workshop','papa_make',9,19]},
  {news:'Стул в мастерской уже стоит сам. Осталась спинка.',things:[th('chair_2','workshop',585,1272,215,'planks','Не шатается. Папа проверял.')],pose:['papa','workshop','papa_make',9,19]},
  {news:'Стул готов. Он в детской, и мышонок никого на него не пускает.',things:[],pose:['kids','nursery','kids_chair',8,20.5]}],
  stay:[th('chair_3','nursery',850,1130,205,'bench','Стул мышонка. С сердечком.',{unless:'kids_chair'})]},
 {id:'pea',name:'Горошина',pic:'story_3',end:'Из одной горошины вышло два стручка. Один оставили на семена.',ch:[
  {news:'Мышата посадили в детской горошину. Уже дважды проверили, не проросла ли.',things:[th('story_0','nursery',455,692,118,'crock','Здесь спит горошина.')]},
  {news:'Горошина проросла! В детской теперь ходят на цыпочках.',things:[th('story_1','nursery',455,692,118,'crock','Два листика. Вчера не было ни одного.')]},
  {news:'Горошина в детской догнала спичку и держится за неё.',things:[th('story_2','nursery',455,692,118,'crock','Растёт быстрее мышонка. Он мерил.')]},
  {news:'На горошине в детской цветы и два стручка.',things:[]}],
  stay:[th('story_3','nursery',455,692,118,'crock','Горошина мышат. Два стручка, никто не трогает.')]},
 {id:'sparrow',name:'Воробей',pic:'story_6',end:'Крыло зажило, и воробей улетел. Иногда заглядывает.',ch:[
  {news:'Мышата нашли на улице воробья. У него болит крыло. Он спит в корзинке в гостиной.',things:[th('story_4','room',395,1010,124,'sparrow','Тс-с. Воробей спит.')]},
  {news:'Воробей проснулся и съел шесть крошек. Считали всей семьёй.',things:[th('story_5','room',395,1010,124,'sparrow','Смотрит. Кажется, хочет ещё крошку.')]},
  {news:'Повязку сняли. Воробей сидит на краю корзинки и поглядывает на окно.',things:[th('story_6','room',395,1010,124,'sparrow','Крыло как новое. Ну, почти.')]},
  {news:'Воробей улетел. Оставил перо.',things:[th('story_7','room',395,1010,124,'basket','Корзинка пустая. Перо решили не убирать.')]}],
  stay:[th('story_7','attic',860,1010,115,'basket','Корзинка воробья. Вдруг ещё пригодится.')]},
 {id:'scarf',name:'Красный шарф',pic:'story_14',end:'Бабушка связала шарф. Мышонок ходит в нём даже дома.',ch:[
  {news:'Бабушка достала на чердаке красную шерсть и спицы.',things:[th('story_12','attic',690,1330,110,'wool','Красная шерсть. Кому – бабушка не говорит.')],pose:['grandma','attic','grandma_spin',9,20]},
  {news:'На чердаке уже полшарфа. Бабушка всё ещё не говорит, кому.',things:[th('story_13','attic',690,1330,110,'needles','Полшарфа. Мышонок ходит вокруг.')],pose:['grandma','attic','grandma_spin',9,20]},
  {news:'Шарф готов. Лежит в гостиной на лавке, а мышонок делает вид, что не заметил.',things:[th('story_14','room',480,803,72,'wool','Для мышонка. Он уже догадался.')]},
  {news:'Мышонок ходит в новом шарфе. Снимать отказывается.',things:[]}],stay:[]},
 {id:'ship',name:'Кораблик',pic:'story_10',end:'Дедушка построил корабль. Плавать он пока не будет, он красивый.',ch:[
  {news:'Дедушка нашёл половинку ореха и просил в кладовой ничего не трогать.',things:[th('story_8','pantry',700,1290,105,'nuts','Половинка ореха. Дедушка говорит, это корпус.')],pose:['grandpa','pantry','grandpa_jars',8,19]},
  {news:'В кладовой у ореха появилась мачта.',things:[th('story_9','pantry',700,1290,105,'planks','Мачта из спички. Клей ещё липкий.')],pose:['grandpa','pantry','grandpa_jars',8,19]},
  {news:'У дедушкиного кораблика теперь есть парус. Бабушка ищет носовой платок.',things:[th('story_10','pantry',700,1290,105,'curtain','Парус очень похож на платок.')]},
  {news:'Кораблик переехал на камин. Все ходят смотреть.',things:[]}],
  stay:[th('story_10','room',122,592,92,'planks','Дедушкин кораблик. Парус настоящий, из платка.')]},
 {id:'visit',name:'Ежиха в гостях',pic:'story_11',end:'Ежиха выпила четыре чашки чая и обещала прийти ещё.',ch:[
  {news:'Пришло письмо от ежихи: соскучилась, скоро зайдёт. Письмо лежит в гостиной.',things:[th('letter','room',480,803,60,'paper','«Буду послезавтра. С колючим приветом».')]},
  {news:'Завтра гости. Мама печёт пирог.',things:[th('letter','room',480,803,60,'paper','«Буду послезавтра. С колючим приветом».')],pose:['mama','kitchen','mama_dough',8,18]},
  {news:'Ежиха пришла! Сидят с бабушкой на кухне.',things:[],pose:['grandma','kitchen','guest_tea',9,20]},
  {news:'Ежиха забыла в кладовой варенье. Или не забыла.',things:[]}],
  stay:[th('story_11','pantry',250,1010,125,'jar','Сливовое, от ежихи. С дубовым листиком.')]}];
const dayOf=D=>D.getFullYear()+'.'+D.getMonth()+'.'+D.getDate();
let storyNew=null;                                         // the news of a chapter that has just begun
function tellStory(){const D=now(),d=dayOf(D),s=S.st||(S.st={i:0,c:-1,day:'',done:[]});storyNew=null;if(s.day===d||s.i>=STORY.length)return;s.day=d;s.c++;
 if(s.c>=STORY[s.i].ch.length){s.i++;s.c=0;if(s.i>=STORY.length)return}
 if(s.c===STORY[s.i].ch.length-1&&!s.done.some(q=>q.id===STORY[s.i].id))s.done.push({id:STORY[s.i].id,at:D.getTime()});
 storyNew=STORY[s.i].ch[s.c].news}
const told=id=>!!(S.st&&S.st.done.some(q=>q.id===id)),chapter=()=>S.st&&STORY[S.st.i]?STORY[S.st.i].ch[S.st.c]:null;
const poseOn=id=>Object.values(act).some(a=>a.id===id&&a.a>.5);
const ALBUM=th('story_15','room',345,803,64,'book','',{open:1});
function storyThings(){if(!S.st)return[];const L=[ALBUM],c=chapter();if(c)L.push(...c.things);for(const q of STORY)if(told(q.id)&&!(c&&STORY[S.st.i]===q&&c.things.length))L.push(...q.stay);return L.filter(q=>!q.unless||!poseOn(q.unless))}
// whoever is busy with the story is at it about half of the time
function storyCast(out,o){const c=chapter();if(!c||!c.pose)return;const[k,room,id,a,b]=c.pose;if(o.h<a||o.h>=b||!out[k]||/_bed|chess|dinner|tale/.test(out[k].id)||dice(o.day,Math.floor(o.h*60/8),'story')>.6)return;
 const s=SPOT[room][id];for(const q in out)if(q!==k&&out[q]&&out[q].room===room){const z=(SPOT[room]||{})[out[q].id];if(z&&Math.hypot(z[0]-s[0],z[1]-s[1])<235)return}out[k]={room,id}}
const coldNow=()=>/winter|autumn/.test(season()),scarfOn=()=>told('scarf')&&(coldNow()||(S.st&&STORY[S.st.i]&&STORY[S.st.i].id==='scarf'));
/* ---------- the family album: a page for every story ---------- */
function album(n){const s=S.st,P=[];for(const q of STORY){const i=STORY.indexOf(q),d=s.done.find(z=>z.id===q.id);if(d)P.push({q,d});else if(i===s.i)P.push({q})}
 n=Math.max(0,Math.min(P.length-1,n===undefined?P.length-1:n));const{q,d}=P[n],seen=q.ch.slice(0,d?q.ch.length:s.c+1);
 const pic=d?q.pic:((q.ch[s.c].things[0]||{}).n||q.pic),flap=(t,v,on)=>`<button data-p="${v}" class="leaf" ${on?'':'style="visibility:hidden"'}>${t}</button>`;
 show(`<h2>${Tr(q.name)}</h2><div class="photo"><img src="${IMG[pic]?IMG[pic].src:"art/"+pic+".webp"}" alt=""></div><p>${d?Tr(q.end):Tr(seen[seen.length-1].news)}</p><p class="small">${d?new Date(d.at).toLocaleDateString(LANG,{day:'numeric',month:'long',year:'numeric'}):Tr('Что дальше – будет видно завтра.')}</p><div class="row">${flap('‹',n-1,n>0)}<span style="padding:6px 8px">${n+1}</span>${flap('›',n+1,n<P.length-1)}</div>`,e=>{const b=e.target.closest('button');if(b){snd('page',.4);album(+b.dataset.p)}})}
/* the pose of the new chair */
SPOT.nursery.kids_chair=[840,1140,0];SPOT.nursery.kids_chair[2]=Math.round(.72*TALL(1140));PACE.kids_chair=[2600,2400];REST.kids_chair=3;DOES.kids_chair=[[2],'bench',.2];SAY.kids_chair=['Мышонок сидит на своём стуле.','Стул проверен. Держит одного мышонка.'];
ALSO.kids.push(['nursery','kids_chair',8,20.5,()=>told('chair')]);
