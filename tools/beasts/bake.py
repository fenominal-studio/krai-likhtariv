# bake.py – з об'ємів: сітка, розгортка, розпис «гуашшю» (світло, тіні, ребра, мазки), ваги кісток; попередній перегляд
import numpy as np, numba as nb, math, os, sys, time, json, hashlib, pickle
import xatlas, fast_simplification
from skimage import measure
from scipy import ndimage as ndi
import sdf
SS=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
hx=lambda h:np.array([int(h[i:i+2],16)/255 for i in(1,3,5)])
mix=lambda a,b,t:a+(b-a)*t
def lum(c):return c@np.array([.3,.55,.15])
def ramp(c,cool='#33265e',warm='#fff1cc',dk=.30,hi=.42):
    # п'ять тонів однієї фарби: глибока тінь холодна, світло тепле
    c=hx(c) if isinstance(c,str) else np.asarray(c);C=hx(cool);H=hx(warm)
    return np.array([mix(c*.30,C*.55,dk+.18),mix(c*.60,C*.80,dk),c,np.clip(mix(c*1.24,H,hi*.34),0,1),np.clip(mix(c*1.35,H,hi),0,1)])
def rampv(R,t):
    t=np.clip(t,0,1)*4;i=np.minimum(t.astype(int),3);f=(t-i)[:,None];f=f*f*(3-2*f);return R[i]*(1-f)+R[i+1]*f
# плитка мазків: сотні плескатих дотиків пензля
def dabs(n=512,seed=3,cnt=2600,ang=.9):
    fn=f'/tmp/dabs_{n}_{seed}_{cnt}_{ang}.npy'
    if os.path.exists(fn):return np.load(fn)
    g=np.random.default_rng(seed);I=np.zeros((n,n),np.float32);yy,xx=np.mgrid[0:n,0:n].astype(np.float32)
    for k in range(cnt):
        x,y=g.random(2)*n;L=g.uniform(14,46);w=L*g.uniform(.22,.42);a=ang+g.normal(0,.45);v=g.uniform(-1,1);ca,sa=math.cos(a),math.sin(a);r=int(L+3)
        ix=(np.arange(int(x)-r,int(x)+r+1))%n;iy=(np.arange(int(y)-r,int(y)+r+1))%n;X,Y=np.meshgrid(np.arange(-r,r+1),np.arange(-r,r+1));u=(X*ca+Y*sa)/L;q=(-X*sa+Y*ca)/w;d=u*u+q*q+.18*np.sin(u*9+k)*np.abs(q);m=np.clip((1-d)*3.2,0,1)*.86
        S=np.ix_(iy,ix);I[S]=I[S]*(1-m)+v*m
    np.save(fn,I);return I
DB=dabs();DB2=dabs(seed=9,cnt=5200,ang=2.2)
def samp(T,u,v):
    n=T.shape[0];u=u*n;v=v*n;i=np.floor(u).astype(int);j=np.floor(v).astype(int);f=(u-i);g=(v-j);a=T[j%n,i%n];b=T[j%n,(i+1)%n];c=T[(j+1)%n,i%n];d=T[(j+1)%n,(i+1)%n];return (a*(1-f)+b*f)*(1-g)+(c*(1-f)+d*f)*g
def tri(T,P,N,f):
    w=np.abs(N)**5;w/=w.sum(1,keepdims=True)+1e-9;return samp(T,P[:,2]*f,P[:,1]*f)*w[:,0]+samp(T,P[:,0]*f+.37,P[:,2]*f+.11)*w[:,1]+samp(T,P[:,0]*f+.63,P[:,1]*f+.29)*w[:,2]
@nb.njit(cache=True,parallel=True)
def vnoise(P,f,s):
    o=np.empty(P.shape[0])
    for i in nb.prange(P.shape[0]):o[i]=sdf.vn(P[i,0]*f,P[i,1]*f,P[i,2]*f,s)+.5*sdf.vn(P[i,0]*f*2.03+3.1,P[i,1]*f*2.03,P[i,2]*f*2.03,s+1)
    return o/1.3
@nb.njit(cache=True,parallel=True)
def voro(P,f,s):
    n=P.shape[0];A=np.empty(n);B=np.empty(n);C=np.empty(n)
    for i in nb.prange(n):
        x=P[i,0]*f;y=P[i,1]*f;z=P[i,2]*f;a=int(math.floor(x));b=int(math.floor(y));c=int(math.floor(z));d1=9.;d2=9.;h=0.
        for u in range(-1,2):
            for v in range(-1,2):
                for w in range(-1,2):
                    px=a+u+.5+.45*sdf.h3(a+u,b+v,c+w,s);py=b+v+.5+.45*sdf.h3(a+u,b+v,c+w,s+11);pz=c+w+.5+.45*sdf.h3(a+u,b+v,c+w,s+23);d=math.sqrt((px-x)**2+(py-y)**2+(pz-z)**2)
                    if d<d1:d2=d1;d1=d;h=sdf.h3(a+u,b+v,c+w,s+37)
                    elif d<d2:d2=d
        A[i]=d1;B[i]=d2-d1;C[i]=h
    return A,B,C
def grad(P,PR,Q,e):
    G=np.empty_like(P)
    for j in range(3):
        q=np.zeros(3);q[j]=e;G[:,j]=sdf.field(P+q,PR,Q)-sdf.field(P-q,PR,Q)
    L=np.linalg.norm(G,axis=1,keepdims=True)+1e-9;return G/L,L[:,0]/(2*e)
def extract(s,res=150):
    PR,Q=s.bake_arr();A=PR[PR[:,1]==0];lo=(A[:,30:33]-A[:,33:34]).min(0);hi=(A[:,30:33]+A[:,33:34]).max(0);vx=(hi-lo).max()/res
    n=np.ceil((hi-lo)/vx).astype(int)+3;lo=lo-vx;ax=[lo[i]+vx*np.arange(n[i]) for i in range(3)];V=np.empty(n,np.float32)
    YZ=np.stack(np.meshgrid(ax[1],ax[2],indexing='ij'),-1).reshape(-1,2)
    for a in range(0,n[0],16):
        xs=ax[0][a:a+16];X=np.empty((len(xs)*len(YZ),3));X[:,0]=np.repeat(xs,len(YZ));X[:,1:]=np.tile(YZ,(len(xs),1));V[a:a+16]=sdf.field(X,PR,Q).reshape(len(xs),n[1],n[2])
    v,f,_,_=measure.marching_cubes(V,0,allow_degenerate=False);v=v*vx+lo;f=f[:,::-1]
    return v.astype(np.float32),f.astype(np.int64),PR,Q,vx
def drop_small(v,f,mn):
    import scipy.sparse as sp;from scipy.sparse.csgraph import connected_components as cc
    n=len(v);g=sp.coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),(n,n));_,l=cc(g,False);c=np.bincount(l[f[:,0]],minlength=l.max()+1);k=c[l[f[:,0]]]>=mn;f=f[k];u,i=np.unique(f,return_inverse=True);return v[u],i.reshape(-1,3)
@nb.njit(cache=True)
def raster(uv,f,n,ID,BA):
    for t in range(f.shape[0]):
        a=f[t,0];b=f[t,1];c=f[t,2];x0=uv[a,0]*n;y0=uv[a,1]*n;x1=uv[b,0]*n;y1=uv[b,1]*n;x2=uv[c,0]*n;y2=uv[c,1]*n;D=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(D)<1e-9:continue
        for y in range(max(0,int(min(y0,y1,y2)-1.5)),min(n,int(max(y0,y1,y2)+2.5))):
            for x in range(max(0,int(min(x0,x1,x2)-1.5)),min(n,int(max(x0,x1,x2)+2.5))):
                px=x+.5;py=y+.5;u=((x1-px)*(y2-py)-(x2-px)*(y1-py))/D;v=((x2-px)*(y0-py)-(x0-px)*(y2-py))/D;w=1-u-v
                if u>=-.0005 and v>=-.0005 and w>=-.0005:ID[y,x]=t;BA[y,x,0]=u;BA[y,x,1]=v;BA[y,x,2]=w
def mesh(s,tris=2400,res=150,mn=60,ub=1.5):
    t=time.time();v,f,PR,Q,vx=extract(s,res);v,f=drop_small(v,f,mn);n0=len(f)
    r=max(0,1-tris/len(f))
    if r>0:v,f=fast_simplification.simplify(v.astype(np.float32),f.astype(np.int32),r,agg=5)
    v=np.asarray(v,float);f=np.asarray(f,int)
    # вершини назад на поверхню
    for _ in range(2):
        g,l=grad(v,PR,Q,vx*.8);d=sdf.field(v,PR,Q);st=np.clip(d/np.maximum(l,.3),-vx*1.5,vx*1.5);v=v-g*st[:,None]
    a=v[f];cr=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);f=f[np.linalg.norm(cr,axis=1)>1e-7]
    N,_=grad(v,PR,Q,vx*2.2);a=v[f];cr=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
    if np.einsum('ij,ij->i',cr,N[f].mean(1)).mean()<0:f=f[:,::-1].copy();print('  вивернуто')
    A=xatlas.Atlas();A.add_mesh(v.astype(np.float32),f.astype(np.uint32),N.astype(np.float32));co=xatlas.ChartOptions();co.max_cost=ub;co.normal_deviation_weight=1.6;co.max_iterations=3;po=xatlas.PackOptions();po.resolution=512;po.padding=3;po.bruteForce=False;A.generate(co,po);vm,ix,uv=A[0]
    S=dict(v=v[vm],n=N[vm],f=ix.astype(int),uv=uv.astype(float),PR=PR,Q=Q,vx=vx,name=s.n);sz=(v.max(0)-v.min(0));S['lo']=v.min(0);S['hi']=v.max(0)
    print(f'{s.n}: {n0}→{len(f)} тр., вершин {len(vm)}, {time.time()-t:.1f} с, розмір {np.round(S["lo"],2)} {np.round(S["hi"],2)}');return S
# точки розпису – спільні для всіх кольорів однієї істоти
def surf(s,S,n=768):
    ID=np.full((n,n),-1,np.int32);BA=np.zeros((n,n,3),np.float32);raster(S['uv'],S['f'],n,ID,BA);m=ID>=0;t=ID[m];b=BA[m].astype(float);F=S['f'][t];P=(S['v'][F]*b[:,:,None]).sum(1);PR,Q,vx=S['PR'],S['Q'],S['vx'];sz=float((S['hi']-S['lo']).max())
    for _ in range(3):
        g,l=grad(P,PR,Q,vx*.7);d=sdf.field(P,PR,Q);P=P-g*np.clip(d/np.maximum(l,.3),-vx*3,vx*3)[:,None]
    N,_=grad(P,PR,Q,vx*.9);NB,_=grad(P,PR,Q,sz*.035)
    ao=np.zeros(len(P));wt=0
    for h,w in((.02,1.),(.05,.9),(.10,.7),(.18,.5),(.30,.35)):
        q=sdf.field(P+NB*h*sz*.6+N*h*sz*.4,PR,Q);ao+=w*np.clip(1-q/(h*sz*.92),0,1);wt+=w
    ao=1-ao/wt
    def lap(r):
        o=np.zeros(len(P));d0=sdf.field(P,PR,Q)
        for j in range(3):
            q=np.zeros(3);q[j]=r;o+=sdf.field(P+q,PR,Q)+sdf.field(P-q,PR,Q)
        return (o-6*d0)/(r*r)*r
    c1=lap(sz*.010);c2=lap(sz*.035);DM,DP=sdf.info(P,PR,Q,len(s.mats),len(s.parts))
    return dict(m=m,P=P,N=N,NB=NB,ao=ao,c1=c1,c2=c2,DM=DM,sz=sz,n=n,S=S,lo=S['lo'],hi=S['hi'],mats=dict(s.mats),b1=tri(DB,P,N,.95/ max(1,sz/2.2)),b2=tri(DB2,P,N,2.1/max(1,sz/2.2)),no=vnoise(P,3.2/sz*2,5))
L0=np.array([.18,.93,.32]);L0/=np.linalg.norm(L0)
def paint(G,pal,extra=None):
    # pal: матеріал → dict(c=колір або 5 тонів, r=мазок, e=світле ребро, k=темна западина, g=сяйво, h=нахил світла за висотою, pat=візерунок)
    P,N,NB=G['P'],G['N'],G['NB'];n=len(P);C=np.zeros((n,3));GL=np.zeros(n);DM=G['DM'].copy();jit=G['no']*.010*G['sz']/2
    DM+=0;o=np.argsort(DM+np.stack([jit*((i%3)-1) for i in range(DM.shape[1])],1),axis=1);M=o[:,0]
    sr=np.take_along_axis(DM,o[:,:2],1) if DM.shape[1]>1 else None;bd=(sr[:,1]-sr[:,0]) if sr is not None else np.full(n,9.)
    y=(P[:,1]-G['lo'][1])/max(.01,G['hi'][1]-G['lo'][1]);nl=N@L0;nb_=NB@L0
    for name,i in G['mats'].items():
        q=M==i
        if not q.any():continue
        p=pal.get(name) or pal.get('*') or {'c':'#ff00ff'};R=p['c'];R=ramp(R,**p.get('ra',{})) if isinstance(R,str) else np.array([hx(a) if isinstance(a,str) else a for a in R]);r=p.get('r',.20)
        t=.50+.20*nb_[q]+.13*nl[q]+p.get('h',.16)*(y[q]-.45)*1.5+.10*np.clip(G['c2'][q]*1.3,-1,1)-.50*(1-G['ao'][q])**1.15+p.get('t',0)+r*(.62*G['b1'][q]+.38*G['b2'][q])+r*.35*G['no'][q]
        ctx=dict(P=P[q],N=N[q],NB=NB[q],y=y[q],ao=G['ao'][q],b1=G['b1'][q],b2=G['b2'][q],no=G['no'][q],c1=G['c1'][q],c2=G['c2'][q],t=t,bd=bd[q],nl=nl[q],sz=G['sz']);ov=None
        if p.get('pat'):
            ov=p['pat'](ctx);t=ctx['t']
        # напівтверді сходинки тону – плями фарби, а не градієнт
        st=5.5;k=t*st+.10*G['b2'][q];fl=np.floor(k);fr=k-fl;t2=(fl+SS(.32,.68,fr))/st;c=rampv(R,mix(t,t2,p.get('po',.62)))
        if ov is not None:
            for col,a in ov.get('c',[]):c=c*(1-a[:,None])+col*a[:,None]
        e=SS(.16,.50,G['c1'][q]+.16*G['b2'][q])*p.get('e',.55)*SS(-.5,.35,nl[q]+.5*y[q]);c=c*(1-e[:,None])+R[4]*e[:,None]
        v=SS(.14,.55,-G['c1'][q]-.10*G['b2'][q])*p.get('k',.60);c=c*(1-v[:,None])+R[0]*v[:,None]
        ln=(1-SS(.004*G['sz'],.010*G['sz'],bd[q]))*p.get('l',.42);c=c*(1-ln[:,None])+R[0]*ln[:,None]
        g=np.full(q.sum(),float(p.get('g',0)))
        if ov is not None and 'g' in ov:g=np.maximum(g,ov['g'])
        if p.get('g',0)>=.6:
            # сяйливе: біле серце, барвистий край
            c=rampv(R,np.clip(.22+.62*SS(.002*G['sz'],.020*G['sz'],bd[q])+.10*nl[q]+.06*G['b2'][q]+p.get('gt',0),0,1))
        C[q]=c;GL[q]=g
    if extra:extra(dict(P=P,N=N,NB=NB,y=y,ao=G['ao'],b1=G['b1'],b2=G['b2'],no=G['no'],C=C,GL=GL,M=M,mats=G['mats'],sz=G['sz'],nl=nl,bd=bd))
    I=np.zeros((G['n'],G['n'],4),np.float32);I[G['m'],:3]=np.clip(C,0,1);I[G['m'],3]=1-.5*np.clip(GL,0,1)
    return I
def finish(I,m,size):
    # розтягнути фарбу за межі клаптів, щоб шви не темніли здалеку; зменшити
    d,(iy,ix)=ndi.distance_transform_edt(~m,return_indices=True);J=I[iy,ix]
    import cv2;return np.clip(cv2.resize(J,(size,size),interpolation=cv2.INTER_AREA),0,1)
def weights(s,S,sg=.045):
    _,DP=sdf.info(S['v'],S['PR'],S['Q'],len(s.mats),len(s.parts));sz=(S['hi']-S['lo']).max();w=np.exp(-np.clip(DP-DP.min(1,keepdims=True),0,9)/(sg*sz));o=np.argsort(-w,1)[:,:2]
    if w.shape[1]==1:return np.zeros((len(w),2),int),np.stack([np.ones(len(w)),np.zeros(len(w))],1)
    a=np.take_along_axis(w,o,1);a[a<.06]=0;a/=a.sum(1,keepdims=True);return o,a
# ---------- перегляд: власний малювальник, світло як у грі
@nb.njit(cache=True)
def draw(V,N,UV,F,T,W_,H_,Z,IM,OL):
    n=T.shape[0]
    for t in range(F.shape[0]):
        a=F[t,0];b=F[t,1];c=F[t,2];x0,y0,z0=V[a];x1,y1,z1=V[b];x2,y2,z2=V[c];D=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if D>-1e-9:continue
        for y in range(max(0,int(min(y0,y1,y2))),min(H_,int(max(y0,y1,y2))+2)):
            for x in range(max(0,int(min(x0,x1,x2))),min(W_,int(max(x0,x1,x2))+2)):
                px=x+.5;py=y+.5;u=((x1-px)*(y2-py)-(x2-px)*(y1-py))/D;v=((x2-px)*(y0-py)-(x0-px)*(y2-py))/D;w=1-u-v
                if u<0 or v<0 or w<0:continue
                z=u*z0+v*z1+w*z2
                if z<=Z[y,x]:continue
                Z[y,x]=z;nx=u*N[a,0]+v*N[b,0]+w*N[c,0];ny=u*N[a,1]+v*N[b,1]+w*N[c,1];nz=u*N[a,2]+v*N[b,2]+w*N[c,2];L=math.sqrt(nx*nx+ny*ny+nz*nz)+1e-9;nx/=L;ny/=L;nz/=L
                tu=(u*UV[a,0]+v*UV[b,0]+w*UV[c,0])*n-.5;tv=(u*UV[a,1]+v*UV[b,1]+w*UV[c,1])*n-.5;i=int(math.floor(tu));j=int(math.floor(tv));f=tu-i;g=tv-j;i=min(max(i,0),n-2);j=min(max(j,0),n-2)
                nl=nx*.42+ny*.80+nz*.42;l=.5+.5*min(1.,max(0.,(nl+.55)/1.3));l=max(l,.42+.3*min(1.,max(0.,(nl+.2)/.7)));rm=(1-max(0.,ny*.70+nz*.71))**2.5*.20
                for k in range(3):
                    q=(T[j,i,k]*(1-f)+T[j,i+1,k]*f)*(1-g)+(T[j+1,i,k]*(1-f)+T[j+1,i+1,k]*f)*g;al=(T[j,i,3]*(1-f)+T[j,i+1,3]*f)*(1-g)+(T[j+1,i,3]*(1-f)+T[j+1,i+1,3]*f)*g;gl=(1-al)*2
                    sh=(.52,.60,.80)[k];li=(1.06,1.0,.90)[k];cc=q*1.12*(sh+(li-sh)*l)+(.55,.75,.85)[k]*rm*.5;cc=cc if cc<.66 else 1-.34*math.exp(-(cc-.66)/.34);cc=cc*(1-gl)+q*1.06*gl;IM[y,x,k]=min(1.,cc)
def view(S,tex,ang=.55,el=.55,W_=420,zoom=None,bg=(.56,.60,.50)):
    k=2;w=W_*k;c=(S['lo']+S['hi'])/2;ca,sa=math.cos(ang),math.sin(ang);R=np.array([[ca,0,-sa],[0,1,0],[sa,0,ca]]);ce,se=math.cos(el),math.sin(el);E=np.array([[1,0,0],[0,ce,-se],[0,se,ce]]);M=E@R;V=(S['v']-c)@M.T;sz=zoom or np.linalg.norm(S['hi']-S['lo'])*.94;V2=np.empty_like(V);V2[:,0]=V[:,0]/sz*w+w/2;V2[:,1]=-V[:,1]/sz*w+w/2;V2[:,2]=V[:,2];N=S['n']@R.T
    Z=np.full((w,w),-1e9);IM=np.ones((w,w,3))*np.array(bg);draw(V2,N,S['uv'],S['f'],tex.astype(float),w,w,Z,IM,0);m=Z>-1e8
    o=ndi.binary_dilation(m,iterations=3)&~m;IM[o]=(.86,.14,.30)
    import cv2;return (np.clip(cv2.resize(IM,(W_,W_),interpolation=cv2.INTER_AREA),0,1)*255).astype(np.uint8)
