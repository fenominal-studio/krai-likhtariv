/* Local save journal. The canonical key and KL0/KL1 payload stay compatible.
 * A failed primary write never deletes progress. Checkpoints and tab drafts are local only. */
(function (G) {
  'use strict';
  const KEY='lihtarnytsia-rpg-4', LEGACY='lihtarnytsia-rpg-3',
    CK=KEY+':checkpoint-v1', DR=KEY+':tab-draft-v1', UN=KEY+':before-import';
  const isObj=v=>v!==null&&typeof v==='object'&&!Array.isArray(v);
  const json=raw=>{try{return typeof raw==='string'?JSON.parse(raw):null}catch{return null}};
  // Deliberately permissive for old, sparse heroes and future fields. Never merge
  // two different character states: rewards and their claim markers travel together.
  const valid=o=>isObj(o)&&isObj(o.per)&&Object.entries(o.per).every(([k,h])=>/^[a-zA-Z0-9_-]{1,80}$/.test(k)&&!['__proto__','constructor','prototype'].includes(k)&&isObj(h)&&(!('w' in h)||Number.isInteger(h.w)&&h.w>=0&&h.w<=4))&&(!G.KLCharacters||G.KLCharacters.structure(o));
  const getState=raw=>{const o=json(raw);return valid(o)?o:null};
  const wrapper=raw=>{const o=json(raw);return o?.v===1&&getState(o.data)?o:null};
  let initialized=false,memory=null,baseline=null,known=false,dirty=false,problem='',
    backupRaw=null,tabCopy=false,retryAction=null,exportAction=null;
  const text={
    failure:'Не вдалося записати гру. Прогрес залишився у цій вкладці. Повтори запис або скопіюй код перед виходом.',
    conflict:'На пристрої вже є інше збереження. Не перезаписуємо його. Скопіюй код поточної гри перед виходом.',
    recovered:'Відновлено резервну копію. Повтори запис, щоб закріпити прогрес.',
    draft:'Відновлено незаписаний прогрес цієї вкладки. Повтори запис.',
    damaged:'Основне збереження пошкоджене. Зберігаємо оригінал; скопіюй код перед виходом.',
  };
  function paint(){
    const app=G.document?.getElementById('app');
    if(!app)return;
    let bar=app.querySelector('#kl-save-alert');
    if(!problem){if(bar)bar.hidden=true;return}
    if(!bar){
      bar=G.document.createElement('div');bar.id='kl-save-alert';bar.setAttribute('role','status');bar.setAttribute('aria-live','polite');
      const msg=G.document.createElement('span'),retry=G.document.createElement('button'),code=G.document.createElement('button');
      msg.className='kl-save-message';retry.type=code.type='button';retry.id='kl-save-retry';code.id='kl-save-code';
      retry.textContent='Повторити';code.textContent='Код копії';retry.onclick=()=>retryNow();code.onclick=()=>exportAction?.();
      bar.append(msg,retry,code);app.append(bar);
    }
    const msg=bar.querySelector('.kl-save-message'),v=text[problem]||text.failure;
    if(msg.textContent!==v)msg.textContent=v;
    bar.hidden=false;
    bar.querySelector('#kl-save-code').disabled=!exportAction;
  }
  function load(){
    if(initialized)return memory;
    initialized=true;
    let primary=null,legacy=null,checkpoint=null,draft=null;
    try{baseline=G.localStorage.getItem(KEY);known=true;primary=getState(baseline)}catch{}
    try{checkpoint=wrapper(G.localStorage.getItem(CK));backupRaw=checkpoint?.data||null}catch{}
    try{draft=wrapper(G.sessionStorage.getItem(DR))}catch{}
    if(!primary&&known&&baseline===null&&!checkpoint){
      try{legacy=getState(G.localStorage.getItem(LEGACY))}catch{}
    }
    memory=primary||{per:{}};
    if(!primary&&checkpoint){memory=getState(checkpoint.data);dirty=true;problem='recovered'}
    else if(!primary&&legacy){
      // Same v3 migration as previous releases: preserve the original key.
      for(const [k,h] of Object.entries(legacy.per))memory.per[k]={lv:h.lv,xp:h.xp,bn:h.bn};
    }else if(!primary&&known&&baseline!==null){dirty=true;problem='damaged'}
    if(!known){dirty=true;problem='failure'}
    // The session copy belongs to the exact primary version it was based on.
    // Never silently replace a newer, different primary from another window.
    if(draft&&(draft.known===false||draft.known===true&&(draft.base===null||typeof draft.base==='string'))){
      if(known&&draft.data===baseline){clearDraft()}
      else {
        // Even when the primary changed, keep this tab's unsaved branch available
        // for export. Keep its original baseline so it can never overwrite the other branch.
        const conflict=known&&(draft.known?draft.base!==baseline:baseline!==null);
        if(draft.known){baseline=draft.base;known=true}else{baseline=null;known=false}
        memory=getState(draft.data);dirty=true;problem=conflict?'conflict':'draft';tabCopy=true;
      }
    }
    paint();return memory;
  }
  function needUnchanged(){
    const raw=G.localStorage.getItem(KEY);
    if(!known){if(raw!==null)throw Error('conflict');baseline=null;known=true}
    if(raw!==baseline)throw Error('conflict');
    // Preserve damaged bytes before any automatic repair. One backup per distinct
    // broken snapshot, never truncate or evict an old backup to make space.
    if(raw!==null&&!getState(raw)){
      let h=2166136261;for(let i=0;i<raw.length;i++){h^=raw.charCodeAt(i);h=Math.imul(h,16777619)}
      const key=KEY+':damaged-v1:'+(h>>>0).toString(16),old=G.localStorage.getItem(key);
      if(old!==null&&old!==raw)throw Error('damaged');
      if(old===null)G.localStorage.setItem(key,raw);
    }
    return raw;
  }
  function checkpoint(raw){
    if(raw===backupRaw)return;
    try{G.localStorage.setItem(CK,JSON.stringify({v:1,data:raw}));backupRaw=raw}catch{}
  }
  function clearDraft(){try{G.sessionStorage.removeItem(DR)}catch{}tabCopy=false}
  function committed(o,raw){
    baseline=raw;known=true;memory=o;G.__sv=o;dirty=false;problem='';
    clearDraft();checkpoint(raw);paint();
  }
  function failed(raw,e){
    dirty=true;problem=e?.message==='conflict'?'conflict':e?.message==='damaged'?'damaged':'failure';
    tabCopy=false;
    try{
      G.sessionStorage.setItem(DR,JSON.stringify({v:1,data:raw,base:baseline,known}));tabCopy=true;
    }catch{}
    paint();return false;
  }
  function persist(o){
    load();memory=o;G.__sv=o;
    let raw;try{
      raw=JSON.stringify(o);if(!getState(raw))throw Error('format');
      needUnchanged();
      if(raw!==baseline){
        try{G.localStorage.setItem(KEY,raw)}catch(e){
          // Do not let a redundant checkpoint itself exhaust the primary's quota.
          // Only free a byte-for-byte copy of the current primary; never an older unique backup.
          if(e?.name!=='QuotaExceededError'||baseline===null||wrapper(G.localStorage.getItem(CK))?.data!==baseline)throw e;
          const redundant=G.localStorage.getItem(CK);G.localStorage.removeItem(CK);backupRaw=null;
          try{G.localStorage.setItem(KEY,raw)}catch(error){
            try{G.localStorage.setItem(CK,redundant);backupRaw=baseline}catch{}
            throw error;
          }
        }
      }
      committed(o,raw);return true;
    }catch(e){return failed(raw,e)}
  }
  function retryNow(){
    try{if(retryAction){retryAction();return !dirty}if(memory)return persist(memory)}catch{}
    return false;
  }
  function bind(save,code){retryAction=save||null;exportAction=code||null;paint()}
  function undoRaw(){try{const raw=G.localStorage.getItem(UN);return getState(raw)?raw:null}catch{return null}}
  // User-confirmed import. The caller first snapshots/persists the current hero.
  // If either write fails, leave the active heroes and canonical primary intact.
  // Best-effort restore the earlier undo point after a failed second write.
  function replace(o,keepUndo){
    load();if(!valid(o)||dirty)return false;
    const raw=JSON.stringify(o);
    let undoBefore=null,undoChanged=false;
    try{
      const old=needUnchanged();
      if(keepUndo&&getState(old)&&Object.keys(getState(old).per).length){
        undoBefore=G.localStorage.getItem(UN);
        G.localStorage.setItem(UN,old);undoChanged=true;
      }
      G.localStorage.setItem(KEY,raw);
    }catch{
      if(undoChanged)try{undoBefore===null?G.localStorage.removeItem(UN):G.localStorage.setItem(UN,undoBefore)}catch{}
      return false;
    }
    committed(o,raw);
    if(!keepUndo)try{G.localStorage.removeItem(UN)}catch{}
    return true;
  }
  // Roster changes are transactions, unlike autosave drafts. If a write fails,
  // keep the current character, every archived character and the import undo intact.
  function commitRoster(o){
    load();if(!valid(o)||dirty)return false;
    try{const raw=JSON.stringify(o);if(!getState(raw))return false;needUnchanged();G.localStorage.setItem(KEY,raw);committed(o,raw);return true}catch{return false}
  }
  G.KLSaveGuard=Object.freeze({load,persist,bind,paint,retry:retryNow,replace,undoRaw,commitRoster,safeToReload:()=>!dirty||!Object.keys(memory?.per||{}).length,status:()=>({dirty,problem,tabCopy,hasCheckpoint:!!backupRaw})});
})(globalThis);
