/* ============ НІЧ ЛІХТАРІВ: теплі кола світла, сяйво, світло з вікон, світляки ============
   Кожне світло — дві площинки: лежача множить те, що під нею (тож барви землі лишаються своїми), стояча — м'яке сяйво.
   Усе разом — два виклики малювання і лише тоді, коли темно. Ближчі люди з ліхтариками світять самі. */
const NICH_=(()=>{
 const N=self.__lite?12:phone?18:30,q=new T.InstancedBufferGeometry();q.setAttribute('position',new T.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3));q.setIndex([0,1,2,0,2,3]);
 const aP=new T.InstancedBufferAttribute(new Float32Array(N*4),4),aQ=new T.InstancedBufferAttribute(new Float32Array(N*4),4);aP.setUsage(T.DynamicDrawUsage);aQ.setUsage(T.DynamicDrawUsage);q.setAttribute('aP',aP);q.setAttribute('aQ',aQ);q.instanceCount=0;
 const u={uT:U.uT,tN:U.tN,uN:{value:0},uP:U.uP},H=`attribute vec4 aP,aQ;uniform vec3 uP;uniform float uN,uT;varying vec2 u;varying vec3 c;`,F=`c=aQ.rgb*uN*smoothstep(34.,24.,distance(aP.xz,uP.xz))*(.94+.06*sin(uT*(5.+3.*fract(aP.x*.7))+aP.z*3.1));`;
 const mk=(vs,fs,o,ro)=>{const m=new T.Mesh(q,new T.ShaderMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,uniforms:u,vertexShader:H+vs,fragmentShader:fs,blending:T.CustomBlending,blendEquation:T.AddEquation,blendDst:T.OneFactor,blendSrcAlpha:T.ZeroFactor,blendDstAlpha:T.OneFactor,...o}));m.frustumCulled=false;m.visible=false;m.renderOrder=ro;scene.add(m);return m};
 const pool=mk(`varying vec2 w;void main(){u=position.xy;${F}vec3 p=vec3(aP.x+u.x*aP.w,aP.y+.08,aP.z+abs(aQ.w)*.895+u.y*aP.w);w=p.xz;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,`uniform sampler2D tN;varying vec2 u,w;varying vec3 c;void main(){float d=length(u)+(texture2D(tN,w*.10).g-.5)*.26,f=smoothstep(1.,.12,d)*.60+smoothstep(.60,.50,d)*.16+smoothstep(.33,.25,d)*.24;gl_FragColor=vec4(c*f,1.);}`,{blendSrc:T.DstColorFactor},2);
 const halo=mk(`void main(){u=position.xy;${F}float s=aQ.w>0.?.5+aP.w*.62:0.;vec4 m=viewMatrix*vec4(aP.xyz,1.);m.xy+=u*s;m.z+=.5;gl_Position=projectionMatrix*m;}`,`varying vec2 u;varying vec3 c;void main(){float d=length(u),f=pow(max(0.,1.-d),2.)*.29+pow(max(0.,1.-d*3.2),2.)*.42+smoothstep(.055,.02,d)*.5;gl_FragColor=vec4(c*vec3(1.,.84,.66)*f,1.);}`,{blendSrc:T.OneFactor},6);
 let n=0,t=0,L=[],HS=null;const wk=[],WC=[.60,.37,.12],HC=[.62,.36,.10],GC=[.80,.50,.20];
 // світло з вікон: перед дверима кожної хати
 const spots=()=>{HS=[];for(const b of BLD){if(!/дім|вежа|хат|зруб|round|arcade|shop|tower|terrace|noble|court|книго|лазня/.test(b[0]))continue;const a=b[3]||0,d=b[5]||b[4]||4,X=b[1]+sin(a)*(d/2+.5),Z=b[2]+cos(a)*(d/2+.5),y=ground(X,Z);if(X===X&&y===y)HS.push(Object.assign([X,y+1.5,Z,3.3,HC],{g:y}))}
  for(const d of DVS){if(!DVT[d.k][2].length)continue;const c=col(DVC[d.k+'_'+d.v]||'#ffb050'),y=ground(d.x,d.z+d.R*.6);HS.push(Object.assign([d.x,y+1.6,d.z+d.R*.5,5.6,[c.r,c.g,c.b]],{g:y}))}};
 const put=(i,x,y,z,r,c,k,h)=>{aP.setXYZW(i,x,y,z,r);aQ.setXYZW(i,c[0]*k,c[1]*k,c[2]*k,h)};
 return{get n(){return n},walker(x,y,z){if(n>.02&&wk.length<5)wk.push([x,y,z])},
  step(dt){const w=MORE_.nite();n=abs(w-n)<.004?w:mix(n,w,1-Math.exp(-dt*1.8));const on=n>.02;pool.visible=halo.visible=on;if(!on){wk.length=0;return}u.uN.value=n;
   if((t-=dt)<0){t=.2;if(!HS)spots();L=[];for(const A of[lampL,HS]){const q=[];for(const a of A){const d=hypot(a[0]-look.x,a[2]-look.z-2);if(d<33)q.push([d,a])}q.sort((a,b)=>a[0]-b[0]);for(const o of q)if(!L.some(b=>hypot(b[1][0]-o[1][0],b[1][2]-o[1][2])<2.6))L.push(o)}L.sort((a,b)=>a[0]-b[0])}
   let i=0;put(i++,P.x,hero.g.position.y+1.3,P.z,4.6,GC,1,-1.3);for(const p of wk)put(i++,p[0],p[1]+.95,p[2],2.2,WC,1,.95);wk.length=0;
   for(const[,a]of L){if(i>=N)break;const c=a[4],m=max(c[0],c[1],c[2])||1,g=a.g??(a.g=ground(a[0],a[2]));put(i++,a[0],a[1],a[2],a[3]*.92,c,A_K(a,m),max(0,a[1]-g))}
   q.instanceCount=i;aP.needsUpdate=aQ.needsUpdate=true}};
 function A_K(a,m){return a[4]===HC?1:(a[4][1]>a[4][0]?.5:.98*min(1,5.2/a[3]))/m}
})();
