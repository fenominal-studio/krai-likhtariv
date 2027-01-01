# wl.py — спільне для ваг: об'єм, відстань усередині тіла, колір вершин
import numpy as np,split as S,vox,cutlib
from numba import njit
from scipy.spatial import cKDTree
import heapq
@njit(cache=True)
def geo(sol,seed,h):
    """відстань усередині об'єму від посівних клітинок; 26 сусідів, черга-купа"""
    nx,ny,nz=sol.shape;D=np.full((nx,ny,nz),1e9,np.float32);q=[(np.float32(0.),np.int64(0))];q.pop()
    for i in range(seed.shape[0]):
        x,y,z=seed[i]
        if D[x,y,z]>0:D[x,y,z]=0;heapq.heappush(q,(np.float32(0.),np.int64((x*ny+y)*nz+z)))
    while len(q)>0:
        d,i=heapq.heappop(q);z=i%nz;y=(i//nz)%ny;x=i//(nz*ny)
        if d>D[x,y,z]+1e-9:continue
        for a in range(-1,2):
            for b in range(-1,2):
                for c in range(-1,2):
                    X=x+a;Y=y+b;Z=z+c
                    if (a==0 and b==0 and c==0) or X<0 or Y<0 or Z<0 or X>=nx or Y>=ny or Z>=nz or sol[X,Y,Z]==0:continue
                    e=np.float32(d+h*np.sqrt(a*a+b*b+c*c))
                    if e<D[X,Y,Z]:D[X,Y,Z]=e;heapq.heappush(q,(e,np.int64((X*ny+Y)*nz+Z)))
    return D
class Vol:
    def __init__(s,n,h=.0085):
        import os
        p=f'g/{n}_vol.npz'
        if os.path.exists(p):z=np.load(p);s.s,s.lo,s.h=z['s'],z['lo'],float(z['h'])
        else:
            d=np.load(f'{n}_body.npz');s.s,s.lo=vox.fill(d['V'],d['F'],h);s.h=h;np.savez_compressed(p,s=s.s,lo=s.lo,h=h)
        s.i=np.argwhere(s.s>0);s.kd=cKDTree(s.i*s.h+s.lo)
    def cell(s,p):return s.i[s.kd.query(np.atleast_2d(p))[1]]
    def dist(s,segs):
        P=np.concatenate([a+(b-a)*np.linspace(0,1,40)[:,None] for a,b in segs]);return geo(s.s,np.unique(s.cell(P),axis=0),s.h)
    def at(s,D,V,N=None):
        """значення в найближчій внутрішній клітинці"""
        q=V if N is None else V-N*s.h*.8;c=s.cell(q);return D[c[:,0],c[:,1],c[:,2]]
def adj(F,nv):
    import scipy.sparse as sp
    i=np.r_[F[:,0],F[:,1],F[:,2],F[:,1],F[:,2],F[:,0]];j=np.r_[F[:,1],F[:,2],F[:,0],F[:,0],F[:,1],F[:,2]];A=sp.csr_matrix((np.ones(len(i)),(i,j)),(nv,nv));A.data[:]=1;return A
def smooth(W,A,it,fix=None,k=.6):
    d=np.asarray(A.sum(1)).ravel();
    for _ in range(it):
        Q=(A@W)/np.maximum(d,1)[:,None];Q=W+(Q-W)*k
        if fix is not None:Q[fix]=W[fix]
        W=Q
    return W
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def vcolor(n,V):
    c=S.vcol(n);d=np.load(n+'.npz');lab=np.load(n+'_lab.npy');u=np.unique(d['F'][lab==0]);k=cKDTree(d['V'][u]);_,i=k.query(V,k=6);return c[u][i].mean(1)
