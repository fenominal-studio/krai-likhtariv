# runs.py — біг лицаря: ноги й таз пораховані наново (стопа стоїть на землі, політ короткий), руки й тулуб із бібліотеки
import numpy as np,mot
from mot import MI,rot,slerp
def spl(t,P,x):
    """замкнений кубічний сплайн через точки (t, P) з періодом 1"""
    t=np.asarray(t,float);P=np.asarray(P,float);n=len(t);h=np.diff(np.r_[t,t[0]+1]);A=np.zeros((n,n));B=np.zeros((n,P.shape[1]))
    for i in range(n):
        p,q=(i-1)%n,(i+1)%n;A[i,p]+=h[p];A[i,i]+=2*(h[p]+h[i]);A[i,q]+=h[i];B[i]=6*((P[q]-P[i])/h[i]-(P[i]-P[p])/h[p])
    M=np.linalg.solve(A,B);x=np.asarray(x,float)%1;x=np.where(x<t[0],x+1,x);i=np.clip(np.searchsorted(t,x,'right')-1,0,n-1);j=(i+1)%n;H=h[i][:,None];a=(x-t[i])[:,None];b=H-a
    return (M[i]*b**3+M[j]*a**3)/(6*H)+(P[i]/H-M[i]*H/6)*b+(P[j]/H-M[j]*H/6)*a
def smooth(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def foot(r,q,L,s,zt,th,up):
    """щиколотка й нахил стопи для фази u: 0 — торкання, s — відрив. up — висота маху"""
    o=r.off['Toe'+q];ty=r.ank+o[1];fz=o[2];hy=-o[1];ba=zt+fz                       # подушечка стопи в мить торкання
    def stance(u):
        k=u/s;pit=np.where(k<.16,-np.radians(11)*(1-smooth(0,.16,k)),np.radians(th)*np.clip((k-.42)/.58,0,1)**1.7);zb=ba-L*u;c,si=np.cos(pit),np.sin(pit)
        # до відриву п'яти стопа пласка; п'ята йде вгору довкола подушечки
        n=pit<0;return np.stack([np.where(n,r.ank,ty+hy*c+fz*si),np.where(n,zb-fz,zb-fz*c+hy*si),pit],-1)
    U=np.linspace(0,s,9);S=stance(U);T=list(U);P=list(S);w=lambda a:s+(1-s)*a;g=r.leg
    z0,z1=S[-1][1],S[0][1]
    for a,y,z,p in((.10,S[-1][0]+.10*g*up,z0-.075*g,th*1.12),(.30,(.46*up+.02)*g+.04,z0+(z1-z0)*.17,th*1.20),(.52,(.40*up+.02)*g+.04,z0+(z1-z0)*.56,th*.62),(.72,(.27*up+.02)*g+.05,z0+(z1-z0)*.97,th*.12),(.88,.10*g+.085,z1+.115*g,-9.),(.955,.035*g+.10,z1+.075*g,-12.)):
        T.append(w(a));P.append([y,z,np.radians(p)])
    return np.array(T),np.array(P)
def make(b,src,T,L,s,zt=.35,th=62,up=1.,drop=.105,bob=.027,lean=0.,ab=14,fx=.65,N=30,ph=.512,clav=.8,tw=1.,hipw=.6):
    r=b.r;k=r.clip(src,60);n=len(k['t'])-1;an=k['ank']['R'][:-1,2];p0=-np.angle(np.fft.fft(an)[1])/2/np.pi
    # фаза: 0 — торкання правої; зсув такий, щоб мах правої ноги збігався з ходою
    x=np.linspace(0,1,N+1);TT={q:foot(r,q,L,s,zt,th,up) for q in'RL'};fz=spl(*TT['R'],np.arange(256)/256)[:,1];pf=-np.angle(np.fft.fft(fz)[1])/2/np.pi;u=x-ph+pf
    sp=(x-ph+p0)%1*n;i=np.floor(sp).astype(int)%n;f=sp-np.floor(sp);j=(i+1)%n;D=np.stack([slerp(k['D'][i,m],k['D'][j,m],f) for m in range(len(mot.MB))],1)
    H=k['H'][i]*(1-f)[:,None]+k['H'][j]*f[:,None]
    D=r.spread(D,dict(R=ab,L=ab))
    # таз: менший нахил і хитання
    M=D[:,0].copy();mean=slerp(M[:1],M[N//2:N//2+1],.5);D[:,0]=slerp(np.repeat(mean,N+1,0),M,hipw)
    if lean:
        for m,w in(('Hips',.35),('Spine',.7)):D[:,MI[m]]=rot([1,0,0],np.radians(-lean*w))@D[:,MI[m]]
        for m in('Chest','MantleR','ArmR','ForeR','HandR','MantleL','ArmL','ForeL','HandL'):D[:,MI[m]]=rot([1,0,0],np.radians(-lean))@D[:,MI[m]]
        for m,w in(('Neck',.8),('Head',.55)):D[:,MI[m]]=rot([1,0,0],np.radians(-lean*w))@D[:,MI[m]]
    hj=r.ank+r.leg-drop+bob*np.cos(4*np.pi*(u-(s+.5)/2));md=np.einsum('fab,b->fa',D[:,0],r.mid);H=np.stack([H[:,0]*.9,hj-md[:,1],np.zeros(N+1)-md[:,2]*0],1)
    A={}
    for q,o in(('R',0),('L',.5)):
        F=spl(*TT[q],u+o);sg=-1 if q=='R' else 1;hx=r.off['Thigh'+q][0];A[q]=np.stack([np.full(N+1,hx*fx),F[:,0],F[:,1]],1)
        yaw=rot([0,1,0],np.radians(6*sg));P=rot([1,0,0],F[:,2]);D[:,MI['Foot'+q]]=yaw@P
        # носок лишається на землі, доки п'ята йде вгору, потім розгинається
        uu=(u+o)%1;k_=np.where(uu<=s,1.,1-smooth(s,s+.16,uu));k_=np.where(F[:,2]>0,k_,0.);D[:,MI['Toe'+q]]=yaw@rot([1,0,0],F[:,2]*(1-k_)+np.where(uu>s,F[:,2]*.0,0))
        kn=rot([0,1,0],np.radians(7*sg));D[:,MI['Thigh'+q]]=kn@rot([1,0,0],np.radians(-35));D[:,MI['Calf'+q]]=kn@rot([1,0,0],np.radians(35))
    o=dict(D=D,H=H,A=A,t=x*T,td=float((ph-pf)%1));o['D']=r.legs(D,H,A);return o,TT
def put(b,nm,src,T,**k):
    o,_=make(b,src,T,**k);b.out[nm]=dict(D=o['D'],H=o['H'],loop=1,fps=30,d=T);b.chk={**getattr(b,'chk',{}),nm:dict(check(b,o,k['L']),торкання=round(o['td'],3))};return b
def check(b,o,L,s=0):
    r=b.r;X=r.fk(o['D'],o['H']);to={q:X[:,MI['Toe'+q]]-[0,r.ank+r.off['Toe'+q][1],0] for q in'RL'};an={q:X[:,MI['Foot'+q]]-[0,r.ank,0] for q in'RL'};lo=np.minimum(np.minimum(to['R'][:,1],to['L'][:,1]),np.minimum(an['R'][:,1],an['L'][:,1]))
    l=[np.linalg.norm(X[:,MI['Foot'+q]]-X[:,MI['Thigh'+q]],axis=1).max()/r.leg for q in'RL'];err=[np.abs(X[:,MI['Foot'+q]]-o['A'][q]).max() for q in'RL']
    return dict(найнижче=round(lo.min(),3),політ=round(float(np.mean(lo[:-1]>.035)),2),зазор=round(lo.max(),3),таз=round(np.ptp(X[:,0,1]),3),нога_макс=np.round(l,3),похибка=np.round(err,3))
if __name__=='__main__':
    import clips
    for f,c in((lambda:clips.Bake('sw',dict(R=9,L=9)),dict(T=.66,L=2.9,s=.345)),(lambda:clips.Bake('ew',dict(R=12,L=12)),dict(T=.70,L=3.0,s=.35,zt=.36,drop=.115))):
        b=f();o,TT=make(b,'Jog_Fwd_Loop',**c);print(b.n,check(b,o,c['L']))
