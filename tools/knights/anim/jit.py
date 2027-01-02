from kit import *
import sys
for f,lim in((1,0),(2,0)):
    k=Kn(OUT+f'lycar{f}.kn.gz')
    for n in k.H['cl']:
        if n in('backr','rise','leap','heavy','dash','bash','parry','roll','die','pick','use'):continue
        D,H,c=k.clip(n);dt=c['d']/(c['f']-1);v=np.degrees(np.linalg.norm(m2v(np.swapaxes(D[:-1],-1,-2)@D[1:]),axis=-1))/dt;a=np.abs(np.diff(v,axis=0))/dt;o=[]
        for i,b in enumerate(MB):
            j=int(v[:,i].argmax());o.append((int(v[j,i]),b,round(j*dt,2)))
        o.sort(reverse=True);L=np.degrees(np.linalg.norm(m2v(np.swapaxes(D[0],-1,-2)@D[-1]),axis=-1)).max() if c['l'] else 0
        # рвані місця: стрибок швидкості, що одразу вертається
        jk=np.abs(v[1:-1]-(v[:-2]+v[2:])/2);q=np.unravel_index(jk.argmax(),jk.shape);print(f,n,'|',*[f'{x[1]} {x[0]}°/с@{x[2]}' for x in o[:3]],'| ривок',int(jk.max()),MB[q[1]],round((q[0]+1)*dt,2),'| шов',round(float(L),2))
