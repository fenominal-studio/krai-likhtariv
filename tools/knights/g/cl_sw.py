import sys;sys.path.insert(0,'/home/claude/dk')
import numpy as np,wl,ras,split as S,rigs
d=np.load('g/sw_low.npz');V,F=d['V'],d['F'];c=np.load('g/sw_vc.npy');J=rigs.R_['sw']['J']
def seg(P,a,b):
    t=np.clip(((P-a)@(b-a))/((b-a)@(b-a)),0,1);return np.linalg.norm(P-a-(b-a)*t[:,None],axis=1),t
dl=np.min([seg(V,J[a],J[b])[0] for a,b in(('ThighR','CalfR'),('CalfR','FootR'),('ThighL','CalfL'),('CalfL','FootL'))],0)
r,g,b=c.T;blue=(b>r*1.22)&(b>.09);brown=(r>b*1.18)
y=V[:,1]
s1=blue&(y<.135)&(y>-.9)&(dl>.055)
s0=(y>.19)|(dl<.05)|(brown&(y<.16)&(dl<.10))|(y<-.72)|(brown&(y>0)&(y<.19))
# наколінники
for q in'RL':
    k=J['Calf'+q];s0|=(np.linalg.norm(V-k-[0,0,.07],axis=1)<.075)&~blue
x=S.walker(V,F,s1,s0&~s1,c.astype('f4'));np.save('g/sw_cl.npy',x);m=x>.5;print(m.sum())
fc=np.where(m[F].mean(1)[:,None]>.5,[.2,.45,1.],[.8,.7,.55])
R=[np.asarray(ras.view(V,F,a,0,520,760,c=(.2,-.25,-.22),s=640,fc=fc,gain=1.)) for a in(0,np.pi/2,np.pi,-np.pi/2)];ras.save('g/v1.jpg',np.hstack(R))
