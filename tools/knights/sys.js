/* ============ ЛИЦАРІ: воїн і темний паладин — готові моделі автора гри ============
   Тіло, рухи, тканина й зброя живуть у knights.js. Файл лицаря довантажується, коли обирають його клас;
   доти (і якщо файл не дійшов) стоїть старий герой, тож гра не чекає й не ламається. */
const KN_={f:{warrior:{u:'lycar1.kn.gz',n:'lycar1.nor.webp',c:'sw',s:1.30},dark:{u:'lycar2.kn.gz',n:'lycar2.nor.webp',c:'ew',s:1.24}},j:{},
 mats(tx,nr){const u={...U,tS:{value:tx},tK:{value:nr},uKG:{value:V(0,0,0)}},mk=d=>mat({ACTOR:1,PNT:1,KNT:1,...(nr?{KNN:1}:{}),...d},{uniforms:u}),h=k=>({HIT:M[k].defines.HIT});const o={hero:mk({}),hitW:mk(h('hitW')),hitI:mk(h('hitI')),hitR:mk(h('hitR')),u};o.foe=o.actor=o.hero;return o},
 load(k){return this.j[k]||(this.j[k]=(async()=>{try{const f=this.f[k],m=this.m||(this.m=await import('./knights.js')),K=await m.readKnight(f.u);let nr=null;if(!phone)try{const i=new Image();i.src=f.n;await i.decode();nr=wTex(i);nr.anisotropy=2}catch{}
   if(!K.col)throw Error('фарба');if(LIFE.dead)return 0;const p=this.up(k,K,nr);try{if(rd.compileAsync)await Promise.race([rd.compileAsync(p.g,cam,scene),new Promise(r=>setTimeout(r,2500))])}catch{}return 1}catch(e){console.warn('Лицар: запасний вигляд',e);this.j[k]=null;return 0}})())},
 // той самий герой гри, але з новим тілом
 up(k,K,nr){const p=HERO[k],f=this.f[k],m=this.m,cf=m.KCF[f.c],H=K.H,sc=f.s,tx=wTex(K.col);tx.premultiplyAlpha=false;const mm=this.mats(tx,nr),was=p.lk||'hero',old=[...p.g.children];
  const bones=H.n.map((n,i)=>{const b=new T.Bone();b.name=n;b.position.fromArray(H.t[i]);return b}),id={};H.n.forEach((n,i)=>id[n]=i);H.b.forEach((q,i)=>q>=0&&bones[q].add(bones[i]));
  const g=m.knightGeo(T,K.body),me=(G,c=1)=>{const o=new T.Mesh(G,mm.hero);o.mm=mm;o.castShadow=!phone;o.receiveShadow=!!c;o.frustumCulled=false;return o},mesh=new T.SkinnedMesh(g,mm.hero);mesh.mm=mm;mesh.add(bones[0]);mesh.bind(new T.Skeleton(bones,H.n.map((_,i)=>new T.Matrix4().fromArray(K.ib,i*16))),new T.Matrix4());mesh.frustumCulled=false;mesh.castShadow=!phone;mesh.receiveShadow=true;
  const r={name:'Knight',mesh,bones,nm:H.n,id,NB:H.n.length,clip:{},G:{h:{n:H.n,b:H.b,t:H.t},og:g}},b=mkBody(r,sc,{wr:1.5,bob:.85,lean:13});
  b.wR={m:null,q0:wAxes([0,1,0],[1,0,0]),ax:V(0,1,0),Q:new T.Quaternion(),P:V()};
  const sw=me(m.knightMir(T,K.sw)),sh=K.sh?me(m.knightGeo(T,K.sh)):null,A0=HB[k].act,B=HB[k];
  for(const o of old)p.g.remove(o);p.g.scale.setScalar(sc);p.g.add(mesh,sw);if(sh)p.g.add(sh);
  Object.assign(p,{r,b,kn:1,ms:sh?[mesh,sw,sh]:[mesh,sw],lk:'',sw18:sw,sh18:sh,sl18:[H.sw.y[1]*.12,H.sw.y[1]],R:new m.Knight(K,cf),H,mmk:mm,pose:this.pose,post:null,pre:null,act:this.act,cut:0,mv:null,mt:0,
   B:{idle:B.idle,guard:B.guard,act:{cry:sh?HB.warrior.act.cry:A0.cry,draw:A0.draw,sheath:A0.sheath,flip:A0.flip,toss:A0.toss,...cf.act}},vf:0,vl:0,af:0,al:0,tr:0,pa:null,lo:0,ext:new Float32Array(3),
   dress(){},ol18(){},look18:()=>0,need21:()=>Promise.resolve(),wear(s,it){this.eq[s]=it||null},arm21(it){this.it21=it||null;KN_.blade(this,it)},dk:'лицар'});
  p.gq=new T.Quaternion().fromArray(H.sw.q);p.gp=V(...H.sw.p);p.arm21(p.it21||p.eq?.w||null);look_(p,was);return p},
 // знайдений меч міняє відтінок сталі, рідкісний світиться
 blade(p,it){const c=it&&it.r>=3?col(RC[it.r]||'#ffffff'):null;p.gc=c},
 act(n,ts=1){if(n==='roll'&&this.k==='dark')n='dashf';const K=this.B.act[n];if(!K||this.mv==='die')return;if(this.mv)this.cut=.09;this.b.from.set(this.b.out);const F=this.b.from;for(const c of[BC.hp,BC.cp,BC.np])F[c]=Math.atan2(sin(F[c]),cos(F[c]));this.mv=n;this.K=K;this.ts=ts;this.mt=0;if(!SOFT_.has(n)&&n!=='roll'&&n!=='flip')this.arm=1},
 pose(t,v){let dt=t-this.lt;this.lt=t;const snap=dt<0||dt>.25;if(snap)dt=0;const b=this.b,B=this.B,k=this.k,R_=this.R,me=cls===k,spin=me&&P.spin>0,ram=me&&!!P.charge,dead=me&&!!P.dead;
  if(me){if(dead){if(this.mv!=='die')this.act('die')}else{if(this.mv==='die'){this.mv=null;this.cut=.3}
   if(!(this.mv&&this.mt===0)&&!snap){if(this.sw>this.psw+.05&&!spin)this.act(this.sd>0?'cut':'back');else if(this.it>this.pit+.3&&this.cb<.4)this.act(actIO?.node||this.low?'pick':'use')}}}
  this.psw=this.sw;this.pai=this.aim;this.pcs=this.cs;if(this.it>0)this.it-=dt;this.pit=this.it;
  const want=me&&!dead&&(P.cb>0||spin||ram||this.mv&&!SOFT_.has(this.mv)&&this.mv!=='roll'&&this.mv!=='flip');this.cb+=((want?1:0)-this.cb)*(1-Math.exp(-dt*(want?12:5)));if(snap)this.cb=want?1:0;
  if(want&&!this.arm){this.arm=0;if(!this.mv)this.act('draw');if(this.mt>.10||this.mv!=='draw')this.arm=1}else if(!want&&this.arm&&!this.mv)this.act('sheath');if(this.mv==='sheath'&&this.mt>.38)this.arm=0;this.aw+=(this.arm-this.aw)*(1-Math.exp(-dt*26));if(snap)this.aw=this.arm;
  if(this.hs>0)this.hs-=dt;if(this.mv){this.mt+=dt*(this.hs>0?.12:this.ts||1);const e=this.K.at(-1)[0];if(this.mt>e){if(this.mv==='die')this.mt=e;else this.mv=null}}
  // швидкість у власних метрах; ривок і таран не розганяють крок до смішного
  let vx=0,vz=0,a=me?P.a:0;if(me&&v>.01&&!dead){vx=P.vx;vz=P.vz;if(hypot(vx,vz)<.1){const V_=v*P.spd*1.35;vx=sin(a)*V_;vz=cos(a)*V_}}if(ram){vx=sin(a)*10;vz=cos(a)*10}if(spin)vx=vz=0;let sp=hypot(vx,vz);const q=min(1,10.5/(sp||1))/b.sc;vx*=q;vz*=q;sp*=q;
  let dr=sp>.05?Math.atan2(vx,vz)-a:0,back=0;dr=Math.atan2(sin(dr),cos(dr));if(abs(dr)>2.0){back=1;dr=Math.atan2(-sin(dr),-cos(dr))}
  const c=cos(a),s=sin(a),f0=this.vf,l0=this.vl,e1=1-Math.exp(-dt*16),e2=1-Math.exp(-dt*9);this.vf+=(vx*s+vz*c-this.vf)*e1;this.vl+=(vx*c-vz*s-this.vl)*e1;if(dt>0){this.af+=(clamp((this.vf-f0)/dt,-22,22)-this.af)*e2;this.al+=(clamp((this.vl-l0)/dt,-22,22)-this.al)*e2;let d=this.pa===null||spin?0:a-this.pa;d=Math.atan2(sin(d),cos(d));this.tr+=(clamp(d/dt,-9,9)-this.tr)*e2}this.pa=a;if(snap)this.vf=this.vl=this.af=this.al=this.tr=0;
  bodySpring(b,dt);const rf=b.rx*s+b.rz*c,rl=b.rx*c-b.rz*s,i={v:sp,dir:dr,back,cb:this.cb,x:this.g.position.x,z:this.g.position.z,a:this.g.rotation.y,sc:b.sc,snap,cut:this.cut,dy:b.sq*.9,pitch:clamp(this.af*.0085,-.12,.15)+b.rec*.9*rf,roll:clamp(-this.tr*sp*.0095-this.al*.007,-.20,.20)-b.rec*.6*rl};this.cut=0;
  // погляд на ворога
  let lk=0;if(me&&this.cb>.4&&alive(tgt)&&!spin&&!FULL_.has(this.mv)){let d=Math.atan2(tgt.x-P.x,tgt.z-P.z)-P.a;d=Math.atan2(sin(d),cos(d));lk=abs(d)<2.2?clamp(d,-1.0,1.0)*this.cb*(this.mv?.35:.8):0}this.lo+=(lk-this.lo)*(1-Math.exp(-dt*9));i.look=this.lo;i.nod=(k==='warrior'?-.03:-.05)*this.cb*(this.mv?.4:1);i.arm=this.aw;
  let ext=null;if(spin&&R_.K.cl.spin){i.act={clip:'spin',t:1+t%60,d:99,w:[[0,0],[99,99]],full:1,fi:0,hold:1}}
  else if(this.mv){const K=this.K;i.act=K.clip?{...K,t:this.mt}:{clip:null,t:this.mt,d:K.at(-1)[0],fi:.07,fo:.14,full:FULL_.has(this.mv),gl:this.sh18&&this.mv==='cry'?.9:0};i.air=K.air||this.mv==='flip'||this.mv==='die';
   if(!K.clip){const S=bmix(this.p2,B.idle,B.guard,this.cb),O=actPose(b,K,this.mt,S,this.p4);b.out.set(O);b.A.fill(0);bodySolve(b,O);ext=o=>{const mb=R_.mb;for(let j=0;j<mb.length;j++){const D=b.D[mb[j]];o.Q[j*4]=D.x;o.Q[j*4+1]=D.y;o.Q[j*4+2]=D.z;o.Q[j*4+3]=D.w}const h=b.X[mb[0]];o.h[0]=h.x;o.h[1]=h.y;o.h[2]=h.z}}}
  if(!ext)bmix(b.out,B.idle,B.guard,this.cb);
  R_.step(i,dt,ext);R_.apply(this.r.bones);
  // звук кроку — у мить, коли стопа торкається землі
  if(me&&sp>.3){const q=floor((R_.ph-R_.cf.td+2)%1*2);if(q!==this.ft_){this.ft_=q;this.ph+=PI}}KN_.arms(this,t,dt,me);
  const on=me&&k==='dark'&&P.dmn>0&&this.g.parent===scene?1:0;this.dm15=(this.dm15||0)+(on-(this.dm15||0))*(1-Math.exp(-dt*7));if(k==='dark'){const f=(.75+.25*sin(t*9))*this.dm15;this.mmk.u.uKG.value.set(f*(P.dmu?1.15:.95),f*.10,f*(P.dmu?.16:.34))}},
 // меч і щит: за спиною чи в руках
 arms(p,t,dt,me){const R_=p.R,D=R_.D,X=R_.P,id=p.r.id,q1=kq_[0],q2=kq_[1],q3=kq_[2],v1=kv_[0],v2=kv_[1],c=id.Chest,h=id.HandR,k=EZ.s(clamp(p.aw)),S_=KNB[p.k];
  q1.fromArray(D,h*4);v1.copy(p.gp).applyQuaternion(q1);v1.x+=X[h*3];v1.y+=X[h*3+1];v1.z+=X[h*3+2];q1.multiply(p.gq);q2.fromArray(D,c*4);v2.copy(S_.p).applyQuaternion(q2);v2.x+=X[c*3];v2.y+=X[c*3+1];v2.z+=X[c*3+2];q2.multiply(S_.q).slerp(q1,k);v2.lerp(v1,k);p.sw18.quaternion.copy(q2);p.sw18.position.copy(v2);p.b.wR.Q.copy(q2);p.b.wR.P.copy(v2);
  if(p.sh18){const f=id.ForeL,j=id.HandL,g=p.H.sh.g,n=kv_[2],d=kv_[3],u=kv_[4],x=kv_[5],kk=EZ.s(clamp(p.aw*1.5-.5));q1.fromArray(D,f*4);d.set(0,-1,0).applyQuaternion(q1);n.set(1,0,0).applyQuaternion(q1);u.set(0,1,0).addScaledVector(d,-.35);u.addScaledVector(n,-u.dot(n)).normalize();x.crossVectors(u,n);q3.setFromRotationMatrix(bM.makeBasis(x,u,n));v1.set(g[0]*.3,g[1]*.3,g[2]).applyQuaternion(q3).multiplyScalar(-1).addScaledVector(d,.06);v1.x+=X[j*3];v1.y+=X[j*3+1];v1.z+=X[j*3+2];
   q2.fromArray(D,c*4);v2.copy(S_.sp).applyQuaternion(q2);v2.x+=X[c*3];v2.y+=X[c*3+1];v2.z+=X[c*3+2];q2.multiply(S_.sq).slerp(q3,kk);v2.lerp(v1,kk);p.sh18.quaternion.copy(q2);p.sh18.position.copy(v2)}}};
const kq_=Array.from({length:4},()=>new T.Quaternion()),kv_=Array.from({length:8},()=>V()),kBk=(y,x)=>{y=V(...y).normalize();x=V(...x);x.addScaledVector(y,-x.dot(y)).normalize();return new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(x,y,x.clone().cross(y)))},
 KNB={warrior:{p:V(-.19,.33,-.205),q:kBk([.50,-.862,-.045],[.862,.50,0])},dark:{p:V(-.235,.36,-.315),q:kBk([.47,-.88,-.04],[.88,.47,0]),sp:V(.02,-.06,-.40),sq:kBk([0,1,.06],[-1,0,0])}};
/* поки лицар не дійшов, героя підміняє старий мандрівник: чекаємо файл там, де гра й так чекала обладунок */
for(const k of['warrior','dark']){const p=HERO[k],n0=p?.need21;if(!p)continue;p.knf=1;p.need21=async()=>{if(await KN_.load(k))return;return n0?.call(p)}}
