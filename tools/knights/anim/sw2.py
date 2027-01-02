# sw2.py — дворучний меч: ключові пози, дуги клинка, обидві кисті на руків'ї
from kit import *
GPL=np.array([-.0458,-.0517,.0319]);DL=.235           # де лівий кулак тримає й на якій відстані від правого
def frame(B,E):
    y=nz(B);x=E-y*(E*y).sum(-1,keepdims=True);x=nz(x);return np.stack([x,y,np.cross(x,y)],-1)
def carryframe(B,E0):
    R=[frame(B[:1],E0[None])[0]]
    for i in range(1,len(B)):R.append(bt(B[i-1],B[i])@R[-1])
    return np.stack(R)
def ang(R,v):
    """кут напряму v довкола клинка в рамці R (0 — вісь x)"""
    l=ap(np.swapaxes(R,-1,-2),v);return np.arctan2(l[...,2],l[...,0])
def smooth(a,s,loop=0):
    r=int(3*s+1);w=np.exp(-.5*(np.arange(-r,r+1)/max(s,1e-6))**2);w/=w.sum();n=len(a);i=np.arange(n)
    if loop:m=n-1;o=sum(w[j+r]*a[(i+j)%m] for j in range(-r,r+1))
    else:o=sum(w[j+r]*a[np.clip(i+j,0,n-1)] for j in range(-r,r+1))
    return o
def assist(k,D,X,q,W,hi=.93,mx=22):
    """плече тягнеться за рукою"""
    m=I['Mantle'+q];S=X[:,I['Arm'+q]];d=W-S;L=np.linalg.norm(d,axis=1)/(k.a1[q]+k.a2[q]);a=S-X[:,m];ax=np.cross(a,d);s=np.linalg.norm(ax,axis=1);up=np.clip(d[:,1]/np.linalg.norm(d,axis=1),0,1);an=np.radians(mx)*np.clip(ss(hi-.22,hi+.1,L)+.55*up,0,1.1);R=v2m(nz(ax)*(an*np.clip(s/(np.linalg.norm(a,axis=1)*np.linalg.norm(d,axis=1)),0,1))[:,None]);D[:,m]=R@D[:,m];return k.fk(D,X[:,0])
def ikq(k,S,q,W,pole):
    """рука аналітично, довільна форма масивів: напрям передпліччя, осі передпліччя, розтяг"""
    L1,L2=k.a1[q],k.a2[q];d=W-S;l=np.linalg.norm(d,axis=-1);e=np.clip(l,abs(L1-L2)+.03,(L1+L2)*.995);u=d/l[...,None];c=np.clip((L1**2+e*e-L2**2)/(2*L1*e),-1,1);sn=np.sqrt(1-c*c);p=nz(pole-u*(pole*u).sum(-1,keepdims=True));a=u*c[...,None]+p*sn[...,None];b=nz(u*e[...,None]-a*L1);f=nz(b-a*(a*b).sum(-1,keepdims=True)+1e-9*p);h=np.cross(-a,f);return b,np.stack([h,-b,np.cross(h,-b)],-1),l/(L1+L2),a
RS=np.radians(np.arange(-180,180,5));SW=np.radians(np.array([-48,-32,-16,0,16,32,48]))
def wrist(Df,Dh):
    """згин і скрут кисті відносно передпліччя, градуси"""
    R=np.swapaxes(Df,-1,-2)@Dh;bend=np.degrees(np.arccos(np.clip(R[...,1,1],-1,1)));tw=np.degrees(2*np.arctan2(R[...,0,2]-R[...,2,0],1+R[...,0,0]+R[...,1,1]+R[...,2,2]));tw=(tw+180)%360-180;return bend,tw
def wcost(bend,tw,q):
    s=1 if q=='L' else -1;t=tw*s                                                 # + — долоня вниз (пронація)
    return (bend/42)**2+(np.maximum(bend-62,0)/14)**2+((t-10)/75)**2+(np.maximum(np.abs(t-5)-85,0)/16)**2
def grip(k,D,X,q,hand,Rs,pole,off,loop=0,r0=None,r1=None,soft=None,al=None,near=0,aim=0.):
    """найзручніший скрут кисті на руків'ї й винос ліктя: шлях за всіма кадрами одразу (Вітербі)"""
    n=len(D);S=X[:,I['Arm'+q]];nr,ns=len(RS),len(SW);Ry=np.stack([RY(np.degrees(-a)) for a in RS]);Dh=Rs[:,None]@Ry[None]@k.G.T                # n,nr,3,3
    W=hand[:,None]-ap(Dh,off);ax=nz(W-S[:,None]);V=(ax[:,:,None]*SW[:,None]) ;Rp=v2m(V);pl=np.broadcast_to(np.asarray(pole,float),S.shape);P=ap(Rp,pl[:,None,None]);b,Df,l,a=ikq(k,S[:,None,None],q,W[:,:,None],P);be,tw=wrist(Df,Dh[:,:,None]);C=wcost(be,tw,q)+(SW/.7)**2*.45+(np.maximum(l-.985,0)*60)**2
    # лікоть не заходить у тулуб і не стирчить над плечем
    el=S[:,None,None]+a*k.a1[q];cx=X[:,I['Chest']][:,None,None];C=C+np.maximum(el[...,1]-S[:,None,None,1]-.10,0)*14
    # права: лезо йде за кулаком, у розмаху — лезом уперед (меч двосічний, тому через пів оберту те саме); ліва: не прокручується довкола руків'я
    if al is not None:m=np.abs((RS[None]-np.broadcast_to(aim,(n,))[:,None]+np.pi/2)%np.pi-np.pi/2);C=C+(al[:,None]*(m/np.radians(24))**2)[:,:,None]
    if near:C=C+near*((np.abs(RS)/np.radians(70))**2)[None,:,None]
    dr=np.abs((RS[:,None]-RS[None]+np.pi)%(2*np.pi)-np.pi);Tr=(dr/np.radians(11))**2*.30+np.where(dr>np.radians(32),60,0);ds=np.abs(SW[:,None]-SW[None]);Ts=(ds/np.radians(16))**2*.35
    if r0 is not None:C[0]+=((np.abs((RS-r0+np.pi)%(2*np.pi)-np.pi)/np.radians(3.5))**2)[:,None]*5
    if r1 is not None:C[-1]+=((np.abs((RS-r1+np.pi)%(2*np.pi)-np.pi)/np.radians(3.5))**2)[:,None]*5
    if soft is not None:C[0]+=((np.abs((RS-soft+np.pi)%(2*np.pi)-np.pi)/np.radians(40))**2)[:,None]
    TT=(Tr[:,None,:,None]+Ts[None,:,None,:]).reshape(nr*ns,nr*ns).astype('f4')
    def run(C,tw):
        C=C.reshape(len(C),-1).astype('f4');tw=tw.reshape(len(C),-1).astype('f4');A=C[0].copy();B=[]
        for i in range(1,len(C)):
            M=A[:,None]+TT+((tw[i-1][:,None]-tw[i][None])/20.)**2*.8;j=M.argmin(0);A=M[j,np.arange(M.shape[1])]+C[i];B.append(j)
        q=int(A.argmin());P=[q]
        for j in B[::-1]:q=int(j[q]);P.append(q)
        P=np.array(P[::-1]);return P//ns,P%ns
    if loop:
        m=n-1;R,Q=run(np.concatenate([C[:-1]]*3),np.concatenate([tw[:-1]]*3));R,Q=R[m:2*m+1],Q[m:2*m+1];R[-1]=R[0];Q[-1]=Q[0]
    else:R,Q=run(C,tw)
    r=np.unwrap(RS[R]);r=r-2*np.pi*np.round(r[-1]/(2*np.pi));r=smooth(r,1.6,loop) if r0 is None and r1 is None else smooth(r,1.3,loop);s=smooth(SW[Q],1.8,loop)
    if loop:r[-1]=r[0];s[-1]=s[0]
    Dh=Rs@np.stack([RY(np.degrees(-a)) for a in r])@k.G.T;W=hand-ap(Dh,off);P=ap(v2m(nz(W-S)*s[:,None]),pl);l,f=k.arm(D,X,q,W,P,Dh);be,tw=wrist(D[:,I['Fore'+q]],D[:,I['Hand'+q]]);return r,dict(розтяг=round(float(l.max()),2),згин=int(be.max()),скрут=(int(tw.min()),int(tw.max())),_b=be.astype(int).tolist(),_t=tw.astype(int).tolist(),_r=np.degrees(r).astype(int).tolist(),_s=np.degrees(s).astype(int).tolist())
def torso(k,D,X,p):
    """точка в осях тулуба: (збоку, вперед) від осі хребта, осі"""
    a,b=X[:,I['Spine']],X[:,I['Chest']];u=b-a;L=np.linalg.norm(u,axis=1,keepdims=True);t=((p-a)*u).sum(1,keepdims=True)/L**2;t=np.clip(t,-.45,1.8);c=a+u*t;R=sl(D[:,I['Spine']],D[:,I['Chest']],np.clip(t[:,0],0,1));l=ap(np.swapaxes(R,-1,-2),p-c);return l,R
TOR=(.165,.142)                                                                  # півширина й півглибина тулуба
def clear(k,D,H,P,B,dl=DL,loop=0,pom=.345,two=1,tor=None,it=40,sg=1.5,show=0):
    """руків'я й кулаки не заходять у тулуб, а руки дістають: зсув і доворот меча, плавно в часі"""
    a0,b0=tor or TOR;X=k.fk(D,H);SR,SL=X[:,I['ArmR']],X[:,I['ArmL']];rR,rL=(k.a1['R']+k.a2['R'])*.96+.045,(k.a1['L']+k.a2['L'])*.96+.045;B=nz(B);T0,T1=P.copy(),P-B*dl;p0,p1=T0.copy(),T1.copy()
    def run(p0,p1,it,soft):
        for _ in range(it):
            p0=p0+(T0-p0)*soft;p1=p1+(T1-p1)*soft;u=p0-p1
            for w0,w1,f,cl in((.5,.95,-(pom-dl)/dl,.030),(.5,.95,0,.050),(1,.55,1.,.045)):
                p=p1+(p0-p1)*f if f<=0 else p0;l,R=torso(k,D,X,p);a,b=a0+cl,b0+cl;q=np.sqrt((l[:,0]/a)**2+(l[:,2]/b)**2);m=q<1;dx,dz=l[:,0]*.5,np.maximum(l[:,2],0)+.06;n=np.hypot(dx,dz);dx,dz=dx/n,dz/n
                # наскільки йти вздовж (dx,dz), щоб вийти на межу
                A=(dx/a)**2+(dz/b)**2;Bq=2*(l[:,0]*dx/a**2+l[:,2]*dz/b**2);C=q*q-1;s=np.where(m,(-Bq+np.sqrt(np.maximum(Bq*Bq-4*A*C,0)))/(2*A),0);d=ap(R,np.stack([dx*s,0*s,dz*s],1))*.8;p0=p0+d*w0;p1=p1+d*w1
            for S,r,z in((SR,rR,0),(SL,rL,1)):
                if z and not two:continue
                p=p1 if z else p0;v=p-S;n=np.linalg.norm(v,axis=1,keepdims=True);d=-v/n*np.maximum(n-r,0)
                if z:p1=p1+d*.9;p0=p0+d*.35
                else:p0=p0+d*.9;p1=p1+d*.35
            c=(p0+p1)/2;u=nz(p0-p1)*dl/2;p0,p1=c+u,c-u
        return p0,p1
    p0,p1=run(p0,p1,it,.05);d0,d1=smooth(p0-T0,sg,loop),smooth(p1-T1,sg,loop);p0,p1=run(T0+d0,T1+d1,14,.0);d0,d1=smooth(p0-T0,.8,loop),smooth(p1-T1,.8,loop);p0,p1=T0+d0,T1+d1
    if show:print('      зсув меча',round(float(np.linalg.norm(d0,axis=1).max()),3),'доворот°',int(np.degrees(np.arccos(np.clip((nz(p0-p1)*B).sum(1),-1,1))).max()))
    return p0,nz(p0-p1)
def hold(k,D,H,P,Rs,pR,pL,dl=DL,two=1,loop=0,rR=None,rL=None,soft=None,al=None):
    """меч: початок P, осі Rs; руки — IK. Повертає скрут меча в правій кисті (для гри); rR,rL — скрути в кінці"""
    X=k.fk(D,H);y=Rs[:,:,1];X=assist(k,D,X,'R',P);X=assist(k,D,X,'L',P-y*dl) if two else X
    aim=np.zeros(len(D))
    if not loop:
        Re=Rs;Rs=carryframe(Re[:,:,1],Re[0,:,0]);aim=ang(Rs,Re[:,:,0]);rR=None if rR is None else rR+aim[-1];soft=soft and (soft[0]+aim[0],soft[1])
    r,i=grip(k,D,X,'R',P,Rs,pR,k.gp,loop,None,rR,soft and soft[0],al=np.full(len(D),.01) if al is None else al,aim=aim);d=r-aim;inf=dict(R=i,r=float(d[-1]),лезо=int(np.degrees(np.abs((d+np.pi/2)%np.pi-np.pi/2)*(1 if al is None else (al>.5))).max()))
    Rs=Rs@np.stack([RY(np.degrees(-a)) for a in r])
    if two:q,i=grip(k,D,X,'L',P-y*dl,Rs,pL,GPL,loop,None,rL,soft and soft[1],near=.35);inf['L']=i;inf['q']=float(q[-1])
    return None,inf
def spline(t,V,x,tens=1.):
    """кубічний Ерміт; дотичні — зважені різниці, без перельотів на сталих ділянках"""
    t=np.asarray(t,float);V=np.asarray(V,float);V=V.reshape(len(t),-1);h=np.diff(t)[:,None];d=np.diff(V,axis=0)/h;m=np.zeros_like(V);m[1:-1]=(h[1:]*d[:-1]+h[:-1]*d[1:])/(h[1:]+h[:-1]);m[0]=m[-1]=0
    eq=(np.abs(d[:-1]).max(1)<1e-9)|(np.abs(d[1:]).max(1)<1e-9);m[1:-1][eq]=0;m*=tens;i=np.clip(np.searchsorted(t,x,'right')-1,0,len(t)-2);H=h[i];s=((x-t[i])[:,None])/H
    return (2*s**3-3*s*s+1)*V[i]+(s**3-2*s*s+s)*H*m[i]+(-2*s**3+3*s*s)*V[i+1]+(s**3-s*s)*H*m[i+1]
DEF=dict(R=(-.27,.98,.03),L=(.28,.98,.04),tR=(0,),tL=(0,),nL=(0,0,0),nR=(0,0,0),hip=(0,0,0),H=(0,0,0),C=(0,0,0),hd=(0,0,0),fL=(.10,0,8,0,0),fR=(-.10,0,-12,0,0),P=(0,1.1,.3),B=(0,1,0),E=(0,-.8,.6),eR=(-.6,-.8,-.2),eL=(.6,-.8,-.1),sh=(0,0))
def keyed(k,keys,fps=60,two=1,loop=0,edge=1.,dl=DL,tens=1.,**kw):
    """keys: [(t, поза)], поза доповнює попередню. hd — голова (поворот, нахил) у світі; f — стопа (x, z, поворот, висота, п'ята вгору°)"""
    K=[];c=dict(DEF)
    for t,p in keys:c={**c,**p};K.append((t,c))
    t=np.array([a for a,_ in K]);T=t[-1];n=int(round(T*fps))+1;x=np.linspace(0,T,n);S={q:spline(t,[c[q] for _,c in K],x,tens) for q in DEF};D=np.zeros((n,NB,3,3))
    eul=lambda a:np.stack([eu(*v) for v in a]);h=S['H'];C=S['C'];D[:,0]=eul(h);D[:,1]=eul(h*.45+C*.55);D[:,2]=eul(C);hd=S['hd'];D[:,3]=eul(C*.5+hd*.5);D[:,4]=eul(hd);
    for q in'RL':D[:,I['Mantle'+q]]=D[:,2];D[:,I['Arm'+q]]=D[:,2];D[:,I['Fore'+q]]=D[:,2];D[:,I['Hand'+q]]=D[:,2]
    Hp=k.w[0]+S['hip'];ank={}
    for q,s in(('R','fR'),('L','fL')):
        f=S[s];yw=np.stack([RY(a) for a in f[:,2]]);pit=np.stack([RX(a) for a in f[:,4]]);F=yw@pit;D[:,I['Foot'+q]]=F;D[:,I['Toe'+q]]=np.where((f[:,4]>0)[:,None,None],yw,F);o=k.off[I['Toe'+q]]
        # п'ята йде вгору довкола подушечки стопи
        base=np.stack([f[:,0],np.full(n,k.ank)+f[:,3],f[:,1]],1);b=base+ap(yw,o);ank[q]=np.where((f[:,4]>0)[:,None],b-ap(F,o),base);D[:,I['Thigh'+q]]=D[:,0];D[:,I['Calf'+q]]=D[:,0]
    kn={q:np.stack([.5*np.sin(np.radians(S[s][:,2]))+.35*np.sin(np.radians(h[:,0]))+(.10 if q=='L' else -.10),np.zeros(n),np.full(n,1.)],1) for q,s in(('R','fR'),('L','fL'))};kn={q:nz(v) for q,v in kn.items()};D=k.legs(D,Hp,ank,kn)
    def free(q,X):
        """рука без руків'я: зап'ясток у точці, кисть продовжує передпліччя"""
        W=S[q];X=assist(k,D,X,q,W);k.arm(D,X,q,W,S['e'+q]);nm=S['n'+q];ln=np.linalg.norm(nm,axis=1)
        if ln.max()>.01:                                                          # щит на передпліччі дивиться, куди треба
            F=D[:,I['Fore'+q]];l=ap(np.swapaxes(F,-1,-2),nm);an=np.clip(smooth(np.unwrap(np.arctan2(-l[:,2],l[:,0])),1.5,loop),-1.4,1.4)*ss(.01,.5,ln);D[:,I['Fore'+q]]=F@np.stack([RY(np.degrees(v)) for v in an])
        tw=S['t'+q][:,0];D[:,I['Hand'+q]]=D[:,I['Fore'+q]]@np.stack([RY(v) for v in tw]);return X
    fin=lambda r,inf,X:(inf.__setitem__('нога',round(max(float((np.linalg.norm(ank[q]-X[:,I['Thigh'+q]],axis=1)/k.leg).max()) for q in'RL'),2)),dict(D=D,H=Hp,d=T,l=loop,inf=inf,two=two>0))[1]
    if two<0:X=k.fk(D,Hp);X=free('R',X);X=free('L',X);return fin(None,{},k.fk(D,Hp))
    P,B=S['P'],nz(S['B']);P,B=clear(k,D,Hp,P,B,dl,loop,two=two,show=kw.pop('show',0),tor=kw.pop('tor',None),pom=kw.pop('pom',.345));tip=P+B*1.1;v=np.gradient(tip,x,axis=0);v=v-B*(v*B).sum(1,keepdims=True);sp=np.linalg.norm(v,axis=1);w=(ss(9.,18.,sp)*edge)[:,None];E=nz(S['E'])*(1-w)+nz(v)*w;E=smooth(E,1.2,loop);Rs=frame(B,E)
    r,inf=hold(k,D,Hp,P,Rs,S['eR'],S['eL'],dl,two,loop,al=.004+1.1*w[:,0],**kw)
    if not two:free('L',k.fk(D,Hp))
    return fin(r,inf,k.fk(D,Hp))
