# mot.py — рухи з бібліотеки Quaternius (CC0) на скелет лицаря
import numpy as np,stick,rigs
from rigs import fr,nz
MB=['Hips','Spine','Chest','Neck','Head','MantleR','ArmR','ForeR','HandR','MantleL','ArmL','ForeL','HandL','ThighR','CalfR','FootR','ToeR','ThighL','CalfL','FootL','ToeL'];MI={k:i for i,k in enumerate(MB)}
PAR={'Hips':None,'Spine':'Hips','Chest':'Spine','Neck':'Chest','Head':'Neck'}
for s in'RL':PAR.update({'Mantle'+s:'Chest','Arm'+s:'Mantle'+s,'Fore'+s:'Arm'+s,'Hand'+s:'Fore'+s,'Thigh'+s:'Hips','Calf'+s:'Thigh'+s,'Foot'+s:'Calf'+s,'Toe'+s:'Foot'+s})
def rot(ax,a):
    """оберт довкола осі; a — масив чи число, радіани"""
    ax=nz(ax);a=np.asarray(a,float);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+np.sin(a)[...,None,None]*K+(1-np.cos(a))[...,None,None]*(K@K)
def m2q(M):
    M=np.asarray(M,float);sh=M.shape[:-2];m=M.reshape(-1,3,3);q=np.zeros((len(m),4));t=np.trace(m,axis1=1,axis2=2)
    c=np.stack([m[:,0,0]*2-t,m[:,1,1]*2-t,m[:,2,2]*2-t,t],1).argmax(1)
    for k in range(4):
        i=np.where(c==k)[0];a=m[i]
        if k==3:s=np.sqrt(np.maximum(1+t[i],1e-12))*2;q[i]=np.stack([(a[:,2,1]-a[:,1,2])/s,(a[:,0,2]-a[:,2,0])/s,(a[:,1,0]-a[:,0,1])/s,s/4],1)
        else:
            x,y,z=k,(k+1)%3,(k+2)%3;s=np.sqrt(np.maximum(1+a[:,x,x]-a[:,y,y]-a[:,z,z],1e-12))*2;r=np.zeros((len(i),4));r[:,x]=s/4;r[:,y]=(a[:,x,y]+a[:,y,x])/s;r[:,z]=(a[:,x,z]+a[:,z,x])/s;r[:,3]=(a[:,z,y]-a[:,y,z])/s;q[i]=r
    return (q/np.linalg.norm(q,axis=1,keepdims=True)).reshape(*sh,4)
import ual
q2m=ual.qm
def slerp(A,B,t):
    """матриці"""
    a,b=m2q(A),m2q(B);d=(a*b).sum(-1,keepdims=True);b=np.where(d<0,-b,b);d=np.clip(abs(d),0,1);o=np.arccos(d);s=np.sin(o);t=np.broadcast_to(np.asarray(t,float)[...,None] if np.ndim(t) else np.array(t)[None],d.shape)
    k0=np.where(s>1e-5,np.sin((1-t)*o)/np.maximum(s,1e-9),1-t);k1=np.where(s>1e-5,np.sin(t*o)/np.maximum(s,1e-9),t);q=a*k0+b*k1;return q2m(q/np.linalg.norm(q,axis=-1,keepdims=True))
def between(a,b):
    """найменший оберт a→b, масиви (…,3) одиничні"""
    c=np.cross(a,b);d=(a*b).sum(-1);K=np.zeros(a.shape[:-1]+(3,3));K[...,0,1]=-c[...,2];K[...,0,2]=c[...,1];K[...,1,0]=c[...,2];K[...,1,2]=-c[...,0];K[...,2,0]=-c[...,1];K[...,2,1]=c[...,0];return np.eye(3)+K+K@K/np.maximum(1+d,1e-6)[...,None,None]
RZ=lambda d:rot([0,0,1],np.radians(d))
TP={k:np.eye(3) for k in MB}
for b in('Arm','Fore','Hand','Grip','Twist','Elbow','Pad'):TP[b+'L']=RZ(90);TP[b+'R']=RZ(-90)
SRC=dict(Hips='Hips',Chest='S3',Neck='Neck',Head='Head')
for s in'RL':SRC.update({'Mantle'+s:'Cl'+s,'Arm'+s:'Arm'+s,'Fore'+s:'Fore'+s,'Hand'+s:'Hand'+s,'Thigh'+s:'Th'+s,'Calf'+s:'Calf'+s,'Foot'+s:'Foot'+s,'Toe'+s:'Toe'+s})
_T={}
def tpose(c):
    k=0 if c in stick.A.clips else 1
    if k not in _T:r,m=(stick.A,stick.MAP) if k==0 else (stick.B,stick.M2);t,P,M=r.sample('A_TPose');i=[r.names.index(m[q]) for q in stick.KEYS];_T[k]=(P[0,i],M[0,i])
    return _T[k]
class Ret:
    def __init__(s,n,kleg=None):
        s.n=n;N,par,P,B,T,J=rigs.build(n);s.P=dict(zip(N,P));s.N=N;s.B=B;s.T=T
        # A: із позиції сітки в рівну стійку; прив'язані осі збігаються зі світовими
        s.A={};
        for b in N:
            if T.get(b) is None:
                # кисть без своїх осей: як передпліччя
                k='Fore'+b[-1] if b[:4] in('Hand','Grip') else None;s.A[b]=s.A[k] if k else np.eye(3);continue
            s.A[b]=TP.get(b,np.eye(3)).T@T[b]@B[b].T
        s.W={'Root':np.zeros(3)};s.off={};hp=s.P
        s.off={b:s.A[p]@(hp[b]-hp[p]) for b,p in PAR.items() if p}
        s.h={q:hp['Foot'+q][1] for q in'RL'};l1=[np.linalg.norm(s.off['Calf'+q]) for q in'RL'];l2=[np.linalg.norm(s.off['Foot'+q]) for q in'RL']
        # ноги однакові з обох боків
        for q in'RL':s.off['Calf'+q]=np.array([0,-np.mean(l1),0]);s.off['Foot'+q]=np.array([0,-np.mean(l2),0])
        s.leg=np.mean(l1)+np.mean(l2);s.ank=np.mean(list(s.h.values()));m=(s.off['ThighR']+s.off['ThighL'])/2;s.W['Hips']=np.array([0,s.ank+s.leg,0])-m*[1,1,1]
        for b in MB[1:]:s.W[b]=s.W[PAR[b]]+s.off[b]
        s.mid=m;s.k=s.leg/(.4+.428);s.ab=dict(R=0,L=0)
    def fk(s,D,H):
        X=np.zeros(D.shape[:2]+(3,));X[:,0]=H
        for b in MB[1:]:p=MI[PAR[b]];X[:,MI[b]]=X[:,p]+np.einsum('fab,b->fa',D[:,p],s.off[b])
        return X
    def legs(s,D,H,ank,pole=None):
        """поставити щиколотки в ank{R,L} (f,3)"""
        X=s.fk(D,H)
        for q in'RL':
            S,K,F=X[:,MI['Thigh'+q]],X[:,MI['Calf'+q]],X[:,MI['Foot'+q]];l1,l2=-s.off['Calf'+q][1],-s.off['Foot'+q][1];d=ank[q]-S;l=np.linalg.norm(d,axis=1);e=np.clip(l,abs(l1-l2)+.02,(l1+l2)*.9992);u=d/l[:,None];c=np.clip((l1*l1+e*e-l2*l2)/(2*l1*e),-1,1);sn=np.sqrt(1-c*c)
            k=K-S;k=k-u*(k*u).sum(1,keepdims=True);f=np.einsum('fab,b->fa',D[:,MI['Thigh'+q]],np.array([0,0,1.]));f=f-u*(f*u).sum(1,keepdims=True);k=k+f*.02;k/=np.linalg.norm(k,axis=1,keepdims=True)+1e-9
            a=u*c[:,None]+k*sn[:,None];b=(u*e[:,None]-a*l1)/l2;b/=np.linalg.norm(b,axis=1,keepdims=True);dn=np.array([0,-1.,0])
            for nm,v in(('Thigh',a),('Calf',b)):i=MI[nm+q];o=D[:,i]@dn;D[:,i]=between(o,v)@D[:,i]
        return D
    def clip(s,c,fps=30,ab=None,clav=.8,keep=None,dr=1.):
        """сирий перенос; ab — наскільки відвести руки від тіла, град."""
        t,P,M=stick.get(c,fps);PT,MT=tpose(c);I=stick.K;dl=lambda k:M[:,I[k]]@MT[I[k]].T;f=len(t);D=np.zeros((f,len(MB),3,3))
        for b in MB:
            if b=='Spine':D[:,MI[b]]=slerp(dl('S1'),dl('S2'),.5)
            else:D[:,MI[b]]=dl(SRC[b])@TP[b]
        for q in'RL':D[:,MI['Mantle'+q]]=slerp(D[:,MI['Chest']],D[:,MI['Mantle'+q]],clav)
        mid=(P[:,I['ThL']]+P[:,I['ThR']])/2;a=.104;H=mid*s.k;H[:,1]=s.ank+(mid[:,1]-a)*s.k;H=H-np.einsum('fab,b->fa',D[:,0],s.mid)
        ank={q:np.stack([P[:,I['Foot'+q]][:,0]*s.k,s.ank+(P[:,I['Foot'+q]][:,1]-a)*s.k,P[:,I['Foot'+q]][:,2]*s.k],1) for q in'RL'}
        if ab is not None:D=s.spread(D,ab)
        D=s.legs(D,H,ank);return dict(t=t,D=D,H=H,ank=ank)
    def spread(s,D,ab):
        D=D.copy()
        for q,sg in(('R',-1),('L',1)):
            a=ab[q] if isinstance(ab,dict) else ab;C=D[:,MI['Chest']];u=np.einsum('fab,b->fa',D[:,MI['Arm'+q]],np.array([0,-1.,0]));z=C[:,:,2];dn=-(u*C[:,:,1]).sum(1);w=np.clip((dn-.2)/.7,0,1);w=w*w*(3-2*w);an=np.radians(a)*w*sg
            K=np.zeros((len(D),3,3));K[:,0,1]=-z[:,2];K[:,0,2]=z[:,1];K[:,1,0]=z[:,2];K[:,1,2]=-z[:,0];K[:,2,0]=-z[:,1];K[:,2,1]=z[:,0];R=np.eye(3)+np.sin(an)[:,None,None]*K+(1-np.cos(an))[:,None,None]*(K@K)
            for b in('Arm','Fore','Hand'):D[:,MI[b+q]]=R@D[:,MI[b+q]]
        return D
if __name__=='__main__':
    for n in('sw','ew'):
        r=Ret(n);print(n,'k',round(r.k,3),'щиколотка',round(r.ank,3),{b:r.W[b].round(3).tolist() for b in('Hips','Spine','Chest','Neck','Head','ArmR','ForeR','HandR','ArmL','HandL','ThighR','CalfR','FootR','ToeR')})
    for c in('Idle_Loop','Walk_Loop','Jog_Fwd_Loop','Sprint_Loop','Sword_Idle','Sword_Attack','Sword_Regular_A','Sword_Regular_B','Sword_Regular_C','Sword_Heavy_Combo','Sword_Dash','Shield_Dash','Roll','Death01','Hit_Knockback'):
        t,P,M=stick.get(c);I=stick.K;h=P[:,I['Hips']];f=np.stack([P[:,I['FootR']],P[:,I['FootL']]],1);print(f'{c:20s}','таз x',h[:,0].min().round(2),h[:,0].max().round(2),'z',h[:,2].min().round(2),h[:,2].max().round(2),'y',h[:,1].min().round(2),h[:,1].max().round(2),'стопи z',f[...,2].min().round(2),f[...,2].max().round(2),'найнижче',P[:,[I['ToeR'],I['ToeL']],1].min().round(3))
