// Лицарі: сітка з власним скелетом, тканина на ланцюгах. Хода й біг — живі рухи людини (mocap.cs.cmu.edu), удари зліплені позами, решта — бібліотека Quaternius (CC0).
// Один файл на лицаря; гра лише каже, що відбувається, а тіло рухається саме.
const MB=['Hips','Spine','Chest','Neck','Head','MantleR','ArmR','ForeR','HandR','MantleL','ArmL','ForeL','HandL','ThighR','CalfR','FootR','ToeR','ThighL','CalfL','FootL','ToeL'],
 PB=[-1,0,1,2,3,2,5,6,7,2,9,10,11,0,13,14,15,0,17,18,19],NB=21,LEG=[13,14,15,16,17,18,19,20],UP=[1,2,3,4,5,6,7,8,9,10,11,12],
 ss=(a,b,x)=>{x=(x-a)/(b-a);x=x<0?0:x>1?1:x;return x*x*(3-2*x)},cl=(x,a=0,b=1)=>x<a?a:x>b?b:x,mix=(a,b,t)=>a+(b-a)*t;
export async function readKnight(url){
 const r=await fetch(url);if(!r.ok)throw Error('лицар '+r.status);const b=await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(),z=new DataView(b).getUint32(0,true),H=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,z))),B=4+z;
 const d16=(at,n,c,A)=>{const q=n*c,lo=new Uint8Array(b,B+at,q),hi=new Uint8Array(b,B+at+q,q),r=new A(q);for(let k=0;k<c;k++){let s=0;for(let i=0;i<n;i++){const j=k*n+i;s+=(lo[j]|hi[j]<<8)<<16>>16;r[i*c+k]=s}}return r},
  d8=(at,n,c,A)=>{const u=new Uint8Array(b,B+at,n*c),r=new A(n*c);for(let k=0;k<c;k++){let s=0;for(let i=0;i<n;i++){s+=u[k*n+i];r[i*c+k]=s}}return r};
 const part=p=>({nv:p.nv,P:Float32Array.from(d16(p.P,p.nv,3,Int16Array),v=>v*p.s),N:d8(p.N,p.nv,3,Int8Array),T:d8(p.T,p.nv,4,Int8Array),U:d16(p.U,p.nv,2,Uint16Array),I:d16(p.I,p.ni,1,Uint16Array)});
 const K={H,body:part(H),sw:part(H.sw),sh:H.sh?part(H.sh):null,ib:new Float32Array(b.slice(B+H.ib,B+H.ib+H.n.length*64)),cl:{}};K.body.J=d8(H.J,H.nv,4,Uint8Array);K.body.W=d8(H.W,H.nv,4,Uint8Array);
 for(const k in H.cl){const c=H.cl[k],q=d16(c.q,c.f,NB*3,Int16Array),h=d16(c.h,c.f,3,Int16Array),Q=new Float32Array(c.f*NB*4),h2=new Float32Array(c.f*3);for(let i=0;i<c.f*NB;i++){const x=q[i*3]/32000,y=q[i*3+1]/32000,w=q[i*3+2]/32000;Q[i*4]=x;Q[i*4+1]=y;Q[i*4+2]=w;Q[i*4+3]=Math.sqrt(Math.max(0,1-x*x-y*y-w*w))}for(let i=0;i<h2.length;i++)h2[i]=h[i]/8000;K.cl[k]={f:c.f,d:c.d,l:c.l,Q,h:h2,two:H.two&&c.t?1:0}}
 const im=async a=>{if(!a)return null;const B_=new Blob([new Uint8Array(b,B+a[0],a[1])],{type:'image/webp'});try{return await createImageBitmap(B_,{premultiplyAlpha:'none',colorSpaceConversion:'none'})}catch{return await createImageBitmap(B_)}};
 [K.col,K.nor]=await Promise.all([im(H.col),im(H.nor)]);return K}
export function knightGeo(T,p){const g=new T.BufferGeometry(),n4=a=>{const r=new Int8Array(p.nv*4);for(let i=0;i<p.nv;i++){r[i*4]=a[i*3];r[i*4+1]=a[i*3+1];r[i*4+2]=a[i*3+2]}return r};g.setAttribute('position',new T.BufferAttribute(p.P,3));g.setAttribute('normal',new T.BufferAttribute(n4(p.N),4,true));g.setAttribute('tangent',new T.BufferAttribute(p.T,4,true));g.setAttribute('uv',new T.BufferAttribute(p.U,2,true));if(p.J){g.setAttribute('skinIndex',new T.BufferAttribute(p.J,4));g.setAttribute('skinWeight',new T.BufferAttribute(p.W,4,true))}g.setIndex(new T.BufferAttribute(p.I,1));g.computeBoundingBox();g.computeBoundingSphere();return g}
export function knightTex(T,i,a=4){if(!i)return null;const t=new T.Texture(i);t.flipY=false;t.premultiplyAlpha=false;t.anisotropy=a;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.needsUpdate=true;return t}
/* ---------- кватерніони в пласких масивах ---------- */
const qmul=(o,i,a,j,b,k)=>{const ax=a[j],ay=a[j+1],az=a[j+2],aw=a[j+3],bx=b[k],by=b[k+1],bz=b[k+2],bw=b[k+3];o[i]=aw*bx+ax*bw+ay*bz-az*by;o[i+1]=aw*by-ax*bz+ay*bw+az*bx;o[i+2]=aw*bz+ax*by-ay*bx+az*bw;o[i+3]=aw*bw-ax*bx-ay*by-az*bz},
 qinv=(o,i,a,j)=>{o[i]=-a[j];o[i+1]=-a[j+1];o[i+2]=-a[j+2];o[i+3]=a[j+3]},
 qnl=(o,i,a,j,b,k,t)=>{const s=a[j]*b[k]+a[j+1]*b[k+1]+a[j+2]*b[k+2]+a[j+3]*b[k+3]<0?-t:t,u=1-t;let x=a[j]*u+b[k]*s,y=a[j+1]*u+b[k+1]*s,z=a[j+2]*u+b[k+2]*s,w=a[j+3]*u+b[k+3]*s;const l=1/(Math.sqrt(x*x+y*y+z*z+w*w)||1);o[i]=x*l;o[i+1]=y*l;o[i+2]=z*l;o[i+3]=w*l},
 rotv=(o,i,q,j,x,y,z)=>{const qx=q[j],qy=q[j+1],qz=q[j+2],qw=q[j+3],tx=2*(qy*z-qz*y),ty=2*(qz*x-qx*z),tz=2*(qx*y-qy*x);o[i]=x+qw*tx+qy*tz-qz*ty;o[i+1]=y+qw*ty+qz*tx-qx*tz;o[i+2]=z+qw*tz+qx*ty-qy*tx},
 qaa=(o,i,x,y,z,a)=>{const s=Math.sin(a/2);o[i]=x*s;o[i+1]=y*s;o[i+2]=z*s;o[i+3]=Math.cos(a/2)},
 qbt=(o,i,ax,ay,az,bx,by,bz)=>{let d=ax*bx+ay*by+az*bz,x=ay*bz-az*by,y=az*bx-ax*bz,z=ax*by-ay*bx,w=1+d;if(w<1e-5){x=0;y=-az;z=ay;w=0}const l=1/(Math.sqrt(x*x+y*y+z*z+w*w)||1);o[i]=x*l;o[i+1]=y*l;o[i+2]=z*l;o[i+3]=w*l};
const t4=new Float32Array(16),t3=new Float32Array(12);
export class Knight{
 constructor(K,cf){const H=K.H,n=H.n.length;this.K=K;this.H=H;this.cf=cf;this.n=n;this.par=H.b;this.id={};H.n.forEach((a,i)=>this.id[a]=i);this.mb=H.mb;
  const W=this.W=new Float32Array(n*3);for(let i=0;i<n;i++){const p=H.b[i];for(let k=0;k<3;k++)W[i*3+k]=H.t[i][k]+(p<0?0:W[p*3+k])}
  this.off=new Float32Array(NB*3);for(let i=1;i<NB;i++)for(let k=0;k<3;k++)this.off[i*3+k]=W[H.mb[i]*3+k]-W[H.mb[PB[i]]*3+k];
  this.Q=new Float32Array(NB*4);this.h=new Float32Array(3);this.X=new Float32Array(NB*3);this.D=new Float32Array(n*4);this.P=new Float32Array(n*3);
  const buf=()=>({Q:new Float32Array(NB*4),h:new Float32Array(3),tw:0});this.a=buf();this.f=buf();this.b=buf();this.c=buf();this.e=buf();this.g=buf();this.last=buf();this.ph=0;this.w=0;this.r=0;this.t=0;this.s=0;this.yaw=0;this.lift=0;this.sm=0;this.xf=9;this.act=null;
  this.lean=[0,0];this.wind=0;const ch=this.ch=H.ch.map(c=>{const m=c.b.length,o={...c,p:this.id[c.par],m,q:new Float32Array((m+1)*3),o:new Float32Array((m+1)*3),r:c.b[0]};for(let i=0;i<=m;i++){const j=i<m?c.b[i]:-1;for(let k=0;k<3;k++)o.q[i*3+k]=j>=0?W[j*3+k]:o.q[(i-1)*3+k]-(k===1?c.len[i-1]:0)}o.o.set(o.q);return o});
  this.caps=[];this.pose={x:0,z:0,a:0,y:0,f:1}}
 /* ---- відліки ---- */
 smp(o,nm,t,ph=0){const c=this.K.cl[nm],n=c.f-1;let u=(ph?t-Math.floor(t):c.l?(t/c.d)-Math.floor(t/c.d):cl(t/c.d))*n,i=Math.min(n-1,u|0),f=u-i;const a=i*NB*4,b=a+NB*4;for(let k=0;k<NB*4;k+=4)qnl(o.Q,k,c.Q,a+k,c.Q,b+k,f);for(let k=0;k<3;k++)o.h[k]=mix(c.h[i*3+k],c.h[i*3+3+k],f);o.tw=c.two;return o}
 mixp(o,a,b,w,wl=w,wh=wl){for(let i=0;i<NB;i++){const q=i===0?wh:i>12?wl:w;if(q<=0){if(o!==a)for(let k=0;k<4;k++)o.Q[i*4+k]=a.Q[i*4+k]}else qnl(o.Q,i*4,a.Q,i*4,b.Q,i*4,q)}for(let k=0;k<3;k++)o.h[k]=mix(a.h[k],b.h[k],wh);o.tw=mix(a.tw,b.tw,w);return o}
 /* частини тіла з іншої пози, відносно грудей */
 part(o,src,ids,w,ref=2){if(w<=.001)return;qinv(t4,0,src.Q,ref*4);qmul(t4,4,o.Q,ref*4,t4,0);for(const i of ids){qmul(t4,8,t4,4,src.Q,i*4);qnl(o.Q,i*4,o.Q,i*4,t4,8,w)}}
 turn(o,ids,x,y,z,a){if(Math.abs(a)<1e-4)return;qaa(t4,0,x,y,z,a);for(const i of ids){qmul(t4,4,t4,0,o.Q,i*4);o.Q.set(t4.subarray(4,8),i*4)}}
 fk(o,X=this.X){const O=this.off;X[0]=o.h[0];X[1]=o.h[1];X[2]=o.h[2];for(let i=1;i<NB;i++){const p=PB[i];rotv(t3,0,o.Q,p*4,O[i*3],O[i*3+1],O[i*3+2]);X[i*3]=X[p*3]+t3[0];X[i*3+1]=X[p*3+1]+t3[1];X[i*3+2]=X[p*3+2]+t3[2]}return X}
 /* ---- хода: фаза від пройденого шляху, тому стопа стоїть на місці ---- */
 loco(i,dt){const C=this.cf,v=i.v,sg=i.back?-1:1;this.w+=(ss(.10,.9,v)-this.w)*(1-Math.exp(-dt*14));this.r+=(ss(C.wr[0],C.wr[1],v)-this.r)*(1-Math.exp(-dt*10));this.s+=((this.K.cl.sprint?ss(C.sp[0],C.sp[1],v):0)-this.s)*(1-Math.exp(-dt*8));
  const Lw=C.walk*this.K.cl.walk.d,Lr=C.run*this.K.cl.run.d,Ls=this.K.cl.sprint?C.sprint*this.K.cl.sprint.d:Lr,L=mix(mix(Lw,Lr,this.r),Ls,this.s);if(v>.05)this.ph+=dt*Math.max(v/L,.45*this.w)*sg;this.ph-=Math.floor(this.ph);this.t+=dt;
  const A=this.a,B=this.b,two=!!this.K.cl.run2,go=(o,x)=>{this.smp(o,'walk'+x,this.ph,1);if(this.r>.002){this.smp(B,'run'+x,this.ph,1);this.mixp(o,o,B,this.r)}if(this.s>.002){this.smp(B,'sprint'+x,this.ph,1);this.mixp(o,o,B,this.s)}};
  if(two&&i.cb>.995)go(A,'2');else{go(A,'');if(two&&i.cb>.005){go(this.f,'2');this.mixp(A,A,this.f,i.cb)}}
  const E=this.e,G=this.g;this.smp(G,'guard',this.t);this.smp(E,'idle',this.t);this.mixp(E,E,G,i.cb);
  // хода зі зброєю: руки тримають стійку
  if(!two&&i.cb>.01){this.part(A,G,[6,7,8],i.cb*C.gr);this.part(A,G,[10,11,12],i.cb*C.gl)}
  let y=i.dir*this.w;this.yaw+=Math.atan2(Math.sin(y-this.yaw),Math.cos(y-this.yaw))*(1-Math.exp(-dt*12));this.mixp(A,E,A,this.w);if(Math.abs(this.yaw)>.01){this.turn(A,LEG,0,1,0,this.yaw);this.turn(A,[0],0,1,0,this.yaw*.72);this.turn(A,[1],0,1,0,this.yaw*.3);rotv(t3,0,[0,Math.sin(this.yaw*.5),0,Math.cos(this.yaw*.5)],0,A.h[0],0,A.h[2]);A.h[0]=t3[0];A.h[2]=t3[2]}return A}
 /* стопа пішла б під землю: згинається коліно, а тіло не підстрибує */
 knee(A,X,s,dy){const S=s*3,K=S+3,F=S+6,T=S+9,sx=X[S],sy=X[S+1],sz=X[S+2],ax=X[K]-sx,ay=X[K+1]-sy,az=X[K+2]-sz,bx=X[F]-X[K],by=X[F+1]-X[K+1],bz=X[F+2]-X[K+2],l1=Math.hypot(ax,ay,az),l2=Math.hypot(bx,by,bz);let ux=X[F]-sx,uy=X[F+1]+dy-sy,uz=X[F+2]-sz;const L=Math.hypot(ux,uy,uz)||1,e=cl(L,Math.abs(l1-l2)+.02,(l1+l2)*.9995);ux/=L;uy/=L;uz/=L;const c=cl((l1*l1+e*e-l2*l2)/(2*l1*e),-1,1),sn=Math.sqrt(1-c*c);rotv(t3,0,A.Q,s*4,0,0,1);const g=ax+t3[0]*.02,h=ay+t3[1]*.02,i=az+t3[2]*.02,d=g*ux+h*uy+i*uz;let kx=g-ux*d,ky=h-uy*d,kz=i-uz*d;const n=Math.hypot(kx,ky,kz)||1;kx/=n;ky/=n;kz/=n;const px=ux*c+kx*sn,py=uy*c+ky*sn,pz=uz*c+kz*sn,qx=(ux*e-px*l1)/l2,qy=(uy*e-py*l1)/l2,qz=(uz*e-pz*l1)/l2;
  qbt(t4,0,ax/l1,ay/l1,az/l1,px,py,pz);qmul(t4,4,t4,0,A.Q,s*4);A.Q.set(t4.subarray(4,8),s*4);qbt(t4,0,bx/l2,by/l2,bz/l2,qx,qy,qz);qmul(t4,4,t4,0,A.Q,s*4+4);A.Q.set(t4.subarray(4,8),s*4+4);X[K]=sx+px*l1;X[K+1]=sy+py*l1;X[K+2]=sz+pz*l1;const fx=X[K]+qx*l2,fy=X[K+1]+qy*l2,fz=X[K+2]+qz*l2;X[T]+=fx-X[F];X[T+1]+=fy-X[F+1];X[T+2]+=fz-X[F+2];X[F]=fx;X[F+1]=fy;X[F+2]=fz}
 /* ліва кисть лишається на руків'ї, хоч би як змішалися пози */
 grip(A,X,w){const g=this.H.two,q=this.H.sw,o=t3,Q=A.Q;rotv(o,0,Q,32,...g.y);rotv(o,3,Q,32,...q.p);const ux=o[0],uy=o[1],uz=o[2],px=X[24]+o[3],py=X[25]+o[4],pz=X[26]+o[5];rotv(o,6,Q,48,...g.y);qbt(t4,0,o[6],o[7],o[8],ux,uy,uz);qmul(t4,4,t4,0,Q,48);qnl(Q,48,Q,48,t4,4,w);rotv(o,6,Q,48,...g.l);
  const sx=X[30],sy=X[31],sz=X[32],ax=X[33]-sx,ay=X[34]-sy,az=X[35]-sz,bx=X[36]-X[33],by=X[37]-X[34],bz=X[38]-X[35],l1=Math.hypot(ax,ay,az),l2=Math.hypot(bx,by,bz),tx=mix(X[36],px-ux*g.d-o[6],w)-sx,ty=mix(X[37],py-uy*g.d-o[7],w)-sy,tz=mix(X[38],pz-uz*g.d-o[8],w)-sz,L=Math.hypot(tx,ty,tz)||1,e=cl(L,Math.abs(l1-l2)+.02,(l1+l2)*.9995),vx=tx/L,vy=ty/L,vz=tz/L,c=cl((l1*l1+e*e-l2*l2)/(2*l1*e),-1,1),sn=Math.sqrt(1-c*c),d=ax*vx+(ay-.004)*vy+az*vz;let kx=ax-vx*d,ky=ay-.004-vy*d,kz=az-vz*d;const n=Math.hypot(kx,ky,kz)||1;kx/=n;ky/=n;kz/=n;const mx=vx*c+kx*sn,my=vy*c+ky*sn,mz=vz*c+kz*sn,qx=(vx*e-mx*l1)/l2,qy=(vy*e-my*l1)/l2,qz=(vz*e-mz*l1)/l2;
  qbt(t4,0,ax/l1,ay/l1,az/l1,mx,my,mz);qmul(t4,4,t4,0,Q,40);Q.set(t4.subarray(4,8),40);qbt(t4,0,bx/l2,by/l2,bz/l2,qx,qy,qz);qmul(t4,4,t4,0,Q,44);Q.set(t4.subarray(4,8),44);X[33]=sx+mx*l1;X[34]=sy+my*l1;X[35]=sz+mz*l1;X[36]=X[33]+qx*l2;X[37]=X[34]+qy*l2;X[38]=X[35]+qz*l2}
 /* ---- кадр ---- */
 step(i,dt,ext){const A=this.loco(i,dt),C=this.cf;let wa=0,wl=0;
  if(i.act){const a=i.act,o=this.b,full=a.full?1:1-ss(.12,.6,this.w);if(a.clip){let q=a.w,k=1;while(k<q.length-1&&q[k][0]<a.t)k++;const p=q[k-1],r=q[k],f=cl((a.t-p[0])/Math.max(1e-4,r[0]-p[0]));this.smp(o,a.clip,p[1]+(r[1]-p[1])*f);
     if(a.sub!==undefined){/* зсув тіла кліпу лишається в межах кроку */o.h[0]*=a.sub;o.h[2]*=a.sub}}else if(ext){ext(o);o.tw=0}
   wa=ss(0,a.fi??.07,a.t)*(1-ss(a.d-(a.fo??.16),a.d,a.t));if(a.hold)wa=ss(0,a.fi??.07,a.t);wl=wa*full;if(a.gl)this.part(o,this.g,[10,11,12],a.gl);this.mixp(A,A,o,wa,wl,wl)}
  // перехід від попередньої пози, коли дія змінилася на ходу
  if(i.cut){this.c.Q.set(this.last.Q);this.c.h.set(this.last.h);this.c.tw=this.last.tw;this.xf=0;this.xd=i.cut}if(this.xf<(this.xd||0)){this.xf+=dt;const q=1-ss(0,1,this.xf/this.xd);if(q>0)this.mixp(A,A,this.c,q)}
  this.last.Q.set(A.Q);this.last.h.set(A.h);this.last.tw=A.tw;
  // нахил у повороті й розгоні, поштовх від удару, погляд на ворога
  const up=UP;this.turn(A,up,1,0,0,i.pitch||0);this.turn(A,up,0,0,1,i.roll||0);if(i.look){const k=i.look;this.turn(A,[2,5,6,7,8,9,10,11,12],0,1,0,k*.16);this.turn(A,[3],0,1,0,k*.45);this.turn(A,[4],0,1,0,k*.85)}if(i.nod)this.turn(A,[3,4],1,0,0,i.nod);
  A.h[1]+=i.dy||0;const X=this.fk(A);if(!i.air)for(const s of[13,17]){const m=Math.min(X[s*3+7]-this.H.ank,X[s*3+10]-.032);if(m<-.001)this.knee(A,X,s,-m)}
  if(A.tw>.01&&i.arm!==0)this.grip(A,X,Math.min(1,A.tw*(i.arm??1)));
  this.wa=wa;this.cur=A;const D=this.D,P=this.P,W=this.W,mb=this.mb;for(let k=0;k<NB;k++){const j=mb[k];for(let q=0;q<4;q++)D[j*4+q]=A.Q[k*4+q];for(let q=0;q<3;q++)P[j*3+q]=X[k*3+q]}D[3]=1;P[0]=P[1]=P[2]=0;
  // дрібні кістки: наплічники йдуть за рукою наполовину, передпліччя скручується за кистю
  const id=this.id,put=(n,p)=>{const j=id[n],q=id[p];for(let k=0;k<4;k++)D[j*4+k]=D[q*4+k];rotv(t3,0,D,q*4,W[j*3]-W[q*3],W[j*3+1]-W[q*3+1],W[j*3+2]-W[q*3+2]);for(let k=0;k<3;k++)P[j*3+k]=P[q*3+k]+t3[k]};
  for(const s of'RL'){put('Pad'+s,'Mantle'+s);qnl(D,id['Pad'+s]*4,D,id['Chest']*4,D,id['Arm'+s]*4,C.pad);put('Twist'+s,'Fore'+s);{const f=id['Fore'+s]*4,h=id['Hand'+s]*4,j=id['Twist'+s]*4;qinv(t4,0,D,f);qmul(t4,4,t4,0,D,h);/* скрут довкола осі y */const sg=t4[7]<0?-1:1,l=Math.hypot(t4[5],t4[7])||1;let an=2*Math.atan2(t4[5]*sg/l,t4[7]*sg/l);qaa(t4,8,0,1,0,an*.5);qmul(t4,12,D,f,t4,8);D.set(t4.subarray(12,16),j)}put('Fingers'+s,'Hand'+s);put('Thumb'+s,'Hand'+s);put('Grip'+s,'Hand'+s)}put('Back','Chest');
  this.cloth(i,dt);return this}
 /* ---- тканина: ланцюги з вагою, що пам'ятають рух і не проходять крізь ноги ---- */
 cloth(i,dt){const D=this.D,P=this.P,id=this.id,C=this.cf,p0=this.pose,sn=Math.sin(i.a||0),cs=Math.cos(i.a||0),sc=i.sc||1;let dx=((p0.x-(i.x||0))*cs-(p0.z-(i.z||0))*sn)/sc,dz=((p0.x-(i.x||0))*sn+(p0.z-(i.z||0))*cs)/sc,da=(p0.a-(i.a||0));da=Math.atan2(Math.sin(da),Math.cos(da));if(p0.f||Math.hypot(dx,dz)>1.5||i.snap){dx=dz=da=0}p0.f=0;p0.x=i.x||0;p0.z=i.z||0;p0.a=i.a||0;dt=Math.min(dt,.05);const N=i.snap?24:dt>.019?2:1,h=i.snap?1/40:dt/N,ca=Math.cos(da*.8),sa=Math.sin(da*.8);dx*=.62;dz*=.62;this.wind+=dt;
  const caps=this.caps;caps.length=0;const seg=(a,b,r,e=0)=>{const A=id[a]*3,B=id[b]*3,o=[P[A],P[A+1],P[A+2],P[B],P[B+1],P[B+2],r,e];caps.push(o);return o},th=C.cap;const tR=seg('ThighR','CalfR',th[0]),tL=seg('ThighL','CalfL',th[0]),cR=seg('CalfR','FootR',th[1]),cL=seg('CalfL','FootL',th[1]);
  const to=seg('Hips','Chest',th[2],1),t2=seg('Chest','Neck',th[3],1),aR=seg('ArmR','ForeR',th[4],2),aL=seg('ArmL','ForeL',th[4],2);const q=t4,n=[0,0,0],g=i.snap?0:9.8*1.25;
  for(const c of this.ch){const M=c.m,Q=c.q,O=c.o,pj=c.p,r=c.b[0];rotv(t3,0,D,pj*4,this.W[r*3]-this.W[pj*3],this.W[r*3+1]-this.W[pj*3+1],this.W[r*3+2]-this.W[pj*3+2]);const rx=P[pj*3]+t3[0],ry=P[pj*3+1]+t3[1],rz=P[pj*3+2]+t3[2];
   if(dx||dz||da)for(let k=1;k<=M;k++)for(const A of[Q,O]){const x=A[k*3],z=A[k*3+2];A[k*3]=x*ca+z*sa+dx;A[k*3+2]=-x*sa+z*ca+dz}
   rotv(n,0,D,pj*4,...c.n0);{const l=Math.hypot(n[0],n[2])||1;n[0]/=l;n[1]=0;n[2]/=l}const hw=C.hw,stf=c.cape?C.kst:c.tail?.10:C.cst,dmp=c.cape?.90:.88,vm=(c.cape?3.4:4.5)*h;
   for(let s=0;s<N;s++){Q[0]=rx;Q[1]=ry;Q[2]=rz;const wv=(Math.sin(this.wind*1.7+c.r)*.5+Math.sin(this.wind*2.9+c.r*2.1)*.3)*(c.cape?.9:.4);
    for(let k=1;k<=M;k++){const a=k*3;let vx=Q[a]-O[a],vy=Q[a+1]-O[a+1],vz=Q[a+2]-O[a+2];const d=Math.pow(dmp,h*60),vl=Math.hypot(vx,vy,vz);if(vl>vm){const z=vm/vl;vx*=z;vy*=z;vz*=z}if(vy>0)vy*=.6;O[a]=Q[a];O[a+1]=Q[a+1];O[a+2]=Q[a+2];Q[a]+=vx*d+n[0]*wv*h*h*k/M;Q[a+1]+=vy*d-g*h*h;Q[a+2]+=vz*d+n[2]*wv*h*h*k/M;
     // тягнеться до своєї природної форми
     rotv(t3,0,D,pj*4,...c.d0[k-1]);const b=a-3,L=c.len[k-1],w=1-Math.pow(1-stf*(1-.45*(k-1)/M),h*60);Q[a]+=(Q[b]+t3[0]*L-Q[a])*w;Q[a+1]+=(Q[b+1]+t3[1]*L-Q[a+1])*w;Q[a+2]+=(Q[b+2]+t3[2]*L-Q[a+2])*w}
    for(let it=0;it<3;it++)for(let k=1;k<=M;k++){const a=k*3,b=a-3,L=c.len[k-1];
     for(const cp of caps){if(c.cape?cp[7]===0&&k<2:cp[7]!==0)continue;if(c.tail&&cp[7]!==1)continue;for(let z=0;z<2;z++){const u=z?.5:1,px=mix(Q[b],Q[a],u),py=mix(Q[b+1],Q[a+1],u),pz=mix(Q[b+2],Q[a+2],u),ex=cp[3]-cp[0],ey=cp[4]-cp[1],ez=cp[5]-cp[2];const tt=cl(((px-cp[0])*ex+(py-cp[1])*ey+(pz-cp[2])*ez)/(ex*ex+ey*ey+ez*ez)),qx=px-cp[0]-ex*tt,qy=py-cp[1]-ey*tt,qz=pz-cp[2]-ez*tt,en=qx*n[0]+qz*n[2],tx=qx-en*n[0],tz=qz-en*n[2],lt=Math.max(0,Math.hypot(tx,qy,tz)-hw),R=cp[6];if(lt>=R)continue;const nd=Math.sqrt(R*R-lt*lt)-en;if(nd>0){const f=z?nd*1.1:nd;Q[a]+=n[0]*f;Q[a+2]+=n[2]*f}}}
     if(c.cape&&!i.air){const top=ry-.10*k;if(Q[a+1]>top)Q[a+1]=top;const bd=(Q[a]-rx)*n[0]+(Q[a+2]-rz)*n[2];if(bd<-.02){Q[a]+=n[0]*(-.02-bd);Q[a+2]+=n[2]*(-.02-bd)}}if(Q[a+1]<.03)Q[a+1]=.03;const x=Q[a]-Q[b],y=Q[a+1]-Q[b+1],z=Q[a+2]-Q[b+2],l=L/(Math.sqrt(x*x+y*y+z*z)||1);Q[a]=Q[b]+x*l;Q[a+1]=Q[b+1]+y*l;Q[a+2]=Q[b+2]+z*l}}
   // у кістки
   let pr=pj;for(let k=0;k<M;k++){const j=c.b[k],a=k*3,L=c.len[k];rotv(t3,0,D,pr*4,0,-1,0);qbt(q,0,t3[0],t3[1],t3[2],(Q[a+3]-Q[a])/L,(Q[a+4]-Q[a+1])/L,(Q[a+5]-Q[a+2])/L);qmul(q,4,q,0,D,pr*4);D.set(q.subarray(4,8),j*4);P[j*3]=Q[a];P[j*3+1]=Q[a+1];P[j*3+2]=Q[a+2];pr=j}}}
 /* записати в кістки three.js */
 apply(B){const D=this.D,P=this.P,par=this.par,W=this.W;for(let i=0;i<this.n;i++){const p=par[i],b=B[i];if(p<0){b.quaternion.set(0,0,0,1);b.position.set(0,0,0);continue}qinv(t4,0,D,p*4);qmul(t4,4,t4,0,D,i*4);b.quaternion.set(t4[4],t4[5],t4[6],t4[7]);if(i===this.mb[0]||this.free?.[i]){rotv(t3,0,t4,0,P[i*3]-P[p*3],P[i*3+1]-P[p*3+1],P[i*3+2]-P[p*3+2]);b.position.set(t3[0],t3[1],t3[2])}}}
}
export const KMB=MB;
/* ---------- налаштування двох лицарів: w — [час дії, час кліпу], hit — мить удару ---------- */
const act=(clip,w,hit,tr,o={})=>{const a=w.map(q=>[q[0],q]);a.clip=clip;a.w=w;a.d=w.at(-1)[0];a.hit=hit;a.tr=tr||[9,9];return Object.assign(a,o)};
export const KCF={
 sw:{td:0,walk:1.726,run:4.366,sprint:5.39,wr:[1.9,3.5],sp:[5.6,7.4],gr:.45,gl:.25,pad:.50,cap:[.105,.085,.17,.17,.08],hw:.045,cst:.055,kst:.03,
  act:{cut:act('cut',[[0,0],[.205,.205],[.64,.66]],.205,[.13,.30]),back:act('back',[[0,0],[.19,.19],[.62,.64]],.19,[.11,.29]),chop:act('chop',[[0,0],[.82,.82]],.32,[.25,.42]),
   slam:act('slam',[[0,0],[.94,.94]],.335,[.26,.42],{full:1}),toss:act('toss',[[0,0],[.19,.195],[.68,.70]],.19,[.11,.30]),gore:act('gore',[[0,0],[.44,.44]],.05,[0,.16]),
   roll:act('roll',[[0,.10],[.06,.24],[.32,.88],[.48,1.10]],0,0,{full:1,fi:.04,fo:.12,air:1}),die:act('die',[[0,.05],[1.25,1.75],[1.55,2.36]],0,0,{full:1,hold:1,fi:.12}),
   pick:act('pick',[[0,.10],[.34,.80],[.60,1.20],[.96,2.15]],0,0,{full:1,fi:.12,fo:.2}),use:act('use',[[0,.30],[.30,.80],[.60,1.15],[.92,1.75]],0,0,{fi:.12,fo:.2})}},
 ew:{td:0,walk:1.881,run:3.959,sprint:5.725,wr:[1.9,3.5],sp:[5.6,7.4],gr:.45,gl:.92,pad:.48,cap:[.118,.10,.19,.20,.09],hw:.05,cst:.06,kst:.028,
  act:{cut:act('cut',[[0,0],[.74,.74]],.32,[.24,.42]),back:act('back',[[0,0],[.72,.72]],.29,[.20,.40]),over:act('over',[[0,0],[1.10,1.10]],.47,[.41,.55],{full:1}),slam:act('slam',[[0,0],[.90,.90]],.31,[.25,.40],{full:1}),
   claw:act('claw',[[0,0],[.82,.82]],.22,0,{fi:.06}),dashf:act('dashf',[[0,0],[.52,.52]],0,0,{full:1,fi:.05}),
   roll:act('roll',[[0,.10],[.06,.24],[.32,.88],[.48,1.10]],0,0,{full:1,fi:.04,fo:.12,air:1}),die:act('die',[[0,.05],[1.25,1.75],[1.55,2.36]],0,0,{full:1,hold:1,fi:.12}),
   pick:act('pick',[[0,.10],[.34,.80],[.60,1.20],[.96,2.15]],0,0,{full:1,fi:.12,fo:.2}),use:act('use',[[0,.30],[.30,.80],[.60,1.15],[.92,1.75]],0,0,{fi:.12,fo:.2})}}};
/* меч зберігається половиною: друга — дзеркало */
export function knightMir(T,p){const G=knightGeo(T,p),n=p.nv,m=p.I.length,P=new Float32Array(n*6),N=new Int8Array(n*8),U=new Uint16Array(n*4),I=new Uint16Array(m*2),t=new Int8Array(n*8);for(let i=0;i<n;i++){for(let q=0;q<3;q++){const z=q===2?-1:1;P[i*3+q]=p.P[i*3+q];P[(n+i)*3+q]=p.P[i*3+q]*z;N[i*4+q]=p.N[i*3+q];N[(n+i)*4+q]=p.N[i*3+q]*z;t[i*4+q]=p.T[i*4+q];t[(n+i)*4+q]=p.T[i*4+q]*z}t[i*4+3]=p.T[i*4+3];t[(n+i)*4+3]=-p.T[i*4+3];for(let q=0;q<2;q++)U[i*2+q]=U[(n+i)*2+q]=p.U[i*2+q]}for(let i=0;i<m;i+=3){I[i]=p.I[i];I[i+1]=p.I[i+1];I[i+2]=p.I[i+2];I[m+i]=p.I[i]+n;I[m+i+1]=p.I[i+2]+n;I[m+i+2]=p.I[i+1]+n}const at=(k,a,c,z)=>G.setAttribute(k,new T.BufferAttribute(a,c,z));at('position',P,3);at('normal',N,4,true);at('tangent',t,4,true);at('uv',U,2,true);G.setIndex(new T.BufferAttribute(I,1));G.computeBoundingBox();G.computeBoundingSphere();return G}
