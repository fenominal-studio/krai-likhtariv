# wpack.py – випікає речі світу й складає kitN.gz + kitN.webp для кожної землі
import sys,os,json,gzip,pickle,hashlib,time,inspect,warnings,numpy as np
warnings.filterwarnings('ignore')
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);sys.path.insert(0,'/home/claude/post/c22/beasts')
import pvw,wk,bake,sdf,pats
from wk import *
from PIL import Image
C='/tmp/wk_cache';os.makedirs(C,exist_ok=True);A=H+'/assets'
LIB=hashlib.md5((open(sdf.__file__).read()+inspect.getsource(bake.extract)+inspect.getsource(bake.mesh)+inspect.getsource(bake.surf)).encode()).hexdigest()[:8]
GR=rockp(GREY)
# сітка: (функція, трикутників, сторона малюнка, точність)
S={'fir0':(lambda:fir(9.6,2.15,7,1,1),1300,512,240),'fir1':(lambda:fir(7.5,2.1,5,1,2),1100,448,220),'fir2':(lambda:fir(11.7,2.1,8,1,3),1450,512,250),'firs':(lambda:fir(3.9,1.45,4,1,4,9),640,320,190),'firt':(lambda:fir(6.0,1.35,6,0,5,8),800,384,210),'firg':(lambda:fir(7.2,1.65,6,0,6,8),850,384,210),'firw':(lambda:fir(7.4,2.05,6,0,7,9),900,384,210),'firx':(lambda:fir(7.4,2.05,6,1,9,9),1050,448,210),'firL':(lambda:fir(8.2,2.1,5,1,7,7),170,192,170),'firb':(deadfir,420,192,190),
'bare0':(lambda:bare(1,5.5),760,288,190),'bare1':(lambda:bare(2,5.9),760,288,190),'char':(lambda:bare(3,4.6,0,1),620,288,190),
'rkS0':(lambda:rocks(RK0,'snow',1),380,288),'rkS1':(lambda:rocks(RK1,'snow',2),280,224),'rkS2':(lambda:rocks(RK2,'snow',3),560,384),'rkM0':(lambda:rocks(RK0,'moss',1),400,288),'rkM1':(lambda:rocks(RK1,'moss',2),300,224),'rkM2':(lambda:rocks(RK2,'moss',3),600,384),'peb':(lambda:rocks(PEB,'none',7),200,160),
'spiS':(lambda:spire(1,4.9,'snow'),420,352,180),'spi':(lambda:spire(2,4.9,'none'),400,352,180),'bas':(lambda:basalt(8,2.7),340,320),'bas1':(lambda:basalt(5,1.35,.9,2),220,224),'obs':(lambda:shards('ob',5,5,1.7,.55,.26),150,224),
'ice0':(lambda:shards('ice',1,6,2.8),170,288),'ice1':(lambda:shards('ice1',2,6,1.4,.32,.17),150,192),'ser':(serac,500,416,170),'tor':(torosy,360,320),
'hum':(hummock,560,256),'dwb':(shrub,560,288),'cot':(cotton,420,160),'ant':(antler,420,192),'drf':(drift,260,224),'hth':(heather,560,256),'brr':(berries,760,256),'logS':(lambda:log(3.4,.34,2,'snow'),480,288),'logM':(log,560,288),'stump':(stump,460,288),
'aur':(lambda:shards('aur',6,6,1.9,.45,.15),160,192),'orc':(orchid,560,224),'mus':(lambda:shrooms(1,6),760,256),'agv':(agave,480,256),
'shl':(shellp,220,192),'sea1':(lambda:rocks([(0,0,1.9,2.9,1.7),(2.1,.5,1.1,1.3,1.0),(-1.9,.8,.9,.9,.85)],'moss',9),620,448,180),'sto':(lambda:shards('sto',7,6,3.3,.62,.24),170,224),'cor0':(lambda:coral(1),700,256),'cor1':(lambda:coral(2,5,2.2,.18),700,256),'cor2':(lambda:coral(3,6,1.7,.15),700,256),'corf':(cfan,860,320),'corb':(corb,440,288),'spo':(sponge,560,288),'ane':(anem,680,256),'vnt':(vents,480,352),'glw':(glowb,520,256),'klp':(lambda:kelpT(9.0,1,6),760,320,230),'kls':(lambda:kelpT(3.3,2,5),480,224,170),
'stag0':(lambda:stalag(3.6,4,1),560,352,180),'stag1':(lambda:stalag(2.2,3,2),420,288,170),'stag2':(lambda:stalag(1.2,2,3),260,192),'cry0':(lambda:shards('c0',1,7,2.6,.62,.34),190,256),'cry1':(lambda:shards('c1',2,6,4.4,.9,.52),180,320),'cry2':(lambda:shards('c2',3,6,1.2,.34,.16),160,192),'cry3':(lambda:shards('c3',4,7,1.9,.5,.24),190,256),'cry4':(lambda:shards('c4',5,5,1.0,.3,.15),140,192),'cry5':(lambda:shards('c5',6,7,2.0,.52,.26),190,256),
'shrA0':(lambda:shroom(5.4,2.3,1,1),760,384,170),'shrA1':(lambda:shroom(3.0,1.4,1,2),640,288),'shrB0':(lambda:shroom(7.2,2.8,1,3),820,416,180),'shrB1':(lambda:shroom(4.0,1.8,0,4),700,320),'shrC0':(lambda:shroom(2.2,1.1,0,5),620,288),'shrC1':(lambda:shroom(4.6,2.0,0,6),720,352,170),'spo0':(lambda:shrooms(2,6,'s0'),640,224),
'cact0':(lambda:cactus(0),560,352,170),'cact1':(lambda:cactus(1),480,288,160),'cact2':(lambda:cactus(2),560,256),'dry0':(lambda:drygrass(1),320,160),'dry1':(lambda:drygrass(2),320,160),'hoo':(hoodoo,420,352),'bon':(bonepile,520,320),'ru':(ruin,420,352),'rkO2':(lambda:rocks(RK2,'none',5),420,352),
'herb':(herb,620,224),'tuf1':(lambda:tuftg(1),170,144),'tuf2':(lambda:tuftg(2,10,.6),150,144),'flo1':(lambda:flow(1),300,176),'flo2':(lambda:flow(2,5),270,176),'hos':(hosta,240,176),'ore':(ore,360,224),'mush1':(mush1,260,160),
**{f'bM{i}':(lambda i=i:boulder(i+1,'moss',(.80,.66,.95)[i]),260,256) for i in range(3)},**{f'bN{i}':(lambda i=i:boulder(i+4,'none',(.80,.66,.95)[i]),200,256) for i in range(3)},**{f'bS{i}':(lambda i=i:boulder(i+1,'snow',(.80,.66,.95)[i]),250,256) for i in range(3)}}
OBSP=cryp(['#0c0a1c','#1c1834','#3c3260','#8070b0','#e4d8ff'],0);AURP=cryp(['#3a2a9a','#5a5ad8','#6cb0f0','#b0f0ec','#ffffff'],.45)
MUSB=shp(['#4a1a28','#7c2c34','#b45040','#e88c5c','#ffd8a8'],['#f4dcb8','#fff0d8','#ffffff','#ffffff','#ffffff'],['#7a4a3a','#b07c58','#dcb088','#f8dcb8','#fff8e8']);MUSB['spot']['g']=0
SP0=dict(SHV);SP1=shp(['#0f4a44','#1f8068','#40bc8c','#90ecb4','#e4ffd8'],['#a0ffd8','#d0fff0','#ffffff','#ffffff','#ffffff'],['#1a5a54','#3c9c84','#74d8b4','#c0ffe0','#f0fff4'])
HTHG={**HTHP,'flow':dict(c=['#8a5a20','#c8902c','#f4c848','#ffec90','#fffbd8'],r=.2)}
CV=rockp(CAVE);OC=STRP;SD=rockp(SANDC,['#b87c4c','#e0ac60','#f8d488','#ffecb4','#fffae0']);DK=rockp(DARK);MC=rockp(['#1c2a44','#2c4a58','#4a7474','#84a898','#d0e4c4'],['#1a4a50','#2c7868','#54ac80','#98dca0','#e4ffd0']);IC=rockp(['#2a3c78','#4468a8','#74a0cc','#b0d4ea','#f4fcff'],SNOW)
corA=corp(['#6a1c3c','#b8385c','#f4687c','#ffa89c','#ffe8d8']);corB=corp(['#7a3418','#c46424','#f8983c','#ffc878','#fff0cc']);corC=corp(['#5a1a6a','#9c38a4','#dc68c8','#ffa8e0','#ffe8f8']);corW=corp(['#3a2a8a','#5c4ac8','#8c7cf0','#c4b8ff','#fff0ff'])
B3=lambda n,a,p:{f'{n}{i}':(f'{a}{i}',p) for i in range(3)}
KT=[
 {**B3('bM','bM',GR),**B3('bS','bS',GR),'peb':('peb',GR),'rkM1':('rkM1',GR),'stump':('stump',WOODP),'logM':('logM',WOODP),'mus':('mus',MUSB),'ru':('ru',{**GR,'stone':dict(c=['#4a4a60','#74788a','#a4a8ac','#d0d0c4','#f8f4e0'],r=.22,e=.6,pat=crack(2.4,.04,seed=7))})},
 {**B3('bM','bM',GR),**B3('bO','bN',OC),**B3('bD','bN',SD),'hoo':('hoo',OC),'rkO2':('rkO2',OC),'spiO':('spi',{'stone':OC['stone']}),'cact0':('cact0',CACP),'cact1':('cact1',CACP),'cact2':('cact2',CACP),'dry0':('dry0',DRYP),'dry1':('dry1',DRYP),'bon':('bon',BONEP),'pebO':('peb',OC),'peb':('peb',GR),'agv':('agv',AGVP),'stump':('stump',WOODP),'logM':('logM',WOODP),'mus':('mus',MUSB),'bS0':('bS0',GR),'bS1':('bS1',GR),'bS2':('bS2',GR),'orc':('orc',ORCP),'ru':('ru',{**SD,'moss':dict(c=MOSS,r=.3)})},
 {'stag0':('stag0',STGP),'stag1':('stag1',STGP),'stag2':('stag2',STGP),'cryI0':('cry0',CRYI),'cryI1':('cry1',CRYI),'cryI2':('cry2',CRYI),'cryO0':('cry3',CRYO),'cryO1':('cry4',CRYO),'cryV0':('cry5',CRYV),'shrA0':('shrA0',SHA),'shrA1':('shrA1',SHA),'shrB0':('shrB0',SHB),'shrB1':('shrB1',SHB),'shrC0':('shrC0',SHO),'shrC1':('shrC1',SHV),'spo0':('spo0',SP0),'spo1':('spo0',SP1),**B3('bC','bN',CV),**B3('bG','bM',MC),**B3('bI','bS',IC),**B3('bD','bN',SD),'pebC':('peb',CV),'bon':('bon',BONEP),'cryT':('cry2',CRYT),'logM':('logM',WOODP)},
 {'fir0':('fir0',FIRP),'fir1':('fir1',FIRB),'fir2':('fir2',FIRP),'firs':('firs',FIRB),'firt':('firt',FIRG),'firg':('firg',FIRA),'firL':('firL',FIRP),'firb':('firb',BAREP),'bare0':('bare0',BAREP),'bare1':('bare1',BAREP),'char':('char',CHARP),'rk0':('rkS0',GR),'rk1':('rkS1',GR),'rk2':('rkS2',GR),'rt1':('rkM1',rockp(TUND)),'rt2':('rkM2',rockp(TUND)),'peb':('peb',GR),'spi':('spiS',rockp(GREY,None,strata())),'ice0':('ice0',ICEP),'ice1':('ice1',ICEP),'ser':('ser',ICEB),'tor':('tor',ICEB),'hum':('hum',HUMP),'dwb':('dwb',DWBP),'cot':('cot',COTP),'ant':('ant',BONEP),'drf':('drf',DRFP),'hth':('hth',HTHP),'hthg':('hth',HTHG),'brr':('brr',BRRP),'log3':('logS',WOODP),'bas':('bas',BASP),'bas1':('bas1',BASP),'obs':('obs',OBSP),'aur':('aur',AURP),'orc':('orc',ORCP),'mus':('mus',MUSB)},
 {'rk0':('rkM0',GR),'rk1':('rkM1',GR),'rk2':('rkM2',GR),'peb':('peb',GR),'spi':('spi',rockp(GREY,None,strata())),'bas':('bas',BASP),'bas1':('bas1',BASP),'aur':('aur',AURP),'orc':('orc',ORCP),'mus':('mus',MUSB),'shl':('shl',SHLP),'agv':('agv',AGVP),'sea1':('sea1',GR),'sto':('sto',CRYS),'cor0':('cor0',corA),'cor1':('cor1',corB),'cor2':('cor2',corC),'corf':('corf',corW),'corb':('corb',CORBP),'spo':('spo',SPOP),'ane':('ane',ANEP),'vnt':('vnt',VNTP),'glw':('glw',GLWP),'klp':('klp',KLPP),'kls':('kls',KLPP),'dwb':('dwb',DWBP)}]
ND={'n_herb':('herb',HRBP),'n_ore':('ore',OREP)}
MS={'msR':('mush1',MSR),'msC':('mush1',SHB),'msV':('mush1',SHV),'msO':('mush1',SHO),'msP':('mush1',SHA),'msB':('mush1',MUSB)}
for i,K in enumerate(KT):
    K.update(ND)
    if i<3:K.update(MS)
KT[0].update(fr0=('firw',FR0),fr1=('firw',FR1),fr2=('firw',FR2),fr3=('firx',FIRP),fr4=('firw',FR4));KT[1].update(fr0=('firw',FR0),fr1=('firw',FR1),fr2=('firw',FR2),fr3=('firx',FIRP))
TG=dict(G=['#1f5a38','#3f8a3c','#78b848','#c0e068','#fbffb8'],A=['#7a3a26','#b8702c','#e8a83c','#ffdc78','#fffbd0'],D=['#103a3c','#1f6a58','#3f9c68','#8cd488','#e4ffc8'],W=['#6a8cc0','#9cbce0','#cfe4f4','#f4fbff','#ffffff'],N=['#14304a','#2a5a6a','#4a8c8a','#8cd0b8','#dcfff0'],J=['#124a34','#1f7a40','#4caa48','#9cdc5c','#f0ffb0'])
HO=lambda c:hosp(c)
KT[0].update(tuG=('tuf1',tufp(TG['G'])),tuA=('tuf2',tufp(TG['A'])),tuD=('tuf1',tufp(TG['D'])),tuW=('tuf2',tufp(TG['W'])),tuN=('tuf2',tufp(TG['N'])),flW=('flo1',flop(['#a8b4dc','#dce4f8','#ffffff','#ffffff','#ffffff'])),flR=('flo2',flop(['#8a1c2c','#d83a34','#ff7048','#ffb07a','#ffe8c8'])),flB=('flo1',flop(['#2a3ab0','#4a6ae8','#7c9cff','#b8ccff','#ffffff'],TG['D'])),flN=('flo2',flop(['#6a8ce8','#a8c8ff','#dcf0ff','#ffffff','#ffffff'],TG['N'],'#c8fff0')),hoD=('hos',hosp(['#0e3a48','#1a6a5c','#3a9c6a','#84d494','#dcffd0'])),hoN=('hos',hosp(['#1a2a5a','#2f5a7a','#4f8c94','#94d0bc','#e8fff0'])))
KT[1].update(tuG=('tuf1',tufp(TG['G'])),tuD=('tuf1',tufp(TG['J'])),tuW=('tuf2',tufp(TG['W'])),flW=('flo1',flop(['#a8b4dc','#dce4f8','#ffffff','#ffffff','#ffffff'])),flR=('flo2',flop(['#8a1c2c','#d83a34','#ff7048','#ffb07a','#ffe8c8'])),hoJ=('hos',hosp(['#0e4a34','#1a7a44','#3fac50','#8cdc70','#ecffc0'])))
BURN={'stone':dict(c=['#100b12','#221a22','#3a2e34','#5e4c4e','#a08880'],r=.24,e=.6,h=.10,pat=many(crack(2.2,.045,seed=4),crack(1.35,.075,'#ff6a1e',.95,.85,.16,seed=9)))}
ASHG=dict(c=['#1c1418','#3c2e30','#6c5a56','#a8948a','#ffb478'],r=.14,h=.34)
KT[0].update(**B3('bB','bN',BURN),pebB=('peb',BURN),tuB=('tuf2',{'leaf':ASHG}));KT[2].update(**B3('bB','bN',BURN))
def get(name):
    f,tr,tx,rs=(*S[name],150)[:4];s=f();PR,Q=s.bake_arr();h=hashlib.md5(PR.tobytes()+Q.tobytes()+str((tr,rs,list(s.mats),LIB,1)).encode()).hexdigest()[:12];fn=f'{C}/{name}_{h}.pkl'
    if os.path.exists(fn):return pickle.load(open(fn,'rb'))
    M=bake.mesh(s,tr,rs);g=bake.surf(s,M,768);o=dict(S=M,G=g,name=name);pickle.dump(o,open(fn,'wb'));return o
def sig(v):
    if callable(v):return [v.__code__.co_consts,[sig(c.cell_contents) for c in (v.__closure__ or [])]]
    if isinstance(v,(list,tuple)):return [sig(x) for x in v]
    if isinstance(v,np.ndarray):return v.tolist()
    return v
def tone(c,a=1.14,sat=1.14):
    l=(c@np.array([.3,.55,.15]))[...,None];return np.clip(l+(c-l)*sat,0,1)**a
def tex(o,pal,size):
    key=hashlib.md5((o['name']+str(size)+repr([(k,sorted((a,repr(sig(b))) for a,b in v.items())) for k,v in sorted(pal.items())])+inspect.getsource(bake.paint)+open(pats.__file__).read()+inspect.getsource(tone)+str(o['S']['v'].sum())).encode()).hexdigest()[:14];fn=f'{C}/t_{key}.npy'
    if os.path.exists(fn):return np.load(fn)
    I=bake.finish(bake.paint(o['G'],pal),o['G']['m'],size);I[...,:3]=tone(I[...,:3]);np.save(fn,I);return I
def land(L):
    K=KT[L];sz=lambda k:S[K[k][0]][2];it=sorted(K,key=lambda k:-sz(k));W=2048;x=y=h=0;R={};rows=[]
    # полиці: у кожну кладемо все, що ще влазить
    for k in it:
        s=sz(k)
        for r in rows:
            if r[0]+s<=W and s<=r[2]:R[k]=(r[0],r[1],s);r[0]+=s;break
        else:rows.append([s,y,s]);R[k]=(0,y,s);y+=s
    H_=y;IM=np.zeros((H_,W,4),np.float32);IM[...,3]=1;HD={'s':{},'k':{},'w':W,'h':H_};buf=b'';tt=0
    def put(a):
        nonlocal buf
        while len(buf)%4:buf+=b'\0'
        o=len(buf);buf+=a.tobytes();return o
    def enc(a):d=np.diff(a.astype(np.int32),axis=0,prepend=0).astype(np.int16).T.ravel().copy().view(np.uint8);return put(np.concatenate([d[0::2],d[1::2]]))
    for k in it:
        n,pal=K[k];o=get(n);x,y,s=R[k];IM[y:y+s,x:x+s]=tex(o,pal,s);HD['k'][k]=[n,x,y,s]
        if n in HD['s']:continue
        M=o['S'];v=M['v'];sc=float(np.abs(v).max()/1000);ix=M['f'].ravel();tt+=len(ix)//3
        HD['s'][n]=dict(nv=len(v),ni=len(ix),sc=round(sc,8),P=enc(np.round(v/sc).astype(np.int16)),N=enc(np.round(M['n']*15).astype(np.int16)),U=enc(np.round(np.clip(M['uv'],0,1)*1023).astype(np.int16)),I=enc(ix.astype(np.int32)[:,None]))
    h=json.dumps(HD,separators=(',',':')).encode();h+=b' '*(-len(h)%4);gz=gzip.compress(np.uint32(len(h)).tobytes()+h+buf,9,mtime=0);open(f'{A}/kit{L}.gz','wb').write(gz)
    Image.fromarray((np.clip(IM,0,1)*255+.5).astype(np.uint8),'RGBA').save(f'{A}/kit{L}.webp',quality=82,method=6,alpha_quality=60,exact=True);print(f'земля {L}: речей {len(K)}, сіток {len(HD["s"])}, трикутників {tt}, атлас {W}x{H_} {os.path.getsize(f"{A}/kit{L}.webp")//1024} КБ, сітки {len(gz)//1024} КБ',flush=True)
if __name__=='__main__':
    t=time.time()
    for L in ([int(a) for a in sys.argv[1:]] or range(5)):land(L)
    print(round(time.time()-t),'с')
