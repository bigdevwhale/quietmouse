// What makes the house alive: everything that answers a touch, what changes from visit to visit, and the small guests.
// Coordinates are in room pixels (1024 x 1536).
'use strict';
/* ---------- things painted on the walls: [x0,y0,x1,y1, sound, motion (s swing, h hop, r rustle), words...] ---------- */
const HIT={
 room:[[155,60,350,285,'herbs','s','Лаванда, ромашка и шалфей.','Пахнет летом.'],[215,450,340,498,'wall','','Крючки ждут мокрых шапок.'],
  [310,195,400,700,'curtain','r'],[650,195,728,700,'curtain','r'],[795,395,895,460,'cup','h','Жёлуди. На чёрный день.'],[895,335,1024,460,'jar','h','Огурчик. Один, зато целый.'],
  [825,595,990,712,'kettle','h','Чайник ещё тёплый.'],[300,790,728,915,'bench','h'],[0,600,280,645,'brick','']],
 kitchen:[[325,185,440,375,'ladles','s','Половник и шумовка. Раньше были напёрстками.'],[465,185,548,378,'herbs','s','Лук. Мама плачет, но режет.'],[558,185,640,385,'herbs','s','Сушёные грибы.'],
  [350,415,435,705,'curtain','r'],[620,415,682,705,'curtain','r'],[555,600,622,702,'crock','h','Вереск на окне.'],[60,530,215,722,'pot','h','Суп почти готов. Он всегда почти готов.'],[218,645,348,722,'pan','h'],
  [60,110,315,512,'brick',''],[785,330,872,420,'teapot','h'],[875,330,992,420,'crock','h','Молочник с голубыми цветами.'],[750,485,995,555,'cup','h','Чашки из желудей.'],[745,562,990,668,'plate','h','Тарелки. Кто-то носил их на пальто.'],
  [745,690,992,808,'jar','h','Вишня, огурцы, крыжовник.'],[705,395,1022,945,'wardrobe','r']],
 attic:[[10,785,342,902,'suitcase','h','Чемодан, с которым дедушка приехал.','В чемодане ёлочные игрушки.'],[30,692,150,786,'tin','h','Жестянка с пуговицами.'],[133,538,268,732,'cage','h','Клетка пустая. Дверцу сняли нарочно.'],
  [150,722,352,790,'paper','h','Старые карты. На одной отмечен сыр.'],[790,552,900,650,'wool','h','Шерсть. Бабушка напряла.'],[893,480,980,650,'herbs','r'],[795,640,1000,902,'brick','']],
 nursery:[[712,215,1008,338,'bunting','s'],[748,342,862,492,'paper','s','Кошка. Рисовали по рассказам.'],[886,348,1002,492,'paper','s','Солнце. Рисовали с натуры.'],[8,588,150,738,'toyhorse','h','Конь на пуговицах. Зовут Буран.'],
  [152,642,218,735,'top','h','Юла. Папа выточил.'],[222,606,328,732,'book','h','Три книжки. Все про море.'],[768,692,1000,898,'drawer','h','Комод из спичечных коробков.'],[318,195,400,702,'curtain','r'],[660,195,748,702,'curtain','r'],[5,720,340,820,'bench','']],
 bedroom:[[15,372,288,902,'wardrobe','r','В шкафу два платья и один жилет.','Шкаф был футляром. От чего – забыли.'],[762,235,868,402,'frame','s','Папоротник с первой прогулки.'],[888,272,988,432,'frame','s','Клевер. Четырёхлистный.'],
  [762,432,878,678,'frame','h','Зеркало помнит всех.'],[748,655,1005,912,'drawer','h','В ящике письма, перевязанные ниткой.'],[312,195,400,702,'curtain','r'],[660,195,738,702,'curtain','r']],
 street:[[88,690,302,842,'teapot','h','В чайнике живёт ежиха. Соседка.'],[312,655,518,828,'boot','h','В ботинке живёт почтальон. Левый этаж свободен.'],[538,772,662,988,'mailbox','h','Писем нет. Есть листик.'],
  [40,825,570,958,'fence','','Забор из карандашей и спичек.'],[0,395,302,700,'branch','r','С рябины что-то упало.'],[648,585,758,768,'window','','За окошком кто-то ходит.'],[925,0,1024,255,'smoke','','Дымок пахнет поленом.'],[625,255,1024,480,'roof',''],[625,480,1024,985,'brick','']],
 workshop:[[48,360,122,572,'saw','s','Пила. Одолжена у лобзика.'],[122,392,192,572,'tools','s'],[192,396,282,552,'tools','s','Стамески по росту.'],[278,380,392,562,'hammer','s','Киянка.'],[22,575,172,700,'brushes','h'],
  [188,612,322,702,'plane','h','Рубанок. Осторожно, стружка.'],[355,645,488,788,'vise','h'],[98,762,388,858,'tools','h'],[90,872,392,932,'paper','r','Стружка. Ею хорошо топить.'],[8,700,462,930,'bench','h'],
  [712,312,990,442,'brushes','h','Краски в напёрстках: мох, охра, снег, море.'],[686,588,828,922,'planks','r','Дощечки от эскимо.']],
 pantry:[[22,205,190,362,'basket','h','Корзинка для пикника.'],[198,218,312,358,'grinder','h','Кофемолка. Мелет жёлуди.'],[32,385,312,528,'jar','h','Малина, огурцы, малина.'],[46,555,178,688,'plate','h','Сыр под колпаком. По праздникам.'],[182,555,308,688,'crock','h','Мёд. От знакомой пчелы.'],
  [32,712,228,842,'crock','h'],[225,708,316,832,'jar','h','Крыжовник прошлого лета.'],[0,320,340,900,'bench',''],[388,612,520,798,'barrel','h','Квас.'],[520,612,655,798,'barrel','h','Капуста.'],[698,402,872,660,'wheat','r','Колоски. Три – уже урожай.'],
  [784,695,1024,878,'apple','h','Яблоки. Одного хватает на месяц.'],[686,662,852,852,'nuts','h','Орехи. Дедушка их пересчитывает.'],[820,552,998,740,'nuts','h'],[330,425,712,850,'brick','']]};
const FLOOR={room:[895,'floor'],kitchen:[935,'tile'],attic:[898,'floor'],nursery:[888,'floor'],bedroom:[888,'floor'],street:[985,'ground'],workshop:[905,'stone'],pantry:[868,'earth']};
const RUG={room:[500,1210,460,146],attic:[500,1210,460,146],nursery:[510,1212,300,112],bedroom:[510,1195,490,80]};
// voices and things that borrow a recording: [whose, how much higher or lower]
const ALIAS={kids:['mama',1.38],old:['papa',.86],snore:['blow',.72],ladybird:['moth',1.35],snow:['shovel',1.05],plane:['pencil',.72],nuts:['peas',.8],toyhorse:['wagon',1.12],bunting:['curtain',1.18],gift:['paper',1.1],stir:['pour',.78]};
for(const k in ALIAS)if(window.SND&&!SND[k])SND[k]=SND[ALIAS[k][0]];
/* ---------- furniture and work: sound and words ---------- */
const TOUCH={rocker:['chair','Качалка ещё качается.'],armchair:['leather','Кресло было футляром для очков.'],wool:['wool','Клубки. Один всё время укатывается.'],cauldron:['stir','Гороховый. Из одной горошины.'],
 kids_bed_3:['bed','Кровать из спичечного коробка.'],parents_bed_3:['bed','Постель заправлена.'],elders_bed_3:['bed','Кровать из коробки от домино.'],dress:['curtain',''],chair:['bench',''],picture:['frame',''],lantern:['paper',''],ladder:['planks','Лестница из двух карандашей и спичек.'],hatch:['planks','Люк. Внизу ещё один этаж.'],hatch_up:['planks','Люк. Наверху ещё один этаж.'],doorway:['floor','Дверной проём. Двери сняли, чтобы не хлопали.']};
const VOICE={mama:'mama',papa:'papa',kids:'kids',grandma:'old',grandpa:'old',post:'papa',guest:'hedgehog',family:'kids',cricket:'',elders:'snore',parents:'snore'};
// the sound of the work itself: [frames it is heard on, sound, loudness]
const DOES={papa_read:[[1],'page',.3],kids_book:[[1],'page',.25],mama_knit:[[0,1],'needles',.25],papa_make:[[0,1],'plane',.3],mama_cook:[[0,1],'stir',.25],mama_sew:[[1],'curtain',.12],mama_tea:[[1],'sip',.25],mama_dough:[[0,1,2],'dough',.35],mama_water:[[0,1],'pour',.3],
 mama_berries:[[1],'branch',.2],papa_fire:[[1,2],'logs',.35],papa_shovel:[[0,2],'shovel',.4],kids_dance:[[1,2],'dance',.35],kids_ride:[[0,1],'wagon',.3],kids_paint:[[0,1],'pencil',.25],grandma_tale:[[1],'page',.25],guest_tea:[[1],'pour',.3],grandpa_nap:[[2],'paper',.2],
 grandpa_bird:[[1,2],'sparrow',.25],family_dinner:[[0,2],'plate',.25],grandpa_sweep:[[0,1,2],'broom',.3],grandpa_chess:[[1,3],'draughts',.4],grandpa_jars:[[2],'jar',.25],grandma_peas:[[1],'peas',.3],kids_blocks:[[3],'blocks',.3],kids_snow:[[0,1],'snow',.3],kids_boat:[[0],'splash',.3],
 kids_lessons:[[0],'pencil',.2],mama_wash:[[1],'curtain',.2],post_mail:[[0,2],'paper',.3],papa_paint:[[1],'brushes',.12],kids_bed:[[1],'snore',.12],parents_bed:[[1],'snore',.14],mama_bed:[[1],'snore',.12],elders_bed:[[1],'snore',.16]};

/* ---------- places and rhythm of the newer pursuits ---------- */
const more=(room,o)=>Object.assign(SPOT[room],o);
more('kitchen',{mama_dough:[570,1225,390],family_dinner:[470,1330,350],guest_tea:[600,1330,350],kids_paint:[420,1430,215]});
more('bedroom',{mama_water:[425,1075,400]});
more('street',{mama_berries:[530,1240,390],papa_shovel:[590,1210,410],kids_ride:[470,1420,270],grandpa_bird:[500,1200,330]});
more('room',{papa_fire:[345,1085,310],papa_accordion:[600,1215,370],kids_dance:[420,1420,280],kids_paint:[390,1430,215],grandma_tale:[440,1410,370],guest_tea:[430,1400,350],grandpa_nap:[596,1220,350]});
more('nursery',{kids_dance:[560,1390,285],kids_ride:[480,1410,270],kids_paint:[520,1400,215],grandma_tale:[520,1395,380]});
more('attic',{kids_paint:[330,1450,215],grandpa_nap:[430,1340,350]});
more('pantry',{papa_make:[620,1290,345]});
Object.assign(PACE,{mama_dough:[1400,800],papa_accordion:[900,500],papa_shovel:[1300,700],kids_dance:[750,350],kids_ride:[1100,700],grandpa_nap:[3200,2600],family_dinner:[2600,2200],grandma_tale:[3200,2600]});
for(const k of['mama_dough','mama_water','mama_berries','papa_fire','papa_accordion','papa_shovel','kids_dance','kids_ride','kids_paint','grandma_tale','guest_tea','grandpa_nap','grandpa_bird','family_dinner'])REST[k]=3;
for(const f of R_ROOM().things)if(f.n==='armchair')f.not.push('papa_accordion','grandpa_nap');
function R_ROOM(){return HOUSE.find(r=>r.id==='room')}
Object.assign(SAY,{mama_dough:['Мама месит тесто. Пирог будет к вечеру.','Тесту надо отдохнуть. Маме тоже.'],mama_water:['Мама поливает герань.','Герань зацвела второй раз за год.'],mama_berries:['Мама собирает ягоды. Одну в корзинку, одну так.'],
 papa_fire:['Папа подкладывает полено.','Папа греет лапы.'],papa_accordion:['Папа играет вальс. Он знает только этот.','Под эту песню они с мамой познакомились.'],papa_shovel:['Папа расчищает дорожку. Снег не против.','Папа опёрся на лопату. Перерыв.'],
 kids_dance:['Мышата танцуют. Музыка у них в голове.','Раз, два, три, хвост!'],kids_ride:['Поезд до кухни отправляется.','Дальше пассажир повезёт машиниста.'],kids_paint:['Мышата рисуют солнце. Опять получилось большое.','Один рисунок на двоих.'],
 grandma_tale:['Бабушка рассказывает сказку. В ней никто не торопится.','Сказка дошла до моря.'],guest_tea:['К бабушке зашла ежиха. Говорят о погоде.','Ежиха принесла варенье и новости.'],
 grandpa_nap:['Дедушка не спит. Он думает с закрытыми глазами.','Дедушка дочитывает газету во сне.'],grandpa_bird:['Дедушка кормит знакомого воробья.','Воробей пришёл сам. Он всегда приходит.'],family_dinner:['Все ужинают. Место с краю свободно.','Гороховый пирог. Каждому по кусочку.']});

/* ---------- the day never repeats itself: every five minutes, and every visit, somebody does something else ---------- */
const ALSO={ // room, what, from, to, only if
 mama:[['kitchen','mama_dough',7.5,18],['bedroom','mama_water',8,19],['street','mama_berries',9,19,o=>!o.wet&&o.d<.4&&!o.white&&/summer|autumn/.test(o.season)],['room','mama_knit',9,22],['room','mama_tea',7,22.5],['attic','mama_wash',9,18,o=>!o.wet],['kitchen','mama_cook',7,20]],
 papa:[['room','papa_fire',6.5,23],['street','papa_shovel',8,18,o=>o.white],['workshop','papa_make',8,19],['attic','papa_paint',9,19],['room','papa_read',6.5,23],['pantry','papa_make',9,18]],
 kids:[['room','kids_dance',8,20.5],['nursery','kids_dance',8,20.5],['nursery','kids_ride',8,20.5],['street','kids_ride',10,19,o=>!o.wet&&o.d<.5],['nursery','kids_paint',8,20.5],['room','kids_paint',8,20.5],['kitchen','kids_paint',8,20],['attic','kids_paint',10,18],['nursery','kids_blocks',8,20.5],['room','kids_book',8,21],['street','kids_out',10,19,o=>!o.wet&&o.d<.5]],
 grandma:[['kitchen','guest_tea',11,18],['room','guest_tea',14,18],['attic','grandma_spin',7,21.5],['kitchen','grandma_peas',7,20]],
 grandpa:[['room','grandpa_nap',13,19],['attic','grandpa_nap',10,18],['street','grandpa_bird',9,18,o=>!o.wet&&o.d<.5],['street','grandpa_sweep',8,18,o=>!o.wet&&o.d<.6],['pantry','grandpa_jars',7,19.4]]};
const dice=(...k)=>{let h=2166136261;for(const c of k.join('|')){h^=c.charCodeAt(0);h=Math.imul(h,16777619)}h^=h>>>15;h=Math.imul(h,2246822519);h^=h>>>13;return(h>>>0)/4294967296};
function vary(out,o){const h=o.h,put=(k,room,id)=>{out[k]=room?{room,id}:null},near=(k,room,id)=>{const a=(SPOT[room]||{})[id==='kids_out'?'kids_snow':id]||[0,0];let n=0;for(const q in out){const b=out[q];if(q===k||!b||b.room!==room)continue;n++;const s=SPOT[room][b.id==='kids_out'?'kids_snow':b.id]||[0,0];if(Math.hypot(a[0]-s[0],a[1]-s[1])<235)return true}return n>2};
 // things everyone does together
 if(h>=18.5&&h<19.1){put('mama','kitchen','family_dinner');put('papa');put('kids');put('grandma');return}
 const tale=h>=20&&h<21&&dice(o.day,'tale')<.7;
 let i=0;for(const k of['papa','mama','grandma','kids','grandpa']){i++;const b=out[k];if(!b||/_bed|chess/.test(b.id))continue;if(k==='grandpa'&&out.papa&&out.papa.id==='grandpa_chess')continue;
  if(tale&&(k==='grandma'||k==='kids'))continue;
  const turn=Math.floor((h*60+i)/5),q=dice(o.day,turn,k,o.visit);if(q<.42)continue;
  const L=ALSO[k].filter(a=>h>=a[2]&&h<a[3]-.2&&(!a[4]||a[4](o))&&(a[1]!==b.id||a[0]!==b.room)&&!near(k,a[0],a[1]));if(L.length)put(k,...L[Math.floor(dice(o.day,turn,k,o.visit,'x')*L.length)])}
 if(tale&&out.kids&&out.grandma){const R=dice(o.day,'where')<.5?'room':'nursery';put('kids');if(R==='room'&&near('grandma','room','grandma_tale'))put('grandma','nursery','grandma_tale');else put('grandma',R,'grandma_tale')}
 // whoever is left on somebody else's place steps aside
 for(const k of['papa','kids','grandpa','grandma'])if(out[k]&&near(k,out[k].room,out[k].id)&&!/_bed|chess|tale/.test(out[k].id)){const L=ALSO[k].filter(a=>h>=a[2]&&h<a[3]&&(!a[4]||a[4](o))&&!near(k,a[0],a[1]));if(L.length)put(k,...L[0])}}

/* ---------- traces: small things that appear and go while nobody looks. p: place (one thing in one place) ---------- */
const TRACE=[
 {id:'pie',n:'pie',room:'kitchen',at:[475,706,74],p:'ksill',s:'plate',say:'Пирог остывает. Кусочка уже нет.',news:'мама испекла пирог и поставила на окно в кухне'},
 {id:'loaf',n:'loaf',room:'kitchen',at:[475,706,78],p:'ksill',s:'curtain',say:'Хлеб в полотенце. Ещё тёплый.',news:'на кухне испекли хлеб'},
 {id:'piebench',n:'pie',room:'room',at:[352,803,78],p:'bench',s:'plate',say:'Кто-то оставил тебе кусочек.',news:'в гостиной на лавку поставили пирог'},
 {id:'letter',n:'letter',room:'room',at:[236,584,62],p:'mantel',s:'paper',say:'Письмо от тёти с мельницы. Она здорова, чего и вам желает.',news:'пришло письмо, оно на камине'},
 {id:'letter2',n:'letter',room:'bedroom',at:[470,692,62],p:'bsill',s:'paper',say:'Письмо, которое мама перечитывает.',news:'в спальне на окне появилось письмо'},
 {id:'basket',n:'berries',room:'kitchen',at:[640,1010,120],p:'kfloor',s:'basket',say:'Рябина. После мороза она слаще.',news:'на кухню принесли корзинку рябины'},
 {id:'bucket',n:'bucket',room:'kitchen',at:[650,1015,130],p:'kfloor',s:'splash',say:'Пол только что мыли. Почти весь.',news:'на кухне помыли пол'},
 {id:'bucket2',n:'bucket',room:'workshop',at:[600,1010,130],p:'wfloor',s:'splash',say:'В ведре кисти отмокают.',news:'в мастерской что-то красили'},
 {id:'vase',n:'vase',room:'room',at:[618,672,112],p:'rsill',s:'crock',say:'Свежий букет.',news:'на окне в гостиной сменили букет'},
 {id:'vase2',n:'vase',room:'nursery',at:[585,690,108],p:'nsill',s:'crock',say:'Мышата сами собирали.',news:'мышата поставили на окно букет'},
 {id:'vase3',n:'vase',room:'bedroom',at:[600,692,108],p:'bsill2',s:'crock',say:'Папа подарил. Просто так.',news:'папа подарил маме букет'},
 {id:'boots',n:'boots',room:'room',at:[262,985,92],p:'hearth',s:'boot',say:'Сапожки сохнут у огня.',news:'мышата промочили сапожки',when:o=>o.wet||o.white},
 {id:'books',n:'books',room:'room',at:[850,1005,104],p:'rfloor',s:'book',say:'Папа искал закладку.',news:'папа перебирал книги'},
 {id:'books2',n:'books',room:'attic',at:[400,985,104],p:'afloor',s:'book',say:'Нашлись на чердаке. Пахнут яблоками.',news:'на чердаке нашли старые книги'},
 {id:'books3',n:'books',room:'nursery',at:[250,1010,104],p:'nfloor2',s:'book',say:'Башня из книг тоже башня.',news:'мышата построили башню из книг'},
 {id:'scarf',n:'scarf',room:'room',at:[640,803,82],p:'bench2',s:'wool',say:'Шарф стал длиннее. Кому – пока секрет.',news:'мамин шарф стал длиннее'},
 {id:'boat',n:'boat',room:'nursery',at:[770,1180,92],p:'nfloor',s:'paper',say:'Кораблик ждёт лужи.',news:'в детской сложили кораблик'},
 {id:'boat2',n:'boat',room:'kitchen',at:[850,1120,88],p:'kfloor2',s:'paper',say:'Кораблик доплыл до кухни.',news:'кораблик доплыл до кухни'},
 {id:'blocks',n:'fallen',room:'nursery',at:[780,1185,100],p:'nfloor',s:'blocks',say:'Башня была вот такая.',news:'в детской упала башня. Самая высокая'},
 {id:'drawing',n:'drawing',room:'room',at:[262,440,120],p:'rwall',s:'paper',say:'Это наш дом. А это солнце, оно больше.',news:'мышата повесили в гостиной рисунок',flat:1},
 {id:'drawing2',n:'drawing',room:'workshop',at:[610,700,120],p:'wwall',s:'paper',say:'Папа повесил над верстаком. Гордится.',news:'папа повесил у себя рисунок мышат',flat:1},
 {id:'snowmouse',n:'snowmouse',room:'street',at:[300,1240,250],p:'yard',s:'snow',say:'Снежная мышь. Хвост из прутика.',news:'мышата слепили снежную мышь',when:o=>o.white},
 {id:'stepberries',n:'berries',room:'street',at:[690,1035,105],p:'step',s:'basket',say:'Корзинка у порога. Записки нет.',news:'кто-то оставил у порога корзинку ягод'},
 {id:'stepletter',n:'letter',room:'street',at:[870,985,70],p:'step2',s:'paper',say:'Почтальон не стал стучать.',news:'под дверью лежит письмо'},
 {id:'jarberries',n:'berries',room:'pantry',at:[590,1000,120],p:'pfloor',s:'basket',say:'Ягоды на варенье.',news:'в кладовую принесли ягоды'}];
const vaseOf=o=>o.white||o.season==='winter'?'vase_twig':o.season==='spring'?'vase_snowdrop':o.season==='summer'?'vase_daisy':'vase_leaves';
// a feast stays for its days
function easter(y){const a=y%19,b=y%7,c=y%4,d=(19*a+16)%30,e=(2*c+4*b+6*d)%7;return new Date(y,3,3+d+e)} // Orthodox, 20th-21st century
function feasts(D){const m=D.getMonth(),d=D.getDate(),L=[],n=(D-easter(D.getFullYear()))/864e5;
 if((m===11&&d>=18)||(m===0&&d<=10)){L.push({n:'fir',room:'room',at:[500,1020,450],p:'rsill',s:'bells',say:'Ёлка – еловая веточка в ореховой скорлупе.'});if(m===11?d>=24:d<=7)L.push({n:'gifts',room:'room',at:[610,1080,105],p:'rfloor',s:'gift',say:m===0?'Подарки. Самый маленький – тебе.':'Подарки. Открывать ещё рано.'})}
 if((m===9&&d>=25)||(m===10&&d<=2))L.push({n:'pumpkin',room:'street',at:[690,1050,190],s:'barrel',say:'Тыква улыбается. Внутри свечка.'});
 if(n>-3&&n<8)L.push({n:'eggs',room:'kitchen',at:[475,706,82],s:'cup',say:'Расписные яйца. Синее красил папа.',p:'ksill'});return L}

/* ---------- small guests ---------- */
const PERCH={room:[[530,674,84]],kitchen:[[500,700,74]],nursery:[[520,692,84]],bedroom:[[520,694,84]],street:[[260,852,84],[450,1180,120],[600,782,80]]};
const GUEST={
 sparrow:{rooms:Object.keys(PERCH),when:o=>o.d<.55&&o.sky!=='fog',say:['Воробей заглянул проверить, все ли дома.','Воробей. Крошки ищет.'],s:'sparrow'},
 moth:{rooms:['room','kitchen','attic','nursery','workshop','street'],when:o=>o.d>.6,say:['Мотылёк прилетел на свет.'],s:'moth'},
 snail:{rooms:['street','pantry','kitchen'],when:o=>o.season!=='winter'&&!o.white&&(o.wet||o.sky==='fog'||o.d>.5),say:['Улитка идёт в гости. К весне дойдёт.'],s:'snail'},
 ladybird:{rooms:['room','nursery','bedroom','kitchen','attic','street'],when:o=>o.d<.5&&!(o.white&&o.wet),say:['Божья коровка. Хорошая примета.','Божья коровка зимует у нас.'],s:'ladybird'}};

/* ---------- one measure for everybody ----------
   A grown mouse stands 400 high at y=1250, a little less further off and a little more close by.
   BODY: the height of a picture as a share of that, from who it is, how they sit and how large the head is drawn. */
const TALL=y=>400*(1+(y-1250)*.0005);
const BODY={mama_knit:.92,mama_tea:.86,mama_sew:.97,mama_cook:.97,mama_dough:.97,mama_water:.97,mama_wash:.97,mama_berries:.97,
 papa_read:.9,papa_make:.86,papa_paint:1,papa_fire:.73,papa_accordion:.87,papa_shovel:1,parents_bed:.72,mama_bed:.72,
 grandma_peas:.8,grandma_spin:.82,grandma_tale:.81,guest_tea:.83,grandpa_nap:.8,grandpa_jars:.95,grandpa_sweep:.95,grandpa_bird:.78,grandpa_chess:.84,elders_bed:.66,
 kids_dance:.66,kids_snow:.66,kids_ride:.63,kids_blocks:.6,kids_paint:.54,kids_lessons:.57,kids_boat:.56,kids_book:.42,kids_bed:.53,family_dinner:.75,post_mail:.95};
for(const r in SPOT)for(const k in SPOT[r])if(BODY[k])SPOT[r][k][2]=Math.round(BODY[k]*TALL(SPOT[r][k][1]));

/* ---------- every room sounds its own way ----------
   Short real sounds that belong to the room, with quiet between them, and the room's own echo.
   wet: echo; top: where the high notes end, Hz; now: [name, loudness, day|night|-], every gap..2*gap seconds.
   No tunes (the user does not want them) and no recorded room noise, creaks or hum: in a quiet house these turn eerie at once. */
const AIR={
 room:{wet:.08,top:11000,gap:7,now:[['embers',.24],['cup',.18],['book',.16],['needles',.16]]},
 kitchen:{wet:.2,top:16000,gap:5,now:[['clink',.26],['cup',.2],['plate',.16],['peas',.16],['pour',.16,'day']]},
 nursery:{wet:.06,top:14000,gap:6,now:[['blocks',.22,'day'],['pencil',.18,'day'],['draughts',.16,'day'],['page',.13]]},
 bedroom:{wet:.03,top:7000,gap:13,now:[['page',.14],['book',.14],['cup',.1]]},
 attic:{wet:.12,top:12000,gap:7,now:[['sparrow',.2,'day'],['paper',.18],['book',.14],['tin',.14]]},
 workshop:{wet:.26,top:11000,gap:6,now:[['tools',.2],['planks',.18,'day'],['brushes',.2],['hammer',.14,'day'],['saw',.13,'day']]},
 pantry:{wet:.45,top:11000,gap:6,now:[['jar',.22],['drip',.2],['barrel',.18],['cup',.14]]},
 street:{wet:.01,top:18000,gap:6,now:[['sparrow',.26,'day'],['fence',.14],['branch',.16],['bells',.14]]}};
