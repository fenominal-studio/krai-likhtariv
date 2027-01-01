# g/paint.py — фарба гри з карт: затінення, світло згори, блиск металу, маска металу в прозорості
import sys;sys.path.insert(0,'/home/claude/dk')
import numpy as np,cv2
GN=dict(sw=1.10,ew=1.5)
def paint(n,size=1024,mode='game'):
    m=np.load(f'g/{n}_maps.npz');g=lambda k:m[k].astype('f4');C,ao,me,ro,on,pos,ts=g('col'),g('ao')[...,0],g('met')[...,0],g('rou')[...,0],g('on'),g('pos'),g('nor')
    me=np.clip((me-.35)/.4,0,1);a=np.clip(ao*1.12,0,1);L=C*GN[n]*(.20+.80*a**1.15)[...,None]*(.93+.17*np.clip(on[...,1],-1,1))[...,None]
    # випуклі ребра трохи світліші, западини темніші — як у мальованих моделях
    ym=L.mean(2);bl=cv2.GaussianBlur(ym,(0,0),L.shape[0]/170.);k=np.clip((ym+.02)/(bl+.02),.6,1.8)**.35;L=L*k[...,None];lm=L@np.array([.3,.55,.15],'f4');S=np.clip(lm,0,1);S=S*S*(3-2*S);g2=(lm*.68+S*.38)/np.maximum(lm,1e-3);I=np.clip(L*g2[...,None],0,1)
    gl=me*(1-np.clip((ro-.25)/.5,0,1)*.55);A=1-.62*gl
    O=np.dstack([I[...,::-1],A]);O=cv2.resize(O,(size,size),interpolation=cv2.INTER_AREA);T=ts.copy();T=cv2.resize(T,(size,size),interpolation=cv2.INTER_AREA);T/=np.linalg.norm(T,axis=2,keepdims=True)+1e-9;return O,T
if __name__=='__main__':
    for n in sys.argv[1:]:
        O,T=paint(n);cv2.imwrite(f'web/{n}_col.webp',(np.clip(O,0,1)*255+.5).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,86]);N=np.dstack([np.zeros(T.shape[:2],'f4')+.5,T[...,1]*.5+.5,T[...,0]*.5+.5]);cv2.imwrite(f'web/{n}_nor.webp',(np.clip(N,0,1)*255+.5).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,88]);import os;print(n,os.path.getsize(f'web/{n}_col.webp')//1024,os.path.getsize(f'web/{n}_nor.webp')//1024,'КБ')
