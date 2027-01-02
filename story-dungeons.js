// Landscape phone-first dungeon panel. No canvas content or gameplay hitboxes are changed.
if(!document.getElementById('story-d-ux-v2')){const style=document.createElement('style');style.id='story-d-ux-v2';style.textContent=`
#by:has(.sd-hud-label:not([hidden])){min-height:44px;padding:4px 7px;line-height:1.1}
#by .sd-hud-text{display:grid;gap:3px;text-align:left}
#by .sd-hud-label{font-size:11px;font-weight:700;color:#ffd67b;line-height:1}
#by .sd-hud-label[hidden]{display:none}
#by[data-sd-state="available"]{border:1px solid #ffd27d;box-shadow:0 0 0 1px #9e7754}
#by[data-sd-state="won"]{background:#1c503e;color:#fff6d6;box-shadow:0 0 0 2px #a3dba4}
#by[data-sd-state="won"] .sd-hud-label{color:#c5f4b3}
#wel:has(.sd-card){background:linear-gradient(145deg,#101e25f8,#173832f8)}
#wel:has(.sd-card) #wl_{width:min(690px,96%);max-width:690px;min-height:0}
#wel .sd-card{background:#223d38;border:1px solid #547b69;border-radius:16px;padding:12px 16px;box-shadow:0 5px 24px #08171466;display:grid;gap:8px}
#wel .sd-overview{display:flex;justify-content:space-between;align-items:center;gap:8px;color:#c8dbc8;font-size:13px}
#wel .sd-overview small{color:#d3e3bc;white-space:nowrap}
#wel .sd-heading{display:flex;align-items:center;gap:6px 14px;flex-wrap:wrap}
#wel .sd-heading h3{font:700 26px/1.03 'Alegreya',Georgia,serif;color:#ffedcf;margin:0}
#wel .sd-badge{font:700 11px/1.1 'Alegreya Sans',sans-serif;letter-spacing:.03em;border-radius:6px;padding:5px 7px;color:#e7ded0;background:#384c47;white-space:nowrap}
#wel .sd-active{color:#ffe4a4;background:#785a2a}
#wel .sd-ok{color:#caefc1;background:#2d654b}
#wel .sd-locked{background:#445655;color:#d1ddd7}
#wel .sd-chapter{font-size:13px;color:#c2cfbb}
#wel .sd-lead{font:600 16px/1.25 'Alegreya Sans',sans-serif;color:#fff4dd}
#wel .sd-details{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.12fr);gap:8px}
#wel .sd-goals{display:grid;align-content:start;gap:5px;background:#142b2899;border:1px solid #759a7544;border-radius:10px;padding:9px 11px}
#wel .sd-goals>b{font:700 15px/1.1 'Alegreya Sans',sans-serif;color:#e2d3a5}
#wel .sd-goals p{font:15px/1.14 'Alegreya Sans',sans-serif;margin:0;color:#f5ebd7}
#wel .sd-goals .sd-reward{color:#ffdb81;font-weight:700}
#wel .sd-objective{display:flex;align-items:baseline;gap:7px;line-height:1.18;font-size:15px}
#wel .sd-objective i{font:700 17px/1 sans-serif;color:#f3ca7b;flex:none}
#wel .sd-objective.sd-checked i{color:#aee8a9}
#wel .sd-choice-list{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px;margin:0}
#wel .sd-choice{display:grid;text-align:left;align-content:center;gap:2px;min-height:45px;line-height:1.08;background:#142c27;color:#f1e8d9;border-color:#517264;padding:5px 8px;border-radius:9px}
#wel .sd-choice b{font-size:15px}
#wel .sd-choice small{font-size:12px;color:#c2d4cd}
#wel .sd-choice[data-sd-choice="active"] small{color:#ffdd90}
#wel .sd-choice[data-sd-choice="done"] small{color:#b7e7ad}
#wel .sd-choice[aria-pressed=true]{background:#38574a;box-shadow:inset 0 0 0 1px #f0cb8d;border-color:#f0cb8d}
#wel .sd-note,#wel .sd-loot{font:600 14px/1.17 'Alegreya Sans',sans-serif;margin:0;color:#e4dbbd}
#wel .sd-loot{padding:7px 9px;background:#413e2b;border-radius:8px;color:#ffe2a2}
#wel .sd-loot.sd-loot-ok{background:#274c39;color:#c9edb3}
#wel .sd-loot:empty{display:none}
#wel .sd-puzzle{display:grid;gap:6px;padding:10px 12px;background:linear-gradient(145deg,#2a362f,#182c29);border-color:#a78446}
#wel .sd-puzzle-head{display:flex;align-items:center;gap:12px;min-width:0}
#wel .sd-chest-figure{flex:0 0 65px;width:65px;height:48px;filter:drop-shadow(0 3px 5px #0007)}
#wel .sd-puzzle-head h3{margin:0;font:700 23px/1.04 'Alegreya',Georgia,serif;color:#ffe4a4}
#wel .sd-puzzle-head p{font:600 13px/1.2 'Alegreya Sans',sans-serif;margin:4px 0 0;color:#cfdfc8}
#wel .sd-puzzle-clues{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:5px}
#wel .sd-puzzle-clue{border:1px solid #82907866;background:#0e221c88;border-radius:7px;padding:6px 8px;font-size:13px;line-height:1.12;display:flex;gap:5px;align-items:center;color:#efe6ce}
#wel .sd-puzzle-clue i{font:700 14px 'Alegreya',serif;color:#f5d791;flex:none}
#wel .sd-puzzle-row{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:5px}
#wel .sd-puzzle-row>button,#wel .sd-puzzle-slot{min-width:0;min-height:44px;display:flex;align-items:center;justify-content:center;gap:5px;border-radius:8px;color:#f7e9ce;font-weight:700;font-size:14px;line-height:1.05}
#wel .sd-puzzle-row>button{background:#344c40;border:1px solid #789a80;box-shadow:inset 0 -2px #192f27;touch-action:manipulation}
#wel .sd-puzzle-row>button:disabled{opacity:.46}
#wel .sd-puzzle-slot{border:1px dashed #a6a88788;background:#142924;box-shadow:inset 0 1px 8px #08171088;color:#92b3a0;min-height:42px}
#wel .sd-puzzle-slot[data-filled]{border:1px solid #b58c4f;color:#f6e4bd;background:linear-gradient(180deg,#493d2b,#242d28)}
#wel .sd-rune{width:25px;height:25px;flex:none;filter:drop-shadow(0 0 2px #c3bd7c44)}
#wel .sd-puzzle-feedback{min-height:18px;margin:0;font:600 14px/1.2 'Alegreya Sans',sans-serif;color:#eed9ad}
#wel .sd-puzzle-feedback[data-wrong]{color:#ffc58e}
#wel .sd-puzzle-label{font:700 13px/1.1 'Alegreya Sans',sans-serif;color:#e4d9b6}
#wel .sd-puzzle-unlocked{color:#c5edb2;padding:7px 9px;background:#274c39;border:1px solid #66946b55;border-radius:8px;font-weight:700;font-size:14px}
#wel:has(.sd-puzzle) #wlb_{flex-wrap:wrap;gap:6px}
#wel:has(.sd-puzzle) #wlb_ button{min-height:44px;font-size:15px;padding:6px 10px}
@media(max-height:520px){#wel .sd-puzzle{padding:7px 9px;gap:5px}#wel .sd-puzzle-head h3{font-size:21px}#wel .sd-chest-figure{flex-basis:53px;width:53px;height:39px}#wel .sd-puzzle-clue{padding:5px;font-size:12px}#wel .sd-puzzle-row>button{min-height:44px}#wel .sd-puzzle-slot{min-height:40px}}
@media(max-width:550px) and (orientation:landscape){#wel .sd-puzzle-clues{grid-template-columns:repeat(3,minmax(0,1fr))}#wel .sd-puzzle-row>button,#wel .sd-puzzle-slot{font-size:12px}#wel .sd-rune{width:20px;height:20px}}

#wel #wlb_ .sd-primary{background:#d99b38;color:#241b12;box-shadow:0 4px #906825;font-weight:700;min-width:140px}
#wel #wlb_ .sd-secondary{background:#365a4e;color:#fff2d4;box-shadow:0 4px #1d352d}
#wel #wlb_ .sd-primary:disabled{background:#536963;color:#cfdbd1;box-shadow:0 4px #30433d}
@media(min-width:680px) and (max-height:520px){#wel .sd-choice-list{grid-template-columns:repeat(4,minmax(0,1fr))}#wel .sd-choice b{font-size:14px}#wel .sd-card:has(.sd-choice-list){gap:5px}#wel .sd-card:has(.sd-choice-list) .sd-goals{padding:6px 8px;gap:3px}}
@media(max-height:520px){
#wel:has(.sd-card){grid-template-rows:auto minmax(0,1fr) auto;gap:5px;padding-top:6px}
#wel:has(.sd-card) #wl_{width:min(690px,96%);align-content:start;gap:5px;padding:0 2px 3px;overflow-y:auto}
#wel .sd-card{padding:7px 10px;gap:6px}
#wel .sd-heading h3{font-size:23px}
#wel .sd-lead{font-size:15px}
#wel .sd-goals{padding:7px 9px}
#wel .sd-goals p,#wel .sd-objective{font-size:14px}
#wel #wlb_ .sd-primary,#wel #wlb_ .sd-secondary{min-height:44px;height:auto;font-size:17px;padding:7px 13px}
}
@media(max-width:550px){
#wel .sd-details{grid-template-columns:1fr}
#wel .sd-heading h3{font-size:21px}
#wel .sd-overview{font-size:12px;flex-wrap:wrap}
}
`;document.head.append(style)}
// Story entry points reuse the campaign's real encounter, boss flags and quest rewards.
// No quest indices change: existing saves need no renumbering or retroactive clear.
window.makeStoryDungeons=({WLD,S,P,Q,flag,PLACE,CAVE,warp,voyage,save,dlg,setAuto,ico,toast,healUI,travelReady,atRegion,queueSave,echoSpawn,echoDrop,puzzleReward=()=>{},chestStatus=()=>null,materialName=k=>k,pendingLoot=()=>false,autoActive=()=>false,resumeAuto=()=>{},afterTravel=f=>f()})=>{
 const lands=['Край Ліхтарів','Південні землі','Підгір’я','Північ','Острови'];
 const names=['Мідногір','Грибна Безодня','Тиха Крига','Царство Сну'];
 const bosses=['Каменожер','Серце Ліани','Білий Сторож','Перший Цар'];
 const southGifts=['Кам’яна шкіра: отримана шкода −6%','Насіння Серця: +30 здоров’я','Глек ночі: +8% шкоди','Царське око: +5% критичного шансу'];
 const underGifts=['Мідногорська сталь: +6% шкоди','Спори довголіття: +30 здоров’я','Крижаний гарт: отримана шкода −5%','Царський спокій: +5% критичного шансу'];
 const southNext=['Повернися до Богдара','Розкажи Якову, що було в храмі','Повернися до Сніжани','Прийди до намісника Аделіна'];
 const southChapters=['Гора, що дихає','Серце під корінням','Там, де сховалася ніч','Сон Першого Царя'];
 const southRewards=[[760,150],[1100,190],[1300,210],[1600,260]];
 const why=['Звільни горни від Каменожера, щоб відновити видобуток для Колеса.','У корінні прокинулося Серце. Зупини його, поки ліани не поглинули храм.','Поверни частку ночі, яку Білий Сторож береже під кригою.','Поклади край варті царя, який вісім століть не заплющував очей.'];
 const entry=(q,step,last,name,boss,lore,gift,gate=-1)=>({q,step,last,name,boss,lore,gift,gate});
 const row=WLD===0?[entry('c4',1,2,'Мідні Копальні','Сторож Копалень','Велена шукає Мідне Серце. Підніми ґрати важелями й забери його у Сторожа.','Мідне Серце: +12% шкоди')]:
 WLD===3?[entry('n9',2,2,'Печери Дідового Льодовика','Дід Льодовик','У кризі збереглося забуте ім’я Білої Пані. Вислухай спогади криги та розбуди Діда.','Пам’ять льодовика: +40 здоров’я')]:
 WLD===4?[entry('i10',1,2,'Трюм «Надії»','Стара Мурена','Це останній корабель, що бачив Тримайла. Прожени Мурену; на уламках лежать сторінки вахтового журналу.','Дзвін «Надії»: +4% швидкості')]:
 names.map((name,i)=>entry(WLD===1?['d2','d4','d5','d7'][i]:['u2','u3','u4','u5'][i],WLD===1?[3,3,3,1][i]:[2,4,4,4][i],WLD===1?[3,3,3,1][i]:[2,4,4,4][i],name,bosses[i],why[i],(WLD===1?southGifts:underGifts)[i],i));
 const $=id=>document.getElementById(id),state=r=>S.q?.[r.q],isCleared=r=>{const q=state(r);return !!(q?.d||q&&q.s>r.last||(WLD===0?flag.caveBoss:WLD===3?flag.cb0:WLD===4?false:WLD===2?flag['cb'+r.gate]:false))};
 const unlocked=r=>isCleared(r)||!!(state(r)&&state(r).s>=r.step);
 const active=r=>unlocked(r)&&!isCleared(r);
 const pending=r=>isCleared(r)&&!!state(r)&&!state(r).d&&state(r).s>r.last;
 const returnable=()=>S.storyDungeonTrip && S.storyDungeonTrip.to===WLD;
 let localTransition=false;
 // A new world invitation must not interrupt the dungeon, or the short
 // interval between closing the result panel and restoring the saved route.
 const suppressTravel=()=>!!(returnable()||localTransition);
 const arrived=()=>{localTransition=false};
 const settleTravel=()=>afterTravel(arrived);
 const result=t=>t.replay?t.won:WLD===0?flag.caveBoss:WLD===3?flag.cb0:WLD===4?isCleared(row[0]):flag['cb'+t.gate];
 // The Moray is only the first objective: the four persistent journal pages are
 // part of this trip too. Boss-only legacy saves must resume as story, not replay.
 const pageCount=()=>Math.min(4,(S.q.i10?.on||[]).filter(Boolean).length);
 const pageStage=()=>WLD===4&&S.q.i10?.s===2;
 const qReward=r=>{const q=Q[r?.q];return q?{xp:q.r.xp,c:q.r.c,gift:r.gift,next:q.s[r.last+1]?.t||'Заверши сюжетний розділ',chapter:q.n}:null};
 const tripReward=t=>t.from===1&&WLD===2?{xp:southRewards[t.gate]?.[0],c:southRewards[t.gate]?.[1],gift:southGifts[t.gate],next:southNext[t.gate],chapter:southChapters[t.gate]}:qReward(row.find(r=>r.name===t.name));
 const alreadyGranted=t=>t.from===WLD&&!!state(row.find(r=>r.name===t.name)||{})?.d;
 const ready=()=>{const t=returnable()&&S.storyDungeonTrip;return !!(t&&result(t))};
 // The four rune order is a one-solution logic puzzle, not a random code.
 // First and last are fixed by the inscription; the middle pair is constrained
 // by its immediate-neighbour clue. Different dungeon locks use different orders.
 const runeNames={moon:'Місяць',flame:'Вогонь',leaf:'Листок',wave:'Хвиля'};
 const runeGenitive={moon:'Місяцем',flame:'Вогнем',leaf:'Листком',wave:'Хвилею'};
 const runeIcons={
  moon:'<path d="M19 2a10 10 0 1 0 3 17c-8 2-13-6-8-13z" fill="#c0d4f7"/>',
  flame:'<path d="M12 2c2 5-2 6 1 10 3-1 3-4 3-6 7 7 5 15-4 15C3 21 3 11 7 7c0 4 2 4 2 4 1-4 3-6 3-9z" fill="#f7b04b"/><path d="M12 13c-4 5-2 8 0 8s4-3 0-8z" fill="#ffe79a"/>',
  leaf:'<path d="M22 2C5 2 0 10 3 18c8 5 18 0 19-16z" fill="#a9d68b"/><path d="M3 21 17 7" stroke="#f4f1c3" stroke-width="2" stroke-linecap="round"/>',
  wave:'<path d="M2 7q5-6 10 0t10 0M2 13q5-6 10 0t10 0M2 19q5-6 10 0t10 0" fill="none" stroke="#8bdfef" stroke-width="3" stroke-linecap="round"/>'
 };
 const orders=[
 ['leaf','wave','flame','moon'],['flame','leaf','moon','wave'],['wave','moon','leaf','flame'],
 ['moon','wave','flame','leaf'],['leaf','flame','moon','wave'],['wave','flame','leaf','moon'],['moon','leaf','wave','flame']
 ];
 const lockIndex=t=>t.name==='Мідні Копальні'?0:t.name==='Печери Дідового Льодовика'?5:t.name==='Трюм «Надії»'?6:Math.max(1,Math.min(4,1+(Number(t.gate)||0)));
 const lockOrder=t=>orders[lockIndex(t)],lockKey=t=>'storyRuneChest:'+t.name;
 const lock=t=>{if(!t.puzzle||t.puzzle.v!==1)t.puzzle={v:1,selected:[],opened:false,wrong:false};return t.puzzle};
 const lockOpened=t=>!!t?.puzzle?.opened;
 const rune=(node,k)=>{const icon=document.createElementNS('http://www.w3.org/2000/svg','svg');icon.setAttribute('viewBox','0 0 24 24');icon.setAttribute('aria-hidden','true');icon.setAttribute('class','sd-rune');icon.innerHTML=runeIcons[k];node.append(icon)};

 // The ledger records actual rewards from the native gain/loot path. It is carried
 // by the existing trip save across world travel; no reward is granted here.
 const newStats=()=>({sec:0,kills:0,xp:0,coinStart:Number(S.coin)||0,materials:{},items:{},completeAt:0});
 const ledger=t=>t.stats||(t.stats=newStats());
 const note=(kind,key,n=1)=>{
   const t=returnable()&&S.storyDungeonTrip;if(!t)return;
   const m=ledger(t);
   if(kind==='kill')m.kills=(m.kills||0)+1;
   else if(kind==='xp')m.xp=(m.xp||0)+Math.max(0,Number(key)||0);
   else if(kind==='material')m.materials[key]=(m.materials[key]||0)+Math.max(0,Number(n)||0);
   else if(kind==='item'&&key)m.items[key]=(m.items[key]||0)+Math.max(0,Number(n)||0);
 };
 const progress=()=>{
   const t=returnable()&&S.storyDungeonTrip;if(!t)return null;const won=!!result(t);
   if(won){const total=!t.replay&&WLD===0?3:!t.replay&&WLD===3?4:!t.replay&&WLD===4?5:1;return {n:total,total,text:'✓ Основні цілі виконано'}}
   if(t.replay)return {n:0,total:1,text:'Повтори бій: '+t.boss};
   if(WLD===0){const n=CAVE.levers.filter(o=>o.on).length;return {n,total:3,text:n<2?'Підніми ґрати: важелі '+n+'/2':'Здолай '+t.boss}}
   if(WLD===3){const n=CAVE.gates[0]?.open?3:[0,1,2].filter(i=>flag['m'+i]).length;return {n,total:4,text:n<3?'Вислухай три спогади криги · '+n+'/3':'Здолай '+t.boss}}
   if(WLD===4){const cleared=pageStage()||!!S.wb?.[6],n=cleared?1+pageCount():0;return {n,total:5,text:cleared?'Сторінки журналу '+pageCount()+'/4':'Прожени '+t.boss}}
   return {n:0,total:1,text:'Здолай '+t.boss}
 };
 const lootStatus=()=>{const c=chestStatus();return c&&Number.isFinite(c.left)&&Number.isFinite(c.total)&&c.total>0?{left:Math.max(0,Math.min(c.total,c.left)),total:c.total}:null};
 const statusHud=()=>{
  const b=$('by');if(!b)return;let badge=b.querySelector('.sd-hud-label');
  if(!badge){const icon=b.querySelector('.ic'),label=document.createElement('span');label.className='sd-hud-text';label.textContent='Підземелля';badge=document.createElement('small');badge.className='sd-hud-label';badge.hidden=true;label.append(badge);b.replaceChildren(...(icon?[icon]:[]),label)}
  const t=returnable()&&S.storyDungeonTrip,won=!!(t&&result(t)),c=t&&won?lootStatus():null,activeRow=row.find(active);
  const label=t?(won?(!travelReady()?'Після бою':!lockOpened(t)?'Замкнена скриня':c?.left?'Є скарбниця':'Повернутися'):WLD===4&&!t.replay&&pageStage()?'Сторінки '+pageCount()+'/4':'Триває'):activeRow?'За сюжетом':'';
  const kind=t?(won?'won':'ongoing'):activeRow?'available':'';
  if(b.dataset.sdState!==kind){b.dataset.sdState=kind}
  if(badge.textContent!==label)badge.textContent=label;
  badge.hidden=!label;
  const title=t?(won?(!lockOpened(t)?'Рунічна скриня — розв’яжи головоломку':'Підземелля завершено — переглянути результат і повернутися'):'Похід триває — переглянути цілі'):activeRow?'Доступне сюжетне підземелля':'Підземелля';
  if(b.title!==title)b.title=title;
 };
 const go=r=>{
  if(localTransition||!unlocked(r)||!travelReady()||returnable())return;
  const to=WLD===1?2:WLD,wasAuto=autoActive();
  S.storyDungeonTrip={from:WLD,to,gate:r.gate,x:P.x,z:P.z,replay:isCleared(r),won:false,name:r.name,boss:r.boss,stats:newStats()};
  dlg('wel',0);save();statusHud();
  // Native voyage already carries the auto toggle across a realm; local warp briefly
  // pauses navigation to prevent it from pursuing the previous outdoor target.
  if(to!==WLD){voyage(to,r.gate);return}
  localTransition=true;setAuto(false);const pt=(WLD===0||WLD===3)?CAVE.start:WLD===2?PLACE.dun[r.gate]:PLACE.gal;
  warp(pt[0],pt[1]+(WLD===2?1.6:WLD===4?3.5:0));if(wasAuto)resumeAuto();settleTravel();toast(r.name,'well')
 };
 const finish=(next=true)=>{const t=S.storyDungeonTrip;if(localTransition||!returnable()||!travelReady())return;if(result(t)&&!lockOpened(t)){toast('Спершу розгадай замок скрині — похід збережено','well');return}const wasAuto=next&&autoActive();if(!next)setAuto(false);if(t.from===WLD)localTransition=true;dlg('wel',0);if(t.replay)echoDrop();S.storyDungeonTrip=null;statusHud();
  if(t.from===WLD){setAuto(false);warp(t.x,t.z);queueSave();if(wasAuto)resumeAuto();settleTravel()}else{S.storyDungeonLanding={w:t.from,x:t.x,z:t.z};save();voyage(t.from)}
 };
 const button=(w,label,click,disabled=false,klass='big')=>{const b=document.createElement('button');b.type='button';b.className=klass;b.textContent=label;b.disabled=disabled;b.onclick=click;w.append(b);return b};
 const el=(w,tag,text,klass)=>{const e=document.createElement(tag);if(klass)e.className=klass;if(text)e.textContent=text;w.append(e);return e};
 const goalLine=(w,text,done=false)=>{const e=el(w,'div','',done?'sd-objective sd-checked':'sd-objective');el(e,'i',done?'✓':'○');el(e,'span',text);return e};
 const goalBox=(w,title)=>{const b=el(w,'section','','sd-goals');el(b,'b',title);return b};
 const bossGoals=(w,t,won)=>{
  const b=goalBox(w,'Цілі походу');
  if(!t.replay&&WLD===0){const n=CAVE.levers.filter(o=>o.on).length;goalLine(b,'Підняти ґрати · '+(won?2:n)+'/2',won||n===2)}
  if(!t.replay&&WLD===3)goalLine(b,'Вислухати три спогади льодовика',won||!!CAVE.gates[0]?.open);
  if(!t.replay&&WLD===4){goalLine(b,'Прогнати Стару Мурену',won||pageStage()||!!S.wb?.[6]);goalLine(b,'Сторінки журналу · '+(won?4:pageCount())+'/4',won);return}
  goalLine(b,'Здолати: '+t.boss,won);
 };
 const rewardBlock=(w,reward,done,claimed,replay)=>{
  const b=goalBox(w,replay?'Повторний похід':claimed?'✓ Сюжетна нагорода отримана':done?'Сюжетна нагорода очікує':'Нагорода за розділ');
  if(replay){el(b,'p',claimed?'Нової сюжетної нагороди за повторний бій немає.':'Перемога повторно не видає сюжетної нагороди. Якщо розділ ще не здано, забери початкову нагороду у персонажа.');return}
  if(reward){if(Number.isFinite(reward.xp)&&Number.isFinite(reward.c))el(b,'p',reward.xp.toLocaleString('uk-UA')+' досвіду · '+reward.c.toLocaleString('uk-UA')+' мідяків','sd-reward');if(reward.gift)el(b,'p',reward.gift,'sd-reward')}
  if(claimed)el(b,'p','Розділ уже завершено. Повтор не дає цю нагороду ще раз.');
  else if(done)el(b,'p','Отримай після повернення: '+(reward?.next||'Продовжуй сюжет.')+'.');
  else el(b,'p','Отримаєш після здачі розділу.');
 };
 const fmt=n=>Math.max(0,Number(n)||0).toLocaleString('uk-UA',{maximumFractionDigits:0});
 const earned=(h,t)=>{
   const m=ledger(t),sec=Math.floor(m.sec||0),clock=Math.floor(sec/60)+':'+String(sec%60).padStart(2,'0');
   el(h,'b','Статистика походу','sd-summary-h');const stats=el(h,'div','','sd-completion');
   for(const [v,k] of [[clock,'Час походу'],[fmt(m.kills),'Здолано ворогів'],[fmt(m.xp),'Досвід отримано']]){const b=el(stats,'div','','sd-stat');el(b,'b',v);el(b,'small',k)}
   el(h,'b','Здобуто під час походу','sd-summary-h');const loot=el(h,'div','','sd-collected');
   const money=(Number(S.coin)||0)-(Number(m.coinStart)||0);if(money>0)el(loot,'span','Мідяки +'+fmt(money),'sd-drop');
   for(const [k,n] of Object.entries(m.materials||{}))if(n)el(loot,'span',(materialName(k)||k)+' ×'+fmt(n),'sd-drop');
   for(const [k,n] of Object.entries(m.items||{}))if(n)el(loot,'span',k+' ×'+fmt(n),'sd-drop');
   if(!loot.childElementCount)el(loot,'span','Зібраної здобичі поки немає.','sd-drop');
   if(pendingLoot())el(h,'p','На землі ще є здобич. Можеш забрати її та знову переглянути результат.','sd-loot');
 };

 // The locked chest is part of the completed trip, not a second quest or an
 // equipment drop. No limit on retries, and closing/reloading keeps the lock.
 const chestPuzzle=(box,foot,t,refresh)=>{
  const p=lock(t),order=lockOrder(t);
  const panel=el(box,'section','','sd-card sd-puzzle sd-trip');
  const head=el(panel,'div','','sd-puzzle-head');
  const chest=document.createElementNS('http://www.w3.org/2000/svg','svg');chest.setAttribute('class','sd-chest-figure');chest.setAttribute('viewBox','0 0 92 64');chest.setAttribute('aria-hidden','true');
  chest.innerHTML='<path d="M7 28Q7 6 28 6h36Q85 6 85 28v27L74 61H18L7 55z" fill="#4e3622" stroke="#d8b36a" stroke-width="3"/><path d="M9 29h74v25H9z" fill="#795333"/><path d="M10 29Q10 9 29 9h34q19 0 19 20z" fill="#9c7143"/><path d="M9 29h74M25 9v45M67 9v45M9 48h74" fill="none" stroke="#bf9958" stroke-width="5"/><rect x="35" y="24" width="23" height="28" rx="5" fill="#d0a454" stroke="#604b2c" stroke-width="3"/><circle cx="46.5" cy="35" r="5" fill="#254439"/><path d="M46.5 38v7" stroke="#254439" stroke-width="3"/><circle cx="25" cy="48" r="2.5" fill="#f5dc9e"/><circle cx="67" cy="48" r="2.5" fill="#f5dc9e"/>';
  head.append(chest);const title=el(head,'div');el(title,'h3','Замкнена рунічна скриня');
  el(title,'p','Бос переможений. Прочитай напис і натисни руни в правильному порядку.');
  const clues=el(panel,'div','','sd-puzzle-clues');
  const relation=(a,b)=>runeNames[a]+' стоїть одразу за '+runeGenitive[b]+'.';
  const hints=lockIndex(t)===0?[runeNames[order[0]]+' — перша руна.',runeNames[order[1]]+' — друга руна.',runeNames[order[3]]+' — остання руна.']:
   lockIndex(t)>=5?[relation(order[3],order[2]),relation(order[1],order[0]),relation(order[2],order[1])]:
   [runeNames[order[0]]+' — перша руна.',relation(order[2],order[1]),runeNames[order[3]]+' — остання руна.'];
  hints.forEach((txt,i)=>{const c=el(clues,'div','','sd-puzzle-clue');el(c,'i',String(i+1));el(c,'span',txt)});
  const slots=el(panel,'div','','sd-puzzle-row'); slots.setAttribute('aria-label','Обраний порядок рун');
  const options=el(panel,'div','','sd-puzzle-row');
  const feedback=el(panel,'p','','sd-puzzle-feedback');feedback.setAttribute('role','status');feedback.setAttribute('aria-live','polite');
  let open,undo,clear;
  const repaint=()=>{
   slots.replaceChildren();for(let i=0;i<4;i++){const k=p.selected[i],slot=el(slots,'div','','sd-puzzle-slot');slot.setAttribute('aria-label','Позиція '+(i+1)+': '+(k?runeNames[k]:'порожня'));if(k){slot.dataset.filled='';rune(slot,k);el(slot,'span',runeNames[k])}else el(slot,'span',String(i+1)+' · —')}
   options.querySelectorAll('button[data-sd-rune]').forEach(btn=>{btn.disabled=p.selected.includes(btn.dataset.sdRune)||p.selected.length>=4});
   open.disabled=p.selected.length!==4;undo.disabled=p.selected.length===0;clear.disabled=p.selected.length===0;
   feedback.textContent=p.wrong?'Замок не піддався. Звір руни з написом і спробуй ще раз.':p.selected.length===4?'Усі руни обрано. Перевір напис та відкрий замок.':'Обрано '+p.selected.length+'/4 · '+(S.seen?.[lockKey(t)]?'Бонус уже отримано в попередньому поході.':'У скрині: 6 жаринок та 1 серце володаря.');
   feedback.toggleAttribute('data-wrong',!!p.wrong);
  };
  const edit=f=>{if(p.opened)return;f();p.wrong=false;save();repaint()};
  for(const k of Object.keys(runeNames)){const btn=button(options,'',()=>edit(()=>{if(p.selected.length<4&&!p.selected.includes(k))p.selected.push(k)}),false,'sd-rune-button');btn.dataset.sdRune=k;rune(btn,k);el(btn,'span',runeNames[k]);btn.setAttribute('aria-label',runeNames[k])}
  open=button(foot,'Відкрити замок',()=>{
   if(p.opened||p.selected.length!==4)return;
   if(!order.every((k,i)=>p.selected[i]===k)){p.wrong=true;save();repaint();return}
   p.opened=true;p.wrong=false;S.seen=S.seen||{};const key=lockKey(t);p.reward=!S.seen[key];
   if(p.reward){S.seen[key]=1;puzzleReward()}
   save();toast(p.reward?'Рунічну скриню відчинено!':'Рунічний замок розгадано!','well');refresh();
  },true,'big sd-primary');open.dataset.sdOpen='';
  undo=button(foot,'Назад',()=>edit(()=>p.selected.pop()),true,'big sd-secondary');undo.dataset.sdUndo='';
  clear=button(foot,'Очистити',()=>edit(()=>p.selected=[]),true,'big sd-secondary');clear.dataset.sdClear='';
  button(foot,'Закрити',()=>{save();dlg('wel',0)},false,'big sd-secondary').dataset.sdClose='';
  repaint();
 };
 let selection=-1,shownTrip=null,lastClock=0,winWait=0;
 const render=(tabs,tabHandler)=>{
  statusHud();const box=$('wl_'),foot=$('wlb_');foot.innerHTML='';box.innerHTML=returnable()?'':tabs;
  box.querySelectorAll('[data-t]').forEach(b=>b.onclick=()=>tabHandler(b.dataset.t));
  const t=returnable()&&S.storyDungeonTrip;
  if(t){
   const won=!!result(t);
   if(won&&!lockOpened(t)){
    shownTrip=t;$('wel').querySelector('h2').textContent=t.name;
    chestPuzzle(box,foot,t,()=>render(tabs,tabHandler));dlg('wel',1);box.scrollTop=0;return;
   }
   const c=lootStatus(),h=el(box,'section','','story-d-entry sd-card sd-trip'),head=el(h,'header','','sd-heading');
   el(head,'span',won?'✓ ПЕРЕМОГА':'ПОХІД ТРИВАЄ',won?'sd-badge sd-ok':'sd-badge sd-active');el(head,'h3',t.name);
   $('wel').querySelector('h2').textContent=won?'Результат підземелля':'Підземелля';
   if(won){h.classList.add('sd-trip-result');shownTrip=t;el(h,'p','✓ Рунічна скриня відчинена. '+(t.puzzle?.reward?'Винагороду включено у підсумок.':'Бонус уже отримано в попередньому поході.'),'sd-puzzle-unlocked');earned(h,t)}
   el(h,'p',won?(c?.left?'Цілі виконано. Повернися до історії або залишся й забери скарби.':'Основні цілі виконано. Можеш повернутися до історії або ще залишитися тут.'):'Похід завершиться після виконання всіх цілей. Уже зібране збережеться.','sd-lead');
   const row=el(h,'div','','sd-details');bossGoals(row,t,won);rewardBlock(row,tripReward(t),won,alreadyGranted(t),t.replay);
   if(c){const note=el(h,'p','',c.left?'sd-loot':'sd-loot sd-loot-ok');note.textContent=c.left?'Скарбниці: '+(c.total-c.left)+'/'+c.total+(won?' · Ще є скарби. Можна зібрати до повернення.':' · Відкриються після перемоги.'):'✓ Скарбниці: '+c.total+'/'+c.total+' · Усі зібрано.'+(S.chestBoonPending>0?' Дар очікує вибору, навіть після повернення.':'')}
   if(!won)el(h,'small','Авторежим, якщо увімкнений, допомагає виконати цілі.','sd-note');
   if(won){
    const action=button(foot,'Далі за сюжетом',()=>finish(true),false,'big sd-primary sd-next-action');action.dataset.storyReturn='';
    button(foot,'Покинути',()=>finish(false),false,'big sd-secondary').dataset.storyLeave='';
    button(foot,c?.left||pendingLoot()?'Забрати здобич':'Залишитися тут',()=>dlg('wel',0),false,'big sd-secondary').dataset.storyStay='';
   }else{
    button(foot,'Вийти без завершення',()=>finish(false),false,'big sd-secondary').dataset.storyReturn='';
    button(foot,'Продовжити похід',()=>dlg('wel',0),false,'big sd-primary');
   }
   dlg('wel',1);return
  }
  $('wel').querySelector('h2').textContent='Підземелля';if(selection<0||selection>=row.length){selection=row.findIndex(active);if(selection<0)selection=row.findIndex(pending);if(selection<0)selection=row.findIndex(r=>!isCleared(r));if(selection<0)selection=0}
  const r=row[selection],done=isCleared(r),open=unlocked(r),q=Q[r.q],claimed=!!state(r)?.d,claimReady=pending(r);
  const h=el(box,'section','','story-d-entry sd-card');
  const overview=el(h,'div','','sd-overview');el(overview,'span',lands[WLD]+' · '+row.filter(isCleared).length+'/'+row.length+' пройдено');el(overview,'small','Без витрат енергії');
  if(row.length>1){
   const rows=el(h,'div','','story-d-list sd-choice-list');
   row.forEach((a,i)=>{const b=button(rows,'',()=>{selection=i;render(tabs,tabHandler)},false,'story-d-choice sd-choice');
    el(b,'b',a.name);el(b,'small',isCleared(a)?state(a)?.d?'✓ Пройдено':pending(a)?'✓ Здати розділ':'✓ Бос переможений':active(a)?'◆ За сюжетом':'Закрито');b.setAttribute('aria-pressed',String(i===selection));b.dataset.sdChoice=isCleared(a)?'done':active(a)?'active':'locked';if(active(a)&&i!==selection)b.classList.add('sd-next-action')})
  }
  const head=el(h,'header','','sd-heading');
  el(head,'span',done?claimed?'✓ ПРОЙДЕНО':claimReady?'✓ ЦІЛЬ ВИКОНАНО':'✓ БОС ПЕРЕМОЖЕНИЙ':active(r)?'◆ СЮЖЕТНЕ ЗАВДАННЯ':'ЗАКРИТО',done?'sd-badge sd-ok':active(r)?'sd-badge sd-active':'sd-badge sd-locked');
  el(head,'h3',r.name);el(h,'small','Розділ: '+q.n,'sd-chapter');
  if(!open)el(h,'p','Щоб відкрити: '+(state(r)&&state(r).s<r.step?Q[r.q].s[state(r).s]?.t||q.n:'дійди до розділу «'+q.n+'» за головною історією')+'.','sd-loot');
  else if(claimReady)el(h,'p','Наступний крок: '+(Q[r.q].s[r.last+1]?.t||'завершити розділ')+'.','sd-loot');
  else el(h,'p',r.lore,'sd-lead');

  const info=el(h,'div','','sd-details'),g=goalBox(info,done?'Завершений похід':'Мета походу');
  if(WLD===0)goalLine(g,'Підняти дві ґрати важелями',done);
  if(WLD===3)goalLine(g,'Вислухати три спогади криги',done);
  goalLine(g,'Здолати: '+r.boss,done);
  if(WLD===4)goalLine(g,'Зібрати 4 сторінки журналу',done);
  rewardBlock(info,qReward(r),claimReady,claimed,false);
  if(active(r))el(h,'p',(pageStage()?'Сторінки: '+pageCount()+'/4. Увійди й збери решту. ':'')+ 'Вхід звідси. Після перемоги — повернення до сюжету.','sd-note');
  else if(done)el(h,'p',claimed?'Повторюй бій вільно; сюжетну нагороду не дублюємо.':claimReady?'Бій завершено. Здай сюжетний розділ, щоб отримати нагороду. Можеш також повторити бій.':'Бос уже переможений. Нагороду за розділ отримаєш, коли дійдеш до нього за сюжетом.','sd-note');
  else el(h,'p',r.lore,'sd-note');
  const canTravel=travelReady();if(open&&!canTravel)el(h,'p','Герой зараз зайнятий боєм або переходом. Закрий панель та почекай, поки він завершить дію.','sd-loot');
  button(foot,!open?'Поки недоступно':!canTravel?'Після бою':done?'Повторити підземелля':'Увійти',()=>go(r),!open||!canTravel,'big sd-primary'+(active(r)?' sd-next-action':'')).dataset.storyEnter='';
  button(foot,'Закрити',()=>dlg('wel',0),false,'big sd-secondary');dlg('wel',1)
 };
 const stepFor=id=>row.find(r=>r.q===id&&active(r)&&state(r).s>=r.step&&state(r).s<=r.last);
 for(const r of row)for(let i=r.step;i<=r.last;i++){const st=Q[r.q].s[i],txt=st.t,at=st.at;Object.defineProperty(st,'t',{get:()=>returnable()?txt:'Підземелля → '+r.name+': '+(WLD===0&&i===1?'увійди':WLD===4&&i===2?'збери сторінки журналу':r.boss)});st.at=()=>returnable()?at?.():null}
 const tick=()=>{const t=S.storyDungeonTrip,now=performance.now(),dt=lastClock?Math.min(1.2,Math.max(0,(now-lastClock)/1000)):0;lastClock=now;
   if(t&&t.to===WLD){
    const m=ledger(t),won=!!result(t);if(!won){m.sec=(m.sec||0)+dt;winWait=0;shownTrip=null}
    if(t.replay&&!t.won)echoSpawn(t);
    if(WLD===4&&!t.replay&&!won&&t.notified)delete t.notified;
    if(won&&!t.notified){t.notified=1;toast('Бос переможений! Розгадай замок скрині.','well');save()}
    if(won&&shownTrip!==t){winWait+=dt;const c=lootStatus();const collecting=autoActive()&&(c?.left||pendingLoot());
      // Wait for native drop/give, combat lock and modal rewards; never interrupt
      // automatic loot immediately at the killing blow. Bounded wait allows escape.
      if(winWait>=1.5&&travelReady()&&(!collecting||winWait>=12)&&!document.querySelector('.dlg.on')&&!$('talk').classList.contains('on')&&$('load').classList.contains('off')){shownTrip=t;render('',()=>{});save()}
    }
   }else{winWait=0;shownTrip=null}
   statusHud()
 };
 // A guest from the upper world is here for one actual boss, not the underground campaign.
 // Use the same authored target of the current boss step. No encounter or flag is manufactured.
 const mission=()=>{if(WLD!==2||!returnable())return null;const t=S.storyDungeonTrip,r=row.find(r=>r.gate===t.gate);
  if(!r)return null;const won=!!result(t);return {name:r.name,boss:r.boss,won,goal:won?null:Q[r.q].s[r.step].at?.()||null}};
 const echoWon=()=>{const t=S.storyDungeonTrip;if(!t?.replay||t.to!==WLD)return false;t.won=true;save();return true};
 const land=()=>{localTransition=false;const p=S.storyDungeonLanding,t=S.storyDungeonTrip;
  if(p&&p.w===WLD){S.storyDungeonLanding=null;healUI(p.x,p.z);save();statusHud();return}
  // The native save intentionally stores a safe outdoor position for a cave.
  // On reload, restore a saved active story instance at its safe entrance rather
  // than silently dropping the trip. Levers, loot and clear flags are persisted unchanged.
  if(t&&t.from===WLD&&t.to===WLD&&(WLD===0||WLD===3)&&!atRegion()&&CAVE.start){healUI(CAVE.start[0],CAVE.start[1]);save()}
  statusHud();
 };
 return {render,tick,finish,echoWon,mission,fresh:()=>{selection=-1},stepFor,returnable,land,row,ready,progress,note,suppressTravel};
};
