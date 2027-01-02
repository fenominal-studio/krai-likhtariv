/* Player decisions at selected story encounters. No rewards generated here:
   the original interaction and quest code remains responsible for progression. */
(()=>{'use strict';
function panel(title,description,clue,close,postpone){
  const app=document.getElementById('app');let el=document.getElementById('worldDecision');
  if(!el){el=document.createElement('div');el.id='worldDecision';el.className='dlg';el.setAttribute('role','dialog');el.setAttribute('aria-modal','true');app.append(el)}
  el.replaceChildren();
  const body=document.createElement('section');body.className='wd-panel';el.append(body);
  function add(tag,text,cls){const v=document.createElement(tag);v.textContent=text;if(cls)v.className=cls;body.append(v);return v}
  add('small','РІШЕННЯ ГРАВЦЯ','wd-eyebrow');
  const heading=add('h2',title);heading.id='wdTitle';el.setAttribute('aria-labelledby',heading.id);
  add('p',description);
  if(clue)add('p',clue,'wd-clue');
  const choices=add('div','','wd-choices');
  const status=add('p','','wd-status');status.setAttribute('aria-live','polite');
  const actions=add('div','','wd-actions');
  function button(parent,label,fn,cls=''){const b=document.createElement('button');b.type='button';b.className=cls;b.textContent=label;b.onclick=fn;parent.append(b);return b}
  button(actions,'Пізніше',()=>{postpone();close(false)});
  return {el,choices,status,actions,button,close};
}
function sequence(o){
  const p=panel(o.title,o.description,o.clue,o.close,o.postpone);
  let selected=[];
  const label=()=>'Послідовність: '+(selected.map(v=>o.choices.find(c=>c.value===v).label).join(' · ')||'—');
  function render(message){p.status.textContent=message||label();for(const b of p.choices.children){b.disabled=selected.includes(Number(b.dataset.value));b.setAttribute('aria-pressed',String(b.disabled))}ok.disabled=selected.length!==o.target.length}
  for(const c of o.choices){const b=p.button(p.choices,c.label,()=>{if(selected.length<o.target.length&&!selected.includes(c.value)){selected.push(c.value);render()}},'wd-stone');b.dataset.value=c.value;b.setAttribute('aria-label',c.a11y||c.label)}
  p.button(p.actions,'Скинути',()=>{selected=[];render()});
  const ok=p.button(p.actions,'Підтвердити',()=>{if(selected.every((v,i)=>v===o.target[i])){o.accept();p.close(false)}else{selected=[];render('Не той порядок. Зістав зарубки з підказкою й спробуй ще раз.')}},'wd-primary');
  render();p.close(true);p.el.querySelector('.wd-stone').focus({preventScroll:true});
}
// Reproduce an audible/visual melody. Repeated notes are legal; replay is unlimited.
function melody(o){
  let timers=[],selected=[],playing=false;
  const cancel=()=>{for(const t of timers)clearTimeout(t);timers=[];playing=false};
  const p=panel(o.title,o.description,o.clue,v=>{if(!v)cancel();o.close(v)},o.postpone);
  const buttons=[];
  function render(message){p.status.textContent=message||'Твоя мелодія: '+(selected.map(v=>v+1).join(' · ')||'—');ok.disabled=playing||selected.length!==o.target.length;for(const b of buttons)b.disabled=playing||selected.length>=o.target.length;replay.disabled=playing}
  for(const c of o.choices){const b=p.button(p.choices,c.label,()=>{selected.push(c.value);o.ring(c.value);render()},'wd-bell');buttons.push(b)}
  const replay=p.button(p.actions,'Послухати',()=>{cancel();selected=[];playing=true;render('Слухай і дивись на підсвічені дзвони…');o.target.forEach((v,i)=>{timers.push(setTimeout(()=>{o.ring(v);buttons[v].classList.add('wd-note');p.status.textContent='Дзвін '+(v+1)+' · '+(i+1)+'/'+o.target.length},i*550),setTimeout(()=>buttons[v].classList.remove('wd-note'),i*550+430))});timers.push(setTimeout(()=>{playing=false;render('Тепер повтори '+o.target.length+' звуки.')},o.target.length*550))});
  p.button(p.actions,'Скинути',()=>{if(!playing){selected=[];render()}});
  const ok=p.button(p.actions,'Підтвердити',()=>{if(selected.every((v,i)=>v===o.target[i])){o.accept();p.close(false)}else{selected=[];render('Інша мелодія. Послухай ще раз і повтори.') }},'wd-primary');
  render();p.close(true);replay.focus({preventScroll:true});replay.click();
}
// Align each salvaged gear with the mill shaft, using a slow visible timing gauge
// or the step-by-step control (no time pressure). Incorrect alignment costs nothing.
function align(o){
  let timer=0,stage=0,attempt=0,pos=0,slow=matchMedia('(prefers-reduced-motion: reduce)').matches,t0=performance.now();
  const p=panel(o.title,o.description,o.clue,v=>{if(!v)clearInterval(timer);o.close(v)},o.postpone);
  const gauge=document.createElement('div');gauge.className='wd-gauge';gauge.setAttribute('role','meter');gauge.setAttribute('aria-label','Кут шестерні');gauge.setAttribute('aria-valuemin','0');gauge.setAttribute('aria-valuemax','100');p.choices.append(gauge);
  const slot=document.createElement('span'),pin=document.createElement('i');slot.className='wd-slot';pin.className='wd-pin';gauge.append(slot,pin);
  const left=p.button(p.choices,'Повернути вліво',()=>{pos=Math.max(0,pos-.05);draw()});
  const right=p.button(p.choices,'Повернути вправо',()=>{pos=Math.min(1,pos+.05);draw()});
  const toggle=p.button(p.actions,slow?'Повернути до ритму':'Без поспіху',()=>{slow=!slow;toggle.textContent=slow?'Повернути до ритму':'Без поспіху';pos=0;type();t0=performance.now()});
  const targets=[.35,.68,.48];
  function width(){return Math.min(.20,.085+attempt*.025)}
  function draw(){const target=targets[stage];if(target===undefined)return;pin.style.left=(pos*100)+'%';slot.style.left=((target-width())*100)+'%';slot.style.width=(width()*200)+'%';gauge.setAttribute('aria-valuenow',Math.round(pos*100));pin.classList.toggle('wd-good',Math.abs(pos-target)<=width())}
  function type(){left.hidden=right.hidden=!slow;draw()}
  function reset(){t0=performance.now();pos=0;draw();p.status.textContent='Вставлено шестерень: '+stage+'/3'}
  const hit=p.button(p.actions,'Вставити шестерню',()=>{if(Math.abs(pos-targets[stage])<=width()){stage++;attempt=0;if(stage===targets.length){o.accept();p.close(false);return}reset()}else{attempt++;draw();p.status.textContent='Ще трохи: сумісти мітку із гніздом. Вставлено '+stage+'/3.'}},'wd-primary');
  timer=setInterval(()=>{if(!slow){const t=(performance.now()-t0)/1800;pos=1-Math.abs(t%2-1);draw()}},33);
  type();reset();p.close(true);hit.focus({preventScroll:true});
}
function decision(o){
  const p=panel(o.title,o.description,o.clue,o.close,o.postpone);
  let value=null;
  const ok=p.button(p.actions,'Дати наказ',()=>{if(value!==null){o.accept(value);p.close(false)}},'wd-primary');ok.disabled=true;
  for(const c of o.choices){const b=p.button(p.choices,c.title+'\n'+c.detail,()=>{value=c.value;for(const q of p.choices.children)q.setAttribute('aria-pressed',String(q===b));p.status.textContent='Обрано: '+c.title;ok.disabled=false},'wd-order');b.setAttribute('aria-pressed','false');b.style.whiteSpace='pre-line'}
  p.status.textContent='Спочатку оберіть план дій.';p.close(true);p.el.querySelector('.wd-order').focus({preventScroll:true});
}
window.KLWorldEvents={sequence,melody,align,decision};
})();
