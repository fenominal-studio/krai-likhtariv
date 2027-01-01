// One current objective, using the game's existing tracker, quest journal, and hint bubble.
window.makeJourneyGuide = function ({$, app, S, P, saved, touch, WLD, cls, track, Q, goal, WL, LND, dlg, save, hintOff, HNS, hintAge, hintKey, hasDungeon, signal}) {
 const el=(tag,c,t)=>{const e=document.createElement(tag);if(c)e.className=c;if(t)e.textContent=t;return e};
 const button=(label,action)=>{const b=el('button','jg-btn',label);b.type='button';b.onclick=action;return b};
 const details=el('details','jg-guide'),summary=el('summary','','Як грати'),body=el('div','jg-body');
 details.append(summary,body);const qb=$('qb'); // Journal repaints its list, not its outer scroll container.
 const embed=()=>{if(qb.firstElementChild!==details){qb.prepend(details);if(details.open)render()}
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
  row('Маршрут:', 'У журналі «Вести мене» змінює відстежувану ціль; «На мапі» показує місце. «Авто» веде й діє за тебе; повторне натискання вимикає. '+(touch?'Торкнися іншого мешканця, якщо хочеш вибрати його вручну.':'Клацни іншого мешканця, якщо хочеш вибрати його вручну.'));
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
 const opt=button('Як грати',help);opt.id='jg-settings';$('bab').before(opt);
 // Existing one-shot hints retain their saved completion; no second tutorial wheel.
 for(const h of HNS){if(h.k==='bag')h.t='Нова річ: портрет → предмет → «Надягти». ▲/▼ показують зміну сили.';if(h.k==='tal')h.t='Є очко: меню → «Таланти» → обери вузол → «Вивчити».'}
 const seenHero=Object.values(saved.per||{}).some(h=>(h.w||0)>0||h.S?.q?.c1?.d||h.lv>4);
 if(seenHero&&!('jgSeen' in saved.hn))saved.hn.jgSeen=1;
 const contextual=(k,t,e,w)=>HNS.push({k,t,e,w:()=>!saved.hn.jgSeen&&w(),d:()=>(hintKey()===k&&hintAge()>8)||document.activeElement===e()});
 contextual('petGuide','Поза боєм натисни «⇄ Ведмідь», щоб він відволікав ворогів. «Лікувати» — для активного звіра.',()=>document.querySelector('.bond-swap'),()=>WLD===0&&track()==='c1'&&cls()==='hunter'&&!!document.querySelector('.bond-swap')&&S.q.c1?.s>=2&&P.cb<=0);
 contextual('prizeGuide','Відкрий меню з позначкою → «Досягнення та нагороди» → «Нагороди».',()=>$('bm'),()=>!!(S.q.c1?.d||WLD)&&$('blt').classList.contains('dot')&&P.cb<=0);
 // Keep the first trip readable: no list of side quests until the first chapter is complete.
 const decorate=(card,id,active)=>{if(id!==active)return;const q=S.q[id];
   if(!card||WL.on||saved.hn.skipGuide)return;
   const first=WLD===0&&id==='c1'&&!q.d;
   const cue=(s)=>card.append(el('small','jg-cue',s));

   card.classList.toggle('jg-current',!!first);
   if(first){const head=card.querySelector('b');if(head)head.textContent='Далі · крок '+(q.s+1)+'/'+Q.c1.s.length;
   card.title='Ціль і допомога: натисни, щоб відкрити журнал';
    const a=$('al').textContent,g=goal(),near=g&&Math.hypot(P.x-g[0],P.z-g[1])<3.4;
    const m=a==='Поговорити: Мелла'?(touch?'Торкнися «Поговорити: Мелла»':'Натисни E: Мелла'):near?(touch?'Торкнися самої Мелли, щоб вибрати':'Клацни Меллу, щоб вибрати'):(touch?'До Мелли за стрілкою — кнопка зміниться':'WASD до Мелли — потім E');
    const lamp=a==='Оглянути ліхтар'?(touch?'Торкнися «Оглянути ліхтар»':'Натисни E: оглянути ліхтар'):(touch?'До ліхтаря — з’явиться кнопка огляду':'До ліхтаря — потім E');
    const texts=[m,lamp,touch?'Здолай варту й підбери іскру.':'Здолай варту й підійди до іскри.','Ухиляйся від замаху вартового.',m];cue(texts[q.s]||'');
   }else if(WL.story?.stepFor(id)&&!WL.story.returnable()){cue('Натисни ціль: увійти можна звідси.')}
   else if(S.seen?.jgChapterGift&&S.bag?.some(o=>o.i===S.seen.jgChapterGift-1)&&P.cb<=0){cue('Нагорода Мелли в сумці. Натисни портрет, щоб приміряти.')}
 };
 const hint=$('hn');hint.setAttribute('role','button');hint.setAttribute('aria-live','polite');hint.tabIndex=-1;
 const focusHint=()=>{hint.tabIndex=hint.classList.contains('on')?0:-1};const watch=new MutationObserver(focusHint);watch.observe(hint,{attributes:true,attributeFilter:['class']});signal.addEventListener('abort',()=>watch.disconnect(),{once:true});hint.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.stopPropagation();e.preventDefault();hint.click()}};
 const inline=k=>!saved.hn.skipGuide&&WLD===0&&track()==='c1'&&!S.q.c1?.d&&['move','goal','act'].includes(k);
 const reward=(id,grant)=>{if(WLD!==0||id!=='c1'||saved.hn.skipGuide)return grant(id);
  const before=new Set(S.bag.map(it=>it.i));grant(id);const got=S.bag.find(it=>!before.has(it.i));if(got)S.seen.jgChapterGift=1+got.i;
 };
 return {decorate,inline,reward,skip:()=>!!saved.hn.skipGuide};
};
