# sdf.py – ліплення об'ємами: плавні злиття, гранчасте каміння, ряса зі складками, леза-листя; кожен шматок пам'ятає кістку й матеріал
import numpy as np, numba as nb, math
ELL,CONE,BOX,BLADE,TOR,ROCK,LOFT,PLANE=range(8)
W=64
@nb.njit(cache=True,fastmath=True)
def h3(i,j,k,s):
    n=(i*374761393+j*668265263+k*2147483647+s*1274126177)&0xffffffff
    n=((n^(n>>13))*1274126177)&0xffffffff
    return ((n^(n>>16))&0xffff)/32767.5-1.
@nb.njit(cache=True,fastmath=True)
def vn(x,y,z,s):
    i=math.floor(x);j=math.floor(y);k=math.floor(z);fx=x-i;fy=y-j;fz=z-k;i=int(i);j=int(j);k=int(k)
    u=fx*fx*(3-2*fx);v=fy*fy*(3-2*fy);w=fz*fz*(3-2*fz)
    a=h3(i,j,k,s)+(h3(i+1,j,k,s)-h3(i,j,k,s))*u;b=h3(i,j+1,k,s)+(h3(i+1,j+1,k,s)-h3(i,j+1,k,s))*u
    c=h3(i,j,k+1,s)+(h3(i+1,j,k+1,s)-h3(i,j,k+1,s))*u;d=h3(i,j+1,k+1,s)+(h3(i+1,j+1,k+1,s)-h3(i,j+1,k+1,s))*u
    e=a+(b-a)*v;f=c+(d-c)*v
    return e+(f-e)*w
@nb.njit(cache=True,fastmath=True)
def rcone(x,y,z,h,r1,r2):
    # вісь уздовж z від 0 до h
    q=math.sqrt(x*x+y*y)
    b=(r1-r2)/h if h>1e-6 else 0.
    if b>.999:b=.999
    if b<-.999:b=-.999
    a=math.sqrt(1-b*b);k=-q*b+z*a
    if k<0:return math.sqrt(q*q+z*z)-r1
    if k>a*h:return math.sqrt(q*q+(z-h)*(z-h))-r2
    return q*a+z*b-r1
@nb.njit(cache=True,fastmath=True)
def ell(x,y,z,a,b,c):
    k0=math.sqrt((x/a)**2+(y/b)**2+(z/c)**2);k1=math.sqrt((x/(a*a))**2+(y/(b*b))**2+(z/(c*c))**2)
    return k0*(k0-1)/k1 if k1>1e-9 else -min(a,b,c)
@nb.njit(cache=True,fastmath=True)
def prim(P,Q,x,y,z):
    t=int(P[0]);dx=x-P[17];dy=y-P[18];dz=z-P[19]
    lx=P[8]*dx+P[9]*dy+P[10]*dz;ly=P[11]*dx+P[12]*dy+P[13]*dz;lz=P[14]*dx+P[15]*dy+P[16]*dz
    if t==0:d=ell(lx,ly,lz,P[20],P[21],P[22])
    elif t==1:d=rcone(lx,ly,lz,P[20],P[21],P[22])
    elif t==2:
        r=P[23];qx=abs(lx)-P[20]+r;qy=abs(ly)-P[21]+r;qz=abs(lz)-P[22]+r
        d=math.sqrt(max(qx,0)**2+max(qy,0)**2+max(qz,0)**2)+min(max(qx,qy,qz),0)-r
    elif t==3:
        th=P[23];bw=P[24]
        zz=lz/P[20];zz=0. if zz<0 else 1. if zz>1 else zz
        lx=lx-bw*math.sin(zz*math.pi)          # вигин леза
        d=rcone(lx,ly/th,lz,P[20],P[21],P[22]);gy=abs(ly)/th/(abs(lx)+abs(ly)/th+1e-6);d*=th*gy+(1-gy)*min(1.,th*1.6)
    elif t==4:
        q=math.sqrt(lx*lx+lz*lz)-P[20];d=math.sqrt(q*q+ly*ly)-P[21]
    elif t==5:
        o=int(P[20]);n=int(P[21]);k=P[22];d=-1e9
        for i in range(o,o+n):
            v=lx*Q[i,0]+ly*Q[i,1]+lz*Q[i,2]-Q[i,3]
            if v>d+k:d=v
            elif v>d-k:
                h=.5+.5*(v-d)/k;d=d+(v-d)*h+k*h*(1-h)
    elif t==6:
        o=int(P[20]);n=int(P[21]);yy=ly
        y0=Q[o,0];y1=Q[o+n-1,0];c=yy
        if c<y0:c=y0
        if c>y1:c=y1
        i=o
        while i<o+n-2 and Q[i+1,0]<c:i+=1
        f=(c-Q[i,0])/max(1e-6,Q[i+1,0]-Q[i,0])
        i0=max(o,i-1);i3=min(o+n-1,i+2)
        f2=f*f;f3=f2*f
        v=np.zeros(4)
        for j in range(4):
            a=Q[i0,j+1];b=Q[i,j+1];cc=Q[i+1,j+1];e=Q[i3,j+1]
            v[j]=.5*(2*b+(-a+cc)*f+(2*a-5*b+4*cc-e)*f2+(-a+3*b-3*cc+e)*f3)
        rx=max(.012,v[0]);rz=max(.012,v[1]);qx=lx-v[2];qz=lz-v[3]
        fo=(c-y0)/max(1e-6,y1-y0);th=math.atan2(qx,qz)
        am=P[23]*(1-fo)**1.4+P[24]*fo
        s=1+am*(math.sin(th*P[22]+P[25]+2.2*fo)+.45*math.sin(th*P[22]*1.9+1.7*P[25]-3*fo))
        k0=math.sqrt((qx/rx)**2+(qz/rz)**2)/s;k1=math.sqrt((qx/(rx*rx))**2+(qz/(rz*rz))**2)
        ds=k0*(k0-1)/k1*.86 if k1>1e-6 else -min(rx,rz)
        hm=y0
        if P[26]>0:
            a=th*P[27]/6.2831853+P[25];a=a-math.floor(a);tr=1-abs(2*a-1);hm=y0+P[26]*(.55*tr+.45*(.5+.5*math.sin(th*P[27]*.5+P[25]*3)))
        dy_=max(hm-yy,yy-y1);k=.03*min(1.,rx*4)
        h=.5+.5*(dy_-ds)/k
        h=0. if h<0 else 1. if h>1 else h
        d=ds+(dy_-ds)*h+k*h*(1-h)
    else:d=lz
    if P[5]!=0:
        f=P[6];d-=P[5]*(vn(x*f,y*f,z*f,int(P[7]))+.5*vn(x*f*2.1+7,y*f*2.1,z*f*2.1,int(P[7])))
    return d
@nb.njit(cache=True,parallel=True,fastmath=True)
def field(X,PR,Q):
    n=X.shape[0];m=PR.shape[0];D=np.empty(n,np.float32)
    for i in nb.prange(n):
        x=X[i,0];y=X[i,1];z=X[i,2];d=1e3
        for j in range(m):
            P=PR[j];k=P[2];bb=math.sqrt((x-P[30])**2+(y-P[31])**2+(z-P[32])**2)-P[33]
            if P[1]==0:
                if bb>d+k and bb>0:continue
                e=prim(P,Q,x,y,z)
                if k<=1e-6:d=min(d,e)
                else:
                    h=.5+.5*(d-e)/k
                    if h<=0:pass
                    elif h>=1:d=e
                    else:d=d+(e-d)*h-k*h*(1-h)
            elif P[1]==1:
                if bb>k+.02:continue
                e=-prim(P,Q,x,y,z)
                if k<=1e-6:d=max(d,e)
                else:
                    h=.5-.5*(d-e)/k
                    if h<=0:pass
                    elif h>=1:d=e
                    else:d=d+(e-d)*h+k*h*(1-h)
        D[i]=d
    return D
@nb.njit(cache=True,parallel=True,fastmath=True)
def info(X,PR,Q,NM,NP):
    n=X.shape[0];m=PR.shape[0];DM=np.full((n,NM),9.,np.float32);DP=np.full((n,NP),9.,np.float32)
    for i in nb.prange(n):
        x=X[i,0];y=X[i,1];z=X[i,2];d=1e3
        for j in range(m):
            P=PR[j];bb=math.sqrt((x-P[30])**2+(y-P[31])**2+(z-P[32])**2)-P[33]
            if bb>.6:continue
            e=prim(P,Q,x,y,z);a=int(P[4]);b=int(P[3])
            if P[1]==0 or P[1]==2:
                if P[1]==0 and e<DP[i,b]:DP[i,b]=e
                e=max(e,-.004)+P[28]
                if e<DM[i,a]:DM[i,a]=e
            elif a>=0:
                # різець фарбує заглибину, якщо вона тут стінка
                if abs(e)<.03 and abs(e)-.014<DM[i,a]:DM[i,a]=abs(e)-.014
    return DM,DP
def rot(rx=0,ry=0,rz=0):
    a,b,c=rx,ry,rz;X=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]);Y=np.array([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]]);Z=np.array([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]])
    return Y@X@Z
def frame(a,b,up=(0,1,0)):
    z=np.asarray(b,float)-a;L=np.linalg.norm(z);z=z/max(L,1e-9);x=np.cross(up,z)
    if np.linalg.norm(x)<1e-4:x=np.cross((1,0,.01),z)
    x/=np.linalg.norm(x);y=np.cross(z,x);return np.array([x,y,z]),L      # рядки – осі
class Sculpt:
    def __init__(s,name):s.n=name;s.P=[];s.Q=[];s.mats={};s.parts=[];s.par=[];s.piv=[];s._p=0;s._m=0;s._k=.03
    def part(s,name,piv=(0,0,0),parent=None):
        if name in s.parts:s._p=s.parts.index(name);return s
        s.parts.append(name);s.piv.append(tuple(map(float,piv)));s.par.append(-1 if parent is None else s.parts.index(parent));s._p=len(s.parts)-1;return s
    def mat(s,name):
        if name not in s.mats:s.mats[name]=len(s.mats)
        s._m=s.mats[name];return s
    def _add(s,t,R,c,ex,bc,br,k=None,op=0,n=0,f=6,seed=1,mat=None,part=None,bias=0):
        if mat is not None:
            q=s._m;s.mat(mat);m=s._m;s._m=q
        else:m=s._m
        p=s._p if part is None else s.parts.index(part)
        v=np.zeros(W);v[0]=t;v[1]=op;v[2]=s._k if k is None else k;v[3]=p;v[4]=m;v[5]=n;v[6]=f;v[7]=seed;v[8:17]=np.asarray(R,float).ravel();v[17:20]=c;v[20:20+len(ex)]=ex;v[28]=bias if (bias or t!=0 or (mat or list(s.mats)[s._m]) not in('eye','pup')) else (-.02 if (mat or list(s.mats)[s._m])=='eye' else -.03);v[30:33]=bc;v[33]=br+abs(n)*1.6;s.P.append(v);return s
    def ell(s,c,r,ro=(0,0,0),**k):
        r=(r,r,r) if np.isscalar(r) else r;return s._add(ELL,rot(*ro).T,c,r,c,max(r),**k)
    def cone(s,a,b,r1,r2,**k):
        R,L=frame(np.asarray(a,float),b);m=(np.asarray(a,float)+b)/2;return s._add(CONE,R,a,(L,r1,r2),m,L/2+max(r1,r2),**k)
    def chain(s,pts,rs,**k):
        for i in range(len(pts)-1):s.cone(pts[i],pts[i+1],rs[i],rs[i+1],**k)
        return s
    def box(s,c,h,ro=(0,0,0),r=.02,**k):return s._add(BOX,rot(*ro).T,c,(*h,r),c,float(np.linalg.norm(h)),**k)
    def blade(s,a,b,w1,w2,th=.35,up=(0,1,0),bend=0,**k):
        # up – напрям товщини: плескатий бік дивиться туди
        R,L=frame(np.asarray(a,float),b,up);m=(np.asarray(a,float)+b)/2;return s._add(BLADE,R,a,(L,w1,w2,th,bend),m,L/2+max(w1,w2)+abs(bend),**k)
    def tor(s,c,R,r,ro=(0,0,0),**k):return s._add(TOR,rot(*ro).T,c,(R,r),c,R+r,**k)
    def rock(s,c,r,ro=(0,0,0),faces=16,sharp=.05,seed=1,var=.16,**k):
        r=(r,r,r) if np.isscalar(r) else r;g=np.random.default_rng(seed*7919+13);o=len(s.Q);N=[]
        off=g.random()*6.28
        for i in range(faces):
            u=1-2*(i+.5)/faces;a=i*2.39996+off;q=math.sqrt(1-u*u);v=np.array([q*math.cos(a),u,q*math.sin(a)])+g.normal(0,.13,3);v/=np.linalg.norm(v)
            h=np.linalg.norm(np.array(r)*v)*(1-var*g.random());s.Q.append([*v,h,0])
        return s._add(ROCK,rot(*ro).T,c,(o,faces,sharp*max(r)),c,max(r)*1.12,seed=seed,**k)
    def loft(s,rows,folds=0,fb=0,ft=0,ph=0,hem=0,hn=9,c=(0,0,0),ro=(0,0,0),**k):
        # rows: y, rx, rz, зсув x, зсув z
        o=len(s.Q)
        for r in rows:r=list(r)+[0]*(5-len(r));s.Q.append(r)
        A=np.array([list(r)+[0]*(5-len(r)) for r in rows]);y=(A[0,0]+A[-1,0])/2;h=(A[-1,0]-A[0,0])/2;mr=max(A[:,1].max(),A[:,2].max())*1.25+np.abs(A[:,3:]).max()
        R=rot(*ro);bc=np.asarray(c,float)+R@np.array([0,y,0]);return s._add(LOFT,R.T,c,(o,len(rows),folds,fb,ft,ph,hem,hn),bc,math.hypot(h,mr),**k)
    def sub(s):s.P[-1][1]=1;return s
    def paint(s):s.P[-1][1]=2;return s            # лише фарба, об'єму не додає
    def bake_arr(s):return np.array(s.P),np.array(s.Q if s.Q else [[0]*5],float)
def mirror(f):
    for q in(-1,1):f(q)
