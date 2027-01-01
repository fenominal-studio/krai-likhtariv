# pack.py — лицар у файл гри: сітка, скелет, ваги, ланцюги тканини, рухи, фарба
import numpy as np,json,struct,gzip,sys,rigs,mot,skin,clips
from rigs import fr,nz
B29=[('Root',None),('Hips','Root'),('Spine','Hips'),('Chest','Spine'),('Neck','Chest'),('Head','Neck')]
for q in'RL':
    B29+=[('Mantle'+q,'Chest'),('Arm'+q,'Mantle'+q),('Fore'+q,'Arm'+q),('Hand'+q,'Fore'+q),('Fingers'+q,'Hand'+q),('Thumb'+q,'Hand'+q),('Grip'+q,'Hand'+q),('Thigh'+q,'Hips'),('Calf'+q,'Thigh'+q),('Foot'+q,'Calf'+q),('Toe'+q,'Foot'+q)]
B29+=[('Back','Chest')]
ORD='Root,Hips,Spine,Chest,Neck,Head,MantleR,ArmR,ForeR,HandR,FingersR,ThumbR,GripR,ThighR,CalfR,FootR,ToeR,MantleL,ArmL,ForeL,HandL,FingersL,ThumbL,GripL,ThighL,CalfL,FootL,ToeL,Back'.split(',')
assert [b for b,_ in B29]==ORD
class Bin:
    def __init__(s):s.b=bytearray()
    def raw(s,a):
        while len(s.b)%4:s.b.append(0)
        o=len(s.b);s.b+=a.tobytes() if isinstance(a,np.ndarray) else a;return o
    def d16(s,a,wrap=True):
        """цілі: різниця сусідів, окремо молодші й старші байти — краще стискається"""
        a=np.asarray(a).astype('i8').reshape(len(a),-1);d=np.diff(a,axis=0,prepend=0).T.ravel()&0xffff;return s.raw(np.concatenate([(d&255).astype('u1'),(d>>8).astype('u1')]))
    def d8(s,a):a=np.asarray(a).astype('i8').reshape(len(a),-1);d=np.diff(a,axis=0,prepend=0).T.ravel()&0xff;return s.raw(d.astype('u1'))
def order(F,nv):
    """порядок трикутників і вершин — щоб відеокарта менше рахувала, а файл краще стискався"""
    import heapq
    nb=[[] for _ in range(nv)]
    for t,f in enumerate(F):
        for v in f:nb[v].append(t)
    use=np.zeros(len(F),bool);age=np.full(nv,-99);left=np.array([len(x) for x in nb]);out=[];clock=0;stack=[];nxt=0;cur=None
    while len(out)<len(F):
        best=-1;bs=-1
        cand=set()
        for v in stack[-24:]:
            for t in nb[v]:
                if not use[t]:cand.add(t)
        for t in cand:
            sc=sum((1. if clock-age[v]<20 else 0)+1.5/max(1,left[v]) for v in F[t])
            if sc>bs:bs=sc;best=t
        if best<0:
            while use[nxt]:nxt+=1
            best=nxt
        use[best]=True;out.append(best)
        for v in F[best]:
            left[v]-=1
            if clock-age[v]>=20:clock+=1;age[v]=clock
            stack.append(v)
        if len(stack)>200:stack=stack[-60:]
    F2=F[out];u,i=np.unique(F2.ravel(),return_index=True);seq=u[np.argsort(i)];mp=np.full(nv,-1);mp[seq]=np.arange(len(seq));return mp[F2],seq
def rig(n,s):
    r=mot.Ret(n);N=[b for b,_ in B29];par=[p for _,p in B29];P=dict(r.P);A=dict(r.A);J=rigs.R_[n]['J'];cv=lambda p:rigs.conv(n,p)
    for q in'RL':P['Fingers'+q]=cv(J['HandEnd'+q]);P['Thumb'+q]=cv(J['Hand'+q]*.5+J['HandEnd'+q]*.5);P['Grip'+q]=cv(rigs.R_[n]['grip']) if q=='R' else cv(J['HandEndL'])
    P['Back']=P['Chest']
    for b in N:
        if b not in A:A[b]=A['Hand'+b[-1]] if b[:4] in('Fing','Thum','Grip') else A['Chest'] if b=='Back' else np.eye(3)
    for q in'RL':
        for b,p in(('Pad','Mantle'),('Twist','Fore')):N.append(b+q);par.append(p+q)
    Q,c,k=rigs.toM(n);ch=[]
    W={'Root':np.zeros(3)}
    for b in mot.MB:W[b]=r.W[b]
    for b,p in zip(N,par):
        if b not in W:W[b]=W[p]+A[p]@(P[b]-P[p])
    ctr=cv(np.array([skin.CF[n]['ctr'][0],0,skin.CF[n]['ctr'][1]]))
    for nm,c_ in s.ch.items():
        nd=np.array([cv(p) for p in c_['nodes']]);pr=c_['par'];K=c_['N'];Ap=A[pr];root=W[pr]+Ap@(nd[0]-P[pr]);cape='cape' in c_;L=np.linalg.norm(np.diff(nd,axis=0),axis=1);seg=np.diff(nd,axis=0)/L[:,None];tot=nz(nd[-1]-nd[0])
        if cape:nr=np.array([Q@v for v in c_['nr']]);n0=nz(nz((Ap@nr[0])*[1,0,1])*[.55,0,1]+[0,0,-.6])
        elif pr=='Chest':nr=np.repeat((nz((nd[0]-P['Chest'])*[0,0,1])[None]),K+1,0);n0=nz(Ap@nr[0]*[1,0,1])
        else:nr=np.array([nz((p-ctr)*[1,0,1]) for p in nd]);nr=np.repeat(nz(nr[:3].mean(0))[None],K+1,0);n0=nz(Ap@nr[0]*[1,0,1])
        o=dict(nm=nm,par=pr,b=[],len=[round(float(x),4) for x in L],n0=n0.round(4).tolist(),d0=[]);p=pr;w=root
        for i in range(K):
            b=f'{nm}{i}';N.append(b);par.append(p);o['b'].append(len(N)-1);nn=nr[min(i,K)]*.5+nr[min(i+1,K)]*.5;Bf=fr(-seg[i],nn);Tf=fr([0,1,0],n0);A[b]=Tf@Bf.T;P[b]=nd[i];W[b]=w.copy();w=w+[0,-L[i],0];p=b
            if cape:
                si=c_['cape']-.5;d=nz([si*(.34,.26,.18,.12)[i],-1,-((.20,.16,.10,.08)[i]+max(0,si)*(.50,.30,.10,.0)[i])])
            else:d=nz(Ap@(seg[i]*.5+tot*.5)*[1,1,1]+[0,-.25,0]);
            o['d0'].append(np.round(d,4).tolist())
        o['cape']=int(cape);o['tail']=int(pr=='Chest' and not cape);ch.append(o)
    ib=np.zeros((len(N),16),'f4')
    for i,b in enumerate(N):M=np.eye(4);M[:3,:3]=A[b];M[:3,3]=-A[b]@P[b];ib[i]=M.T.ravel()
    return r,N,[-1 if p is None else N.index(p) for p in par],W,A,P,ib,ch
def build(n,tex=None,out=None):
    s=getattr(skin,'build_'+n)();s.finish(2);r,N,par,W,A,P,ib,ch=rig(n,s);z=Bin();Q,c,k=rigs.toM(n)
    import os
    g=np.load(f'g/{n}_body_a.npz');vm=g['vmap'];Jx,Wx=skin.top4(s.W,s.nm,N);F,seq=order(g['F'],len(g['V']));V=rigs.conv(n,g['V'])[seq];Nr=(g['N']@Q.T)[seq];U=g['UV'][seq];Jx,Wx=Jx[vm][seq],Wx[vm][seq];T4=g['T'][seq];T3=T4[:,:3]@Q.T
    sc=float(abs(V).max()/32000);H=dict(name=n,n=N,b=par,t=[np.round((W[b]-(W[N[p]] if p>=0 else 0)),5).tolist() for b,p in zip(N,par)],s=sc,nv=len(V),ni=F.size)
    H['P']=z.d16(np.round(V/sc));H['N']=z.d8(np.round(Nr*126));H['T']=z.d8(np.round(np.c_[T3*126,T4[:,3]*126]));H['U']=z.d16(np.round(U*65535).astype('i8')&0xffff);H['I']=z.d16(F.ravel());H['J']=z.d8(Jx);H['W']=z.d8(Wx);H['ib']=z.raw(ib);H['ch']=ch;H['mb']=[N.index(b) for b in mot.MB]
    # меч і щит
    def part(a,f):
        F,seq=order(a['F'],len(a['V']));V,Nn,U,T_=a['V'][seq],a['N'][seq],a['UV'][seq],a['T'][seq];V,Nn,T3=f(V,True),f(Nn,False),f(T_[:,:3],False);sc=float(abs(V).max()/32000);return dict(nv=len(V),ni=F.size,s=sc,P=z.d16(np.round(V/sc)),N=z.d8(np.round(Nn*126)),T=z.d8(np.round(np.c_[T3*126,T_[:,3]*126])),U=z.d16(np.round(U*65535).astype('i8')&0xffff),I=z.d16(F.ravel())),V
    ks=k*(.86 if n=='ew' else 1.);a=dict(np.load(f'g/{n}_sword_a.npz'));e=lambda X,p:np.stack([-X[:,1],X[:,0]+(.655 if p else 0),X[:,2]],1)*(ks if p else 1);H['sw'],Vs=part(a,e);H['sw']['y']=[round(float(Vs[:,1].min()),3),round(float(Vs[:,1].max()),3)];t=np.radians(rigs.R_[n]['handR']['tilt']);cs,sn=np.cos(t),np.sin(t);G=np.array([[0,0,-1],[-cs,-sn,0],[-sn,cs,0]],float);H['sw']['q']=np.round(mot.m2q(G),5).tolist();H['sw']['p']=np.round(A['HandR']@(P['GripR']-P['HandR']),4).tolist()
    if n=='ew':
        a=dict(np.load('g/ew_shield_a.npz'));q=np.load('g/ew_shl.npz');print('щит: орієнтація',np.linalg.det(q['R']).round(2));e=lambda X,p:X*(k if p else 1);H['sh'],_=part(a,e);fist=(rigs.R_['ew']['J']['HandEndL']-q['c0'])@q['R'].T*k;H['sh']['g']=np.round(fist,4).tolist();print('кулак у щиті',fist.round(3))
    # рухи
    b=getattr(clips,n)();H['cl']={}
    for nm,v in b.out.items():
        q=mot.m2q(v['D']);q=q*np.where(q[...,3:]<0,-1,1);f=len(q);H['cl'][nm]=dict(f=f,d=round(v.get('d',(f-1)/30),4),l=v['loop'],q=z.d16(np.round(q[...,:3].reshape(f,-1)*32000)),h=z.d16(np.round(v['H']*8000)),**{x:v[x] for x in v if x not in('D','H','loop','fps','d')})
    H['ank']=round(r.ank,4);H['k']=round(r.k,4)
    if tex:
        for kk,pth in tex.items():d=open(pth,'rb').read();H[kk]=[z.raw(d),len(d)]
    h=json.dumps(H,ensure_ascii=False,separators=(',',':')).encode();h+=b' '*(-(len(h)+4)%4);raw=struct.pack('<I',len(h))+h+bytes(z.b);d=gzip.compress(raw,9,mtime=0);open(out or f'web/{n}.kn.gz','wb').write(d);print(n,'кісток',len(N),'трикутників',F.size//3,'вершин',len(V),'файл',len(d)//1024,'КБ','заголовок',len(h)//1024,'КБ');return H,s
if __name__=='__main__':
    for n in sys.argv[1:]:build(n)
