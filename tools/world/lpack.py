# lpack.py – дивовижі: pv out.jpg ключі | bake [ключі].  Кожна річ окремим файлом, вантажиться, коли герой підходить
import sys,os,json,gzip,pickle,hashlib,time,numpy as np,warnings
warnings.filterwarnings('ignore')
from PIL import Image
import pvw,lm,bake,cv2
from lm import *
from wpack import tone,sig
H=os.path.dirname(os.path.abspath(__file__));A=H+'/../divo/assets';C='/tmp/lm_cache';os.makedirs(C,exist_ok=True);os.makedirs(A,exist_ok=True)
MC=['#3a3a50','#6a6e7c','#9ca0a0','#ccccc0','#f8f4e0'];OCH_=['#5a2a34','#9a4e34','#d08a4c','#f0c07c','#fff0c8'];CV=['#2a2038','#4a3a4a','#74605e','#a08878','#d8c0a0'];SD_=['#7a4438','#b47a48','#e0b068','#f6d898','#fff4d0'];NG=['#1a2444','#34486a','#5a7690','#90aab4','#d4e4dc']
LVG=LF;JL=dict(c=['#124a34','#1f7a40','#4caa48','#9cdc5c','#f0ffb0'],r=.16)
CRV_=dict(c=['#3a1a7a','#6a3ad0','#a878ff','#dcc0ff','#ffffff'],r=.14,e=.95,h=.2,g=.5);CRC=dict(c=['#0e4a7a','#1f90c0','#5cd4ec','#c0f8ff','#ffffff'],r=.14,e=.95,h=.2,g=.5);CRO_=dict(c=['#b0401e','#f07a2a','#ffae48','#ffdc88','#fffae0'],r=.14,e=.95,h=.2,g=.5)
head=lambda c,b,cov:dict(stone=st(c),beard=st(b),dark=DK,moss=cov,snow=cov,leaf=LF,wax=WAX,flame=FL)
L={
 'ghead':(lambda:ghead('moss'),2300,210,{'a':head(GREY,MC,MO),'b':head(OCH_,SD_,dict(c=['#124a34','#1f7a40','#4caa48','#9cdc5c','#f0ffb0'],r=.3,e=.3))}),
 'gheads':(lambda:ghead('snow'),2200,210,{'a':head(GREY,MC,SN)}),
 'gtrunk':(gtrunk,2300,220,{'a':{'bark':BK,'in':DK,'gold':GO,'flame':FL,'fung':dict(c=['#8a4a2c','#d88a3c','#ffc864','#ffeab0','#ffffff']),'gill':dict(c='#f0dcc0'),'moss':MO,'stone':ST},
   'b':{'bark':dict(c=['#1a1a34','#34304a','#584c60','#84747c','#c4b4a4'],r=.26,e=.6,pat=stripes('#241a34',2.2,.16,.35,1,1.2)),'in':DK,'gold':GO,'flame':FLB,'fung':dict(c=['#1f6a8a','#3ab4c0','#8cf0e0','#d8fff4','#ffffff'],g=.35),'gill':dict(c='#d8f0e0'),'moss':dict(c=['#123c44','#1f6a60','#3c9c78','#84d49c','#dcffd0'],r=.3),'stone':ST}}),
 'gantl':(gantl,2400,250,{'a':{'bone':BN,'horn':HN,'dark':DK,'moss':MO,'flame':FLB,'gold':GO,'stone':ST}}),
 'gring':(gring,2000,240,{'a':{'stone':st(GREY),'moss':MO,'flame':FLB},'b':{'stone':st(NG),'moss':dict(c=['#1a3a5a','#2f6a7a','#5aa094','#a0dcb8','#e8ffe0'],r=.3),'flame':FLV},'c':{'stone':st(SD_),'moss':dict(c=['#6a5a2a','#9c8c34','#d0bc4c','#f0e488','#fffcd0'],r=.3),'flame':FL}}),
 'garch':(lambda:garch('none'),1900,240,{'a':{'stone':st(OCH_,1.1,.03,strata(2.2))},'b':{'stone':st(GREY)}}),
 'garchs':(lambda:garch('snow'),2000,240,{'a':{'stone':st(GREY),'snow':SN}}),
 'gribs':(gribs,2600,260,{'a':{'bone':BN,'horn':HN,'dark':DK,'stone':st(SD_)},'c':{'bone':dict(c=['#1e161c','#4a3c42','#8a7670','#c8b4a0','#fff0d8'],r=.24,e=.5,pat=crack(1.5,.05,'#ff6a1e',.9,.8,.25,seed=6)),'horn':dict(c=['#140e14','#2c2026','#4c3a3c','#7c645c','#c0a48c'],r=.24,e=.6),'dark':FL,'stone':st(['#100b12','#221a22','#3a2e34','#5e4c4e','#a08880'])},'b':{'bone':dict(c=['#4a4a68','#8a8ca0','#c4ccd0','#eef4f0','#ffffff'],r=.22,e=.5,pat=crack(2.0,.03,seed=6)),'horn':HN,'dark':DK,'stone':ST}}),
 'glant':(glant,2400,230,{'a':{'gold':GO,'glass':dict(c=['#c8682a','#ffa040','#ffd478','#fff4c8','#ffffff'],r=.18,g=.42,pat=crack(1.5,.05,'#7a3a24',.8,0,.1,seed=3)),'roof':dict(c=['#14303c','#24525c','#3c7c7c','#74b4a4','#d0f0d8'],r=.2,e=.8),'in':dict(c='#5a2a1c'),'flame':FL,'moss':MO,'leaf':LF,'stone':ST}}),
 'ggeod':(ggeod,2400,230,{'a':{'stone':st(CV),'rim':dict(c=['#5a3a8a','#9a78c8','#d8c0f0','#fff4ff','#ffffff'],r=.12),'in':dict(c='#3a1a5a'),'crys':CRV_,'moss':dict(c=['#123c44','#1f6a60','#3c9c78','#84d49c','#dcffd0'],r=.3)},'b':{'stone':st(OCH_),'rim':dict(c=['#a04a24','#e08a3c','#ffc878','#fff0c8','#ffffff'],r=.12),'in':dict(c='#5a1a1c'),'crys':CRO_,'moss':dict(c=['#5a3a2a','#8a5a34','#c08a44','#ecc070','#fff0c0'],r=.3)}}),
 'ghand':(ghand,2200,220,{'a':{'stone':st(CV),'nail':dict(c='#d8c0a0'),'crys':CRC,'moss':dict(c=['#123c44','#1f6a60','#3c9c78','#84d49c','#dcffd0'],r=.3)},'b':{'stone':st(GREY),'nail':dict(c='#dcdcd0'),'crys':CRO_,'moss':MO}}),
 'gice':(gice,1900,230,{'a':{'ice':dict(c=['#1a4a9a','#3c88d4','#86ccf4','#d4f4ff','#ffffff'],r=.16,e=.95,h=.24,g=.18),'snow':SN}}),
 'gamm':(gamm,2300,240,{'a':{'shell':dict(c=['#6a2a48','#b8584e','#ea9a68','#ffd09c','#fff2dc'],r=.22,e=.6,h=.10,t=-.07),'ridge':dict(c=['#6a2438','#a84040','#dc7050','#ffb488','#ffe4c8'],r=.16,t=-.10),'in':dict(c='#5a2a4a'),'sand':dict(c=['#b08a5c','#dcbc84','#f4dca8','#fff4d4','#ffffff'],r=.14),'star':dict(c=['#b0303a','#f0604c','#ffa070','#ffd8b0','#ffffff'],r=.14),'cor':dict(c=['#a02a6a','#e85a94','#ff9cbc','#ffd8e4','#ffffff'],r=.14)}}),
 'gsword':(gsword,2000,260,{'a':{'steel':dict(c=['#2a3048','#54607a','#8c9cac','#ccd8d8','#ffffff'],r=.24,e=.9,pat=spots(2.2,'#a8623c',.20,.34,.55,0,seed=5)),'edge':dict(c=['#3a4258','#74849a','#b0c0c8','#e8f4f0','#ffffff'],r=.2,e=.9),'gold':{**GO,'h':.05,'t':-.12},'gem':FL,'grip':dict(c=['#2a1420','#54242c','#844038','#b87450','#f0c898'],r=.2,h=.04,t=-.12),'cloth':dict(c=['#3a0c20','#74182c','#ae2e34','#dc5c44','#ffb488'],r=.2,h=.04,t=-.14),'stone':ST,'moss':MO},'b':{'steel':dict(c=['#2a3048','#54607a','#8c9cac','#ccd8d8','#ffffff'],r=.24,e=.9,pat=spots(2.2,'#a8623c',.20,.34,.55,0,seed=5)),'edge':dict(c=['#3a4258','#74849a','#b0c0c8','#e8f4f0','#ffffff'],r=.2,e=.9),'gold':{**GO,'h':.05,'t':-.12},'gem':FL,'grip':dict(c=['#2a1420','#54242c','#844038','#b87450','#f0c898'],r=.2,h=.04,t=-.12),'cloth':dict(c=['#3a0c20','#74182c','#ae2e34','#dc5c44','#ffb488'],r=.2,h=.04,t=-.14),'stone':st(['#100b12','#221a22','#3a2e34','#5e4c4e','#a08880'],1.3,.035,crack(1.0,.06,'#ff6a1e',.95,.85,.16,seed=9)),'moss':dict(c=['#1a1216','#33262a','#584648','#8c7670','#d0b4a0'],r=.3)}})}
def get(k):
    f,tr,rs,_=L[k];s=lead(f(),'crys','flame','gold','horn','in','dark','gem','nail','star','cor');PR,Q=s.bake_arr();h=hashlib.md5(PR.tobytes()+Q.tobytes()+str((tr,rs,list(s.mats),2)).encode()).hexdigest()[:12];fn=f'{C}/{k}_{h}.pkl'
    if os.path.exists(fn):return pickle.load(open(fn,'rb'))
    t=time.time();M=bake.mesh(s,tr,rs);g=bake.surf(s,M,1024);o=dict(S=M,G=g,name=k);pickle.dump(o,open(fn,'wb'));print(k,len(M['f']),'тр.',np.round(M['lo'],1),np.round(M['hi'],1),round(time.time()-t,1),'с',flush=True);return o
def tex(o,pal,size):I=bake.finish(bake.paint(o['G'],pal),o['G']['m'],size);I[...,:3]=tone(I[...,:3]);return I
if __name__=='__main__':
    if sys.argv[1]=='pv':
        R=[]
        for q in sys.argv[3].split(','):
            k,v=(q.split(':')+['a'])[:2];o=get(k);I=tex(o,L[k][3][v],640);R.append(np.hstack([bake.view(o['S'],I,a,e,400) for a,e in((.0,.72),(-.9,.55))]))
        while len(R)%2:R.append(np.zeros_like(R[0]))
        M=np.vstack([np.hstack(R[i:i+2]) for i in range(0,len(R),2)]);cv2.imwrite(sys.argv[2],cv2.cvtColor(M,cv2.COLOR_RGB2BGR),[1,90]);print(M.shape)
    else:
        ks=sys.argv[2].split(',') if len(sys.argv)>2 else list(L);tot=0
        for k in ks:
            o=get(k);M=o['S'];buf=b'';HD={'s':{},'k':{'m':[k,0,0,768]},'w':768,'h':768}
            def put(a):
                global buf
                while len(buf)%4:buf+=b'\0'
                q=len(buf);buf+=a.tobytes();return q
            def enc(a):d=np.diff(a.astype(np.int32),axis=0,prepend=0).astype(np.int16).T.ravel().copy().view(np.uint8);return put(np.concatenate([d[0::2],d[1::2]]))
            v=M['v'];sc=float(np.abs(v).max()/4000);ix=M['f'].ravel();HD['s'][k]=dict(nv=len(v),ni=len(ix),sc=round(sc,8),P=enc(np.round(v/sc).astype(np.int16)),N=enc(np.round(M['n']*15).astype(np.int16)),U=enc(np.round(np.clip(M['uv'],0,1)*1023).astype(np.int16)),I=enc(ix.astype(np.int32)[:,None]))
            h=json.dumps(HD,separators=(',',':')).encode();h+=b' '*(-len(h)%4);open(f'{A}/dv_{k}.gz','wb').write(gzip.compress(np.uint32(len(h)).tobytes()+h+buf,9,mtime=0));tot+=os.path.getsize(f'{A}/dv_{k}.gz')
            for vv,pal in L[k][3].items():Image.fromarray((np.clip(tex(o,pal,768),0,1)*255+.5).astype(np.uint8),'RGBA').save(f'{A}/dv_{k}_{vv}.webp',quality=82,method=6,alpha_quality=60,exact=True);tot+=os.path.getsize(f'{A}/dv_{k}_{vv}.webp')
            print(k,'вершин',len(v),flush=True)
        print('разом КБ',tot//1024)
