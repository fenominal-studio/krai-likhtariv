# kit.py — скелет лицаря, перенесення рухів людини (CMU), обернена кінематика, меч у двох руках
import numpy as np,json,struct,gzip,sys,os
# BASE — файли лицарів ДО цих рухів (коміт bf01ed6): меч подовжується, а кулак дзеркалиться рівно один раз; OUT — куди писати
ROOT=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../..')+'/';BASE=os.environ.get('BASE',ROOT+'base/').rstrip('/')+'/';OUT=os.environ.get('OUT',ROOT).rstrip('/')+'/'
from bvh import Bvh,find
MB=['Hips','Spine','Chest','Neck','Head','MantleR','ArmR','ForeR','HandR','MantleL','ArmL','ForeL','HandL','ThighR','CalfR','FootR','ToeR','ThighL','CalfL','FootL','ToeL'];PB=[-1,0,1,2,3,2,5,6,7,2,9,10,11,0,13,14,15,0,17,18,19];I={k:i for i,k in enumerate(MB)};NB=21
MIRI=[I[k[:-1]+('L' if k[-1]=='R' else 'R')] if k[-1] in'RL' and k not in('Head',) else I[k] for k in MB]
def nz(v):v=np.asarray(v,float);return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def rot(ax,a):
    ax=nz(ax);a=np.asarray(a,float);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+np.sin(a)[...,None,None]*K+(1-np.cos(a))[...,None,None]*(K@K)
RX=lambda d:rot([1,0,0],np.radians(d));RY=lambda d:rot([0,1,0],np.radians(d));RZ=lambda d:rot([0,0,1],np.radians(d))
def eu(y=0,x=0,z=0):return RY(y)@RX(x)@RZ(z)         # поворот, нахил уперед (+), набік
def m2v(M):
    """матриця → вектор оберту"""
    t=np.clip((np.trace(M,axis1=-2,axis2=-1)-1)/2,-1,1);a=np.arccos(t);v=np.stack([M[...,2,1]-M[...,1,2],M[...,0,2]-M[...,2,0],M[...,1,0]-M[...,0,1]],-1);s=np.linalg.norm(v,axis=-1);return v*(a/np.maximum(s,1e-9))[...,None]
def v2m(v):
    a=np.linalg.norm(v,axis=-1);u=v/np.maximum(a,1e-9)[...,None];K=np.zeros(v.shape[:-1]+(3,3));K[...,0,1]=-u[...,2];K[...,0,2]=u[...,1];K[...,1,0]=u[...,2];K[...,1,2]=-u[...,0];K[...,2,0]=-u[...,1];K[...,2,1]=u[...,0];return np.eye(3)+np.sin(a)[...,None,None]*K+(1-np.cos(a))[...,None,None]*(K@K)
def sl(A,B,t):
    t=np.asarray(t,float);return A@v2m(m2v(np.swapaxes(A,-1,-2)@B)*(t[...,None] if t.ndim else t))
def mean(M):
    Q=M[0]
    for _ in range(6):Q=Q@v2m(m2v(Q.T@M).mean(0))
    return Q
def bt(a,b):
    a,b=nz(a),nz(b);c=np.cross(a,b);d=(a*b).sum(-1);K=np.zeros(c.shape[:-1]+(3,3));K[...,0,1]=-c[...,2];K[...,0,2]=c[...,1];K[...,1,0]=c[...,2];K[...,1,2]=-c[...,0];K[...,2,0]=-c[...,1];K[...,2,1]=c[...,0];return np.eye(3)+K+K@K/np.maximum(1+d,1e-6)[...,None,None]
def ss(a,b,x):x=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return x*x*(3-2*x)
ap=lambda M,v:np.einsum('...ab,...b->...a',M,v)
MR=np.diag([-1.,1,1])
# ---------- файл лицаря ----------
class Kn:
    def __init__(s,f):
        b=gzip.open(f).read();z=struct.unpack('<I',b[:4])[0];s.H=json.loads(b[4:4+z]);s.b=b[4+z:];H=s.H;n=len(H['n']);W=np.zeros((n,3))
        for i,p in enumerate(H['b']):W[i]=np.array(H['t'][i])+(W[p] if p>=0 else 0)
        s.W=W;s.w=W[H['mb']];s.off=np.array([s.w[i]-(s.w[PB[i]] if i else 0) for i in range(NB)]);s.ank=H['ank'];s.l1,s.l2=-s.off[I['CalfR'],1],-s.off[I['FootR'],1];s.leg=s.l1+s.l2
        import scipy.spatial.transform as st;s.G=st.Rotation.from_quat(H['sw']['q']).as_matrix();s.gp=np.array(H['sw']['p']);s.a1={q:np.linalg.norm(s.off[I['Fore'+q]]) for q in'RL'};s.a2={q:np.linalg.norm(s.off[I['Hand'+q]]) for q in'RL'}
    def d16(s,a,n,c,sg=1):
        r=np.frombuffer(s.b,'u1',n*c*2,a);v=(r[:n*c].astype('i8')|(r[n*c:].astype('i8')<<8));v=np.where(v>32767,v-65536,v).reshape(c,n).cumsum(1)&65535;v=v.T
        return np.where(v>32767,v-65536,v) if sg else v
    def d8(s,a,n,c,sg=1):
        r=np.frombuffer(s.b,'u1',n*c,a).astype('i8').reshape(c,n).cumsum(1)&255;r=r.T;return np.where(r>127,r-256,r) if sg else r
    def clip(s,k):
        import scipy.spatial.transform as st
        c=s.H['cl'][k];q=s.d16(c['q'],c['f'],63).reshape(c['f'],21,3)/32000;w=np.sqrt(np.maximum(0,1-(q**2).sum(-1)));D=st.Rotation.from_quat(np.concatenate([q,w[...,None]],-1).reshape(-1,4)).as_matrix().reshape(c['f'],21,3,3);return D,s.d16(c['h'],c['f'],3)/8000,c
    def fk(s,D,H):
        X=np.zeros(D.shape[:-2][:1]+(NB,3));X[:,0]=H
        for i in range(1,NB):X[:,i]=X[:,PB[i]]+ap(D[:,PB[i]],s.off[i])
        return X
    def legs(s,D,H,ank,kn=None):
        """щиколотки в ank{R,L}; kn — куди дивиться коліно (напрям), інакше як було"""
        X=s.fk(D,H)
        for q in'RL':
            S=X[:,I['Thigh'+q]];d=ank[q]-S;l=np.linalg.norm(d,axis=1);e=np.clip(l,abs(s.l1-s.l2)+.02,(s.l1+s.l2)*.9985);u=d/l[:,None];c=np.clip((s.l1**2+e*e-s.l2**2)/(2*s.l1*e),-1,1);sn=np.sqrt(1-c*c)
            k=(X[:,I['Calf'+q]]-S)+.05*ap(D[:,I['Thigh'+q]],np.array([0,0,1.])) if kn is None else np.broadcast_to(kn[q],S.shape);k=nz(k-u*(k*u).sum(1,keepdims=True));a=u*c[:,None]+k*sn[:,None];b=nz(u*e[:,None]-a*s.l1)
            for nm,v in(('Thigh',a),('Calf',b)):
                # скрут: передня сторона ноги дивиться туди ж, куди коліно
                y=-v;z=nz(k-y*(k*y).sum(1,keepdims=True)) if nm=='Thigh' else None
                if nm=='Calf':z=nz(k-y*(k*y).sum(1,keepdims=True))
                D[:,I[nm+q]]=np.stack([np.cross(y,z),y,z],-1)
        return D
    def arm(s,D,X,q,W,pole,Dh=None,rng=.995):
        """рука: зап'ясток у W, лікоть у бік pole"""
        S=X[:,I['Arm'+q]];L1,L2=s.a1[q],s.a2[q];d=W-S;l=np.linalg.norm(d,axis=1);e=np.clip(l,abs(L1-L2)+.03,(L1+L2)*rng);u=d/l[:,None];c=np.clip((L1**2+e*e-L2**2)/(2*L1*e),-1,1);sn=np.sqrt(1-c*c);k=np.broadcast_to(np.asarray(pole,float),S.shape);k=nz(k-u*(k*u).sum(1,keepdims=True));a=u*c[:,None]+k*sn[:,None];b=nz(u*e[:,None]-a*L1)
        # шарнір ліктя: передпліччя згинається в бік +z плеча
        f=b-a*(a*b).sum(1,keepdims=True);w=np.linalg.norm(f,axis=1,keepdims=True);f=nz(np.where(w>.02,f,-k));h=np.cross(-a,f)
        D[:,I['Arm'+q]]=np.stack([h,-a,np.cross(h,-a)],-1);D[:,I['Fore'+q]]=np.stack([h,-b,np.cross(h,-b)],-1)
        if Dh is not None:D[:,I['Hand'+q]]=Dh
        X[:,I['Fore'+q]]=S+a*L1;X[:,I['Hand'+q]]=S+a*L1+b*L2;return l/(L1+L2),b
# ---------- запис ----------
class Bin:
    def __init__(s):s.b=bytearray()
    def raw(s,a):
        while len(s.b)%4:s.b.append(0)
        o=len(s.b);s.b+=a.tobytes() if isinstance(a,np.ndarray) else a;return o
    def d16(s,a):a=np.asarray(a).astype('i8').reshape(len(a),-1);d=np.diff(a,axis=0,prepend=0).T.ravel()&0xffff;return s.raw(np.concatenate([(d&255).astype('u1'),(d>>8).astype('u1')]))
    def d8(s,a):a=np.asarray(a).astype('i8').reshape(len(a),-1);d=np.diff(a,axis=0,prepend=0).T.ravel()&0xff;return s.raw(d.astype('u1'))
def quat(D):
    import scipy.spatial.transform as st
    q=st.Rotation.from_matrix(D.reshape(-1,3,3)).as_quat().reshape(D.shape[:-2]+(4,));return q*np.where(q[...,3:]<0,-1,1)
def save(k,out,clips,drop=(),sw=None,body=None,**hd):
    """той самий файл, але з новими рухами (і, за потреби, мечем); clips: назва → dict(D,H,d,l,...)"""
    H=json.loads(json.dumps(k.H));z=Bin();n,ni=H['nv'],H['ni']
    if body is None:
        for x,c,w in(('P',3,2),('N',3,1),('T',4,1),('U',2,2)):o=H[x];H[x]=z.raw(k.b[o:o+n*c*w])
        o=H['I'];H['I']=z.raw(k.b[o:o+ni*2])
        for x in'JW':o=H[x];H[x]=z.raw(k.b[o:o+n*4])
    else:
        b=body;sc=float(abs(b['P']).max()/32000);w=np.round(b['W']*255).astype(int);w[np.arange(len(w)),w.argmax(1)]+=255-w.sum(1);H.update(s=sc,nv=len(b['P']),ni=b['I'].size,P=z.d16(np.round(b['P']/sc)),N=z.d8(np.round(b['N']*126)),T=z.d8(np.round(np.c_[b['T'][:,:3]*126,b['T'][:,3]*126])),U=z.d16(b['U']),I=z.d16(b['I'].ravel()),J=z.d8(b['J']),W=z.d8(w))
    o=H['ib'];H['ib']=z.raw(k.b[o:o+len(H['n'])*64])
    for p in('sw','sh'):
        if p not in H:continue
        q=H[p];m=q['nv']
        if p=='sw' and sw is not None:
            V,N,T,U,F=sw;sc=float(abs(V).max()/32000);q.update(nv=len(V),ni=F.size,s=sc,P=z.d16(np.round(V/sc)),N=z.d8(np.round(N*126)),T=z.d8(np.round(np.c_[T[:,:3]*126,T[:,3]*126])),U=z.d16(U),I=z.d16(F.ravel()),y=[round(float(V[:,1].min()),3),round(float(V[:,1].max()),3)]);continue
        for x,c,w in(('P',3,2),('N',3,1),('T',4,1),('U',2,2)):o=q[x];q[x]=z.raw(k.b[o:o+m*c*w])
        o=q['I'];q['I']=z.raw(k.b[o:o+q['ni']*2])
    cl={}
    for nm,c in H['cl'].items():
        if nm in clips or nm in drop:continue
        f=c['f'];cl[nm]={**c,'q':z.raw(k.b[c['q']:c['q']+f*126]),'h':z.raw(k.b[c['h']:c['h']+f*6])}
    for nm,v in clips.items():
        q=quat(v['D']);f=len(q);cl[nm]=dict(f=f,d=round(float(v['d']),4),l=int(v.get('l',0)),q=z.d16(np.round(q[...,:3].reshape(f,-1)*32000)),h=z.d16(np.round(v['H']*8000)));
        if v.get('two'):cl[nm]['t']=1
    H['cl']=cl;H.update(hd)
    for x in('col','nor'):
        if H.get(x):o,l=H[x];H[x]=[z.raw(k.b[o:o+l]),l]
    h=json.dumps(H,ensure_ascii=False,separators=(',',':')).encode();h+=b' '*(-(len(h)+4)%4);d=gzip.compress(struct.pack('<I',len(h))+h+bytes(z.b),9,mtime=0);open(out,'wb').write(d);return len(d)
# ---------- рух людини на скелет лицаря ----------
SRC=dict(Hips='Hips',Chest='Spine1',Neck='Neck1',Head='Head')
for q,w in(('R','Right'),('L','Left')):SRC.update({'Mantle'+q:w+'Shoulder','Arm'+q:w+'Arm','Fore'+q:w+'ForeArm','Hand'+q:w+'Hand','Thigh'+q:w+'UpLeg','Calf'+q:w+'Leg','Foot'+q:w+'Foot','Toe'+q:w+'ToeBase'})
CH={'Arm':'ForeArm','Fore':'Hand','Thigh':'Leg','Calf':'Foot'}
def ret(k,b,clav=.75):
    """b — Bvh; повертає D (f,21,3,3) у світі джерела, таз, масштаб"""
    f=b.F-1;D=np.zeros((f,NB,3,3));dn=np.array([0,-1.,0])
    for m,i in I.items():
        if m=='Spine':D[:,i]=sl(b.r('LowerBack')[1:],b.r('Spine')[1:],.6);continue
        A=np.eye(3)
        if m[:-1] in CH:
            w='Right' if m[-1]=='R' else'Left';a=b.X[0,b.i[w+CH[m[:-1]]]]-b.X[0,b.i[SRC[m]]];A=bt(dn,nz(a))
        if m[:-1]=='Hand':A=RZ(90 if m[-1]=='L' else -90)
        D[:,i]=b.r(SRC[m])[1:]@A
    for q in'RL':D[:,I['Mantle'+q]]=sl(D[:,I['Chest']],D[:,I['Mantle'+q]],clav)
    sc=k.leg/np.mean([np.linalg.norm(b.o[b.i[w+'Leg']])+np.linalg.norm(b.o[b.i[w+'Foot']]) for w in('Left','Right')]);return D,b.x('Hips')[1:]*sc,sc
def turn(D,H,a):
    Y=RY(a);return Y@D,ap(Y,H)
def mirror(D):return MR@D[:,MIRI]@MR
