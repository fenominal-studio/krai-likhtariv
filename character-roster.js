/* Named character slots layered on the existing class-indexed save. The current
   slot of each class continues to occupy per[class]; same-class alternatives
   are archived atomically in roster.slots. No old hero is deleted. */
(function(G){
 'use strict';
 const ORDER=['warrior','paladin','hunter','mage','dark','spear'];
 const names={warrior:'Воїн',paladin:'Паладин',hunter:'Мисливець',mage:'Маг',dark:'Темний паладин',spear:'Громовий списник'};
 const lands=['Край Ліхтарів','Полуденні Землі','Підгір’я','Біловерх’я','Тисяча Островів'];
 const MAX=18, obj=x=>!!x&&typeof x==='object'&&!Array.isArray(x), clone=x=>JSON.parse(JSON.stringify(x));
 const cleanName=x=>typeof x==='string'?x.normalize('NFC').trim().replace(/\s+/g,' '):'';
 const validName=x=>typeof x==='string'&&cleanName(x)===x&&[...x].length>=2&&[...x].length<=24&&/^[\p{L}\p{M}\p{N}][\p{L}\p{M}\p{N} ’'\-]*$/u.test(x);
 const slotID=x=>typeof x==='string'&&/^[a-zA-Z0-9_-]{1,80}$/.test(x)&&!['__proto__','constructor','prototype'].includes(x);
 const own=(x,k)=>Object.prototype.hasOwnProperty.call(x,k);
 function structure(o,verifyHero){
  if(!own(o,'roster'))return true;
  const r=o.roster;if(!obj(r)||r.v!==1||!obj(r.current)||!Array.isArray(r.slots)||r.slots.length>MAX)return false;
  const ids=new Set();for(const s of r.slots){
   if(!obj(s)||!slotID(s.id)||ids.has(s.id)||!ORDER.includes(s.k)||!validName(s.name)||s.hn!==undefined&&!obj(s.hn))return false;ids.add(s.id);
   const current=r.current[s.k]===s.id;
   if(current){if(!obj(o.per[s.k])||own(s,'hero'))return false}
   else{if(!obj(s.hero)||!Number.isInteger(s.hero.lv)||s.hero.lv<1||s.hero.lv>1000||s.hero.w!==undefined&&(!Number.isInteger(s.hero.w)||s.hero.w<0||s.hero.w>4))return false;if(verifyHero)verifyHero(s.hero,s.k)}
  }
  for(const [k,v] of Object.entries(r.current))if(!ORDER.includes(k)||!slotID(v)||!r.slots.some(s=>s.id===v&&s.k===k)||!obj(o.per[k]))return false;
  for(const k of ORDER)if(obj(o.per[k])&&!r.current[k])return false;
  if(r.slots.length&&(!slotID(r.selected)||!r.slots.some(s=>s.id===r.selected&&r.current[s.k]===s.id)))return false;
  return true
 }
 function snapshot(saved){
  const o=clone(saved);if(o.roster)return o;
  const r=o.roster={v:1,current:{},selected:null,slots:[]};
  for(const k of ORDER)if(obj(o.per?.[k])){const id='legacy-'+k;r.current[k]=id;r.slots.push({id,k,name:names[k],hn:clone(o.hn||{})})}
  r.selected=r.current[o.last]||r.slots[0]?.id||null;return o
 }
 function getHero(o,s){return o.roster.current[s.k]===s.id?o.per[s.k]:s.hero}
 function activeName(saved,k){const r=saved.roster;return r?.slots.find(s=>s.id===r.current[k])?.name||names[k]||'Герой'}
 function unique(r){let id;do{id=G.crypto?.randomUUID?.()||'hero-'+Date.now().toString(36)+'-'+Math.random().toString(36).slice(2)}while(r.slots.some(s=>s.id===id));return id}
 function blockedName(r,n,except){return r.slots.some(s=>s.id!==except&&s.name.toLocaleLowerCase('uk')===n.toLocaleLowerCase('uk'))}
 function activate(o,id){
  const r=o.roster,s=r.slots.find(x=>x.id===id);if(!s)throw Error('hero');
  const previous=r.slots.find(x=>x.id===r.selected);if(previous)previous.hn=clone(o.hn||{});
  const oldId=r.current[s.k];if(oldId!==id){
   if(oldId){const old=r.slots.find(x=>x.id===oldId);if(!old||!obj(o.per[s.k]))throw Error('hero');old.hero=o.per[s.k]}
   if(!obj(s.hero))throw Error('hero');
   o.per[s.k]=s.hero;delete s.hero;r.current[s.k]=id;
  }
  o.hn=clone(s.hn||{});r.selected=id;o.last=s.k;
  if(!structure(o))throw Error('hero');return s;
 }
 function create(o,k,n){
  const r=o.roster;if(r.slots.length>=MAX)throw Error('limit');n=cleanName(n);
  if(!ORDER.includes(k)||!validName(n)||blockedName(r,n))throw Error('name');
  const s={id:unique(r),k,name:n,hero:{lv:1,w:0},hn:{}};r.slots.push(s);return activate(o,s.id)
 }
 const el=(tag,c,t)=>{const e=G.document.createElement(tag);if(c)e.className=c;if(t!==undefined)e.textContent=t;return e};
 function paint({box,saved,CLS,FACE,ORDER,onChoose,onCreate,onRename}){
  let view=snapshot(saved),r=view.roster;
  const error=el('p','kl-char-error','');error.setAttribute('role','alert');
  const button=(c,t,fn)=>{const b=el('button',c,t);b.type='button';b.onclick=fn;return b};
  const setError=t=>{error.textContent=t||''};
  const title=(t,sub)=>{const d=el('div','kl-char-heading');d.append(el('h2','',t),el('p','',sub));return d};
  const face=k=>{const f=FACE[k],c=el('canvas','kl-char-portrait');c.width=128;c.height=160;if(f){const g=c.getContext('2d');const sw=Math.min(f.width,f.height*.8),sh=Math.min(f.height,f.width/.8);g.drawImage(f,(f.width-sw)/2,(f.height-sh)/2,sw,sh,0,0,128,160)}return c};
  const back=()=>showRoster();
  function showRoster(){
   box.className='kl-char-picker';box.replaceChildren();view=snapshot(saved);r=view.roster;
   const head=title('Мої персонажі','Обери героя або почни історію з нуля.');head.classList.add('kl-roster-heading');const add=button('kl-char-primary','+ Створити персонажа',()=>showCreate());head.append(add);box.append(head);
   const grid=el('div','kl-roster-grid');
   for(const s of [...r.slots].sort((a,b)=>Number(b.id===r.selected)-Number(a.id===r.selected))){
    const h=getHero(view,s),card=el('article','kl-roster-card');if(s.id===r.selected)card.classList.add('kl-last');
    const b=button('kl-roster-play','',()=>onChoose(s.id,setError));b.dataset.character=s.id;b.append(face(s.k));
    const info=el('div','kl-roster-info');info.append(el('b','',s.name),el('span','',CLS[s.k].n+' · рівень '+(h?.lv||1)),el('small','',lands[h?.w||0]||lands[0]),el('em','',s.id===r.selected?'Продовжити останнього ›':'Грати ›'));b.append(info);card.append(b);
    const edit=button('kl-rename','Змінити ім’я',()=>showRename(s.id));edit.setAttribute('aria-label','Змінити ім’я '+s.name);card.append(edit);grid.append(card)
   }
   box.append(grid,error);
   if(r.slots.length>=MAX){box.querySelector('.kl-char-primary').disabled=true;setError('Усі '+MAX+' місць зайняті. Існуючі герої збережені.')}
  }
  function nameForm(v){
   const l=el('label','kl-char-name','Ім’я героя'),i=el('input');i.type='text';i.name='heroName';i.id='kl-hero-input';i.maxLength=32;i.autocomplete='off';i.placeholder='Наприклад, Рован';i.value=v||'';l.append(i);return [l,i]
  }
  function showRename(id){
   const s=r.slots.find(x=>x.id===id);if(!s)return back();box.replaceChildren(title('Ім’я персонажа','Прогрес і клас залишаються незмінними.'));
   const f=el('form','kl-char-form'),[label,input]=nameForm(s.name),bar=el('div','kl-char-actions'),submit=el('button','kl-char-primary','Зберегти ім’я');submit.type='submit';bar.append(button('kl-char-secondary','Назад',back),submit);f.append(label,bar,error);box.append(f);
   f.onsubmit=e=>{e.preventDefault();const n=cleanName(input.value);if(!validName(n)){setError('Ім’я: 2–24 літери, цифри, пробіл, апостроф або дефіс.');return}if(blockedName(r,n,id)){setError('Таке ім’я вже має інший герой.');return}onRename(id,n,setError)}
  }
  function showCreate(){
   box.className='kl-char-picker kl-creation';box.replaceChildren(title('Створення персонажа','Обери клас та ім’я. Старі герої не зміняться.'));
   const f=el('form','kl-char-form'),grid=el('div','kl-class-grid'),[label,input]=nameForm('');
   let k=null;const go=el('button','kl-char-primary','Почати історію');go.type='submit';go.disabled=true;
   for(const c of ORDER){const b=button('kl-class-card','',()=>{k=c;grid.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));go.disabled=false;setError('')});b.dataset.class=c;b.setAttribute('aria-pressed','false');b.style.setProperty('--a',CLS[c].c);b.append(face(c),el('b','',CLS[c].n),el('span','',CLS[c].s));grid.append(b)}
   const row=el('div','kl-char-actions');if(r.slots.length)row.append(button('kl-char-secondary','Мої персонажі',back));row.append(go);
   f.append(grid,label,row,error);box.append(f);
   f.onsubmit=e=>{e.preventDefault();if(!k){setError('Спочатку обери клас.');return}const n=cleanName(input.value);if(!validName(n)){setError('Введи ім’я від 2 до 24 символів: літери, цифри, пробіл, апостроф або дефіс.');return}if(blockedName(r,n)){setError('Таке ім’я вже має інший герой.');return}onCreate(k,n,setError)}
  }
  if(r.slots.length)showRoster();else showCreate()
 }
 G.KLCharacters=Object.freeze({structure,snapshot,activate,create,activeName,paint,validName,cleanName,blockedName,MAX});
})(globalThis);
