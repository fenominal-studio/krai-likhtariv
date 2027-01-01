# pack.py – випікає всіх істот (з пам'яттю на диску) і складає для кожної землі beastsN.gz + beastsN.webp
import sys,os,json,gzip,pickle,hashlib,time,inspect,numpy as np,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sdf,bake,mk,pats
from PIL import Image
C='/tmp/bst_cache';os.makedirs(C,exist_ok=True);A=os.path.dirname(os.path.abspath(__file__))+'/assets';os.makedirs(A,exist_ok=True)
LIB=hashlib.md5((open(sdf.__file__).read()+inspect.getsource(bake.extract)+inspect.getsource(bake.mesh)+inspect.getsource(bake.surf)+inspect.getsource(bake.weights)).encode()).hexdigest()[:8]
SK={ # назва: (функція, трикутників, сторона малюнка)
 'burr':(lambda:mk.burr(),2300,384),'pumpkin':(lambda:mk.pumpkin(),3000,384),
 **{'golem_'+k:((lambda k=k:mk.golem(k)),n,448) for k,n in dict(moss=3400,slag=3000,ice=3200,obs=3200,sand=3400,root=3600,cloud=3200,forge=3400).items()},
 **{'imp_'+k:((lambda k=k:mk.imp(k)),n,384) for k,n in dict(ice=2100,fire=2400,storm=2100).items()},
 **{'mara_'+k:((lambda k=k:mk.mara(k)),n,384) for k,n in dict(mara=2200,mirage=2400,frost=2400,wisp=2400).items()},
 **{'crab_'+k:((lambda k=k:mk.crab(k)),n,384) for k,n in dict(crab=2900,beach=3200,ice=3000,chest=3400,hermit=3600,scorp=3000).items()},
 **{'boss_'+k:((lambda k=k:mk.boss(k)),n,640) for k,n in dict(gas=6400,noon=6600,deep=6400,cold=6600,sea=6800).items()}}
G,P=mk.GP,mk
BASE={'burr':('burr',P.BP),'pumpkin':('pumpkin',P.PP),'golem':('golem_moss',G['moss']),'ice':('imp_ice',P.IP['ice']),'mara':('mara_mara',P.MP['mara']),'crab':('crab_crab',P.CP['crab']),'ember':('imp_fire',P.IP['fire']),'slag':('golem_slag',G['slag'])}
S1={**{k:G['slag'][k] for k in('dark','eye')},'stone':G['stone1']['stone'],'crust':dict(c=['#4a1f34','#7e3436','#b4563c','#de8a50','#ffd098'],r=.22)}
KINDS=[{**BASE,'boss':('boss_gas',P.BSP['gas'])},
 {**BASE,'boss':('boss_noon',P.BSP['noon']),'sandg':('golem_sand',G['sand']),'stoneg':('golem_slag',S1),'mirage':('mara_mirage',P.MP['mirage'])},
 {**BASE,'boss':('boss_deep',P.BSP['deep']),'sandg':('golem_sand',G['sand']),'stoneg':('golem_slag',S1),'mirage':('mara_mirage',P.MP['mirage']),'scorp':('crab_scorp',P.CP['scorp']),'iceg':('golem_ice',G['ice']),'smithg':('golem_forge',G['forge'])},
 {**BASE,'boss':('boss_cold',P.BSP['cold']),'frostm':('mara_frost',P.MP['frost']),'iceg':('golem_ice',G['ice']),'stoneg':('golem_root',G['root']),'obsg':('golem_obs',G['obs']),'icecrab':('crab_ice',P.CP['ice'])},
 {**BASE,'boss':('boss_sea',P.BSP['sea']),'crabr':('crab_beach',P.CP['beach']),'crabd':('crab_chest',P.CP['chest']),'shell4':('crab_hermit',P.CP['hermit']),'crabn':('crab_beach',P.CP['tiny']),'burr4':('burr',P.BP4),'wisp':('mara_wisp',P.MP['wisp']),'storm4':('imp_storm',P.IP['storm']),'rock4':('golem_cloud',G['cloud'])}]
TS={'crabn':192}
if hasattr(mk,'MORE'):mk.MORE(SK,KINDS,TS)
def get(name):
    f,tr,tx,rs=(*SK[name],160)[:4];s=f();PR,Q=s.bake_arr();h=hashlib.md5(PR.tobytes()+Q.tobytes()+str((tr,list(s.mats),s.parts,LIB)+((rs,) if rs!=160 else ())).encode()).hexdigest()[:12];fn=f'{C}/{name}_{h}.pkl'
    if os.path.exists(fn):return pickle.load(open(fn,'rb'))
    S=bake.mesh(s,tr,rs);j,w=bake.weights(s,S,.030 if name.startswith('golem') else .042);g=bake.surf(s,S,1024 if tx>500 else 768);o=dict(S=S,G=g,j=j,w=w,parts=s.parts,par=s.par,piv=s.piv,name=name);pickle.dump(o,open(fn,'wb'));return o
def tone(c,a=1.16,sat=1.17):
    l=(c@np.array([.3,.55,.15]))[...,None];return np.clip(l+(c-l)*sat,0,1)**a
def tex(o,pal,size):
    key=hashlib.md5((o['name']+str(size)+repr([(k,sorted((a,(b.__code__.co_consts,[c.cell_contents if not callable(c.cell_contents) else c.cell_contents.__code__.co_consts for c in (b.__closure__ or [])]) if callable(b) else b) for a,b in v.items())) for k,v in sorted(pal.items())])+inspect.getsource(bake.paint)+inspect.getsource(pats)+inspect.getsource(tone)+str(o['S']['v'].sum())).encode()).hexdigest()[:14];fn=f'{C}/t_{key}.npy'
    if os.path.exists(fn):return np.load(fn)
    I=bake.finish(bake.paint(o['G'],pal),o['G']['m'],size);I[...,:3]=tone(I[...,:3]);np.save(fn,I);return I
def land(L):
    K=KINDS[L];it=sorted(K,key=lambda k:-(TS.get(k) or SK[K[k][0]][2]));W=2048;x=y=h=0;R={}
    for k in it:
        s=TS.get(k) or SK[K[k][0]][2]
        if x+s>W:x=0;y+=h;h=0
        R[k]=(x,y,s);x+=s;h=max(h,s)
    H=y+h;IM=np.zeros((H,W,4),np.float32);IM[...,3]=1;HD={'s':{},'k':{},'w':W,'h':H};buf=b''
    def put(a):
        nonlocal buf
        while len(buf)%4:buf+=b'\0'
        o=len(buf);buf+=a.tobytes();return o
    for k in it:
        n,pal=K[k];o=get(n);x,y,s=R[k];IM[y:y+s,x:x+s]=tex(o,pal,s);HD['k'][k]=[n,x,y,s]
        if n in HD['s']:continue
        S=o['S'];v=S['v'];sc=float(np.abs(v).max()/32000);N=S['n'];nv=len(v);ix=S['f'].astype(np.uint16).ravel();j=o['j'].astype(np.uint8);w=np.round(o['w']*255).astype(np.uint8);w[:,0]=255-w[:,1]
        n4=np.zeros((nv,4),np.int8);n4[:,:3]=np.round(N*127);jw=np.zeros((nv,4),np.uint8);jw[:,:2]=j;jw[:,2:]=w
        # стисло: різниці сусідніх значень, стовпцями, байти нарізно
        def enc(a):d=np.diff(a.astype(np.int32),axis=0,prepend=0).astype(np.int16).T.ravel().copy().view(np.uint8);return put(np.concatenate([d[0::2],d[1::2]]))
        HD['s'][n]=dict(n=o['parts'],p=o['par'],v=[[round(c,3) for c in q] for q in o['piv']],nv=nv,ni=len(ix),sc=round(sc*32,8),P=enc(np.round(v/sc/32).astype(np.int16)),N=enc(np.round(n4[:,:3]/8).astype(np.int16)),U=enc(np.round(np.clip(S['uv'],0,1)*1023).astype(np.int16)),J=put(jw.T.copy()),I=enc(ix.astype(np.int32)[:,None]))
    h=json.dumps(HD,separators=(',',':'),ensure_ascii=False).encode();h+=b' '*(-len(h)%4);raw=np.uint32(len(h)).tobytes()+h+buf;gz=gzip.compress(raw,9,mtime=0);open(f'{A}/beasts{L}.gz','wb').write(gz)
    im=Image.fromarray((np.clip(IM,0,1)*255+.5).astype(np.uint8),'RGBA');im.save(f'{A}/beasts{L}.webp',quality=80,method=6,alpha_quality=60,exact=True);print(f'земля {L}: істот {len(K)}, сіток {len(HD["s"])}, атлас {W}x{H} {os.path.getsize(f"{A}/beasts{L}.webp")//1024} КБ, сітки {len(gz)//1024} КБ',flush=True)
if __name__=='__main__':
    t=time.time()
    for L in ([int(a) for a in sys.argv[1:]] or range(5)):land(L)
    print(round(time.time()-t),'с')
