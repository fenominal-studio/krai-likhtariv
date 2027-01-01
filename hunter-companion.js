// Shared by all lands. Models are lazy: no new requests or rigs for other classes.
window.createHunterBond = function({p,P,S,en,model,okAt,ground,usable,canAct=()=>true,onHeal=()=>{},fx,notice,save}) {
 const wolf=p.m; let bear,ui,tick=0,roar=0,last='';
 const maxHP=()=>Math.max(1,Math.round(P.mh*(p.kind==='bear'?1.7:.9)));
 const live=()=>p.ready&&p.hp>0&&!P.dead;
 function sync(){if(p.ready)S.petBond={kind:p.kind,h:p.hp/p.maxHP,heal:0,down:p.down}}
 function place(){for(const r of [1.45,1,.55,0])for(let i=0;i<8;i++){const a=P.a+2+i*Math.PI/4,x=P.x+Math.sin(a)*r,z=P.z+Math.cos(a)*r;if(okAt(x,z,.32)){p.x=x;p.z=z;return}}p.x=P.x;p.z=P.z}
 function equip(k,h){p.m.g.visible=false;p.kind=k==='bear'?'bear':'wolf';p.m=p.kind==='bear'?(bear||=model('bondBear')):wolf;
  p.gs=p.kind==='bear'?1.17:1.12;p.s=p.gs;p.m.g.scale.setScalar(p.gs);p.maxHP=maxHP();p.hp=h>0?Math.max(1,Math.round(p.maxHP*h)):0;p.m.g.visible=p.hp>0;
  Object.assign(p,{bb:null,leap:0,tg:null,bite:0,hit:0,hop:0,fz:0,cd:.3,v:0,gk:1});place();p.m.g.position.set(p.x,ground(p.x,p.z),p.z);roar=0}
 function update(){if(!ui)return;ui.hidden=!p.ready;if(!p.ready)return;
  const n=p.kind==='bear'?'Ведмідь':'Жевжик', sec=Math.ceil(p.down),hp=Math.ceil(p.hp),dead=hp<=0,ready=canAct();
  const tag=[n,hp,p.maxHP,sec,ready,Math.floor(P.mp)>=18].join(':');if(last===tag)return;last=tag;
  ui.querySelector('b').textContent=n+' '+hp+'/'+p.maxHP;ui.querySelector('meter').max=p.maxHP;ui.querySelector('meter').value=hp;
  const sw=ui.querySelector('.bond-swap'),he=ui.querySelector('.bond-heal');
  sw.textContent=dead?(sec?'Повернеться: '+sec+' с':'Покликати'):(p.kind==='bear'?'⇄ Жевжик':'⇄ Ведмідь');
  sw.title=dead?'Покликати супутника з половиною здоров’я':'Зміна поза боєм. Ведмідь тримає ворогів, Жевжик завдає більше шкоди.';sw.disabled=dead&&sec>0;
  he.textContent='Лікувати';he.disabled=dead||!ready||hp>=p.maxHP||P.mp<18;he.title='35% здоров’я · 18 зосередження · без окремого відновлення'}
 function mount(){ui=document.querySelector('#hunter-bond');if(!ui)return;ui.querySelector('.bond-heal').onclick=heal;ui.querySelector('.bond-swap').onclick=swap;
  ui.onpointerdown=e=>e.stopPropagation();ui.onpointerup=e=>e.stopPropagation();ui.onclick=e=>e.stopPropagation();last=''}
 function load(active){mount();p.ready=!!active;
  if(active){const v=S.petBond||{};equip(v.kind,Number.isFinite(v.h)?Math.max(0,Math.min(1,v.h)):1);p.healCD=0;p.down=p.hp?0:Math.min(18,Math.max(0,+v.down||0));sync()}
  else{wolf.g.visible=false;if(bear)bear.g.visible=false}update()}
 const needHeal=(ratio=.66)=>live()&&p.hp<p.maxHP*ratio;
 const needRecall=()=>p.ready&&!P.dead&&p.hp<=0&&p.down<=0;
 function heal(){if(!usable()||!canAct()||!live()||P.mp<18||p.hp>=p.maxHP)return false;
  const n=Math.min(p.maxHP-p.hp,Math.ceil(p.maxHP*.35));p.hp+=n;P.mp-=18;p.healCD=0;onHeal();fx(n);sync();update();save();return true}
 function swap(){if(!usable()||!p.ready||P.dead)return false;if(!p.hp){if(p.down>0)return false;equip(p.kind,.5);notice('Супутник повернувся');}
  else{if(en.some(e=>!e.dead&&!e.gone&&!e.D.neu&&e.st!=='idle'&&e.st!=='home'&&Math.hypot(P.x-e.x,P.z-e.z)<13)){notice('Змінити супутника можна поза боєм');return false}
   equip(p.kind==='bear'?'wolf':'bear',p.hp/p.maxHP);notice(p.kind==='bear'?'Ведмідь прикриває тебе':'Жевжик знову поруч')}
  sync();update();save();return true}
 function hit(d){if(!live()||!(d>0))return;const n=Math.max(1,Math.round(d*(p.kind==='bear'?.78:1)));p.hp=Math.max(0,p.hp-n);p.hit=.2;
  if(!p.hp){p.down=18;p.m.g.visible=false;p.fz=p.leap=0;p.tg=null;en.forEach(e=>e.taunt=0);notice('Супутник вибув. Знову покликати можна за 18 с.')}sync();update()}
 function step(dt){if(!p.ready)return false;const m=maxHP();if(m!==p.maxHP){p.hp=p.hp?Math.max(1,Math.round(m*p.hp/p.maxHP)):0;p.maxHP=m}
  p.down=Math.max(0,p.down-dt);p.healCD=0;p.hit=Math.max(0,p.hit-dt);tick-=dt;roar-=dt;
  if(live()&&p.kind==='bear'&&roar<=0){roar=.36;for(const e of en)if(!e.dead&&!e.gone&&!e.hid&&!e.D.neu&&!e.D.pal&&!['idle','home'].includes(e.st)&&Math.hypot(p.x-e.x,p.z-e.z)<4.7)e.taunt=Math.max(e.taunt,1.25)}
  if(tick<=0){tick=.12;sync();update()}return p.hp>0}
 return {load,live,step,heal,needHeal,needRecall,swap,hit,sync,place}
};
