# skin.py — ваги лицарів: кінцівки за відстанню всередині тіла, обладунок цілими пластинами, тканина на ланцюгах
import numpy as np,wl,rigs,split as S,sys,bake
from wl import ss
def seg(P,a,b,cl=True):
    t=((P-a)@(b-a))/((b-a)@(b-a));t2=np.clip(t,0,1) if cl else t;return np.linalg.norm(P-a-(b-a)*t2[:,None],axis=1),t
nz=rigs.nz
CF={
 'sw':dict(spine=(.165,.045),chest=(.285,.05),neck=(.625,.035),head=(.70,.03),rE=.045,rK=.05,rW=.018,rA=.03,pad=(.058,.078),padend=.62,ctr=(.2,-.22),legr=(.098,.118),legy=-.04,
   panels=[('F',[0]),('R',[-75,-125]),('B',[178]),('L',[82,126])],top=.135),
 'ew':dict(spine=(.165,.045),chest=(.30,.05),neck=(.63,.035),head=(.715,.03),rE=.045,rK=.05,rW=.018,rA=.03,pad=(.062,.082),padend=.62,ctr=(-.145,.0),legr=(.098,.118),legy=-.04,panels=[],top=.1)}
class Skin:
    def __init__(s,n,pre='g/'):
        s.n=n;d=np.load(f'{pre}{n}_low.npz');s.V,s.F=d['V'].astype(float),d['F'];s.N=S.vnorm(d['V'],d['F']);s.J=rigs.R_[n]['J'];s.C=CF[n];s.A=wl.adj(s.F,len(s.V));s.names=[];s.w={};s.vol=wl.Vol(n)
    def base(s):
        """частки тулуба, рук і ніг"""
        V,J,C,vol=s.V,s.J,s.C,s.vol;at=lambda g:vol.at(vol.dist(g),V,s.N)
        dt=at([(J['Hips'],J['Neck']),(J['Hips'],J['ThighR']),(J['Hips'],J['ThighL'])]);dh=at([(J['Neck'],J['HeadEnd'])]);da={q:at([(J['Arm'+q],J['Fore'+q]),(J['Fore'+q],J['Hand'+q]),(J['Hand'+q],J['HandEnd'+q])]) for q in'RL'};dl={q:at([(J['Thigh'+q]+(J['Calf'+q]-J['Thigh'+q])*.25,J['Calf'+q]),(J['Calf'+q],J['Foot'+q]),(J['Foot'+q],J['ToeEnd'+q])]) for q in'RL'};s.da,s.dl,s.dt=da,dl,dt
        w={};y=V[:,1];n=len(V);ld=np.minimum(da['R'],da['L'])
        body=np.minimum(dt,dh);arm={q:ss(-.030,.045,body-da[q]-.012) for q in'RL'}
        # руку від плеча вниз веде сама рука
        for q in'RL':
            S_,E,H,HE=J['Arm'+q],J['Fore'+q],J['Hand'+q],J['HandEnd'+q];u=nz(E-S_);f=nz(H-E);sh=(V-S_)@u;o=da['L' if q=='R' else 'R'];arm[q]=np.where((da[q]<o)&(y>-.2),arm[q],0);far=da[q]>.5;arm[q][far]=0
            arm[q]=np.maximum(arm[q]*ss(-.10,.02,sh),0)
            a=arm[q];nE=nz(u+f);h_=nz(HE-H);nH=nz(f+h_);we=ss(-C['rE'],C['rE'],(V-E)@nE);wh=ss(-C['rW'],C['rW'],(V-H)@nH);we=np.maximum(we,wh);_,t=seg(V,E,H,False);tw=np.clip((t-.12)/.80,0,1)*(1-wh)*we
            w['Hand'+q]=a*wh;w['Twist'+q]=a*tw*.95;w['Fore'+q]=a*(we*(1-wh)-tw*.95).clip(0);w['Arm'+q]=a*(1-we)
        rest=1-arm['R']-arm['L']
        # ноги
        cx=J['Hips'][0];side=(V-J['Hips'])@nz(J['ThighL']-J['ThighR'])
        for q,sg in(('R',-1),('L',1)):
            T,K,A_,B,BE=J['Thigh'+q],J['Calf'+q],J['Foot'+q],J['Toe'+q],J['ToeEnd'+q];u=nz(K-T);f=nz(A_-K);d=(V-T)@u
            g=ss(-.065,.055,d+.25*np.abs((V-T)@nz(np.cross(u,[0,0,1])))*0);r_,_=seg(V,T,K);g=g*np.where(y>C['legy'],1-ss(*C['legr'],r_),1.);lr=ss(-.012,.012,side*sg);g=g*np.where(y>-.25,lr,(dl[q]<dl['L' if q=='R' else 'R'])*1.)*(rest>0)
            nK=nz(u+f);wk=ss(-C['rK'],C['rK'],(V-K)@nK);fa=ss(-C['rA'],C['rA'],(V-A_)@nz(f+[0,-.6,0]+.0*(B-A_)));hd=nz((B-A_)*[1,0,1]);ft=np.maximum(fa,ss(.02,.055,(V-A_)@hd)*ss(.055,.0,V[:,1]-A_[1]));wt=ss(-.018,.018,(V-B)@nz((BE-B)*[1,0,1]))*ft
            g=g*rest;w['Toe'+q]=g*wt;w['Foot'+q]=g*(ft-wt).clip(0);w['Calf'+q]=g*(1-ft)*wk;w['Thigh'+q]=g*(1-ft)*(1-wk)
            rest_=g if q=='R' else rest_+g
        t_=(rest-rest_).clip(0)
        sp=ss(C['spine'][0]-C['spine'][1],C['spine'][0]+C['spine'][1],y);ch=ss(C['chest'][0]-C['chest'][1],C['chest'][0]+C['chest'][1],y);nk=ss(C['neck'][0]-C['neck'][1],C['neck'][0]+C['neck'][1],y);hd_=ss(C['head'][0]-C['head'][1],C['head'][0]+C['head'][1],y)
        # шия й голова лише там, де вони й справді є: комір і шарф лишаються на грудях
        ax,_=seg(V,J['Neck'],J['HeadEnd']);nr=ss(.115,.075,ax);hd_=hd_*np.where(y>C['head'][0]+.05,1,ss(.15,.11,ax));nk=nk*np.maximum(nr*.9,hd_)
        w['Head']=t_*hd_;w['Neck']=t_*(nk-hd_).clip(0);w['Chest']=t_*(ch-np.maximum(nk,hd_)).clip(0);w['Spine']=t_*(sp-ch).clip(0);w['Hips']=t_*(1-sp)
        # ключиці й наплічники
        for q,sg in(('R',-1),('L',1)):
            S_,E=J['Arm'+q],J['Fore'+q];M=J['Mantle'+q];lat=(V-J['Neck'])@nz((J['ArmL']-J['ArmR'])*[1,0,1])*sg;m=ss(.05,.15,lat)*ss(J['Chest'][1]+.05,J['Chest'][1]+.16,y)*.65;k=w['Chest']*m;w['Mantle'+q]=k;w['Chest']=w['Chest']-k
            r_,t=seg(V,S_,E);up=ss(C['padend']+.10,C['padend']-.06,(V-S_)@nz(E-S_)/np.linalg.norm(E-S_));z=np.linalg.norm(V-S_,axis=1);latS=(S_-J['Neck'])@nz((J['ArmL']-J['ArmR'])*[1,0,1])*sg;p=ss(*C['pad'],r_)*up*ss(.24,.19,z)*(da[q]<.35)*ss(-.02,.02,(y-S_[1]+.01)+2.2*(lat-latS+.015));s.pad=getattr(s,'pad',{});s.pad[q]=p
            for b in list(w):
                if b!='Pad'+q:w[b]=w[b]*(1-p)
            w['Pad'+q]=p
        s.w=w;return s
    def finish(s,it=3,rigid=None):
        """згладити, лишити чотири найбільші"""
        nm=sorted(s.w,key=lambda b:b);W=np.stack([s.w[b] for b in nm],1);W=np.maximum(W,0);W/=W.sum(1,keepdims=True)+1e-9;W=wl.smooth(W,s.A,it,rigid);W/=W.sum(1,keepdims=True);s.nm=nm;s.W=W;return s
def top4(W,names,order):
    """→ J,W у порядку кісток order"""
    ix=np.array([order.index(b) for b in names]);k=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,k,1);w[w<.02]=0;w/=w.sum(1,keepdims=True);q=np.floor(w*255+.5).astype(int);q[:,0]+=255-q.sum(1);j=ix[k];j[q==0]=0;return j.astype('u1'),q.astype('u1')
def chain_w(s,nm,mask,share,y0,y1,nodes,par='Hips',N=3,hw=.14,top=(-.05,.05)):
    """ваги ланцюга: mask — м'яка належність, share — частка цього ланцюга в полотнищі"""
    t=(y0-s.V[:,1])/(y0-y1);e=np.linspace(0,1,N+1);a=ss(*top,t);g=[a]+[ss(e[k]-hw,e[k]+hw,t) for k in range(1,N)]+[0*t];o={par:(1-a)*mask*share}
    for k in range(N):o[f'{nm}{k}']=(g[k]-g[k+1]).clip(0)*mask*share
    return o
def add_cloth(s,mask,parts):
    """mask — частка тканини; parts — список словників, сума часток у полотнищі = 1"""
    for b in list(s.w):s.w[b]=s.w[b]*(1-mask)
    for o in parts:
        for b,v in o.items():s.w[b]=s.w.get(b,np.zeros(len(mask)))+v
def box(V,a,b):return ((V>=np.array(a))&(V<=np.array(b))).all(1)
import scipy.sparse.csgraph as cg
def panels(s,x,lev,cut=.5):
    """окремі полотнища: зв'язані шматки нижче рівня, вище — за найближчим по поверхні"""
    V=s.V;m=x>cut;A=s.A;i=np.where(m&(V[:,1]<lev))[0];k,l=cg.connected_components(A[i][:,i],False);lab=-np.ones(len(V),int);z=0;big=[c for c in range(k) if (l==c).sum()>25]
    for c in big:lab[i[l==c]]=z;z+=1
    # розповзання по поверхні
    import scipy.sparse as sp
    E=A.tocoo();w=np.linalg.norm(V[E.row]-V[E.col],axis=1)+(~(m[E.row]&m[E.col]))*9.;G=sp.csr_matrix((w,(E.row,E.col)),A.shape);D=np.stack([cg.dijkstra(G,False,np.where(lab==c)[0],min_only=True) for c in range(z)]);p=D.argmin(0);p[~m]=-1;return p,z,D
def build_sw(pre='g/'):
    s=Skin('sw',pre);V=s.V;y=V[:,1];J=s.J;s.base();c=np.load('g/sw_vc.npy') if pre=='g/' else wl.vcolor('sw',V);r,g,b=c.T;C=s.C
    # хвости шарфа
    blue=(b>r*1.2)&(b>.08);tails=[]
    for nm,bx,y0,y1,nodes in(('cS',((.315,.28,-.245),(.395,.55,-.09)),.545,.325,None),('cT',((.24,.27,-.47),(.375,.56,-.372)),.555,.315,None)):
        bb=box(V,*bx);big=box(V,np.array(bx[0])-.03,np.array(bx[1])+[.02,.03,.02]);s1=bb&blue&(y<y0-.01);s0=~big|(big&(r>b*1.3))|(y>y0+.02);x=S.walker(V.astype('f4'),s.F,s1,s0&~s1,c.astype('f4'));tails.append((nm,x,y0,y1,V[s1].mean(0)))
    # спідниця
    x=np.load('g/sw_cl.npy') if pre=='g/' else None
    for h in((-.18,.01,-.06),(.513,-.02,-.2)):x=np.where(np.linalg.norm(V-h,axis=1)<.085,0,x)
    x=x*(y<.19);m=ss(.35,.65,x);p,z,D=panels(s,x,-.08);th=np.degrees(np.arctan2(V[:,0]-C['ctr'][0],V[:,2]-C['ctr'][1]));med=[np.median(th[(p==k)&(abs(th)<179)]) if (p==k).any() else 0 for k in range(z)];s.ch={};parts=[];ids={}
    for k in range(z):
        q=(p==k)&(y<-.08);a=th[q];a2=np.where(a<0,a+360,a);ids['F' if abs(np.median(a))<50 else 'B' if 148<np.median(a2)<215 else 'L' if np.median(a2)<=148 else 'R']=k
    print('полотнища',ids);tot=np.zeros(len(V));PP=[]
    for nm,angs in C['panels']:
        pk=(p==ids[nm])*1.;tt=np.where(th<-178+0*th,th+360,th) if nm!='B' else np.where(th<0,th+360,th)
        for i,an in enumerate(angs):
            sh=np.ones(len(V))
            if len(angs)>1:
                o=angs[1-i];lo,hi=min(an,o),max(an,o);u=ss(lo+.2*(hi-lo),hi-.2*(hi-lo),tt);sh=u if an==hi else 1-u
            own=(p==ids[nm])&(sh>.5)&(abs(tt-an)<(60 if nm=='F' else 26));y1=np.percentile(y[own],1.5);y0=C['top'];name='c'+nm+(str(i) if len(angs)>1 else '')+'_';nodes=[]
            for e in np.linspace(0,1,4):
                yy=y0+(y1-y0)*e;k=own&(abs(y-yy)<.05);
                if k.sum()<4:k=own&(abs(y-yy)<.10)
                P_=V[k].mean(0);P_[1]=yy;nodes.append(P_)
            s.ch[name]=dict(par='Hips',N=3,nodes=np.array(nodes),own=own);parts.append(chain_w(s,name,m*pk,sh,y0,y1,nodes))
    cov=sum(sum(o.values()) for o in parts);add_cloth(s,m,parts);lost=(m-cov).clip(0);s.w['Hips']=s.w['Hips']+lost
    for nm,x,y0,y1,ce in tails:
        m=ss(.35,.65,x);o=chain_w(s,nm+'_',m,1.,y0,y1,None,par='Chest',N=2,hw=.16);add_cloth(s,m,[o]);k=x>.5;nd=[]
        for e in(0,.5,1):
            yy=y0+(y1-y0)*e;q=k&(abs(y-yy)<.05);P_=V[q].mean(0);P_[1]=yy;nd.append(P_)
        s.ch[nm+'_']=dict(par='Chest',N=2,nodes=np.array(nd),own=k)
    return s
def auto_panels(s,x,ctr,top,lev,step=58,N=3,pre='c',hipsframe=True):
    """спідниця: окремі полотнища нижче рівня lev; у кожному ланцюги через step градусів"""
    V=s.V;y=V[:,1];m=ss(.35,.65,x);p,z,D=panels(s,x,lev);th=np.degrees(np.arctan2(V[:,0]-ctr[0],V[:,2]-ctr[1]));parts=[];k2=0
    for k in range(z):
        q=(p==k)&(y<lev);a=th[q];c0=np.degrees(np.angle(np.exp(1j*np.radians(a)).mean()));rel=(th-c0+180)%360-180;lo,hi=np.percentile(rel[q],[3,97]);n=max(1,int(round((hi-lo)/step)));an=lo+(np.arange(n)+.5)*(hi-lo)/n;print('  полотнище',k,'центр',round(c0),'від',round(lo),'до',round(hi),'ланцюгів',n)
        pk=(p==k)*1.
        for i in range(n):
            h=(hi-lo)/n;u=np.ones(len(V))
            if i>0:u=u*ss(an[i]-h*.85,an[i]-h*.15,rel)
            if i<n-1:u=u*(1-ss(an[i]+h*.15,an[i]+h*.85,rel))
            own=(p==k)&(abs(rel-an[i])<h*.5+2);y1=np.percentile(y[own&(y<lev+.05)],3);nm=f'{pre}{k2}_';k2+=1;nd=[]
            for e in np.linspace(0,1,N+1):
                yy=top+(y1-top)*e;g=own&(abs(y-yy)<.05)
                if g.sum()<4:g=own&(abs(y-yy)<.11)
                P_=V[g].mean(0) if g.any() else nd[-1]*1.;P_[1]=yy;nd.append(P_)
            s.ch[nm]=dict(par='Hips',N=N,nodes=np.array(nd),own=own,ang=c0+an[i]);parts.append(chain_w(s,nm,m*pk,u,top,y1,nd,N=N))
    return m,parts
def build_ew(pre='g/'):
    s=Skin('ew',pre);V=s.V;y=V[:,1];J=s.J;C=s.C;s.base();z=np.load('g/ew_cl.npz');xc,xs,lt=z['xc'].copy(),z['xs'].copy(),z['lt'];s.ch={}
    # плащ — одна найбільша зв'язана частина
    m=xc>.5;i=np.where(m)[0];k,l=cg.connected_components(s.A[i][:,i],False);b=np.bincount(l).argmax();drop=i[l!=b];xc[drop]=0
    mk=ss(.35,.65,xc)
    # смуги плаща: від лінії плечей до подолу, віялом
    bk=z['bk'];xc[(bk<.115)&(lt<.28)&(y<.42)]=0;mk=ss(.35,.65,xc);own=xc>.5;L2=np.stack([lt,y],1);K=np.array([0,.25,.5,.75,1.])
    RT=np.array([(-.29,.50),(-.16,.55),(-.02,.57),(.10,.55),(.215,.51)]);HM=np.array([(-.19,-.60),(.02,-.67),(.34,-.64),(.60,-.50),(.82,-.25)])
    from scipy.spatial import cKDTree
    gs,gt=np.meshgrid(np.linspace(-.06,1.06,113),np.linspace(-.05,1.05,111));gs,gt=gs.ravel(),gt.ravel();P2=lambda Q,u:np.stack([np.interp(u,K,Q[:,0])+(u>1)*(u-1)*.5-(u<0)*(-u)*.4,np.interp(u,K,Q[:,1])],1);G=P2(RT,gs)*(1-gt)[:,None]+P2(HM,gs)*gt[:,None];ix=cKDTree(G).query(L2)[1];S,T_=gs[ix].clip(0,1),gt[ix].clip(0,1)
    s.cape=dict(s=S,t=T_,own=own);nc,N=5,4;cs=np.linspace(.06,.94,nc);parts=[];fw=np.array([np.sin(np.radians(-31.)),0,np.cos(np.radians(-31.))]);e=np.linspace(0,1,N+1);hw=.11
    for i,si in enumerate(cs):
        h=cs[1]-cs[0];u=np.clip(1-abs(S-si)/h,0,1)
        if i==0:u[S<si]=1
        if i==nc-1:u[S>si]=1
        u=u*u*(3-2*u);nd=[];nr=[]
        for te in e:
            q=own&(abs(S-si)<.13)&(abs(T_-te)<.09);nd.append(V[q].mean(0));o=q&((s.N@fw)<-.15);nr.append(nz(s.N[o].mean(0)) if o.any() else -fw)
        nm=f'k{i}_';s.ch[nm]=dict(par='Chest',N=N,nodes=np.array(nd),nr=np.array(nr),own=own,cape=si);a=ss(-.03,.05,T_);g=[a]+[ss(e[k]-hw,e[k]+hw,T_) for k in range(1,N)]+[0*T_];o={'Chest':(1-a)*mk*u}
        for k in range(N):o[f'{nm}{k}']=(g[k]-g[k+1]).clip(0)*mk*u
        parts.append(o)
    add_cloth(s,mk,parts);s.w['Chest']=s.w['Chest']+(mk-sum(sum(o.values()) for o in parts)).clip(0)
    xs=xs*(1-mk);ms,ps=auto_panels(s,xs,(-.145,0.),.10,-.16,step=62);cov=sum(sum(o.values()) for o in ps);add_cloth(s,ms,ps);s.w['Hips']=s.w['Hips']+(ms-cov).clip(0);return s
