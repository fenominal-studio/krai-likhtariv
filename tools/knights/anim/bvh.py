# читання BVH (CMU, перетворення B. Hahne): світові повороти відносно Т-пози і положення суглобів
import numpy as np,glob,os
def eul(a,o):
    a=np.radians(a);c,s=np.cos(a),np.sin(a);z=np.zeros_like(a);e=np.ones_like(a)
    M={'X':[[e,z,z],[z,c,-s],[z,s,c]],'Y':[[c,z,s],[z,e,z],[-s,z,c]],'Z':[[c,-s,z],[s,c,z],[z,z,e]]}[o]
    return np.moveaxis(np.array(M),(0,1),(-2,-1))
class Bvh:
    def __init__(b,f):
        t=open(f).read().split();i=0;b.n=[];b.p=[];b.o=[];b.c=[];st=[];k=0;end=0
        while t[i]!='MOTION':
            w=t[i]
            if w in('ROOT','JOINT'):b.n.append(t[i+1]);b.p.append(st[-1] if st else -1);b.o.append(None);b.c.append([]);cur=len(b.n)-1;i+=2;continue
            if w=='End':b.n.append('End'+str(len(b.n)));b.p.append(st[-1]);b.o.append(None);b.c.append([]);cur=len(b.n)-1;i+=2;continue
            if w=='{':st.append(cur)
            elif w=='}':st.pop()
            elif w=='OFFSET':b.o[st[-1]]=[float(x) for x in t[i+1:i+4]];i+=4;continue
            elif w=='CHANNELS':n=int(t[i+1]);b.c[st[-1]]=t[i+2:i+2+n];i+=2+n;continue
            i+=1
        F=int(t[i+2]);b.dt=float(t[i+5]);D=np.array(t[i+6:],float).reshape(F,-1);b.F=F;b.o=np.array(b.o);J=len(b.n);R=np.zeros((F,J,3,3));X=np.zeros((F,J,3));k=0
        for j in range(J):
            L=np.repeat(np.eye(3)[None],F,0);P=np.repeat(b.o[j][None],F,0)
            for c in b.c[j]:
                if c[1:]=='position':P=P.copy();P[:,'XYZ'.index(c[0])]=D[:,k] if j==0 else P[:,'XYZ'.index(c[0])]+D[:,k]
                else:L=L@eul(D[:,k],c[0])
                k+=1
            if b.p[j]<0:R[:,j]=L;X[:,j]=P
            else:q=b.p[j];R[:,j]=R[:,q]@L;X[:,j]=X[:,q]+np.einsum('fab,fb->fa',R[:,q],P)
        b.i={n:j for j,n in enumerate(b.n)};b.R=R@np.swapaxes(R[:1],-1,-2);b.X=X
    def x(b,n):return b.X[:,b.i[n]]
    def r(b,n):return b.R[:,b.i[n]]
def find(n):return glob.glob(os.environ.get('CMU','cmu-mocap/data')+f'/**/{n}.bvh',recursive=True)[0]   # CMU — тека з .bvh
