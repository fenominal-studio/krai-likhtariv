# clips.py — рухи двох лицарів: що з бібліотеки, що підправлено, коли саме удар
import numpy as np,mot,runs
from mot import MI,MB,rot,slerp,between,nz
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
mv=lambda M,v:np.einsum('fab,b->fa',M,np.asarray(v,float))
def frame(y,z):
    y=y/np.linalg.norm(y,axis=-1,keepdims=True);z=z-y*(z*y).sum(-1,keepdims=True);z=z/np.linalg.norm(z,axis=-1,keepdims=True);return np.stack([np.cross(y,z),y,z],-1)
class Bake:
    def __init__(s,n,ab):s.r=mot.Ret(n);s.n=n;s.ab=ab;s.out={}
    def get(s,c,t0=0,t1=None,zs=1.,bob=1.,ab=None,pin=0.,fps=30,rev=False):
        """клип, відрізок; zs — довжина кроку; pin — прибрати зсув тіла"""
        r=s.r;k=r.clip(c,fps);t=k['t'];i=np.where((t>=t0-1e-4)&(t<=(99 if t1 is None else t1)+1e-4))[0];D=k['D'][i].copy();H=k['H'][i].copy();A={q:k['ank'][q][i].copy() for q in'RL'}
        if pin:
            d=(A['R']+A['L'])/2*[1,0,1];m=H*[1,0,1];c0=(d+m)/2;off=c0-c0[0]*(1-0);H-=off*pin;A={q:A[q]-off*pin for q in A}
        if zs!=1:
            for q in A:A[q][:,2]*=zs
        if bob!=1:m=H[:,1].mean();H[:,1]=m+(H[:,1]-m)*bob
        D=r.spread(D,s.ab if ab is None else ab);o=dict(D=D,H=H,A=A,t=t[i]-t[i][0]);return o
    def done(s,nm,o,loop=0,low=True,**k):
        r=s.r;D=r.legs(o['D'],o['H'],o['A'])
        if low:# стопа не глибше землі
            X=r.fk(D,o['H']);b=np.stack([X[:,MI['Toe'+q],1]-r.off['Toe'+q][1]*0-.030 for q in'RL']+[X[:,MI['Foot'+q],1]-r.ank for q in'RL'],1).min(1);lift=np.clip(-b,0,.3);lift=np.convolve(np.pad(lift,2,'edge'),np.ones(5)/5,'valid');o['H'][:,1]+=lift
            for q in'RL':o['A'][q][:,1]+=lift
            D=r.legs(o['D'],o['H'],o['A'])
        s.out[nm]=dict(D=D,H=o['H'],loop=loop,fps=30,d=float(o['t'][-1]),**k);return s
    # ---- правки ----
    def X(s,o):return s.r.fk(o['D'],o['H'])
    def arm(s,o,q,tg,pole,w=1.,hand=None,ref='Chest'):
        """кисть q у точку tg (у системі ref від плечового пояса), лікоть до pole; hand=(вісь руків'я, тил кисті) у системі ref"""
        r=s.r;D=o['D'];f=len(D);X=s.X(o);R=D[:,MI[ref]];w=np.broadcast_to(np.asarray(w,float),(f,));sh=X[:,MI['Arm'+q]];C=X[:,MI['Chest']];T=C+np.einsum('fab,fb->fa',R,np.broadcast_to(np.asarray(tg,float),(f,3)))
        T=X[:,MI['Hand'+q]]*(1-w[:,None])+T*w[:,None];l1,l2=np.linalg.norm(r.off['Fore'+q]),np.linalg.norm(r.off['Hand'+q]);d=T-sh;l=np.linalg.norm(d,axis=1);e=np.clip(l,abs(l1-l2)+.02,(l1+l2)*.998);u=d/l[:,None];c=np.clip((l1*l1+e*e-l2*l2)/(2*l1*e),-1,1);sn=np.sqrt(1-c*c)
        k0=X[:,MI['Fore'+q]]-sh;k0=k0/np.linalg.norm(k0,axis=1,keepdims=True);kp=np.einsum('fab,fb->fa',R,np.broadcast_to(np.asarray(pole,float),(f,3)));kp=kp/np.linalg.norm(kp,axis=1,keepdims=True);k=k0*(1-w[:,None])+kp*w[:,None];k=k-u*(k*u).sum(1,keepdims=True);k/=np.linalg.norm(k,axis=1,keepdims=True)+1e-9
        a=u*c[:,None]+k*sn[:,None];b=(u*e[:,None]-a*l1)/l2;b/=np.linalg.norm(b,axis=1,keepdims=True);rel=np.swapaxes(D[:,MI['Fore'+q]],1,2)@D[:,MI['Hand'+q]]
        # згин ліктя лежить у площині (плече, лікоть, кисть): передпліччя дивиться вперед по своїй осі z
        z=b-a*(a*b).sum(1,keepdims=True);zl=np.linalg.norm(z,axis=1,keepdims=True);zo=D[:,MI['Arm'+q]][:,:,2];z=np.where(zl>.08,z/np.maximum(zl,1e-6),zo);Da=frame(-a,z);zf=Da[:,:,2];Db=frame(-b,zf-0*b)
        D[:,MI['Arm'+q]]=Da;D[:,MI['Fore'+q]]=Db;nh=Db@rel
        if hand is not None:
            ax=np.einsum('fab,fb->fa',R,np.broadcast_to(np.asarray(hand[0],float),(f,3)));do=np.einsum('fab,fb->fa',R,np.broadcast_to(np.asarray(hand[1],float),(f,3)));ax=ax/np.linalg.norm(ax,axis=1,keepdims=True);x=do-ax*(do*ax).sum(1,keepdims=True);x/=np.linalg.norm(x,axis=1,keepdims=True);sg=-1 if q=='R' else 1;x=x*sg;h2=np.stack([x,np.cross(ax,x),ax],-1);nh=slerp(nh,h2,w)
        D[:,MI['Hand'+q]]=nh;return o
    def turn(s,o,bones,ax,deg,w=1.):
        f=len(o['D']);a=np.radians(np.broadcast_to(np.asarray(deg,float)*w,(f,)));R=rot(ax,a)
        for b in bones:o['D'][:,MI[b]]=R@o['D'][:,MI[b]]
        return o
UP=['Chest','Neck','Head','MantleR','ArmR','ForeR','HandR','MantleL','ArmL','ForeL','HandL']
def mixo(a,b,w):
    """покадрове змішування двох рухів однакової довжини"""
    w=np.broadcast_to(np.asarray(w,float),(len(a['D']),));o=dict(t=a['t'],D=np.stack([slerp(a['D'][:,k],b['D'][:,k],w) for k in range(len(MB))],1),H=a['H']*(1-w[:,None])+b['H']*w[:,None],A={q:a['A'][q]*(1-w[:,None])+b['A'][q]*w[:,None] for q in'RL'});return o
def rep(o,f):return dict(t=np.arange(f)/30,D=np.repeat(o['D'][:1],f,0),H=np.repeat(o['H'][:1],f,0),A={q:np.repeat(o['A'][q][:1],f,0) for q in'RL'})
def sw():
    b=Bake('sw',dict(R=9,L=9));g=b.get
    b.done('idle',g('Idle_Loop'),1).done('walk',g('Walk_Loop'),1,low=False);runs.put(b,'run','Jog_Fwd_Loop',ph=.440,T=.66,L=2.9,s=.345,drop=.115,lean=12);runs.put(b,'sprint','Sprint_Loop',ph=.420,T=.60,L=3.7,s=.30,zt=.37,drop=.125,bob=.030,lean=14,up=1.08)
    b.done('guard',g('Sword_Idle'),1)
    b.done('cut',g('Sword_Attack',.13,1.23)).done('back',g('Sword_Regular_B',0,.53)).done('backr',g('Sword_Regular_B_Rec')).done('rise',g('Sword_Regular_A')).done('leap',g('Sword_Regular_C')).done('heavy',g('Sword_Heavy_Combo')).done('dash',g('Sword_Dash')).done('roll',g('Roll'),low=False).done('die',g('Death01')).done('pick',g('Farm_Harvest',0,2.4)).done('use',g('Interact'))
    return b
def ew():
    b=Bake('ew',dict(R=12,L=12));g=b.get
    b.done('idle',g('Idle_Loop'),1).done('walk',g('Walk_Loop'),1,low=False);runs.put(b,'run','Jog_Fwd_Loop',ph=.440,T=.70,L=3.0,s=.35,zt=.36,drop=.125,ab=18,lean=12,fx=.72);runs.put(b,'sprint','Sprint_Loop',ph=.420,T=.64,L=3.85,s=.305,zt=.39,drop=.135,bob=.030,ab=18,lean=14,up=1.06,fx=.72)
    b.done('guard',g('Idle_Shield_Loop'),1)
    b.done('heavy',g('Sword_Heavy_Combo')).done('leap',g('Sword_Regular_C')).done('bash',g('Shield_Dash')).done('parry',g('Shield_OneShot')).done('roll',g('Roll'),low=False).done('die',g('Death01')).done('pick',g('Farm_Harvest',0,2.4)).done('use',g('Interact'))
    return b
if __name__=='__main__':
    for f in(sw,ew):b=f();print(b.n,{k:(len(v['D']),round((len(v['D'])-1)/30,2)) for k,v in b.out.items()},sum(len(v['D']) for v in b.out.values()),'кадрів')
