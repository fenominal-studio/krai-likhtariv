# зібрати файли гри в латку lyc
import sys;sys.path.insert(0,'/home/claude/dk');sys.path.insert(0,'/home/claude/dk/g')
import numpy as np,cv2,os,shutil,pack,paint
O='/home/claude/post/c22/lyc/assets';os.makedirs(O,exist_ok=True)
for n,f in(('sw','lycar1'),('ew','lycar2')):
    C,T=paint.paint(n,1024);cv2.imwrite(f'g/{n}_c.webp',(np.clip(C,0,1)*255+.5).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,80]);N=np.dstack([T[...,2],T[...,1],T[...,0]])*.5+.5;cv2.imwrite(f'{O}/{f}.nor.webp',(np.clip(N,0,1)*255+.5).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,78]);pack.build(n,dict(col=f'g/{n}_c.webp'),f'{O}/{f}.kn.gz');print(f,os.path.getsize(f'g/{n}_c.webp')//1024,'фарба',os.path.getsize(f'{O}/{f}.nor.webp')//1024,'рельєф',os.path.getsize(f'{O}/{f}.kn.gz')//1024,'разом КБ')
shutil.copy('web/knights.js',O+'/knights.js')
