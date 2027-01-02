// Presentation only. All hits, charge movement, damage, state/clock transitions and removals
// remain in the native enemy() function. No new geometry, no new textures.
const HYBRID=new Set(['meshRadiantBoar','meshCrystalPanther']);
const AUTHORED=new Set(['meshGourdwarden','meshyMara','meshyMirage','meshyAxeRaider','frostGolemV1','MoltenScorpionMeshy','RedWidowMeshy','SnowLeopardMeshy','CrystalclawMeshy']);
const RANDOM2=new Set(['SnowLeopardMeshy','CrystalclawMeshy']);
const clamp=(x,l=0,h=1)=>Math.min(h,Math.max(l,x)),mix=(x,y,t)=>x+(y-x)*t;
const smooth=x=>(x=clamp(x),x*x*(3-2*x));
const CAST_FINISH=new Set(['pool','rain','web','nova','spiral','shield','net','lob','cone']);
// Keep contact limbs in their gait when an enemy receives a non-staggering hit
// while advancing. Skeleton naming varies; ForeUpper/ForePaw are legs, not arms.
const upper=/^(Neck|Head|Skull|Chest|Spine|Tail|Ear|Jaw|Shoulder|UpperArm|Arm|Forearm|Fore[RL]$|Elbow|Hand|Wrist|Finger|Thumb|Mask|Mantle|Veil|Wake|[LR](Arm|Claw|Fang)|Abdomen)/i;
const gait=n=>n==='Walk'||n==='Trot'||n==='Run';
const nextGait=(r,old,amount)=>{
 const walkMin=old==='Idle'?.105:.060;
 if(amount<walkMin)return'Idle';
 if(old==='Run'?amount>.66:amount>.82)return'Run';
 if(r.clip.Trot&&(old==='Trot'?amount>.32:amount>.47))return'Trot';
 return'Walk'
};
function gaitPhase(a,r,n,dt,speed){
 // Change the clip duration but not the normalized stride (no restarting
 // with the same paw planted whenever navigation fluctuates near a threshold).
 if(a.gaitClip!==n){
  const before=r.clip[a.gaitClip]?.d||r.clip[n].d;
  a.phase=(a.phase/before%1)*r.clip[n].d;a.gaitClip=n
 }
 a.phase=(a.phase+dt*speed)%r.clip[n].d;return a.phase
}
function key(r){const k=r?.mesh?.userData?.meshy;return HYBRID.has(k)?k:r?.name}
function snap(r,a){if(!a.pose)a.pose=r.bones.map(b=>[b.position.clone(),b.quaternion.clone()]);else r.bones.forEach((b,i)=>{a.pose[i][0].copy(b.position);a.pose[i][1].copy(b.quaternion)})}
function blendFrom(r,a,w){for(let i=0;i<r.bones.length;i++){const b=r.bones[i],p=a.pose[i];b.position.lerp(p[0],w);b.quaternion.slerp(p[1],w)}}
export function enemyMotionPose(e,dt,mv,wu,lu,legacy,rand){
 const r=e.m.rig,k=key(r),hybrid=HYBRID.has(k);
 if(!hybrid&&!AUTHORED.has(k))return false;
 if(!r?.clip?.Idle||!r.clip.Attack||!r.clip.Hit||!r.clip.Walk||!r.clip.Run)return false;
 if(e.fz>0){if(e.enemyMotion){e.enemyMotion.ox=e.x;e.enemyMotion.oz=e.z;e.enemyMotion.move=0;e.enemyMotion.gaitChoice='Idle'}if(e.bb){e.bb.ox=e.x;e.bb.oz=e.z}return true}
 const g=e.m.g;
 let a=e.enemyMotion;
 if(!a){
  // Preserve the old random cadence exactly, including the initial procedural IK bind.
  if(hybrid&&!e.bb)legacy(e,dt,0,0,0,e.D);
  const initial=RANDOM2.has(k)?rand(1):((Math.abs(e.hx*7.133+e.hz*3.97)%1));if(RANDOM2.has(k))rand(100);
  a=e.enemyMotion={clip:'Idle',mode:'clip',phase:initial*r.clip.Idle.d,phaseIdle:initial*r.clip.Idle.d,hitLeft:0,hitStamp:null,hitValue:0,stun:false,move:0,gaitClip:'Walk',gaitChoice:'Idle',windU:0,wind:false,run:null,chargeHit:false,lu:0,recover:0,chargePulse:0,stage:'idle',at:0,ox:e.x,oz:e.z,mask:r.nm.map(n=>upper.test(n)),axis:r.bones[0].position.clone().set(0,1,0),blendLeft:0};
  r.sync();
 }
 const A=r.clip.Attack.d,I=typeof r.G.h.impact==='number'?r.G.h.impact:A*(k==='meshGourdwarden'?.47:hybrid?.48:.49),H=r.clip.Hit.d;
 const run=e.st==='run'?e.run:null,charge=run?.k==='charge',rush=!!(charge&&run.ph&&mv>.08),previousRun=a.run;
 // The native mv flag is an intent (chase can be blocked). Use position delta
 // to choose presentation only, never move the enemy or change its collision.
 const distance=Math.hypot(e.x-a.ox,e.z-a.oz),speed=dt>0&&distance<Math.max(1.2,(e.v||3)*dt*3)?distance/dt:0;
 const amount=mv>.035?clamp(speed/Math.max(.7,e.v||3),0,1.6):0;
 a.move+=(amount-a.move)*(1-Math.exp(-Math.max(0,dt)*(amount>a.move?13:10)));
 a.gaitChoice=nextGait(r,a.gaitChoice,a.move);
 const hitStamp=e.hitT,hitValue=Math.max(0,e.hit||0);
 const hitEvent=hitValue>0&&(hitStamp!==undefined?hitStamp!==a.hitStamp:hitValue>a.hitValue+.004);
 if(hitEvent){a.hitLeft=H;a.hitStamp=hitStamp}
 a.hitValue=hitValue;
 const stunned=e.stun>0;
 if(stunned&&!a.stun)a.hitLeft=Math.max(a.hitLeft,H*.72);
 a.stun=stunned;
 const newChargeHit=!!((charge&&run.hit&&(previousRun!==run||!a.chargeHit))||(!run&&previousRun?.k==='charge'&&previousRun.hit&&!a.chargeHit));
 a.chargeHit=charge?!!run.hit:false;a.run=run;
 if(e.hid){a.ox=e.x;a.oz=e.z;a.lu=lu;a.wind=false;a.recover=0;a.move=0;a.gaitChoice='Idle';return true}
 const lunge=lu>.015&&lu>a.lu+.015;a.lu=lu;
 let wind=!stunned&&(e.st==='wind'||(run&&!rush&&wu>.001)),w=clamp(wu);
 // A stunned or interrupted wind is not a hit. A finished spell can be a real
 // impact even when the native spell does not set a lunge flag.
 if(e.st==='wind'&&e.wm>0)w=clamp(1-e.w/e.wm);
 const castDone=!run&&previousRun&&CAST_FINISH.has(previousRun.k)&&a.windU>.70&&e.st==='chase'&&e.t>.45&&!stunned&&!e.fin;
 const contact=!stunned&&((lunge&&!rush)||castDone);
 let name='',t=0,blend=1-Math.exp(-dt*18),mode='clip',hitOverlay=0,attackOverlay=null,stage='';
 if(newChargeHit)a.chargePulse=.20;
 if(stunned){
  a.wind=false;a.windU=0;a.recover=0;
  name='Hit';t=clamp(H-a.hitLeft,0,H*.62);stage='stagger';blend=1-Math.exp(-dt*26);
 }else if(contact){
  a.wind=false;a.windU=0;a.recover=A-I;name='Attack';t=I;stage='impact';blend=1;
 }else if(wind){
  a.recover=0;a.wind=true;a.windU=w;name='Attack';
  // Match the actual attack wind. Keep a slight anticipatory hold, never show
  // the strike pose before the native impact.
  t=I*mix(w,smooth(w),.48)*.92;stage='wind';blend=1-Math.exp(-dt*24);
  if(hitEvent)hitOverlay=.18;
 }else if(hybrid&&(rush||mv>.06)){
  a.wind=false;a.windU=0;a.recover=0;mode='ik';name=rush?'Run':mv>.82?'Run':'Walk';stage=rush?'charge':'move';
 }else if(rush){a.wind=false;a.windU=0;a.recover=0;name='Run';stage='charge';t=gaitPhase(a,r,name,dt,1.65);
 }else if(a.recover>0&&e.st!=='home'&&e.st!=='idle'){
  a.wind=false;a.windU=0;a.recover=Math.max(0,a.recover-dt);name='Attack';t=A-a.recover;stage='recover';blend=1-Math.exp(-dt*24);
  if(hitEvent)hitOverlay=.18;
  if(a.gaitChoice!=='Idle'&&amount>.22){
   attackOverlay=t;name=a.gaitChoice;t=gaitPhase(a,r,name,dt,clamp(speed/(name==='Run'?3.1:1.8),.55,1.9));stage='recover-move'
  }
 }else if(newChargeHit&&!rush){
  a.wind=false;a.windU=0;a.recover=A-I;name='Attack';t=I;stage='impact';blend=1;
 }else if(a.hitLeft>0&&!run&&a.gaitChoice==='Idle'){
  a.wind=false;a.windU=0;name='Hit';t=H-a.hitLeft;stage='hit';blend=1-Math.exp(-dt*24);
 }else{
  a.wind=false;a.windU=0;a.recover=0;
  name=a.gaitChoice;stage=name==='Idle'?'idle':'move';
  // Keep independent breathing phase; transitions never restart all enemies
  // at an identical rest pose.
  const cadence=name==='Idle'?1:clamp(speed/(name==='Run'?3.1:name==='Trot'?2.5:1.55),.45,1.85);
  if(name==='Idle'){a.phaseIdle=(a.phaseIdle+dt*(e.st==='chase'?1.16:1))%r.clip.Idle.d;t=a.phaseIdle}
  else{t=gaitPhase(a,r,name,dt,cadence);if(a.hitLeft>0)hitOverlay=.65*Math.sin(Math.PI*clamp((H-a.hitLeft+dt)/H))}
 }
 // Real movement remains the prior distance-driven IK for the new quadrupeds.
 // On return blend the last clip's pose into the live gait; no feet locked in
 // place during charge, and no one-frame jump from rest to moving.
 if(mode==='ik'){
  if(a.mode!=='ik'){snap(r,a);a.blendLeft=.14;if(e.bb){e.bb.ox=a.ox;e.bb.oz=a.oz;e.bb.mv=0;e.bb.mt=0;e.bb.vf=0}}
  legacy(e,dt,mv,0,0,e.D);
  if(a.blendLeft>0){a.blendLeft=Math.max(0,a.blendLeft-dt);blendFrom(r,a,smooth(a.blendLeft/.14))}
  if(a.chargePulse>0||a.hitLeft>0){r.sync();if(a.chargePulse>0)r.lay('Attack',I,.36*Math.sin(Math.PI*clamp(a.chargePulse/.20)),a.mask);if(a.hitLeft>0)r.lay('Hit',Math.min(H*.85,H-a.hitLeft+dt),.58*Math.sin(Math.PI*clamp((H-a.hitLeft+dt)/H)),a.mask);r.show(1)}
 }else{
  if(a.mode==='ik')r.sync();
  g.rotation.x=g.rotation.z=0;g.scale.setScalar(e.s);
  r.lay(name,clamp(t,0,r.clip[name].d),1);if(attackOverlay!==null)r.lay('Attack',attackOverlay,.78,a.mask);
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
