// Story entry points reuse the campaign's real encounter, boss flags and quest rewards.
// No quest indices change: existing saves need no renumbering or retroactive clear.
window.makeStoryDungeons=({WLD,S,P,Q,flag,PLACE,CAVE,warp,voyage,save,dlg,setAuto,ico,toast,healUI,travelReady,atRegion,queueSave,echoSpawn,echoDrop})=>{
 const lands=['Край Ліхтарів','Південні землі','Підгір’я','Північ','Острови'];
 const names=['Мідногір','Грибна Безодня','Тиха Крига','Царство Сну'];
 const bosses=['Каменожер','Серце Ліани','Білий Сторож','Перший Цар'];
 const why=['Звільни горни від Каменожера, щоб відновити видобуток для Колеса.','У корінні прокинулося Серце. Зупини його, поки ліани не поглинули храм.','Поверни частку ночі, яку Білий Сторож береже під кригою.','Поклади край варті царя, який вісім століть не заплющував очей.'];
 const entry=(q,step,last,name,boss,lore,gift,gate=-1)=>({q,step,last,name,boss,lore,gift,gate});
 const row=WLD===0?[entry('c4',1,2,'Мідні Копальні','Сторож Копалень','Велена шукає Мідне Серце. Підніми ґрати важелями й забери його у Сторожа.','Мідне Серце: +12% шкоди')]:
 WLD===3?[entry('n9',2,2,'Печери Дідового Льодовика','Дід Льодовик','У кризі збереглося забуте ім’я Білої Пані. Вислухай спогади криги та розбуди Діда.','Пам’ять льодовика: +40 здоров’я')]:
 WLD===4?[entry('i10',1,1,'Трюм «Надії»','Стара Мурена','Це останній корабель, що бачив Тримайла. Прожени Мурену; на уламках лежать сторінки вахтового журналу.','Дзвін «Надії»: +4% швидкості')]:
 names.map((name,i)=>entry(WLD===1?['d2','d4','d5','d7'][i]:['u2','u3','u4','u5'][i],WLD===1?[3,3,3,1][i]:2,WLD===1?[3,3,3,1][i]:2,name,bosses[i],why[i],null,i));
 const $=id=>document.getElementById(id),state=r=>S.q?.[r.q],isCleared=r=>{const q=state(r);return !!(q?.d||q&&q.s>r.last||(WLD===0?flag.caveBoss:WLD===3?flag.cb0:WLD===4?S.wb?.[6]:WLD===2?flag['cb'+r.gate]:false))};
 const unlocked=r=>isCleared(r)||!!(state(r)&&state(r).s>=r.step);
 const active=r=>unlocked(r)&&!isCleared(r);
 const returnable=()=>S.storyDungeonTrip && S.storyDungeonTrip.to===WLD;
 const result=t=>t.replay?t.won:WLD===0?flag.caveBoss:WLD===3?flag.cb0:WLD===4?S.wb?.[6]:flag['cb'+t.gate];
 const go=r=>{
  if(!unlocked(r)||!travelReady()||returnable())return;
  const to=WLD===1?2:WLD;
  S.storyDungeonTrip={from:WLD,to,gate:r.gate,x:P.x,z:P.z,replay:isCleared(r),won:false,name:r.name,boss:r.boss};
  dlg('wel',0);setAuto(false);save();
  if(to!==WLD){voyage(to,r.gate);return}
  const pt=(WLD===0||WLD===3)?CAVE.start:WLD===2?PLACE.dun[r.gate]:PLACE.gal;
  warp(pt[0],pt[1]+(WLD===2?1.6:WLD===4?3.5:0));toast(r.name,'well')
 };
 const finish=()=>{const t=S.storyDungeonTrip;if(!returnable()||!travelReady())return;dlg('wel',0);if(t.replay)echoDrop();S.storyDungeonTrip=null;setAuto(false);
  if(t.from===WLD){warp(t.x,t.z);queueSave()}else{S.storyDungeonLanding={w:t.from,x:t.x,z:t.z};save();voyage(t.from)}
 };
 const button=(w,label,click,disabled=false,klass='big')=>{const b=document.createElement('button');b.className=klass;b.textContent=label;b.disabled=disabled;b.onclick=click;w.append(b);return b};
 let selection=-1;const render=(tabs,tabHandler)=>{
  const box=$('wl_'),foot=$('wlb_');foot.innerHTML='';box.innerHTML=returnable()?'':tabs;
  box.querySelectorAll('[data-t]').forEach(b=>b.onclick=()=>tabHandler(b.dataset.t));
  const t=returnable()&&S.storyDungeonTrip;
  if(t){const won=!!result(t);box.insertAdjacentHTML('beforeend','<div class="story-d-entry"><small>'+ (won?'ПРОЙДЕНО':'ПОХІД ТРИВАЄ')+'</small><h3></h3><p></p></div>');box.querySelector('h3').textContent=t.name;box.querySelector('p').textContent=won?(t.replay?'Повторний похід завершено. Сюжетну нагороду вже отримано.':'Ціль виконано. Повернися до сюжетного завдання.'):'Ціль: '+t.boss+'. Вихід до перемоги не зарахує проходження.';button(foot,won?'Повернутися до історії':'Покинути підземелля',finish).dataset.storyReturn='';button(foot,'Продовжити',()=>dlg('wel',0));dlg('wel',1);return}
  if(selection<0||selection>=row.length){selection=row.findIndex(active);if(selection<0)selection=row.findIndex(r=>!isCleared(r));if(selection<0)selection=0}
  const r=row[selection],done=isCleared(r),open=unlocked(r),q=Q[r.q];const tip=done?'✓ Пройдено':active(r)?'◆ Сюжетне завдання':'Ще закрито';
  const h=document.createElement('div');h.className='story-d-entry';h.innerHTML='<small>'+lands[WLD]+' · Сюжетні підземелля</small>';box.append(h);
  const rows=document.createElement('div');rows.className='story-d-list';h.append(rows);row.forEach((a,i)=>{const b=button(rows,(isCleared(a)?'✓ ':active(a)?'◆ ':'')+a.name,()=>{selection=i;render(tabs,tabHandler)},false,'story-d-choice');b.setAttribute('aria-pressed',String(i===selection))});
  h.insertAdjacentHTML('beforeend','<h3>'+r.name+'</h3><b>'+tip+' · '+q.n+'</b><p>'+r.lore+'</p><p class="q">Противник: '+r.boss+'. Після здачі завдання: '+(r.gift||q.r.xp+' досвіду, '+q.r.c+' мідяків')+'.</p>');
  if(active(r))h.insertAdjacentHTML('beforeend','<p class="q">Натисни «Увійти». Шукати вхід на мапі не потрібно. Після перемоги ця вкладка поверне тебе туди, звідки ти вирушив.</p>');
  if(done)h.insertAdjacentHTML('beforeend','<p class="q">Повторити бій можна вільно. Сюжетна нагорода видається лише один раз.</p>');
  if(!open)h.insertAdjacentHTML('beforeend','<p class="q">Продовжуй розділ «'+q.n+'» до завдання в підземеллі.</p>');
  button(foot,done?'Повторити підземелля':open?'Увійти':'Поки недоступно',()=>go(r),!open).dataset.storyEnter='';button(foot,'Закрити',()=>dlg('wel',0));dlg('wel',1)
 };
 const stepFor=id=>row.find(r=>r.q===id&&active(r)&&state(r).s>=r.step&&state(r).s<=r.last);
 for(const r of row)for(let i=r.step;i<=r.last;i++){const st=Q[r.q].s[i],txt=st.t,at=st.at;Object.defineProperty(st,'t',{get:()=>returnable()?txt:'Підземелля → '+r.name+': '+(WLD===0&&i===1?'увійди':r.boss)});st.at=()=>returnable()?at?.():null}
 const tick=()=>{const t=S.storyDungeonTrip;if(t?.replay&&!t.won&&t.to===WLD)echoSpawn(t);if(t&&t.to===WLD&&result(t)&&!t.notified){t.notified=1;toast('Підземелля пройдено! Вкладка «Підземелля» поверне тебе до історії.','well');save()}};
 const echoWon=()=>{const t=S.storyDungeonTrip;if(!t?.replay||t.to!==WLD)return false;t.won=true;save();return true};
 const land=()=>{const p=S.storyDungeonLanding,t=S.storyDungeonTrip;
  if(p&&p.w===WLD){S.storyDungeonLanding=null;healUI(p.x,p.z);save();return}
  // Native cave saves restore players outside the cave. Close only the interrupted trip.
  if(t&&t.from===WLD&&t.to===WLD&&(WLD===0||WLD===3)&&!atRegion()){S.storyDungeonTrip=null;healUI(t.x,t.z);save()}
 };
 return {render,tick,finish,echoWon,fresh:()=>{selection=-1},stepFor,returnable,land,row};
};
