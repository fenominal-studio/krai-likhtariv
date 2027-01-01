// One current objective, using the game's existing tracker, quest journal, and hint bubble.
window.makeJourneyGuide = function ({$, app, S, P, saved, touch, WLD, cls, track, Q, goal, WL, LND, dlg, save, hintOff, HNS, hintAge, hintKey, hasDungeon, signal}) {
 const el=(tag,c,t)=>{const e=document.createElement(tag);if(c)e.className=c;if(t)e.textContent=t;return e};
 const button=(label,action)=>{const b=el('button','jg-btn',label);b.type='button';b.onclick=action;return b};
 const details=el('details','jg-guide'),summary=el('summary','','Як грати'),body=el('div','jg-body');
 details.append(summary,body);const qb=$('qb'); // Journal repaints its list, not its outer scroll container.
 const embed=()=>{if(!qb.contains(details)){const side=[...qb.children].find(e=>e.tagName==='H3'&&['Листи','Взяті побічні','Доступні поруч','В інших землях'].includes(e.textContent));if(side)qb.insertBefore(details,side);else qb.append(details);if(details.open)render()}
  for(const b of qb.querySelectorAll('.qg')){const name=b.closest('.qi')?.classList.contains('on')?'Відстежую':'Відстежувати';if(b.textContent!==name)b.textContent=name}

  if(!saved.hn.skipGuide&&WLD===0&&track()==='c1'&&!S.q.c1?.d){
   const extra=[...qb.children].find(e=>e.tagName==='H3'&&['Доступні поруч','В інших землях'].includes(e.textContent));
   if(extra){const other=el('details','jg-guide jg-extra');other.append(el('summary','','Побічні справи й інші землі'));let n=extra;while(n){const next=n.nextElementSibling;other.append(n);n=next}qb.append(other)}
  }
 };
 const drawer=new MutationObserver(()=>{if($('qlog').classList.contains('on'))embed()});drawer.observe(qb,{childList:true});signal.addEventListener('abort',()=>drawer.disconnect(),{once:true});

 const setHintMode=skip=>{saved.hn.skipGuide=skip?1:0;hintOff(false);save();render()};
 const isDungeon=()=>hasDungeon()&&$('by').textContent.includes('Підземелля');
 const current=()=>{
  const id=track(),q=id&&S.q[id],s=q&&Q[id]?.s[q.s],target=s?.t||'Обери завдання в журналі';
  const trip=S.storyDungeonTrip;
  if(trip&&trip.to===WLD)return [trip.won||trip.notified?'Повернися до історії':trip.name,trip.won||trip.notified?'Відкрий «Підземелля» → «Повернутися до історії».':'Стеж за ціллю всередині підземелля.',target];
  if(isDungeon()&&/^Підземелля/.test(target))return [target,'Відкрий «Підземелля» → «Сюжет». Обери підсвічене завдання й натисни «Увійти». Бігти до входу не треба.',target];
  let tip=touch?'Веди пальцем по лівій половині екрана за жовтою стрілкою.':'Іди за жовтою стрілкою: WASD або клавіші зі стрілками.';
  if(WLD===0&&id==='c1'){
   const g=goal(),near=!!g&&Math.hypot(P.x-g[0],P.z-g[1])<3.4,mella=$('al').textContent==='Поговорити: Мелла';
   if(q.s===0||q.s===4)tip=mella?(touch?'Торкнися «Поговорити: Мелла».':'Натисни E: «Поговорити: Мелла».'):near?(touch?'Торкнися самої Мелли, щоб вибрати її. Потім натисни кнопку розмови.':'Клацни Меллу, потім натисни E.'):(tip+' Підійди до Мелли — кнопка розмови зміниться.');
   if(q.s===1)tip=touch?'Підійди до згаслого ліхтаря й торкнися кнопки взаємодії.':'Підійди до згаслого ліхтаря й натисни E.';
   if(q.s===2)tip=touch?'Стрілка веде до іскри. Переможи згаслих великою кнопкою атаки та підійди до іскри.':'Іди до іскри, бий згаслих лівою кнопкою миші або 1 і підійди до іскри.';
   if(q.s===3)tip='Повернися з трьома іскрами до ліхтаря. Приготуйся до бою з вартовим.';
  }else if(s?.npc)tip=touch?'Дійди за стрілкою до співрозмовника й торкнися кнопки розмови.':'Дійди за стрілкою до співрозмовника й натисни E.';
  if(!s)tip='У журналі відкрий «Головна історія» й обери доступний розділ.';
  return [target,tip,target];
 };
 const row=(title,text)=>{const p=el('p');p.append(el('b','',title+' '),document.createTextNode(text));body.append(p)};
 function render(){
  const [target,tip]=current();body.replaceChildren();row('Зараз:',target+'. '+tip);
  row('Маршрут:', 'У журналі «Відстежувати» змінює ціль, а «На мапі» показує місце. «Авто» виконує її за тебе; повторне натискання вимикає. '+(touch?'Торкнися іншого мешканця, якщо хочеш вибрати його вручну.':'Клацни іншого мешканця, якщо хочеш вибрати його вручну.'));
  if(S.q.c1?.s>=2||WLD||P.lv>1)row('Бій:',touch?'Велика кнопка атакує. Утримуй її для серії ударів; ривком вийди із зони замаху.':'Ліва кнопка миші або 1 атакує. Пробіл робить ривок.');
  if((S.bag?.length||0)>0||Object.values(S.eq||{}).some(Boolean)||P.lv>1)row('Нова річ:', 'Портрет героя → предмет у сумці. ▲/▼ показують зміну загальної сили; під «Зараз» є властивості вдягненої речі. Натисни «Надягти» або «Вдягти краще».');
  if(P.lv>1)row('Таланти:', 'Меню → «Таланти». Обери вузол і натисни «Вивчити». «За мене» розподіляє доступні очки автоматично.');
  if(cls()==='hunter'&&$('hunter-bond')&&(S.q.c1?.s>=2||WLD||P.lv>1))row('Супутник:', 'Біля його здоров’я натисни «⇄ Ведмідь» поза боєм, щоб він відвертав увагу ворогів. «Лікувати» відновлює здоров’я активного звіра за 18 зосередження.');
  if(isDungeon()&&(P.lv>1||/Підземелля/.test(target)||S.storyDungeonTrip))row('Підземелля:', '«Підземелля» → «Сюжет». В описі закритого підземелля побачиш умову; коли історія його відкриє, входь просто звідси.');
  if($('blt').classList.contains('dot'))row('Є нагорода:', 'Меню → «Досягнення та нагороди» → «Нагороди». '+(S.lt?.ra?.n?'За виконаний етап натисни «Забрати нагороду».':'Вибери доступну нагороду. Завдання зі списку здаються тому, хто їх дав.'));
  if(isDungeon()&&(/Підземелля/.test(target)||S.storyDungeonTrip))body.append(button('Відкрити підземелля',()=>{dlg('qlog',0);dlg('set',0);$('by').click()}));
  body.append(button(saved.hn.skipGuide?'Увімкнути підказки':'Пропустити підказки',()=>setHintMode(!saved.hn.skipGuide)));
 }
 details.ontoggle=()=>{if(details.open)render()};
 const help=()=>{if(WL.on){$('jg-settings').after(details);details.open=true;render();return}dlg('set',0);LND.journal();embed();details.open=true;render();details.scrollIntoView({block:'nearest'});summary.focus()};
 const oldOpt=$('jg-settings');oldOpt?.remove();const opt=button('Як грати',help);opt.id='jg-settings';$('bab').before(opt);
 // Human-readable destinations retain the native listeners, icons and state badges.
 const menuNames={bm:'Меню',bi:'Спорядження',bv:'Таланти',bk:'Майстерня',bj:'Герой',blt:'Нагороди',bz:'Камера',bs:'Звук',bf:'Екран',bq:'Налаштування'};
 for(const [id,name] of Object.entries(menuNames)){const b=$(id);if(!b)continue;let label=b.querySelector('.jg-menu-label');if(!label){label=el('span','jg-menu-label',name);b.append(label)}else label.textContent=name}
 $('bj').setAttribute('aria-label','Герой та статистика');
 $('fc').setAttribute('aria-label','Відкрити спорядження');$('fc').setAttribute('role','button');$('fc').tabIndex=0;
 $('fc').addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();e.stopPropagation();$('fc').click()}},{signal});
 document.addEventListener('pointerdown',e=>{if($('menu').classList.contains('open')&&!$('menu').contains(e.target)){ $('menu').classList.remove('open');$('bm').setAttribute('aria-expanded','false') }},{capture:true,signal});
 for(const id of ['bi','bv','bk','bj','blt','bq','mws','mwq']) $(id)?.addEventListener('click',()=>{ $('menu').classList.remove('open');$('bm').setAttribute('aria-expanded','false') },{signal});
 // Keep the two reward destinations obvious. Secondary collections are still
 // available in one tap, and expand automatically if opened by a native link.
 const litTabs=$('litT'),lit=$('lit');let moreRewards=false;
 const rewardTabs=()=>{
  const tabs=[...litTabs.querySelectorAll('[data-k^="tab/"]')];if(tabs.length<3)return;
  const extra=tabs.filter(b=>!['tab/ach','tab/rewards'].includes(b.dataset.k));
  if(extra.some(b=>b.classList.contains('on'))&&!litTabs.querySelector('.jg-more-rewards'))moreRewards=true;
  for(const b of extra){b.hidden=!moreRewards&&!b.classList.contains('on');if(b.dataset.k==='tab/rep'&&!b.dataset.jgNamed){for(const n of b.childNodes)if(n.nodeType===3&&n.textContent.includes('Добра слава'))n.textContent='Репутація';b.dataset.jgNamed='1'}}
  let toggle=litTabs.querySelector('.jg-more-rewards');if(!toggle){toggle=button('Інше',()=>{moreRewards=!moreRewards;rewardTabs()});toggle.className='jg-more-rewards';litTabs.append(toggle)}
  const label=moreRewards?'Інше ▴':'Інше ▾';if(toggle.textContent!==label)toggle.textContent=label;
  toggle.setAttribute('aria-expanded',String(moreRewards));toggle.setAttribute('aria-label','Додаткові розділи: репутація, справи, оповіді та рідкісні істоти');
 };
 const rewardWatch=new MutationObserver(rewardTabs);rewardWatch.observe(litTabs,{childList:true});
 const litWatch=new MutationObserver(()=>{if(!lit.classList.contains('on'))moreRewards=false;else rewardTabs()});litWatch.observe(lit,{attributes:true,attributeFilter:['class']});
 signal.addEventListener('abort',()=>{rewardWatch.disconnect();litWatch.disconnect()},{once:true});
 // Real quest interaction is highlighted only while it is available.
 // Highlight the actual control, not a static picture of it. Never capture taps.
 let focused=null;
 const focus=(id)=>{const e=id?document.querySelector(id.startsWith('#')?id:'#'+id):null;if(focused&&focused!==e)focused.classList.remove('jg-focus');focused=e;if(e)e.classList.add('jg-focus')};
 const progress=(card,n,total,label)=>{
  if(!total)return;const wrap=el('div','jg-progress'),fill=el('div','jg-progress-track'),bar=el('i','');bar.style.width=Math.max(0,Math.min(100,n/total*100))+'%';fill.append(bar);wrap.append(fill,el('small','',label||n+' / '+total));wrap.setAttribute('aria-label',(label||n+' з '+total));card.append(wrap);
 };
 signal.addEventListener('abort',()=>focus(''),{once:true});
 // Existing one-shot hints retain their saved completion; no second tutorial wheel.
 for(const h of HNS){if(h.k==='bag')h.t='Нова річ: портрет → предмет → «Надягти». ▲/▼ показують зміну сили.';if(h.k==='tal')h.t='Є очко: меню → «Таланти» → обери вузол → «Вивчити».'}
 const seenHero=(saved.roster?[saved.per?.[saved.last]]:Object.values(saved.per||{})).some(h=>(h?.w||0)>0||h?.S?.q?.c1?.d||h?.lv>4);
 if(seenHero&&!('jgSeen' in saved.hn))saved.hn.jgSeen=1;
 const contextual=(k,t,e,w)=>HNS.push({k,t,e,w:()=>!saved.hn.jgSeen&&w(),d:()=>(hintKey()===k&&hintAge()>8)||document.activeElement===e()});
 contextual('petGuide','Поза боєм натисни «⇄ Ведмідь», щоб він відволікав ворогів. «Лікувати» — для активного звіра.',()=>document.querySelector('.bond-swap'),()=>WLD===0&&track()==='c1'&&cls()==='hunter'&&!!document.querySelector('.bond-swap')&&S.q.c1?.s>=2&&P.cb<=0);
 contextual('prizeGuide','Відкрий меню з позначкою → «Досягнення та нагороди» → «Нагороди».',()=>$('bm'),()=>!!(S.q.c1?.d||WLD)&&$('blt').classList.contains('dot')&&P.cb<=0);
 // Keep the first trip readable: no list of side quests until the first chapter is complete.
 const decorate=(card,id,active)=>{
   if(id!==active||!card||WL.on)return;
   const q=S.q[id],target=Q[id]?.s[q.s],skip=!!saved.hn.skipGuide,first=!skip&&WLD===0&&id==='c1'&&!q.d;
   const cue=(s)=>{if(s)card.append(el('small','jg-cue',s))};
   card.classList.toggle('jg-current',!!first);
   app.classList.toggle('jg-intro',!!first);app.classList.toggle('jg-precombat',!!first&&q.s<2);const head=card.querySelector('b');
   if(first&&head)head.textContent='Вступ · крок '+(q.s+1)+'/'+Q.c1.s.length;
   else if(head)head.textContent=(Q[id]?.main?'Історія · ':'Завдання · ')+Q[id].n;
   const action=$('al').textContent,available=$('act').classList.contains('on');
   let focusId='';
   if(first){
    const a=action,g=goal(),near=g&&Math.hypot(P.x-g[0],P.z-g[1])<3.4;
    const m=a==='Поговорити: Мелла'&&available?(touch?'Натисни кнопку «Поговорити: Мелла».':'Натисни E, щоб поговорити.'):(near?(touch?'Торкнися Мелли, потім кнопки розмови.':'Клацни Меллу, потім E.'):(touch?'Ліворуч веди пальцем до жовтої мітки.':'Іди за жовтою міткою (WASD).'));
    const lamp=a==='Оглянути ліхтар'&&available?(touch?'Натисни «Оглянути ліхтар».':'Натисни E, щоб оглянути ліхтар.'):(touch?'Підійди за міткою — з’явиться дія.':'WASD до мітки, потім E.');
    const sparks=touch?'Атакуй великою кнопкою, потім підійди до іскри.':'Атака: 1 або ЛКМ. Збери іскру після бою.';
    const standardCue=[m,lamp,sparks,'Повернися до ліхтаря. Ривок допоможе ухилитися.',m][q.s];
    progress(card,q.s,Q.c1.s.length,q.s+' із '+Q.c1.s.length+' виконано');
    if(available&&((q.s===0||q.s===4)&&a==='Поговорити: Мелла'||q.s===1&&a==='Оглянути ліхтар'||q.s===2&&/іскр/i.test(a)))focusId='act';
    else if(q.s>=2&&q.s<=3&&P.cb>0)focusId='#skills .sk:first-child';
    else if(q.s===2&&available&&/іскр/i.test(a))focusId='act';
    else if($('ba').getAttribute('aria-pressed')!=='true')focusId='ba';
    cue(focusId==='ba'?(touch?'Натисни підсвічене «Авто» або веди пальцем до мітки.':'Натисни «Авто» або йди до мітки (WASD).'):focusId==='#skills .sk:first-child'?(touch?'Натисни підсвічену кнопку атаки.':'Атакуй клавішею 1 або ЛКМ.'):focusId==='act'&&q.s===2?'Збери іскру кнопкою дії.':!focusId&&$('ba').getAttribute('aria-pressed')==='true'?'Авто веде до поточної цілі.':standardCue);
   }
   if(!skip&&WLD===0&&!first&&id==='c2'){
    if(q.s===1){cue(available&&action==='Забрати сніп'?'Натисни «Забрати сніп».': 'Збирання: підійди до мітки, з’явиться кнопка дії.');if(available&&action==='Забрати сніп')focusId='act'}
    else if(q.s===2)cue('Підійди до опудала й скористайся кнопкою дії.');
   }
   if(!skip&&WLD===0&&id==='c3'&&q.s===1)cue('Оглядай позначені камені по черзі — від однієї зарубки до чотирьох.');
   const inTrip=WL.story?.returnable()&&S.storyDungeonTrip;
   if(inTrip){
    if(head)head.textContent='Підземелля · '+inTrip.name;
    const complete=WL.story.ready?.(),sub=card.querySelector('span:not(.ic)');
    if(sub)sub.textContent=complete?'Основні цілі виконано':inTrip.replay?'Повтори бій з босом':(target?.t&&Q[id]?.main&&WLD===inTrip.from?target.t:'Переглянь цілі походу');
    const route=WL.story.progress?.();
    if(route){if(sub)sub.textContent=route.text;progress(card,route.n,route.total,route.n+' / '+route.total+' цілі');}
    if(complete){card.querySelector('i:not(.ic)')?.remove();cue('Переглянь результат, здобич та наступний крок.')}
    card.append(el('small','jg-action',complete?'Результат походу ›':'Цілі підземелля ›'));
    card.onclick=()=>$('by').click();card.title='Переглянути цілі та результат підземелля';
    focus(complete?'by':available&&(/важел|спогад|сторінк|скарб|ґрат|рук|пам.ят/i.test(action))?'act':P.cb>0?'#skills .sk:first-child':'');return;
   }
   const dungeon=WL.story?.stepFor(id)&&!WL.story.returnable();
   if(dungeon){cue('Натисни підсвічені «Підземелля» → «Увійти».');focusId='by'}
   else if(!skip&&!first&&Q[id]?.main&&available&&target?.npc&&action.startsWith('Поговорити'))focusId='act';
   card.append(el('small','jg-action',dungeon?'Відкрити підземелля ›':'Завдання / маршрут ›'));
   card.title=dungeon?'Відкрити потрібне сюжетне підземелля':'Відкрити завдання та маршрут';
   // One contextual follow-up; the real inventory/skill screen does the work.
   let lesson=$('jg-lesson');
   const gift=WLD===0&&!skip&&S.seen?.jgChapterGift&&S.bag?.find(o=>o.i===S.seen.jgChapterGift-1);
   const learn=!skip&&!first&&WLD===0&&P.lv>1&&P.lv<=4&&$('bv').classList.contains('dot');
   const prize=!skip&&!first&&WLD===0&&P.lv<=4&&$('blt').classList.contains('dot');
   if(!P.cb&&!P.dead&&(gift||learn||prize)&&!dungeon){
    if(!lesson){lesson=button('',()=>{});lesson.id='jg-lesson';lesson.className='jg-lesson';$('ql_').append(lesson)}
    lesson.textContent=gift?'Нагорода Мелли · приміряти':learn?'Новий рівень · відкрити таланти':'Досягнення · забрати нагороду';
    lesson.onclick=()=>{if(gift){$('fc').click();const i=$('eqb').querySelector('[data-i="'+gift.i+'"]');if(i)i.click()}else if(learn)$('bv').click();else $('blt').click()};
    if(gift)focusId='fc';else focusId=$('menu').classList.contains('open')?(learn?'bv':'blt'):'bm';
   }else lesson?.remove();
   focus(focusId);
 };
 const hint=$('hn');hint.setAttribute('role','button');hint.setAttribute('aria-live','polite');hint.tabIndex=-1;
 const focusHint=()=>{hint.tabIndex=hint.classList.contains('on')?0:-1};const watch=new MutationObserver(focusHint);watch.observe(hint,{attributes:true,attributeFilter:['class']});signal.addEventListener('abort',()=>watch.disconnect(),{once:true});hint.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.stopPropagation();e.preventDefault();hint.click()}};
 const trackWatch=new MutationObserver(()=>{if(WL.on||!$('ql_').querySelector('.tq.on')){focus('');app.classList.remove('jg-intro','jg-precombat')}const ls=$('jg-lesson');if(ls&&ls.nextElementSibling)$('ql_').append(ls)});trackWatch.observe($('ql_'),{childList:true});signal.addEventListener('abort',()=>trackWatch.disconnect(),{once:true});
 const inline=k=>!saved.hn.skipGuide&&((WLD===0&&track()==='c1'&&!S.q.c1?.d&&['move','goal','act'].includes(k))||(['bag','tal','prizeGuide'].includes(k)&&!!$('jg-lesson'))||(k==='bag'&&$('lc').classList.contains('on')));
 const reward=(id,grant)=>{if(WLD!==0||id!=='c1'||saved.hn.skipGuide)return grant(id);
  const before=new Set(S.bag.map(it=>it.i));grant(id);const got=S.bag.find(it=>!before.has(it.i));if(got)S.seen.jgChapterGift=1+got.i;
 };
 return {decorate,inline,reward,skip:()=>!!saved.hn.skipGuide};
};
