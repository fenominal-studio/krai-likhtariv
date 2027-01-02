// Private rig resource per biome. Packed skeleton/animation and painted coat share one response.
export async function readBiomeCreature(RIGS,T,materials,createMat,uniforms,file,name,tag){
 try{
  const req=await fetch(file);if(!req.ok)throw Error(req.status);
  const b=await new Response(req.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  const k=new DataView(b).getUint32(0,true),z=4+k,H=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,k)))[name],types={u1:Uint8Array,u2:Uint16Array,i2:Int16Array,f4:Float32Array};
  const valid=d=>!!d&&d[3]===tag&&types[d[2]]&&d[1]>0&&d[0]>=0&&z+d[0]+d[1]*types[d[2]].BYTES_PER_ELEMENT<=b.byteLength;
  if(!H||H.n.length!==H.t.length||!['p','c','i','u','j','w','coat'].every(s=>valid(H[s]))||!['Idle','Walk','Trot','Run','Attack','Hit','Death'].every(s=>H.a[s]?.[0]>0&&H.a[s][1].every(q=>valid(q[2])&&valid(q[3]))))throw Error('incomplete creature');
  const read=d=>new types[d[2]](b.slice(z+d[0],z+d[0]+d[1]*types[d[2]].BYTES_PER_ELEMENT));
  const bitmap=await createImageBitmap(new Blob([read(H.coat)],{type:'image/webp'})),tex=new T.Texture(bitmap);tex.flipY=false;tex.minFilter=T.LinearMipmapLinearFilter;tex.generateMipmaps=true;tex.needsUpdate=true;
  const meshRim=({"meshRadiantBoar":".78","meshCrystalPanther":".78","MoltenScorpionMeshy":".55"})[name];
  const mm={};for(const s of ['foe','hitW','hitI','hitR']){const m=mm[s]=createMat(materials[s].defines,{uniforms:{...uniforms,tS:{value:tex}}});if(meshRim)m.fragmentShader=m.fragmentShader.replace('#define RK 1.','#define RK '+meshRim);if(name==='MeshyBrownBear')m.fragmentShader=m.fragmentShader.replaceAll(',.80);base*=1.12;',',.56);base*=1.12;');}
  const old=RIGS.get;RIGS.get=d=>d[3]===tag?read(d):old(d);RIGS.H[name]=H;return mm;
 }catch(e){console.warn('Biome creature not available: '+name,e);return null;}
}
