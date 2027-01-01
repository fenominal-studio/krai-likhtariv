import sys;sys.path.insert(0,'/home/claude/dk')
import numpy as np,wl,ras,split as S,rigs,skin
d=np.load('g/ew_low.npz');V,F=d['V'],d['F'];c=np.load('g/ew_vc.npy');J=rigs.R_['ew']['J'];N=S.vnorm(V,F)
sg=lambda a,b:skin.seg(V.astype(float),J[a],J[b])[0]
dl=np.min([sg('ThighR','CalfR'),sg('CalfR','FootR'),sg('ThighL','CalfL'),sg('CalfL','FootL')],0);da=np.min([sg('ArmR','ForeR'),sg('ForeR','HandR'),sg('ArmL','ForeL'),sg('ForeL','HandL'),sg('HandL','HandEndL')],0);dt=np.min([sg('Hips','Spine'),sg('Spine','Chest'),sg('Chest','Neck')],0)
x,y,z=V.T;lum=c.mean(1)
# плащ
# задня межа тіла залежить від x: площина, повернута разом із тілом
a=np.radians(-31.);fw=np.array([np.sin(a),0,np.cos(a)]);rt=np.array([np.cos(a),0,-np.sin(a)]);P=V-np.array([-.145,0,-.0]);bk=-(P@fw);lt=P@rt
print('назад',np.percentile(bk,[1,50,99]).round(2),'вбік',np.percentile(lt,[1,99]).round(2))
s1=(y<.50)&(bk>.215)&(lum<.16)&(dl>.10)&(da>.10);s1|=(y<.30)&(y>-.6)&(x>.26)&(lum<.2)&(da>.09)
s0=(dl<.085)|(da<.085)|(dt<.15)|(bk<.02)&(x<.18)|(y>.60)&(bk<.2)|(y>.66)|(lum>.33)&(da<.16)
xc=S.walker(V,F,s1,s0&~s1,c);mc=xc>.5
# спідниця
e1=(y<.02)&(y>-.6)&(dl>.122)&(lum<.2)&~mc&(da>.07)&(xc<.2);e1|=(y<.02)&(y>-.5)&(N[:,2]>.2)&(z>.10)&(dl>.115)&(lum<.2)&~mc&(da>.08)
e0=(dl<.088)|(y>.17)|mc|(lum>.36)|(da<.07)|(dt<.08)
xs=S.walker(V,F,e1&~e0,e0,c);ms=(xs>.5)&~mc
np.savez('g/ew_cl.npz',xc=xc,xs=xs,bk=bk,lt=lt);print('плащ',mc.sum(),'спідниця',ms.sum())
fc=np.where((mc[F].mean(1)>.5)[:,None],[.25,.5,1.],np.where((ms[F].mean(1)>.5)[:,None],[1.,.45,.2],[.75,.75,.7]))
import importlib.util as iu
sp=iu.spec_from_file_location('grid','/home/claude/dk/g/grid.py');g=iu.module_from_spec(sp);sp.loader.exec_module(g);p=np.pi/2
g.grid('ew',[(0,(0,-.1,0)),(p,(0,-.1,0)),(2*p,(0,-.1,0)),(3*p,(0,-.1,0))],620,760,420,'g/v4.jpg',1.,fc);k=~(mc[F].any(1));g.grid('ew',[(0,(-.1,-.2,0)),(p,(0,-.2,0)),(2*p,(-.1,-.2,0)),(3*p,(0,-.2,0))],620,760,700,'g/v5.jpg',1.,fc,k)
