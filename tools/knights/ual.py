import json,struct,numpy as np,os
def load(p):
    if p.endswith('.glb'):
        b=open(p,'rb').read();n=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+n]);bufs=[b[20+n+8:]]
    else:g=json.load(open(p));bufs=[open(os.path.join(os.path.dirname(p),x['uri']),'rb').read() for x in g['buffers']]
    def acc(i):
        a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];dt={5126:'f4',5123:'u2',5125:'u4',5121:'u1',5122:'i2',5120:'i1'}[a['componentType']];k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride');
        if st and st!=np.dtype(dt).itemsize*k:return np.stack([np.frombuffer(bufs[v['buffer']],dt,k,o+j*st) for j in range(a['count'])])
        x=np.frombuffer(bufs[v['buffer']],dt,a['count']*k,o).reshape(-1,k);return x
    return g,acc
def qm(q):
    q=np.asarray(q,float);x,y,z,w=np.moveaxis(q/np.linalg.norm(q,axis=-1,keepdims=True),-1,0);return np.stack([np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],-1),np.stack([2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],-1),np.stack([2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1)],-2)
class Rig:
    def __init__(s,p):
        s.g,s.acc=load(p);N=s.g['nodes'];s.names=[n.get('name','') for n in N];s.par=[-1]*len(N)
        for i,n in enumerate(N):
            for c in n.get('children',[]):s.par[c]=i
        s.T0=np.array([n.get('translation',[0,0,0]) for n in N],float);s.R0=np.array([n.get('rotation',[0,0,0,1]) for n in N],float);s.S0=np.array([n.get('scale',[1,1,1]) for n in N],float);s.order=[];st=[i for i in range(len(N)) if s.par[i]<0]
        while st:i=st.pop(0);s.order.append(i);st+=N[i].get('children',[])
        s.clips={a['name']:a for a in s.g['animations']}
    def glob(s,T,R,S):
        """T,R,S: [кадр,вузол,…] → світові позиції й матриці"""
        f=T.shape[0];P=np.zeros((f,len(s.par),3));M=np.zeros((f,len(s.par),3,3));L=qm(R)*S[:,:,None,:]
        for i in s.order:
            p=s.par[i]
            if p<0:P[:,i]=T[:,i];M[:,i]=L[:,i]
            else:P[:,i]=P[:,p]+np.einsum('fab,fb->fa',M[:,p],T[:,i]);M[:,i]=np.einsum('fab,fbc->fac',M[:,p],L[:,i])
        return P,M/np.linalg.norm(M,axis=2,keepdims=True)
    def sample(s,name,fps=30):
        a=s.clips[name];d=max(s.acc(x['input']).max() for x in a['samplers']);n=int(round(d*fps))+1;t=np.linspace(0,d,n);T=np.repeat(s.T0[None],n,0);R=np.repeat(s.R0[None],n,0);S=np.repeat(s.S0[None],n,0)
        for c in a['channels']:
            sm=a['samplers'][c['sampler']];k=s.acc(sm['input'])[:,0].astype(float);v=s.acc(sm['output']).astype(float);i=c['target']['node'];pt=c['target']['path']
            if sm.get('interpolation')=='CUBICSPLINE':v=v.reshape(len(k),3,-1)[:,1]
            j=np.clip(np.searchsorted(k,t,side='right')-1,0,max(0,len(k)-2));u=np.clip((t-k[j])/np.maximum(k[np.minimum(j+1,len(k)-1)]-k[j],1e-9),0,1)[:,None];a0,a1=v[j],v[np.minimum(j+1,len(k)-1)]
            if sm.get('interpolation')=='STEP':u=u*0
            if pt=='rotation':sg=np.sign((a0*a1).sum(1,keepdims=True));sg[sg==0]=1;q=a0*(1-u)+a1*sg*u;R[:,i]=q/np.linalg.norm(q,axis=1,keepdims=True)
            elif pt=='translation':T[:,i]=a0*(1-u)+a1*u
            elif pt=='scale':S[:,i]=a0*(1-u)+a1*u
        return t,*s.glob(T,R,S)
if __name__=='__main__':
    A=Rig('ual1/AnimationLibrary_Godot_Standard.gltf');B=Rig('ual/UAL2_Standard.glb');print(B.names);P,M=A.glob(A.T0[None],A.R0[None],A.S0[None])
    for r,c in((A,'A_TPose'),(B,'A_TPose')):
        t,P,M=r.sample(c);print(len(t))
        for i,n in enumerate(r.names):
            if any(k in n.lower() for k in('hips','pelvis','spine','neck','head','arm','hand','shoulder','clav','thigh','shin','calf','foot','toe','ball','root')) and not n.lower().endswith(('.r','_r')):print(n,'←',r.names[r.par[i]] if r.par[i]>=0 else '-',P[0,i].round(3),'y-вісь',M[0,i][:,1].round(2),'z',M[0,i][:,2].round(2))
