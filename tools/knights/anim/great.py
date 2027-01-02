# great.py — дворучний меч із довгого: руків'я на дві руки, ширший і довший клинок, бокові шипи над гардою
from kit import *
def part(k,q):
    n=q['nv'];return k.d16(q['P'],n,3)*q['s'],k.d8(q['N'],n,3)/126,k.d8(q['T'],n,4)/126,k.d16(q['U'],n,2,0),k.d16(q['I'],q['ni'],1,0).reshape(-1,3)
def great(k,lug=0):
    V,N,T,U,F=part(k,k.H['sw']);V,N,T=V.copy(),N.copy(),T.copy();y=V[:,1].copy();sy=np.ones(len(y));sx=sy.copy();sz=sy.copy();Y=y.copy()
    a=y<-.115;Y[a]=(y[a]+.115)*1.3-.345;sy[a]=sx[a]=sz[a]=1.3
    a=(y>=-.115)&(y<.075);Y[a]=-.345+(y[a]+.115)*2.38;sy[a]=2.38;sx[a]=sz[a]=1.06
    a=(y>=.075)&(y<.19);Y[a]=.075+(y[a]-.075)*1.25;sy[a]=1.25;sx[a]=1.42;sz[a]=1.38
    a=y>=.19;Y[a]=.219+(y[a]-.19)*1.27;sy[a]=1.27;w=ss(.19,.24,y[a]);sx[a]=1.42+(1.78-1.42)*w;sz[a]=1.38+.14*w
    V[:,0]*=sx;V[:,2]*=sz;V[:,1]=Y;N=nz(N/np.stack([sx,sy,sz],1));T[:,:3]=nz(T[:,:3]*np.stack([sx,sy,sz],1))
    if lug:
        sg=np.sign(V[:,2][np.abs(V[:,2]).argmax()]);V0,Y0=V.copy(),Y
        for s in(1,-1):
            e=V0[(np.abs(Y0-.36)<.08)&(np.sign(V0[:,0])==s)];x0=np.abs(e[:,0]).max()*.96;i=np.argmin(np.abs(y-.24)+np.abs(V0[:,0]*s-.03)+np.abs(V0[:,2])*4);u=U[i];P=np.array([[x0*s,.315,0],[x0*s,.425,0],[(x0+.060)*s,.405,0],[x0*.7*s,.372,sg*.019]]);b=len(V)
            f=np.array([[0,2,3],[2,1,3]]);n=np.zeros((4,3))
            for t in f:
                m=np.cross(P[t[1]]-P[t[0]],P[t[2]]-P[t[0]]);
                if m[2]*sg<0:m=-m
                n[t]+=nz(m)
            f=np.array([t if np.cross(P[t[1]]-P[t[0]],P[t[2]]-P[t[0]])[2]*sg>0 else t[[0,2,1]] for t in f]);V=np.r_[V,P];N=np.r_[N,nz(n)];T=np.r_[T,np.tile([0,1,0,1.],(4,1))];U=np.r_[U,np.array([u+[0,0],u+[0,260],u+[200,120],u+[90,120]])%65536];F=np.r_[F,f+b]
    return V,N,T,U,F
if __name__=='__main__':
    k=Kn(BASE+'lycar1.kn.gz');S=great(k);print(S[0].min(0).round(3),S[0].max(0).round(3),len(S[0]),len(S[4]))
