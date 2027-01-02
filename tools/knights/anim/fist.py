# fist.py — ліва кисть воїна стискає руків'я: дзеркальний кулак правої руки, пришитий до лівого зап'ястка
from kit import *
def body(k):
    H=k.H;n=H['nv'];return dict(P=k.d16(H['P'],n,3)*H['s'],N=k.d8(H['N'],n,3)/126,T=k.d8(H['T'],n,4),U=k.d16(H['U'],n,2,0),I=k.d16(H['I'],H['ni'],1,0).reshape(-1,3),J=k.d8(H['J'],n,4,0),W=k.d8(H['W'],n,4,0)/255.)
def mats(k):
    """матриці кісток у прямій позі (руки вниз): із сітки в тіло"""
    n=len(k.H['n']);ib=np.frombuffer(k.b,'<f4',n*16,k.H['ib']).reshape(n,4,4).transpose(0,2,1);M=np.zeros((n,3,4));M[:]=ib[:,:3];M[:,:,3]+=k.W;return M.astype(float)
def blend(M,J,W):return np.einsum('ni,niab->nab',W/W.sum(1,keepdims=True),M[J])
def canon(M,b):
    B=blend(M,b['J'],b['W']);return np.einsum('nab,nb->na',B[:,:,:3],b['P'])+B[:,:,3],B
def hw(k,b,q,names=('Hand','Fingers','Thumb','Grip')):
    ids=[k.H['n'].index(a+q) for a in names];return (b['W']*np.isin(b['J'],ids)).sum(1)
def fist(k,cut=.5,take=.02,scale=1.,inset=0.):
    b=body(k);M=mats(k);X,B=canon(M,b);nm=k.H['n'];wr,wl=hw(k,b,'R'),hw(k,b,'L');F=b['I'];hR,hL=k.W[nm.index('HandR')],k.W[nm.index('HandL')]
    keep=F[~(wl[F].min(1)>cut)];src=F[wr[F].min(1)>take];ids=np.unique(src);mp=-np.ones(len(X),int);mp[ids]=np.arange(len(ids))+len(X)
    v=(X[ids]-hR)*[-1,1,1]*scale+hL;j=b['J'][ids].copy();sw=np.array([nm.index(a[:-1]+'L') if a.endswith('R') and a[:-1]+'L' in nm else i for i,a in enumerate(nm)]);j=sw[j];w=b['W'][ids];B2=blend(M,j,w);p=np.linalg.solve(B2[:,:,:3],(v-B2[:,:,3])[...,None])[...,0]
    def dirn(a):
        c=nz(np.einsum('nab,nb->na',B[ids][:,:,:3],a))*[-1,1,1];return nz(np.linalg.solve(B2[:,:,:3],c[...,None])[...,0])
    N=dirn(b['N'][ids]);T=np.c_[dirn(b['T'][ids,:3]/126),-np.sign(b['T'][ids,3])]
    o=dict(P=np.r_[b['P'],p],N=np.r_[b['N'],N],T=np.r_[np.c_[b['T'][:,:3]/126,np.sign(b['T'][:,3])],T],U=np.r_[b['U'],b['U'][ids]],J=np.r_[b['J'],j],W=np.r_[b['W'],w],I=np.r_[keep,mp[src][:,[0,2,1]]])
    # викинути вершини, які більше нікому не потрібні
    u=np.unique(o['I']);m=-np.ones(len(o['P']),int);m[u]=np.arange(len(u));r={a:o[a][u] for a in'PNTUJW'};r['I']=m[o['I']];print('кулак: прибрано',len(F)-len(keep),'додано',len(src),'вершин',len(u),'трик.',len(r['I']));return r
if __name__=='__main__':
    k=Kn(BASE+'lycar1.kn.gz');b=body(k);wr,wl=hw(k,b,'R'),hw(k,b,'L');M=mats(k);X,_=canon(M,b);nm=k.H['n']
    for q,w in(('R',wr),('L',wl)):
        h=k.W[nm.index('Hand'+q)];d=X-h
        for lo,hi in((.02,.35),(.35,.7),(.7,1.01)):
            s=(w>lo)&(w<=hi);print(q,lo,hi,s.sum(),d[s].min(0).round(3) if s.any() else'',d[s].max(0).round(3) if s.any() else'')
    print(sorted(set(np.array(nm)[b['J'][(wl>.02)&(b['W'].max(1)>0)]].ravel())))
    print('T.w',np.unique(b['T'][:,3]),'норм',np.abs(np.linalg.norm(b['N'],axis=1)-1).max().round(3))
