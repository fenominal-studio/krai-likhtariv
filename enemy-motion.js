// Presentation only. All hits, charge movement, damage, state/clock transitions and removals
// remain in the native enemy() function. No new geometry, no new textures.
const HYBRID=new Set(['meshRadiantBoar','meshCrystalPanther']);
const AUTHORED=new Set(['meshGourdwarden','meshyMara','meshyMirage','meshyAxeRaider','frostGolemV1','MoltenScorpionMeshy','RedWidowMeshy','SnowLeopardMeshy','CrystalclawMeshy']);
const RANDOM2=new Set(['SnowLeopardMeshy','CrystalclawMeshy']);
const clamp=(x,l=0,h=1)=>Math.min(h,Math.max(l,x)),mix=(x,y,t)=>x+(y-x)*t;
const smooth=x=>(x=clamp(x),x*x*(3-2*x));
const CAST_FINISH=new Set(['pool','rain','web','nova','spiral','shield','net','lob','cone']);
const upper=/^(Neck|Head|Chest|Spine|Tail|Ear|neck|head|chest|spine|arm|fore|hand|Mask|Mantle|Veil|Wake)/i;
function key(r){const k=r?.mesh?.userData?.meshy;return HYBRID.has(k)?k:r?.name}
function snap(r,a){if(!a.pose)a.pose=r.bones.map(b=>[b.position.clone(),b.quaternion.clone()]);else r.bones.forEach((b,i)=>{a.pose[i][0].copy(b.position);a.pose[i][1].copy(b.quaternion)})}
function blendFrom(r,a,w){for(let i=0;i<r.bones.length;i++){const b=r.bones[i],p=a.pose[i];b.position.lerp(p[0],w);b.quaternion.slerp(p[1],w)}}
export function enemyMotionPose(e,dt,mv,wu,lu,legacy,rand){
 const r=e.m.rig,k=key(r),hybrid=HYBRID.has(k);
 if(!hybrid&&!AUTHORED.has(k))return false;
 if(!r?.clip?.Idle||!r.clip.Attack||!r.clip.Hit||!r.clip.Walk||!r.clip.Run)return false;
 if(e.fz>0){if(e.bb){e.bb.ox=e.x;e.bb.oz=e.z}return true}
 const g=e.m.g;
 let a=e.enemyMotion;
 if(!a){
  // Preserve the old random cadence exactly, including the initial procedural IK bind.
  if(hybrid&&!e.bb)legacy(e,dt,0,0,0,e.D);
  const initial=RANDOM2.has(k)?rand(1):((Math.abs(e.hx*7.133+e.hz*3.97)%1));if(RANDOM2.has(k))rand(100);
  a=e.enemyMotion={clip:'Idle',mode:'clip',phase:initial*r.clip.Idle.d,phaseIdle:initial*r.clip.Idle.d,hitLeft:0,hitStamp:null,hitValue:0,stun:false,windU:0,wind:false,run:null,chargeHit:false,lu:0,recover:0,chargePulse:0,stage:'idle',at:0,ox:e.x,oz:e.z,mask:r.nm.map(n=>upper.test(n)),axis:r.bones[0].position.clone().set(0,1,0),blendLeft:0};
  r.sync();
 }
 const A=r.clip.Attack.d,I=typeof r.G.h.impact==='number'?r.G.h.impact:A*(k==='meshGourdwarden'?.47:hybrid?.48:.49),H=r.clip.Hit.d;
 const run=e.st==='run'?e.run:null,charge=run?.k==='charge',rush=!!(charge&&run.ph&&mv>.08),previousRun=a.run;
 const hitStamp=e.hitT,hitValue=Math.max(0,e.hit||0);
 const hitEvent=hitValue>0&&(hitStamp!==undefined?hitStamp!==a.hitStamp:hitValue>a.hitValue+.004);
 if(hitEvent){a.hitLeft=H;a.hitStamp=hitStamp}
 a.hitValue=hitValue;
 const stunned=e.stun>0;
 if(stunned&&!a.stun)a.hitLeft=Math.max(a.hitLeft,H*.72);
 a.stun=stunned;
 const newChargeHit=!!((charge&&run.hit&&(previousRun!==run||!a.chargeHit))||(!run&&previousRun?.k==='charge'&&previousRun.hit&&!a.chargeHit));
 a.chargeHit=charge?!!run.hit:false;a.run=run;
 if(e.hid){a.ox=e.x;a.oz=e.z;a.lu=lu;a.wind=false;a.recover=0;return true}
 const lunge=lu>.015&&lu>a.lu+.015;a.lu=lu;
 let wind=!stunned&&(e.st==='wind'||(run&&!rush&&wu>.001)),w=clamp(wu);
 // A stunned or interrupted wind is not a hit. A finished spell can be a real
 // impact even when the native spell does not set a lunge flag.
 if(e.st==='wind'&&e.wm>0)w=clamp(1-e.w/e.wm);
 const castDone=!run&&previousRun&&CAST_FINISH.has(previousRun.k)&&a.windU>.70&&e.st==='chase'&&e.t>.45&&!stunned&&!e.fin;
 const contact=!stunned&&((lunge&&!rush)||castDone);
 let name='',t=0,blend=1-Math.exp(-dt*18),mode='clip',hitOverlay=0,stage='';
 if(newChargeHit)a.chargePulse=.20;
 if(stunned){
  a.wind=false;a.windU=0;a.recover=0;
  name='Hit';t=clamp(H-a.hitLeft,0,H*.62);stage='stagger';blend=Math.max(blend,.68);
 }else if(contact){
  a.wind=false;a.windU=0;a.recover=A-I;name='Attack';t=I;stage='impact';blend=1;
 }else if(wind){
  a.recover=0;a.wind=true;a.windU=w;name='Attack';
  // Match the actual attack wind. Keep a slight anticipatory hold, never show
  // the strike pose before the native impact.
  t=I*mix(w,smooth(w),.48)*.92;stage='wind';blend=Math.max(blend,.66);
  if(hitEvent)hitOverlay=.18;
 }else if(hybrid&&(rush||mv>.06)){
  a.wind=false;a.windU=0;a.recover=0;mode='ik';name=rush?'Run':mv>.82?'Run':'Walk';stage=rush?'charge':'move';
 }else if(rush){a.wind=false;a.windU=0;a.recover=0;name='Run';stage='charge';if(a.clip!==name)a.phase=0;a.phase=(a.phase+dt*1.65)%r.clip.Run.d;t=a.phase;
 }else if(a.recover>0&&e.st!=='home'&&e.st!=='idle'){
  a.wind=false;a.windU=0;a.recover=Math.max(0,a.recover-dt);name='Attack';t=A-a.recover;stage='recover';blend=Math.max(blend,.65);
  if(hitEvent)hitOverlay=.18;
 }else if(newChargeHit&&!rush){
  a.wind=false;a.windU=0;a.recover=A-I;name='Attack';t=I;stage='impact';blend=1;
 }else if(a.hitLeft>0&&!run){
  a.wind=false;a.windU=0;name='Hit';t=H-a.hitLeft;stage='hit';blend=Math.max(blend,.65);
 }else{
  a.wind=false;a.windU=0;a.recover=0;
  name=mv>=.78?'Run':mv>=.42&&r.clip.Trot?'Trot':mv>.06?'Walk':'Idle';stage=name==='Idle'?'idle':'move';
  // Keep independent breathing phase; transitions never restart all enemies
  // at an identical rest pose.
  const speed=name==='Idle'?1:clamp(mv>.75?e.v/3.1:mv*2.2,.65,1.8);
  if(name==='Idle'){a.phaseIdle=(a.phaseIdle+dt*(e.st==='chase'?1.16:1))%r.clip.Idle.d;t=a.phaseIdle}
  else{if(a.clip!==name)a.phase=0;a.phase=(a.phase+dt*speed)%r.clip[name].d;t=a.phase}
 }
 // Real movement remains the prior distance-driven IK for the new quadrupeds.
 // On return blend the last clip's pose into the live gait; no feet locked in
 // place during charge, and no one-frame jump from rest to moving.
 if(mode==='ik'){
  if(a.mode!=='ik'){snap(r,a);a.blendLeft=.14;if(e.bb){e.bb.ox=a.ox;e.bb.oz=a.oz;e.bb.mv=0;e.bb.mt=0;e.bb.vf=0}}
  legacy(e,dt,mv,0,0,e.D);
  if(a.blendLeft>0){a.blendLeft=Math.max(0,a.blendLeft-dt);blendFrom(r,a,smooth(a.blendLeft/.14))}
  if(a.chargePulse>0){r.sync();r.lay('Attack',I,.36*Math.sin(Math.PI*clamp(a.chargePulse/.20)),a.mask);r.show(1)}
 }else{
  if(a.mode==='ik')r.sync();
  g.rotation.x=g.rotation.z=0;g.scale.setScalar(e.s);
  r.lay(name,clamp(t,0,r.clip[name].d),1);
  // A landed hit while winding remains readable without erasing the wind.
  if(hitOverlay)r.lay('Hit',Math.min(H*.48,H-a.hitLeft+dt),hitOverlay,a.mask);
  if(name==='Idle'&&hybrid){
   const yaw=.085*Math.sin(a.phaseIdle/r.clip.Idle.d*Math.PI*2);
   if(r.id.Neck!==undefined)r.rot('Neck',a.axis,yaw);
   if(r.id.Head!==undefined)r.rot('Head',a.axis,yaw*.66);
  }
  r.show(blend);
  if(e.bb){e.bb.ox=e.x;e.bb.oz=e.z}
 }
 // Hit reaction time is only consumed once visually shown (except the small
 // masked reactions when hit during wind). Never keep a delayed stale hit for seconds.
 if(name==='Hit'||hitOverlay||mode==='ik')a.hitLeft=Math.max(0,a.hitLeft-dt*(hitOverlay?2:1));
 else if(a.hitLeft>0)a.hitLeft=Math.max(0,a.hitLeft-dt*.75);
 a.chargePulse=Math.max(0,a.chargePulse-dt);a.clip=name;a.mode=mode;a.at=t;a.stage=stage;a.ox=e.x;a.oz=e.z;
 return true
}
