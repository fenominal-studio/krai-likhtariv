# розрізати місця, де тканина приросла до ноги, руки чи іншої тканини, і залатати обидва боки
import sys;sys.path.insert(0,'/home/claude/dk')
import numpy as np,json,shot,ks,rigs,skin,split as S,cutlib,shutil,os
from scipy.spatial import cKDTree
n=sys.argv[1]
POS=[('t=>({cb:1,aw:1})',[.2,.8]),('t=>({cb:0,aw:0})',[.5]),('t=>({v:5.8,cb:1,aw:1})',[.5,.65,.8,.95,1.1,1.25]),('t=>({v:5.8,cb:0,aw:0})',[.6,.75,.9,1.05,1.2,1.35]),('t=>({v:1.5,cb:0,aw:0})',[.5,.9])]+[(ks.at(a),t) for a,t in((('cut',[.1,.16,.22,.4]),('back',[.1,.2,.4]),('chop',[.08,.16,.3,.5]),('slam',[.16,.25,.3,.5]),('roll',[.1,.2,.3]),('toss',[.1,.2,.3]),('die',[.5,.8,1.2])) if n=='sw' else (('cut',[.1,.16,.25,.33,.5]),('back',[.1,.2,.3,.5]),('over',[.12,.24,.38,.5]),('slam',[.1,.2,.25,.5]),('claw',[.1,.22,.4]),('dashf',[.1,.3]),('die',[.5,.8,1.2]),('roll',[.1,.2,.3])))]
async def J(pg):
    await pg.evaluate('n=>A.load(n)',n);O={}
    for fn,ts in POS:
        for t in ts:
            r=await pg.evaluate("""([fn,t])=>{A.strip(fn,[t],[0,0,5,1],64,64);const k=A.k;k.g.updateMatrixWorld(true);const g=k.me.geometry,P=g.attributes.position,I=g.index.array,n=P.count,v=new T.Vector3(),X=new Float32Array(n*3);k.me.skeleton.update();for(let i=0;i<n;i++){v.fromBufferAttribute(P,i);k.me.applyBoneTransform(i,v);X[i*3]=v.x;X[i*3+1]=v.y;X[i*3+2]=v.z}const R=[];for(let f=0;f<I.length;f+=3){let m=0;for(let e=0;e<3;e++){const a=I[f+e],b=I[f+(e+1)%3],l0=Math.hypot(P.getX(a)-P.getX(b),P.getY(a)-P.getY(b),P.getZ(a)-P.getZ(b)),l=Math.hypot(X[a*3]-X[b*3],X[a*3+1]-X[b*3+1],X[a*3+2]-X[b*3+2]);if(l>l0*1.7)m=Math.max(m,l-l0)}if(m>.045)R.push([f/3,m])}return R}""",[fn,t])
            for f,m in r:O[f]=max(O.get(f,0),m)
    P=await pg.evaluate("()=>[Array.from(A.k.me.geometry.attributes.position.array),Array.from(A.k.me.geometry.index.array)]");return O,np.array(P[0]).reshape(-1,3),np.array(P[1]).reshape(-1,3)
O,P,I=shot.run(J,page='k.html');p0=f'g/{n}_low0.npz'
if not os.path.exists(p0):shutil.copy(f'g/{n}_low.npz',p0)
d=np.load(f'g/{n}_low.npz');V,F=d['V'],d['F'];Q,c,k=rigs.toM(n);ix=cKDTree(rigs.conv(n,V)).query(P)[1];key={tuple(sorted(f)):i for i,f in enumerate(F.tolist())};bad=np.zeros(len(F));
for t,m in O.items():
    i=key.get(tuple(sorted(ix[I[t]].tolist())));
    if i is not None:bad[i]=max(bad[i],m)
s=getattr(skin,'build_'+n)();names=sorted(s.w);W=np.stack([s.w[b] for b in names],1)
def grp(b):
    if b[0]=='k' and b[1].isdigit():return 'плащ'
    if b[:2] in('cS','cT'):return b[:2]
    if b[0]=='c':return 'спідниця:'+(b.split('_')[0][:2] if n=='sw' else ('1' if b[:2]=='c4' else '0'))
    if b[:5]=='Thigh' or b[:4] in('Calf','Foot','Toe'+b[-1]):return 'нога'+b[-1]
    if b[:3]=='Toe':return 'нога'+b[-1]
    if b[:3] in('Arm','For','Twi','Han'):return 'рука'+b[-1]
    return 'тіло'
gs=sorted({grp(b) for b in names});Gm=np.stack([W[:,[i for i,b in enumerate(names) if grp(b)==g]].sum(1) for g in gs],1);lab=Gm.argmax(1);L=np.array(gs)[lab];T=L[F]
def clash(a):
    u=set(a)
    if len(u)<2:return False
    cloth=[x for x in u if x=='плащ' or x.startswith('спідниця') or x in('cS','cT')]
    if not cloth:return ('рукаR' in u or 'рукаL' in u) and ('ногаR' in u or 'ногаL' in u)
    o=u-set(cloth);return len(cloth)>1 or any(x!='тіло' for x in o)
cl=np.array([clash(t) for t in T.tolist()]);cut=(bad>.045)&cl;print(n,'розтягнутих',(bad>.045).sum(),'зрощених',cl.sum(),'ріжемо',cut.sum())
# прихопити сусідні мішані трикутники, щоб не лишилось ниток
for _ in range(2):
    vs=np.zeros(len(V),bool);vs[F[cut].ravel()]=True;cut|=cl&vs[F].any(1)
print('з сусідами',cut.sum());from collections import Counter;print(Counter(tuple(sorted(set(t))) for t in T[cut].tolist()).most_common(8))
F1=F[~cut];l,kk=cutlib.comps(V,F1);cn=np.bincount(l,minlength=kk);keep=cn[l]>=24;print('уламків прибрано',(~keep).sum(),'частин',(cn>=24).sum());F1=F1[keep];v,f,mask,info=S.fill(V.astype('f4'),F1.astype('i4'));u,i=np.unique(f,return_inverse=True);v,f=v[u],i.reshape(-1,3).astype('i4');np.savez(f'g/{n}_low.npz',V=v,F=f);print('латок',len(info),'трикутників',len(f),'відкритих ребер',len(S.bedges(f)))
