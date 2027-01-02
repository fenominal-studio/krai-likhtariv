# loco.py — хода й біг: справжній рух людини, усереднений у чисту петлю, стопи стоять на землі
from kit import *
N=30
def cycle(k,name,K=6,clav=.75,sp=(5,5),amp={},lean=0,t0=None,t1=None,bounce=1.,sway=.8,hw=1.):
    b=Bvh(find(name));D,H,sc=ret(k,b,clav);a,e=0,len(D)
    if t0 is not None:a=int(t0/b.dt)
    if t1 is not None:e=int(t1/b.dt)
    D,H=D[a:e],H[a:e];d=H[-1]-H[0];D,H=turn(D,H,-np.degrees(np.arctan2(d[0],d[2])));X=k.fk(D,H);g=X[:,I['FootL'],2]-X[:,I['FootR'],2];t=np.arange(len(D))*b.dt;z=np.where(np.sign(g[:-1])!=np.sign(g[1:]))[0];z=z[np.r_[True,np.diff(z)*b.dt>.12]]
    zt=np.array([t[i]+b.dt*abs(g[i])/(abs(g[i])+abs(g[i+1])) for i in z]);P=np.polyfit(np.arange(len(zt)),zt,1);T=2*P[0];p0=P[1] if g[z[0]+1]>0 else P[1]-P[0];ph=(t-p0)/T   # фаза 0 — ліва нога минає праву, йдучи вперед
    v=np.polyfit(t,H[:,2],1)[0];Hr=np.stack([H[:,0]-np.polyval(np.polyfit(t,H[:,0],1),t),H[:,1],H[:,2]-np.polyval(np.polyfit(t,H[:,2],1),t)],1)
    A=lambda x:np.concatenate([np.ones((len(x),1))]+[f(2*np.pi*(j+1)*x)[:,None] for j in range(K) for f in(np.cos,np.sin)],1);Dm=mirror(D);al=np.concatenate([D,Dm]);M=np.stack([mean(al[:,i]) for i in range(NB)]);V=m2v(np.swapaxes(M,-1,-2)@al).reshape(len(al),-1);x=np.r_[ph,ph+.5];C,*_=np.linalg.lstsq(A(x),V,rcond=None);Ch,*_=np.linalg.lstsq(A(x),np.r_[Hr,Hr*[-1,1,1]],rcond=None)
    u=np.linspace(0,1,N+1);VV=(A(u)@C).reshape(N+1,NB,3)
    for m,s in amp.items():
        for i in([I[m]] if m in I else [I[m+'R'],I[m+'L']]):VV[:,i]*=s
    D=M@v2m(VV);H=A(u)@Ch;H[:,0]*=sway;H[:,1]=H[:,1].mean()+(H[:,1]-H[:,1].mean())*bounce
    return dict(D=D,H=H,T=T,L=v*T,u=u,v=v,src=name)
def spread(D,a):
    D=D.copy();C=D[:,I['Chest']]
    for q,sg,w in(('R',-1,a[0]),('L',1,a[1])):
        R=v2m(C[:,:,2]*np.radians(w)*sg)
        for m in('Arm','Fore','Hand'):D[:,I[m+q]]=R@D[:,I[m+q]]
    return D
def bend(D,lean,parts=(('Hips',.35),('Spine',.7))):
    """нахил тулуба вперед; голова лишається рівно"""
    D=D.copy()
    for m,w in parts:D[:,I[m]]=RX(lean*w)@D[:,I[m]]
    for m in('Chest','MantleR','ArmR','ForeR','HandR','MantleL','ArmL','ForeL','HandL'):D[:,I[m]]=RX(lean)@D[:,I[m]]
    D[:,I['Neck']]=RX(lean*.6)@D[:,I['Neck']];D[:,I['Head']]=RX(lean*.15)@D[:,I['Head']];return D
def gs(a,s):
    """згладити замкнений ряд (останній відлік = перший)"""
    b=a[:-1];n=len(b);r=int(3*s+1);w=np.exp(-.5*(np.arange(-r,r+1)/s)**2);w/=w.sum();o=sum(w[i+r]*np.roll(b,i,0) for i in range(-r,r+1));return np.concatenate([o,o[:1]])
def plant(k,c,toe=.032,lo=.012,hi=.05,rest=1.,st=None,lift=0):
    D,H,u,L=c['D'].copy(),c['H'].copy(),c['u'],c['L'];ot=k.off[I['ToeR']];hl=np.array([0,-k.ank,-.05]);inf={}
    # нахил стопи: посередині опори вона пласка
    for q in'RL':
        X=k.fk(D,H);F=D[:,I['Foot'+q]];low=X[:,I['Foot'+q],1];z=X[:,I['Foot'+q],2]-X[:,0,2];i=np.argmin(low+.15*abs(z)+(np.abs(z)>.12)*9);f=F[i];p=np.arcsin(np.clip(-f[1,2],-1,1));D[:,I['Foot'+q]]=F@RX(-np.degrees(p))
    X=k.fk(D,H);pts={};
    for q in'RL':F=D[:,I['Foot'+q]];A=X[:,I['Foot'+q]];of=k.off[I['Toe'+q]];pts[q]=(A,A+ap(F,of),A+ap(F,hl))
    lw={q:np.minimum(p[1][:,1]-toe,p[2][:,1]) for q,p in pts.items()};H[:,1]-=min(l.min() for l in lw.values())*rest
    sh=min(l.min() for l in lw.values())*rest;ank={}
    for q in'RL':
        A,B,hE=[p.copy() for p in pts[q]];
        for p in(A,B,hE):p[:,1]-=sh
        l=np.minimum(B[:,1]-toe,hE[:,1]);zw=B[:,2]+L*u;n=N;l_=l[:-1];c0=int(np.argmin(l_+.0));
        # опора: суцільний проміжок довкола найнижчої точки
        on=l_<hi;a=c0
        while on[(a-1)%n] and c0-a<n*.45:a-=1
        e=c0
        while on[(e+1)%n] and e-c0<n*.45:e+=1
        idx=np.arange(a,e+1);zz=B[:-1,2][idx%n]+L*(idx/n);w0=1-ss(lo,hi,l_[idx%n]);zc=(zz*w0).sum()/w0.sum();dz=np.zeros(n);dy=np.zeros(n);w=np.zeros(n)
        for j,i in enumerate(idx):w[i%n]=w0[j];dz[i%n]=(zc-zz[j])*w0[j];dy[i%n]=-l_[i%n]*w0[j]
        dy=np.where(l_+dy<0,-l_,dy);dz=gs(np.r_[dz,dz[0]],.8);dy=gs(np.r_[dy,dy[0]],.8);w=gs(np.r_[w,w[0]],.8)
        A[:,1]+=dy;A[:,2]+=dz;F=D[:,I['Foot'+q]];
        low=np.minimum(A[:,1]+ap(F,k.off[I['Toe'+q]])[:,1]-toe,A[:,1]+ap(F,hl)[:,1]);A[:,1]+=np.maximum(0,-low)
        ank[q]=A;yaw=np.arctan2(F[:,0,2],F[:,2,2]);fl=RY(0)@np.stack([RY(np.degrees(y)) for y in yaw]);up=ss(0,.25,-F[:,1,2]);heel=ss(.01,.06,hE[:,1]+dy);D[:,I['Toe'+q]]=sl(F,fl,np.clip(w*heel,0,1)*.9)
        inf[q]=dict(опора=round(float((l_<.03).mean()),2),від=round(a/n,2),до=round(e/n,2),ковз=round(float(abs(dz).max()),3))
    D=k.legs(D,H,ank);X=k.fk(D,H);ex=max(np.linalg.norm(ank[q]-X[:,I['Thigh'+q]],axis=1).max()/k.leg for q in'RL');c=dict(c,D=D,H=H,ank=ank,inf=inf,ex=round(ex,3));return c
def strike(k,c,q='R'):
    """фаза, коли стопа торкається землі"""
    return c['inf'][q]['від']
def roll(c,s):
    """зсунути початок петлі на s"""
    n=N;j=int(round(s*n))%n;f=lambda a:np.concatenate([np.roll(a[:-1],-j,0),np.roll(a[:-1],-j,0)[:1]]);return dict(c,D=f(c['D']),H=f(c['H']))
