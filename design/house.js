// The house: where the rooms are, what can be lit, who is where at what hour. Coordinates are in room pixels (1024 x 1536).
'use strict';
const fire=(o)=>Object.assign({kind:'fire',p:1},o),lamp=(o)=>Object.assign({kind:'lamp',p:.95,say:['Огонёк горит.','Огонёк погас.']},o);
const HOUSE=[
 {id:'attic',name:'Чердак',col:.5,row:0,home:512,lights:{
   lamp:lamp({x:790,y:385,r:1150,hit:[710,190,880,480],day:[[790,385,46]],say:['Фонарь горит.','Фонарь погас.']})},
  things:[{n:'elders_bed_3',at:[655,1100,235],not:['elders_bed']}]},
 {id:'nursery',name:'Детская',col:0,row:1,home:560,lights:{
   lamp:lamp({x:880,y:620,r:860,hit:[790,470,980,690],day:[[880,630,36]],say:['Фонарик горит.','Фонарик погас.']})},
  things:[{n:'kids_bed_3',at:[375,1130,215],not:['kids_bed']}]},
 {id:'bedroom',name:'Спальня',col:1,row:1,home:600,lights:{
   lamp:lamp({x:950,y:585,r:900,hit:[880,540,1024,690],day:[[950,583,20]],say:['Свеча зажглась.','Свеча погасла.']})},
  things:[{n:'parents_bed_3',at:[560,1260,310],not:['parents_bed','mama_bed']}]},
 {id:'street',name:'Улица',col:-1,row:2,home:640,door:[750,690,940,1000],lights:{
   lamp:lamp({x:940,y:760,r:520,when:(h,d)=>d>.35,hit:[895,570,1015,760],day:[[955,695,50]],say:['Фонарь над дверью горит.','Фонарь над дверью погас.']})},
  panes:[[957,692,130],[702,692,150],[203,812,62],[368,792,58]],things:[]},
 {id:'room',name:'Гостиная',col:0,row:2,home:390,lights:{
   fire:fire({x:118,y:800,r:960,when:h=>h>=16||h<1||(h>6.5&&h<10),hit:[0,640,280,930],day:[[118,812,116]],spark:[80,80,800],say:['Камин разгорается.','Угли гаснут.']}),
   candles:{kind:'candle',x:135,y:510,r:620,p:.8,when:h=>(h>=17.5&&h<23.2)||(h>=1&&h<5),hit:[0,482,240,600],day:[[52,500,26],[190,498,26]],say:['Свечи зажглись.','Свечи погасли.']},
   lamp:lamp({x:790,y:275,r:640,p:.9,when:h=>h>=16.5&&h<22,hit:[715,60,870,330],day:[[790,275,68]],say:['Лампа горит.','Лампа погасла.']}),
   stove:fire({x:905,y:790,r:330,p:.7,loud:.3,when:h=>(h>=7&&h<9)||(h>=14&&h<15)||(h>=18.5&&h<20.5),hit:[800,590,1024,920],day:[[905,785,52]],steam:[893,660],say:['Чайник скоро зашумит.','Плита остывает.']})},
  things:[
   {n:'rocker',at:[222,1150,268],not:['mama_knit','mama_tea'],off:c=>c&&!c.paused&&c.id==='dress'},
   {n:'armchair',at:[596,1215,208],not:['papa_read','grandpa_chess'],off:c=>c&&!c.paused&&(c.id==='chair'||c.id==='picture')},
   {n:'wool',at:[92,1225,84],off:c=>c&&!c.paused&&c.id==='dress'}]},
 {id:'kitchen',name:'Кухня',col:1,row:2,home:390,lights:{
   range:fire({x:190,y:830,r:880,loud:.8,when:h=>(h>=6.5&&h<9.5)||(h>=11.3&&h<14)||(h>=16.5&&h<22),hit:[0,520,350,950],day:[[190,835,96]],steam:[135,560],say:['Печь затопили.','Печь остывает.']}),
   lamp:lamp({x:795,y:285,r:760,hit:[700,60,890,330],day:[[795,285,68]],say:['Лампа горит.','Лампа погасла.']})},
  things:[{n:'cauldron',at:[262,1150,205]}]},
 {id:'workshop',name:'Мастерская',col:0,row:3,home:420,lights:{
   lamp:lamp({x:520,y:430,r:860,hit:[420,60,630,470],day:[[520,440,60]],say:['Лампа горит.','Лампа погасла.']}),
   stove:fire({x:910,y:775,r:560,p:.85,loud:.6,when:h=>(h>=8.3&&h<12.5)||(h>=13.8&&h<19),hit:[810,480,1024,930],day:[[895,780,52]],spark:[880,30,780],say:['Печурка загудела.','Печурка остывает.']})},things:[]},
 {id:'pantry',name:'Кладовая',col:1,row:3,home:470,lights:{
   lamp:lamp({x:840,y:345,r:980,hit:[750,80,950,400],day:[[840,345,42]],say:['Фонарь горит.','Фонарь погас.']})},things:[]}];

const SPOT={any:{},
 room:{mama_knit:[222,1150,430],mama_tea:[222,1150,430],mama_sew:[372,1130,450],papa_read:[588,1215,410],papa_make:[468,1235,345],papa_paint:[478,1235,450],
  kids_book:[375,1405,215],kids_lessons:[370,1425,300],grandpa_chess:[540,1235,312]},
 kitchen:{mama_cook:[415,1140,440],grandma_peas:[620,1370,360],cricket_violin:[640,1130,215]},
 nursery:{kids_bed:[375,1130,250],kids_blocks:[450,1390,270]},
 bedroom:{parents_bed:[560,1260,330],mama_bed:[560,1260,330]},
 attic:{elders_bed:[655,1100,255],grandma_spin:[375,1330,390],mama_wash:[480,1410,430],papa_paint:[600,1370,450]},
 workshop:{papa_make:[350,1270,365]},
 pantry:{grandpa_jars:[450,1170,440]},
 street:{grandpa_sweep:[770,1200,420],kids_snow:[520,1420,300],kids_boat:[520,1420,250],post_mail:[470,1110,400]}};
const FLIP={papa_read:1,mama_cook:1};
// what stands beside a resident at work
const WITH={get'workshop/papa_make'(){return typeof S!=='undefined'&&S.st&&STORY[S.st.i]&&STORY[S.st.i].id==='chair'&&S.st.c<3?[]:[{n:'chair_0',at:[585,1272,215]}]},'attic/papa_paint':[{n:'picture_2',at:[815,1366,345]}]};
const WORK={dress:{at:[165,1130,340],who:'mama',pose:'mama_sew',name:'Платье',ing:'Мама шьёт платье',left:'Платье осталось недошитым',done:'Платье готово',bench:[420,150]},
 chair:{at:[668,1236,210],who:'papa',pose:'papa_make',name:'Стульчик',ing:'Папа мастерит стульчик',left:'Стульчик остался недоделанным',done:'Стульчик готов',bench:[508,132]},
 picture:{at:[690,1228,350],who:'papa',pose:'papa_paint',name:'Картина',ing:'Папа пишет море по памяти',left:'Картина осталась недописанной',done:'Картина дописана',bench:[600,112]},
 lantern:{at:[622,1425,205],who:'kids',pose:'kids_lessons',name:'Фонарик',ing:'Мышата клеят бумажный домик',left:'Фонарик остался недоклеенным',done:'Фонарик светится',bench:[682,120]}};
const DAY={ // from hour, room, what
 mama:[[0,'bedroom','parents_bed'],[6.5,'room','mama_tea'],[7.8,'kitchen','mama_cook'],[9.3,'attic','mama_wash'],[10.5,'room','mama_knit'],[11.7,'kitchen','mama_cook'],[13.3,'room','mama_tea'],[14.5,'room','mama_knit'],[17,'kitchen','mama_cook'],[19,'room','mama_knit'],[22,'room','mama_tea'],[23,'bedroom','parents_bed']],
 papa:[[0],[6.5,'room','papa_read'],[8.5,'workshop','papa_make'],[12.5,'room','papa_read'],[14,'workshop','papa_make'],[15.5,'attic','papa_paint'],[17.5,'room','papa_read'],[19.5,'room','grandpa_chess'],[21.5,'room','papa_read'],[23]],
 kids:[[0,'nursery','kids_bed'],[7.8,'room','kids_book'],[9.5,'room','kids_lessons'],[11.5,'street','kids_out'],[13.3,'nursery','kids_blocks'],[15,'street','kids_out'],[16.3,'room','kids_lessons'],[17.8,'nursery','kids_blocks'],[19,'room','kids_book'],[21,'nursery','kids_bed']],
 grandma:[[0,'attic','elders_bed'],[7,'kitchen','grandma_peas'],[10.6,'attic','grandma_spin'],[11.8,'kitchen','grandma_peas'],[14,'attic','grandma_spin'],[17,'kitchen','grandma_peas'],[18.8,'attic','grandma_spin'],[22,'attic','elders_bed']],
 grandpa:[[0],[7,'pantry','grandpa_jars'],[9.3,'street','grandpa_sweep'],[11.3,'pantry','grandpa_jars'],[13.6,'street','grandpa_sweep'],[15,'pantry','grandpa_jars'],[19.4]],
 post:[[0],[8,'street','post_mail'],[9.2],[11,'street','post_mail'],[12],[16.2,'street','post_mail'],[17.3]],
 cricket:[[0]]};
// the plan of the day bends to the sky, the sun and the weekend. o: h hour, d darkness 0..1, sky, storm, free (weekend), sunday, season
function adapt(out,o){const wet=o.sky==='rain',is=(k,id)=>out[k]&&out[k].id===id,put=(k,room,id)=>{out[k]=room?{room,id}:null};
 // no school at the weekend: blocks in the morning, a walk in the afternoon
 if(o.free&&is('kids','kids_lessons'))o.h<12?put('kids','nursery','kids_blocks'):put('kids','street','kids_out');
 // light dry evenings are for playing outside
 if(is('kids','kids_book')&&o.h>=19&&!wet&&o.d<.35&&(o.free||o.season==='summer'))put('kids','street','kids_out');
 if(is('kids','kids_out')&&(wet||o.d>.7))o.h<14?put('kids','room','kids_book'):put('kids','nursery','kids_blocks');
 // rain, and Saturday or Sunday after dinner: draughts instead of the broom and the plane
 if(is('grandpa','grandpa_sweep')&&o.h>=13&&(wet||o.free)){put('grandpa');put('papa','room','grandpa_chess')}
 else if(is('grandpa','grandpa_sweep')&&wet)put('grandpa','pantry','grandpa_jars');
 if(o.free&&is('papa','papa_make')&&o.h<12.5)put('papa','room','papa_read');
 // washing dries only when it is dry outside
 if(wet&&is('mama','mama_wash'))put('mama','room','mama_knit');
 if(o.sunday)put('post');
 // the cricket with his violin is gone together with all the music
 }
const WET={kids_book:'На улице дождь. Зато есть книжка про море.',kids_blocks:'Гулять мокро. Мышата строят башню повыше.',grandpa_chess:'В дождь дедушка всегда зовёт папу играть в шашки.',grandpa_jars:'Дедушка пережидает дождь среди варенья.',mama_knit:'Бельё в дождь не сохнет. Мама вяжет.',papa_read:'Папа читает под дождь.',post_mail:'Почтальон прячет письма под плащ.'};
const SAY={mama_knit:['Мама вяжет шарф. Кому – пока секрет.','Мама считает петли.'],mama_tea:['Мама пьёт чай с чабрецом.','Мама просто сидит. Так тоже можно.'],mama_cook:['На плите суп из одной горошины. Хватит всем.','Мама пробует, не пора ли солить.'],mama_sew:['Стежок, ещё стежок.'],mama_wash:['Мама развешивает бельё. Один носок опять пропал.'],
 papa_read:['Папа читает. Эту книгу он читает с осени.','Папа дошёл до самого интересного места.'],papa_make:['Папа строгает. Торопиться некуда.','Пахнет стружкой.'],papa_paint:['Папа рисует море, которое видел один раз.'],
 kids_book:['Мышата рассматривают картинки.','Мышата шепчутся над книжкой.'],kids_lessons:['Мышата делают уроки.','Сложная задача: три крошки на двоих.'],kids_bed:['Мышата спят. Тише.'],kids_blocks:['Башня уже выше брата.','Мышата строят башню.'],kids_snow:['Мышата лепят снежную мышь.'],kids_boat:['Кораблик плывёт на тот берег лужи.'],
 grandma_spin:['Бабушка прядёт. Колесо чуть поскрипывает.','Бабушка вспоминает песню.'],grandma_peas:['Бабушка лущит горох. Одного стручка хватит на неделю.'],elders_bed:['Бабушка с дедушкой спят.'],parents_bed:['Мама с папой спят.'],mama_bed:['Мама спит.'],
 grandpa_jars:['Дедушка проверяет варенье.','Дедушка ищет банку с малиной.'],grandpa_sweep:['Дедушка подметает у порога.','Дедушка смотрит, какая будет погода.'],grandpa_chess:['Папа с дедушкой играют в шашки. Дедушка поддаётся.','Пуговицы ходят по диагонали.'],
 post_mail:['Почтальон разбирает письма.'],cricket_violin:['Сверчок играет за печкой.','Сверчок настраивает скрипку.']};
const EMPTY='Сейчас тут никого. Тихо.';
// how often a pose changes (ms: at least, plus up to) and which frame is the resting one
const PACE={mama_sew:[1500,900],papa_make:[1500,900],papa_paint:[1700,1200],mama_cook:[1500,1000],grandma_spin:[1300,700],grandpa_sweep:[1300,800],cricket_violin:[900,600],kids_snow:[2200,1800]};
const REST={mama_tea:3,mama_knit:3,papa_read:3,kids_book:3,mama_cook:3,papa_make:3,papa_paint:3,mama_sew:3,grandma_spin:3,grandma_peas:3,grandpa_jars:3,grandpa_sweep:3,mama_wash:3,cricket_violin:3,post_mail:3};
