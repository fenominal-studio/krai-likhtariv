// Real, role-selected resident models. Native asset is loaded once per biome, shared
// geometry and texture across actors; no mid-game substitution or duplicate hidden rig.
import {readMeshyNpc} from './meshy-npc-loader.js';
const clips=['Idle','Walk','Run','Talk','Greet'];
export async function prepare(RIGS,T,M,mat,U,models,roles){
 const chosen=[...new Set(Object.values(roles))];
 const assets=Object.create(null);
 await Promise.all(chosen.map(async key=>{
  const spec=models[key];if(!spec)return;
  const m=await readMeshyNpc(RIGS,T,M,mat,U,spec.url,spec.name,spec.tag,clips);
  if(m)assets[key]={...spec,materials:m};
 }));
 return {assets,roles};
}
export function create(T,scene,mkRig,bank,id,nr){
 const key=bank?.roles[id],spec=bank?.assets[key];if(!spec||!nr)return null;
 const r=mkRig(spec.name,{br:spec.brightness??.98},spec.materials.foe),g=new T.Group(),sc=spec.scale??1.08;
 r.mesh.mm=spec.materials;r.mesh.userData.resident=spec.name;g.add(r.mesh);g.scale.setScalar(sc);scene.add(g);
 // Initial pose before showing the actor; source skeleton/texture stay intact.
 r.lay('Idle',0,1);r.show(1);
 return {g,ms:[r.mesh],s:sc*.82,sc,rig:r,newResident:true,residentSpec:spec};
}
export function pose(f,t,player,talking){
 const r=f.p.rig,spec=f.p.residentSpec;
 const a=f.residentMotion||(f.residentMotion={last:t,clip:'Idle',time:0,greet:false,greetUntil:0,nextLook:0,skip:0});
 const dt=Math.min(.12,Math.max(0,t-a.last));a.last=t;
 const d=Math.hypot(player.x-f.x,player.z-f.z);
 if(d>17&&(++a.skip%3))return;
 if(d>11){a.greet=false;a.greetUntil=0;}
 let action='Idle';
 if(talking||f.act>0){action='Talk';a.greet=true;a.greetUntil=0;}
 else if(d<5.2&&!a.greet){a.greet=true;a.greetUntil=t+r.clip.Greet.d;action='Greet';}
 else if(a.greetUntil>t)action='Greet';
 // Optional natural role motions must be explicitly verified and never swing an invisible tool.
 else if(spec.workClip&&r.clip[spec.workClip]&&d>5.2&&d<16&&Math.sin(t*.37+f.x+f.z)>.70)action=spec.workClip;
 if(action!==a.clip){a.clip=action;a.time=0;}else a.time+=dt;
 const c=r.clip[action];if(!c)return;
 const at=action==='Greet'?Math.min(c.d,Math.max(0,c.d-(a.greetUntil-t))):a.time%c.d;
 r.lay(action,at,1);r.show(1-Math.exp(-Math.max(.018,dt)*22));
}
export function portrait(T,f){
 const r=f.p.rig,g=f.p.g;const i=Object.keys(r.id).find(n=>/^head$/i.test(n))||Object.keys(r.id).find(n=>/head$/i.test(n)&&!/end/i.test(n));
 const pos=new T.Vector3(f.x,g.position.y+(f.p.residentSpec.height??1.7)*f.p.sc*.91,f.z);
 if(i!==undefined){g.updateMatrixWorld(true);r.bones[r.id[i]].getWorldPosition(pos);pos.y+=.13*f.p.sc;}
 const ang=g.rotation.y+.1,D=1.72*f.p.sc;
 return [pos.x+Math.sin(ang)*D,pos.y+.09,pos.z+Math.cos(ang)*D,pos.x,pos.y-.10,pos.z,36];
}
