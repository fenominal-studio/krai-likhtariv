// All transforms from the authored FIT clips; collision, hit timing and loot stay in the parent enemy.
export function meshHumanoidPose(e,dt,mv,wu,lu){
 const r=e.m.rig;if(e.fz>0)return;
 const a=e.meshyAnim||(e.meshyAnim={phase:0,clip:'Idle',hit:0,lastHit:0,rest:0,wind:false,lunge:0});
 const clamp=(v,l=0,h=1)=>Math.min(h,Math.max(l,v));const impact=.49*r.clip.Attack.d,back=r.clip.Attack.d-impact;
 if(e.hit>0&&e.hit>a.lastHit+.004)a.hit=r.clip.Hit.d;a.lastHit=Math.max(0,e.hit);
 const wind=e.st==='wind'||(e.st==='run'&&wu>.001),strike=lu>.01&&lu>a.lunge+.02;a.lunge=lu;let name,t,blend=1-Math.exp(-dt*22);
 if(wind){a.wind=true;a.rest=0;name='Attack';t=impact*clamp(wu);blend=Math.max(blend,.72)}
 else if(a.wind||strike){a.wind=false;a.rest=back;name='Attack';t=impact;blend=1}
 else if(a.rest>0){a.rest=Math.max(0,a.rest-dt);name='Attack';t=r.clip.Attack.d-a.rest}
 else if(a.hit>0){name='Hit';t=r.clip.Hit.d-a.hit;blend=Math.max(blend,.66)}
 else{name=mv>=.80?'Run':mv>=.42?'Trot':mv>.05?'Walk':'Idle';if(name!==a.clip)a.phase=0;const speed=name==='Idle'?1:clamp((name==='Walk'?mv*2.4:e.v/3.5),.68,1.35);a.phase=(a.phase+dt*speed)%r.clip[name].d;t=a.phase}
 a.hit=Math.max(0,a.hit-dt);a.clip=name;a.t=t;r.lay(name,t,1);r.show(blend)
}
