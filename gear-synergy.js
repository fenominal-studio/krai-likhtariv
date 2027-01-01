/* Curated gear links. Existing legendary effects are the only prerequisites.
 * No set currency, passive stacking, or recursive damage dispatch. */
window.makeGearSynergy=function({equipped,legendary,name,clock,baseDamage,notify,heal}){
 const rules=[
  {id:'venom',parts:['sting','spore'],label:'Отруєне насіння',note:'Удар по вже отруєному ворогу завдає +12% шкоди (не більше 45% базової шкоди героя). Раз на 3 с.',cd:3},
  {id:'shadow',parts:['shade','wings'],label:'Тінь під крилами',note:'Перше влучання героя або його супутника впродовж 2 с після ривка відновлює 5% максимального здоров’я. Раз на 8 с.',cd:8},
  {id:'ice',parts:['frost','glac'],label:'Пам’ять криги',note:'Кожний шостий удар заморожує довше: на 0,6 с, а боса — на 0,15 с. Раз на 4 с. Бонус Ока по заморожених зберігається.',cd:4}
 ];
 let ready=Object.create(null);
 const keys=()=>new Set(Object.values(equipped()||{}).filter(Boolean).map(it=>it.p));
 const enabled=r=>r.parts.every(id=>keys().has(id));
 const use=id=>{const r=rules.find(r=>r.id===id),now=clock();if((ready[id]??0)>now||!enabled(r))return false;ready[id]=now+r.cd;notify(r.label);return true};
 const eligible=e=>e&&!e.D?.neu&&!e.D?.pal;
 const pre=(e,d)=>d>0&&eligible(e)&&e.dot?.n>0&&use('venom')?d+Math.min(d*.12,Math.max(0,baseDamage()*.45)):d;
 const strike=(e,d,dashUntil)=>{if(d>0&&eligible(e)&&clock()<dashUntil&&use('shadow'))heal(.05)};
 const bonusFreeze=e=>eligible(e)&&use('ice')?(e.boss?.15:.6):0;
 const partName=id=>{const n=legendary[id].n;return typeof n==='string'?n:n[name()]||n.warrior||Object.values(n)[0]};
 const tooltip=it=>it?.p?rules.filter(r=>r.parts.includes(it.p)).map(r=>{
  const companion=r.parts.find(id=>id!==it.p),have=keys().has(companion),active=enabled(r);
  return '<p class="gear-link"><b>'+r.label+'</b> · <small>'+(active?'✓ Активна':have?'Надягни цю річ':'Потрібна друга річ')+'</small><br>Синергія з «'+partName(companion)+'»<br>'+r.note+'</p>';
 }).join(''):'';
 return {pre,strike,bonusFreeze,tooltip,reset:()=>{ready=Object.create(null)},active:()=>rules.filter(enabled).map(r=>r.id),cooldowns:()=>({...ready})};
};
