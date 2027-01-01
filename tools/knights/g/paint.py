# g/paint.py — фарба гри з карт: затінення, світло згори, блиск металу, маска металу в прозорості
import sys;sys.path.insert(0,'/home/claude/dk')
import numpy as np,cv2
GN=dict(sw=1.10,ew=1.5)
def sat(I,k):l=(I@np.array([.3,.55,.15],'f4'))[...,None];return np.clip(l+(I-l)*k,0,1)
# камера гри далеко: темні місця світліші й насиченіші, щоб лицаря було видно серед яскравого світу
def lift(n,I,me):
    l=I@np.array([.3,.55,.15],'f4');r,g,b=I[...,0],I[...,1],I[...,2]
    if n=='sw':
        bl=np.clip((b-np.maximum(r,g)*1.06)/np.maximum(b,.02)*5,0,1);bl=cv2.GaussianBlur(bl,(0,0),1.2)          # синя тканина
        I=I*(np.maximum(l,1e-3)**-.20*.86)[...,None];I=sat(I,1.16)
        T=sat(I,.80)*np.array([1.12,1.16,1.22],'f4');I=I+(T-I)*bl[...,None]
        m=me*np.clip((l-.10)/.3,0,1);I=I*(1+.14*m)[...,None]
    else:
        I=I*(np.maximum(l,1e-3)**-.24*.84)[...,None];I=sat(I,1.06);d=np.clip(1-l/.16,0,1)*(1-me)
        I=I+np.array([.030,.022,.040],'f4')*d[...,None]
        rd=np.clip((r-np.maximum(g,b)*1.45)/np.maximum(r,.03)*3,0,1);I=I+np.stack([I[...,0]*.10,I[...,1]*-.05,I[...,2]*-.02],-1)*rd[...,None]
    return np.clip(I,0,1)
def paint(n,size=1024,mode='game'):
    m=np.load(f'g/{n}_maps.npz');g=lambda k:m[k].astype('f4');C,ao,me,ro,on,pos,ts=g('col'),g('ao')[...,0],g('met')[...,0],g('rou')[...,0],g('on'),g('pos'),g('nor')
    me=np.clip((me-.35)/.4,0,1);a=np.clip(ao*1.12,0,1);L=C*GN[n]*(.20+.80*a**1.15)[...,None]*(.93+.17*np.clip(on[...,1],-1,1))[...,None]
    # випуклі ребра трохи світліші, западини темніші — як у мальованих моделях
    ym=L.mean(2);bl=cv2.GaussianBlur(ym,(0,0),L.shape[0]/170.);k=np.clip((ym+.02)/(bl+.02),.6,1.8)**.35;L=L*k[...,None];lm=L@np.array([.3,.55,.15],'f4');S=np.clip(lm,0,1);S=S*S*(3-2*S);g2=(lm*.68+S*.38)/np.maximum(lm,1e-3);I=np.clip(L*g2[...,None],0,1)
    I=lift(n,I,me)
    gl=me*(1-np.clip((ro-.25)/.5,0,1)*.55);A=1-.62*gl
    O=np.dstack([I[...,::-1],A]);O=cv2.resize(O,(size,size),interpolation=cv2.INTER_AREA);T=ts.copy();T=cv2.resize(T,(size,size),interpolation=cv2.INTER_AREA);T/=np.linalg.norm(T,axis=2,keepdims=True)+1e-9;return O,T
if __name__=='__main__':
    for n in sys.argv[1:]:
        O,T=paint(n);cv2.imwrite(f'web/{n}_col.webp',(np.clip(O,0,1)*255+.5).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,86]);N=np.dstack([np.zeros(T.shape[:2],'f4')+.5,T[...,1]*.5+.5,T[...,0]*.5+.5]);cv2.imwrite(f'web/{n}_nor.webp',(np.clip(N,0,1)*255+.5).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,88]);import os;print(n,os.path.getsize(f'web/{n}_col.webp')//1024,os.path.getsize(f'web/{n}_nor.webp')//1024,'КБ')
