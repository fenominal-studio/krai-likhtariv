# wk.py – речі світу, виліплені з нуля: ялини, каміння, крига, печери, море, пустеля
import sys,math,numpy as np
sys.path.insert(0,'/home/claude/post/c22/beasts')
from sdf import Sculpt
import bake
from bake import SS,hx,mix,ramp,voro,vnoise
from pats import *
from mk import crys,hue_r,GP
V=lambda *a:np.array(a,float)
R_=np.random.default_rng
U3=V(0,1,0)
ang=lambda a:V(math.sin(a),0,math.cos(a))
def up_cover(col,lo=.25,hi=.55,amt=.95,n=.16,hsv=None):
    # мох або сніг лягає на те, що дивиться вгору; край рваний
    C=np.array([hx(c) for c in col])
    def q(c):
        m=SS(lo,hi,c['NB'][:,1]*.65+c['N'][:,1]*.35+n*c['b1']+n*.5*c['no']);t=np.clip(c['t']+.10*c['b2'],0,1)*(len(C)-1);i=np.minimum(t.astype(int),len(C)-2);f=SS(.2,.8,t-i)[:,None];return dict(c=[(C[i]*(1-f)+C[i+1]*f,m*amt)])
    return q
MOSS=['#234231','#3c6434','#5c883a','#86ac46','#c0d472'];SNOW=['#6f8fd0','#a6c0ea','#dfeafa','#ffffff','#ffffff']
GREY=['#34374f','#5a6072','#868c96','#b2b6b6','#e2e0d0'];SANDC=['#6a3a48','#a46a4c','#d8a25e','#f2ca84','#fff0c0'];CAVE=['#2a2038','#4a3a4a','#74605e','#a08878','#d8c0a0'];DARK=['#16152a','#2a2a42','#454660','#6a6c86','#a6a8c0'];TUND=['#3a3448','#665c60','#948878','#c0b498','#ece2c0']
# ---------- ялини
def fir(H=9.6,W=2.15,T=7,snow=1,seed=1,n0=9,top=1.0,r=.26,droop=.42):
    # яруси лап: кожна лапа з трьох загострених китиць, сніг лежить грудками на згині
    s=Sculpt(f'fir{H}_{seed}');g=R_(seed);s.part('b');s._k=.04;s.mat('bark').chain([(0,-.3,0),(.02,H*.25,.0),(0,H*.8,0)],[r*1.5,r,r*.35])
    y0=H*.10;T=T+1;n0=n0+1
    for t in range(T):
        u=t/(T-1);y=y0+(H*.89-y0)*u**.90;w=W*(1-u)**.84+.20;n=max(5,int(n0-u*5));ph=t*.9+g.random();hh=(H/T)*.62
        s.mat('leaf').cone((0,y-.10*w,0),(0,y+hh*1.25,0),w*.46,w*.08+.03,k=.08)
        for k in range(n):
            a=ph+k/n*6.283+g.uniform(-.12,.12);d=ang(a);L=w*g.uniform(.84,1.12);ww=min(.46,2.5*w/n)*.54;p=V(0,y+hh*.55,0)+d*w*.10;m=V(0,y+hh*.14,0)+d*L*.56;e=V(0,y-L*droop*g.uniform(.50,.72),0)+d*L;side=ang(a+1.571)
            s.mat('leaf').blade(p,m,ww*.70,ww,.50,up=U3+d*.35,k=.05).blade(m-d*.03,e,ww*.92,ww*.10,.50,up=U3+d*.75,k=.03)
            for q in(-1,1):b=mix(p,m,.55);s.blade(b,b+d*L*.34+side*q*ww*1.15-V(0,L*.20,0),ww*.62,ww*.08,.50,up=U3+d*.6,k=.03)
            if snow and g.random()<(.94 if snow==1 else .5):
                o=V(0,.075+.02*w,0);c0=mix(p,m,g.uniform(.45,.70))+o;c1=mix(m,e,g.uniform(.34,.66))+o*.95;s.mat('snow').blade(c0,m+o,ww*.74,ww*1.02,.42,up=U3+d*.35,k=.05).blade(m+o-d*.03,c1,ww*1.02,ww*.34,.42,up=U3+d*.75,k=.05)
    s.mat('leaf').cone((0,H*.87,0),(0,H,0),.15,.012,k=.06)
    if snow:s.mat('snow').cone((0,H*.93,0),(0,H*1.005,0),.080,.02,k=.04)
    return s
def needles(c):
    # хвоя: темне нутро, світлі кінчики, штрихи вздовж лапи
    P=c['P'];r=np.sqrt(P[:,0]**2+P[:,2]**2);q=P*np.array([8.5,2.0,8.5]);n=vnoise(q,1.,3);n2=vnoise(P*np.array([17.,4.,17.]),1.,8)
    c['t']+=.17*np.tanh(n*2.6)+.10*np.tanh(n2*2.5)-.20*SS(.0,-.6,c['N'][:,1])+.12*SS(.35,1.0,r/(r.max()*(1-.86*c['y'])+.2))-.06;return None
FIRP={'bark':dict(c=['#2a1e34','#4a3440','#705048','#9a7458','#d0a878'],r=.24),'leaf':dict(c=['#12283e','#1c4a54','#2c7264','#58a078','#a6d89c'],r=.26,h=.06,pat=needles,e=.30),'snow':dict(c=SNOW,r=.14,e=.15,h=.10)}
FIRG={**FIRP,'leaf':dict(c=['#163430','#22583e','#3a8048','#6cac54','#c0de80'],r=.26,h=.08,pat=needles,e=.3)}
FIRA={**FIRP,'leaf':dict(c=['#5a2a34','#9a4e2e','#d88a30','#f8c04a','#fff0a0'],r=.26,h=.10,pat=needles,e=.3)}
FR0={**FIRP,'leaf':dict(c=['#123a38','#1e6046','#3c9450','#84c858','#dcf088'],r=.26,h=.08,pat=needles,e=.3)}
FR1={**FIRP,'leaf':dict(c=['#142c48','#1f5664','#2f8478','#6cb890','#c8ecb0'],r=.26,h=.08,pat=needles,e=.3)}
FR2={**FIRP,'leaf':dict(c=['#0a2036','#12464e','#1f7460','#4cb07c','#b4ecac'],r=.26,h=.08,pat=needles,e=.3)}
FR4={**FIRP,'leaf':dict(c=['#12183c','#22405c','#3a6c78','#78aca0','#d0f0dc'],r=.26,h=.08,pat=needles,e=.3)}
FIRB={**FIRP,'leaf':dict(c=['#1a3054','#2a5474','#447e92','#78aeb4','#c0e0d8'],r=.26,h=.06,pat=needles,e=.3)}
def bare(seed=1,H=5.6,snow=1,char=0):
    s=Sculpt(f'bare{seed}');g=R_(seed);s.part('b');s._k=.05;s.mat('bark')
    def grow(p,d,L,r,dep):
        q=p
        for i in range(3):
            d=d+V(g.uniform(-.34,.34),g.uniform(-.06,.20),g.uniform(-.34,.34));d/=np.linalg.norm(d);e=q+d*L/3;r2=r*.84;s.mat('bark').cone(q,e,r,r2,k=.04);
            if snow and abs(d[1])<.72 and r>.035:s.mat('snow').cone(q+V(0,r*.9,0),e+V(0,r2*.9,0),r*.72,r2*.66,k=.02)
            q=e;r=r2
        if dep>0:
            n=3 if dep>1 else 2
            for k in range(n):
                a=k/n*6.283+g.uniform(0,1.5);dd=d*.55+V(math.cos(a)*.85,g.uniform(.25,.65),math.sin(a)*.85);grow(q,dd/np.linalg.norm(dd),L*g.uniform(.60,.74),r*.72,dep-1)
    for k in range(5):a=k*1.257+.4;s.cone((0,.18,0),ang(a)*.62+V(0,-.10,0),.20,.05,k=.10)
    grow(V(0,-.2,0),V(g.uniform(-.15,.15),1,g.uniform(-.1,.1)),H*.50,.27,2 if not char else 2);return s
BAREP={'bark':dict(c=['#33283e','#5c4a56','#8a7474','#b8a294','#ecdcc0'],r=.26,pat=stripes('#4a3a48',5,.18,.4,1,.5)),'snow':dict(c=SNOW,r=.12,e=.1)}
CHARP={'bark':dict(c=['#0e0c18','#1c1826','#322a36','#544850','#8c7c7c'],r=.26,pat=crack(5,.05,'#ff7a2a',.8,.7,.35,seed=3)),'snow':dict(c=SNOW)}
# ---------- каміння
def rocks(L,cover='moss',seed=1,round_=.16,faces=15,tufts=0,var=.12):
    # L: x, z, rx, ry, rz
    s=Sculpt(f'rk{seed}_{cover}');g=R_(seed);s.part('b');s._k=.02
    for i,(x,z,rx,ry,rz) in enumerate(L):
        s.mat('stone').rock((x,ry*.42,z),(rx,ry,rz),(g.uniform(-.14,.14),g.uniform(0,6),g.uniform(-.14,.14)),faces=faces,sharp=round_,seed=seed*10+i,var=var,n=.018*rx,f=3.2/max(.4,rx),k=.03)
        if cover in('moss','snow') and rx>.34:
            m='moss' if cover=='moss' else 'snow';s.mat(m).ell((x-.05*rx,ry*1.215,z-.07*rz),(rx*.77,ry*.44,rz*.77),n=.024*rx,f=4/max(.4,rx),k=.06*rx+.02)
            for k in range(7 if rx>.8 else 5):
                a=k*6.283/(7 if rx>.8 else 5)+g.uniform(-.3,.3);d=ang(a);p=V(x-.05*rx,ry*1.20,z-.07*rz)+d*V(rx,1,rz)*.64;s.mat(m).cone(p,p+d*rx*.17-V(0,ry*g.uniform(.16,.48),0),.14*rx,.060*rx,k=.06*rx)
    if tufts:
        for k in range(tufts):
            a=g.uniform(0,6.28);x,z,rx,ry,rz=L[int(g.integers(len(L)))];b=V(x,0,z)+ang(a)*V(rx*1.02,0,rz*1.02)
            for j in range(4):e=b+V(g.uniform(-.14,.14),g.uniform(.22,.40),g.uniform(-.14,.14));s.mat('grass').blade(b-V(0,.05,0),e,.055,.012,.5,up=V(g.uniform(-1,1),.2,1),k=.01)
    return s
def rockp(c,cover=None,extra=None):
    f=[crack(2.2,.045,seed=4)]
    if cover:f.append(up_cover(cover))
    if extra:f.append(extra)
    return {'stone':dict(c=c,r=.24,e=.55,pat=many(*f)),'moss':dict(c=MOSS,r=.30,e=.3),'snow':dict(c=SNOW,r=.13,e=.1),'grass':dict(c=['#2c5a34','#4a8a3a','#7ab548','#b4d85c','#eaf4a4'],r=.14)}
RK0=[(0,0,1.0,.72,.88),(1.22,.32,.52,.42,.48)];RK1=[(0,0,.66,.48,.58),(-.78,.28,.34,.28,.32)];RK2=[(0,0,1.50,1.22,1.28),(1.72,.50,.92,.70,.82),(-1.45,.72,.66,.50,.60)]
PEB=[(-.42,-.20,.24,.15,.20),(.12,.24,.19,.12,.16),(.46,-.12,.27,.17,.22),(-.10,-.38,.14,.10,.12),(-.48,.28,.13,.09,.12)]
def spire(seed=1,H=4.9,cover='none'):
    s=Sculpt(f'spi{seed}');g=R_(seed);s.part('b');s._k=.04;s.mat('stone')
    for i,(x,z,h,r) in enumerate(((0,0,H,.72),(.78,.28,H*.52,.50),(-.72,.20,H*.62,.50),(.18,-.62,H*.44,.46),(-.30,.72,H*.30,.42),(.62,.80,H*.20,.34))):
        for j in range(3):t=j/3;s.rock((x+.10*j*(x>0 or -1),h*(.20+.30*j),z),(r*(1-.28*j),h*.26,r*.9*(1-.28*j)),(g.uniform(-.06,.06),g.uniform(0,6),g.uniform(-.06,.06)),faces=14,sharp=.07,seed=seed*40+i*4+j,var=.14,k=.05)
        s.cone((x,h*.72,z),(x+.06,h,z),r*.34,.05,k=.10)
        if cover=='snow':s.mat('snow').ell((x,h*.40,z+.05),(r*.66,.10,r*.60),n=.04,f=4,k=.05);s.mat('stone')
    return s
def strata(f=7):return stripes('#3a3a54',f,.20,.40,1,.35)
def basalt(n=8,H=2.7,R=1.25,seed=1):
    s=Sculpt(f'bas{seed}');g=R_(seed);s.part('b');P=[(0,0)]+[(math.cos(a)*R*.62,math.sin(a)*R*.62) for a in np.arange(6)*1.047+.3]+[(math.cos(a)*R*1.18,math.sin(a)*R*1.1) for a in np.arange(7)*.9+.1]
    for i,(x,z) in enumerate(P[:n]):
        h=H*(1-.24*math.hypot(x,z)/R*g.uniform(.8,1.9));h=max(.5,h);r=.40;o=len(s.Q);ph=.2
        for k in range(6):a=ph+k*1.047;s.Q.append([math.cos(a),0,math.sin(a),r*g.uniform(.94,1.02),0])
        s.Q.append([g.uniform(-.10,.10),1,g.uniform(-.10,.10),h/2,0]);s.Q.append([0,-1,0,h/2+.2,0]);s.mat('stone')._add(5,np.eye(3),V(x,h/2,z),(o,8,.030),V(x,h/2,z),math.hypot(h/2+.2,r)*1.05,k=.006)
    return s
BASP={'stone':dict(c=DARK,r=.22,e=.85,pat=many(stripes('#16152a',5.2,.10,.55,1,.25),up_cover(['#3a3c58','#5a5e7c','#8286a0','#b4b8cc','#e6e8f0'],.55,.85,.8)))}
def shards(st='ice',seed=1,n=6,H=2.8,R=.5,w=.34,lean=.9):
    s=Sculpt(f'sh{st}{seed}');g=R_(seed);s.part('b')
    for i in range(n):
        a=i*2.4+.3;q=0 if i==0 else R*(.55+.45*((i*7)%5)/4);h=H*(1 if i==0 else g.uniform(.34,.66));d=ang(a);b=d*q-V(0,.25,0);e=b+U3*(h+.25)+d*(0 if i==0 else h*.30*lean);crys(s,b,e,w*(1 if i==0 else g.uniform(.62,.90)),'crys',g,k=.02,up=.24,bs=.95)
    return s
ICEP={'crys':dict(c=['#2c5cb8','#4a90dc','#7cc2f0','#b8e8fc','#ffffff'],r=.18,e=.95,h=.34,g=.10)}
def cryp(c,g=.45):return {'crys':dict(c=c,r=.16,e=.95,h=.30,g=g,pat=lambda q:dict(g=np.clip(.25+.9*(1-q['y']),0,1)*g))}
CRYO=cryp(['#a8381e','#e86a2a','#ffa23e','#ffd078','#fff8d8']);CRYV=cryp(['#3c1f8e','#6c3fd0','#a074f4','#d4b4ff','#ffffff']);CRYI=cryp(['#2452b8','#3f8ae0','#74c4f6','#bcf0ff','#ffffff'],.35);CRYS=cryp(['#3a2a9a','#5a48d0','#8c80f4','#c8c0ff','#ffffff'],.3);CRYT=cryp(['#0f5a7a','#1f94a4','#4fdcd0','#b0fff0','#ffffff'],.5)
def serac(seed=1):
    s=Sculpt('serac');g=R_(seed);s.part('b')
    for i,(x,z,h,r) in enumerate(((0,0,4.3,1.05),(1.55,.35,2.6,.80),(-1.45,.45,3.1,.85),(.25,1.35,2.0,.72),(-.95,-1.0,3.5,.80))):
        s.mat('ice').rock((x,h*.46,z),(r,h*.58,r*.92),(g.uniform(-.07,.07),g.uniform(0,6),g.uniform(-.07,.07)),faces=18,sharp=.05,seed=30+i,var=.13,k=.02);s.mat('snow').ell((x,h*.985,z),(r*.74,.17,r*.68),n=.05,f=2.5,k=.06)
        for k in range(5):a=k*1.25+i;d=ang(a);p=V(x,h*.97,z)+d*r*.66;s.cone(p,p+d*.12-V(0,g.uniform(.25,.60),0),.14,.04,k=.08)
    return s
ICEB={'ice':dict(c=['#2c5cb0','#4a8cd4','#7cbcea','#b8e2fa','#f4feff'],r=.20,e=.9,h=.26,pat=many(stripes('#3f78c8',2.6,.14,.45,1,.5),crack(1.5,.03,seed=6))),'snow':dict(c=SNOW,r=.12,e=.1)}
def torosy(seed=2):
    s=Sculpt('tor');g=R_(seed);s.part('b')
    for i in range(9):
        x=-2.6+i*.64+g.uniform(-.1,.1);h=g.uniform(.75,1.7)*(1.2-abs(i-4)*.12);s.mat('ice').box((x,h*.42,g.uniform(-.35,.35)),(g.uniform(.40,.62),h*.62,g.uniform(.13,.20)),(g.uniform(-.5,.5),g.uniform(-.7,.7),g.uniform(-.55,.55)),r=.05,k=.015)
    for i in range(7):s.mat('snow').ell((-2.3+i*.78,.10,g.uniform(-.2,.5)),(.62,.24,.46),n=.05,f=3,k=.10)
    return s
# ---------- печери
def stalag(H=3.6,n=4,seed=1):
    s=Sculpt(f'stag{seed}');g=R_(seed);s.part('b');s._k=.06;s.mat('stone')
    for i in range(n):
        a=i*2.2+.4;q=0 if i==0 else .72+.08*i;h=H*(1 if i==0 else g.uniform(.30,.60));r=.16*h+.16;x,z=math.cos(a)*q,math.sin(a)*q;Y=-.15
        for j in range(6):
            t=j/6;t2=(j+1)/6;ra=r*(1-t)**.85+.035;rb=r*(1-t2)**.85+.03;s.cone((x+.03*math.sin(j*2+i),h*t+Y,z),(x+.03*math.sin(j*2+2+i),h*t2+Y,z),ra,rb,k=.05);s.tor((x,h*t+Y+.03,z),ra*.90,.045+.02*ra,k=.07)
        for j in range(3):b=g.uniform(0,6.28);d=ang(b);s.cone(V(x,Y+h*.5,z)+d*r*.42,V(x,Y,z)+d*r*1.15,r*.16,r*.34,k=.08)
        s.ell((x,Y+.02,z),(r*1.7,.16,r*1.6),n=.03,f=4,k=.14)
    return s
def drip(c):
    # натічний камінь: вологий блиск, світлі патьоки
    P=c['P'];a=np.arctan2(P[:,0],P[:,2]);m=SS(.55,.95,np.sin(a*9+P[:,1]*1.5+5*c['no'])*.5+.5)*SS(.0,.5,1-np.abs(c['N'][:,1]));c['t']+=.16*m;return None
STGP={'stone':dict(c=['#2c2240','#504058','#80686c','#b49a8a','#f0dcb8'],r=.20,h=.26,e=.6,pat=many(drip,stripes('#4a3854',4.4,.16,.35,1,.3)))}
STGI={'stone':dict(c=['#24346c','#3f62a0','#6c98c8','#a8cee8','#f0fcff'],r=.18,h=.26,e=.8,pat=many(drip,stripes('#3a5ca8',4.4,.16,.35,1,.3)))}
STGR={'stone':dict(c=['#34202e','#66383a','#9c5c48','#d09468','#fcdca8'],r=.20,h=.26,e=.6,pat=many(drip,stripes('#5c3238',4.4,.16,.35,1,.3)))}
def shroom(H=5.4,W=2.3,flat=1,seed=1):
    s=Sculpt(f'shr{H}{seed}');g=R_(seed);s.part('b');s._k=.08;q=.14*H**.7;P=[(0,-.15,0),(.05*H*.2,H*.22,.02),(.06*H,H*.50,0),(.02*H,H*.84,.04)]
    s.mat('stem').chain(P,[q*1.7,q*1.15,q*.92,q*1.0],k=.12)
    for k in range(6):a=k*1.047+.3;s.cone((0,.16*H**.5,0),ang(a)*q*2.3+V(0,-.10,0),q*.55,q*.24,k=.14)
    for k in range(9):a=k*.698;d=ang(a);s.mat('skirt').cone(V(.045*H,H*.66,.02)+d*q*.9,V(.045*H,H*.60-.04*(k%2)*H**.5,.02)+d*q*1.9,q*.30,q*.14,k=.07)
    c=V(.02*H,H*.86,.04)
    if flat:s.mat('cap').loft([(-.10*W,W*.96,W*.96),(.02*W,W*1.0,W*1.0),(.20*W,W*.84,W*.84),(.34*W,W*.52,W*.52),(.41*W,W*.14,W*.14)],folds=7,fb=.035,ft=.01,c=c,k=.04)
    else:s.mat('cap').loft([(-.16*W,W*.90,W*.90),(.0,W*1.0,W*1.0),(.34*W,W*.84,W*.84),(.66*W,W*.48,W*.48),(.84*W,W*.10,W*.10)],folds=6,fb=.04,ft=.02,c=c,k=.04)
    s.mat('gill').ell(c-V(0,(.10 if flat else .15)*W,0),(W*.86,W*.16,W*.86),k=.02).sub()
    for k in range(15):
        a=k*2.4;q2=W*(.16+.052*k);y=(.40-.36*(q2/W)**2.1)*W if flat else (.82-.78*(q2/W)**1.8)*W;r=W*g.uniform(.050,.105);s.mat('spot').ell(c+ang(a)*q2+V(0,y,0),(r,r*.42,r),(0,0,0),k=.02)
    return s
def gills(c):
    a=np.arctan2(c['P'][:,0],c['P'][:,2]);return dict(c=[(hx('#fff6d8')[None]*np.ones((len(a),1)),SS(.55,.8,np.sin(a*34)*.5+.5)*.55)],g=.55*np.ones(len(a)))
def shp(cap,spot,gill,stem=['#5a4a6a','#9a8698','#d4c0b4','#f6ead4','#ffffff']):return {'cap':dict(c=cap,r=.22,h=.10,e=.3,pat=fade(cap[1],-.1,.66,.0)),'spot':dict(c=spot,r=.10,g=.75,l=.2),'stem':dict(c=stem,r=.20,pat=stripes(stem[1],9,.14,.3,1,.3)),'skirt':dict(c=stem,r=.16),'gill':dict(c=gill,r=.10,e=0,pat=gills)}
SHA=shp(['#4a1436','#8c2450','#cc4a72','#f4829a','#ffd0d8'],['#ff8ac8','#ffb8e0','#ffe0f4','#ffffff','#ffffff'],['#6a2448','#a04468','#d8789a','#ffb0cc','#ffe0ee'])
SHB=shp(['#0c3048','#14586c','#1f8c96','#4cc4bc','#b8fff0'],['#4fe8dc','#90fff0','#d0fff8','#ffffff','#ffffff'],['#1a4a68','#2c7c94','#54b8c0','#98ecdc','#e0fff8'])
SHO=shp(['#6a2420','#b0481e','#ec8428','#ffb84a','#ffeca0'],['#ffd85a','#fff090','#fffbd0','#ffffff','#ffffff'],['#8a4a2a','#c87c38','#f4b45c','#ffe09a','#fff8dc'])
SHV=shp(['#241450','#44288c','#7448c8','#a880f0','#e4d0ff'],['#c090ff','#dcc0ff','#f4e8ff','#ffffff','#ffffff'],['#3a2a78','#6448ac','#9478dc','#c8b4fc','#f4ecff'])
def shrooms(seed=1,n=6,st='spo'):
    s=Sculpt(f'mus{seed}{st}');g=R_(seed);s.part('b')
    for i in range(n):
        a=i*2.4;q=0 if i==0 else .22+.075*i;h=(.92 if i==0 else g.uniform(.34,.66));w=(.42 if i==0 else g.uniform(.17,.28));b=ang(a)*q;e=b+V(0,h,0)+ang(a)*.10*(i>0);s.mat('stem').cone(b-V(0,.08,0),e,w*.30,w*.24,k=.03)
        s.mat('cap').loft([(-.16*w,w*.96,w*.96),(.10*w,w,w),(.52*w,w*.70,w*.70),(.86*w,w*.16,w*.16)],c=e,k=.02);s.mat('gill').ell(e-V(0,.18*w,0),(w*.84,w*.20,w*.84),k=.01).sub()
        for k in range(7 if i==0 else 4):aa=k*2.4+i;q2=w*(.18+.10*k);s.mat('spot').ell(e+ang(aa)*q2+V(0,(.84-.74*(q2/w)**1.9)*w,0),(w*.13,w*.06,w*.13),k=.01)
    return s
# ---------- ліс
def stump(seed=1):
    s=Sculpt(f'stump{seed}');g=R_(seed);s.part('b');s._k=.06;s.mat('bark').loft([(-.1,.78,.74),(.16,.56,.54),(.46,.46,.45),(.66,.47,.46)],folds=11,fb=.06,ft=.05,k=.03)
    for k in range(7):a=k*.9+g.uniform(-.2,.2);d=ang(a);s.chain([d*.38+V(0,.26,0),d*.78+V(0,.06,0),d*g.uniform(1.0,1.3)+V(0,-.08,0)],[.17,.12,.05],k=.09)
    s.mat('wood').ell((0,.68,0),(.40,.035,.39),k=.01);s.mat('moss').ell((-.20,.66,-.16),(.34,.09,.30),n=.03,f=6,k=.05)
    for k in range(6):a=3.2+k*.45;d=ang(a);p=V(-.05,.64,-.05)+d*.42;s.cone(p,p+d*.05-V(0,g.uniform(.16,.34),0),.085,.035,k=.05)
    for x,y,z,w in((.52,.36,.20,.13),(.56,.22,.06,.16),(.44,.48,.34,.10)):s.mat('cap').ell((x,y,z),(w,.045,w*.9),k=.01)
    return s
def log(L=3.4,r=.34,seed=1,cover='moss'):
    s=Sculpt(f'log{seed}{cover}');g=R_(seed);s.part('b');s._k=.05;h=L/2;s.mat('bark').cone((-h,r*.92,0),(h,r*.86,0),r,r*.90,n=.022,f=5)
    s.mat('wood').ell((-h-r*.80,r*.92,0),(.14,r*.78,r*.78),k=.01);s.ell((h+r*.72,r*.86,0),(.14,r*.70,r*.70),k=.01)
    for a,b,w in(((.5,r*1.5,.1),(.95,r*2.7,.35),.10),((-.7,r*1.3,-.15),(-1.05,r*2.3,-.45),.085)):s.mat('bark').cone(a,b,w,w*.5,k=.05)
    m='moss' if cover=='moss' else 'snow';s.mat(m)
    for i in range(6):
        x=-h*.86+i*L*.172;w=g.uniform(.26,.36);s.ell((x,r*1.78,g.uniform(-.06,.06)),(w,.085,r*.74),n=.03,f=6,k=.06)
        for q in(-1,1):
            if g.random()<.75:p=V(x+g.uniform(-.1,.1),r*1.66,q*r*.66);s.cone(p,p+V(0,-g.uniform(.12,.34),q*.09),.085,.034,k=.05)
    if cover=='moss':
        for x,z,w in((-.9,.34,.13),(-.74,.36,.10),(.95,-.34,.12)):s.mat('cap').ell((x,r*1.05,z),(w,.045,.10),k=.01)
        for x in(.2,.34,.28):s.mat('cream').cone((x,r*1.8,.0),(x+.02,r*2.2,.02),.030,.024,k=.006);s.mat('cap').ell((x+.02,r*2.28,.02),(.085,.055,.085),k=.004)
    return s
def rings(c):
    P=c['P'];r=np.sqrt(P[:,0]**2+P[:,2]**2) if c['N'][:,1].mean()>.6 else np.sqrt((P[:,1]-.30)**2+P[:,2]**2);c['t']+=.16*np.sin(r*62+2*c['no'])-.04;return None
WOODP={'bark':dict(c=['#33223a','#5c4046','#8a6450','#b8906a','#ecd0a0'],r=.28,pat=stripes('#402a3c',3.2,.20,.45,2,1.1)),'wood':dict(c=['#8a5a3c','#c08a50','#ecc078','#ffe4ac','#fff8dc'],r=.14,pat=rings),'moss':dict(c=MOSS,r=.30,e=.3),'snow':dict(c=SNOW,r=.12,e=.1),'cap':dict(c=['#8a3a24','#cc6a2c','#f8a544','#ffd480','#fff4cc'],r=.14),'cream':dict(c='#f0e0bc')}
def drift():
    s=Sculpt('drf');s.part('b');s._k=.05;s.mat('bark').chain([(-1.55,.20,.0),(-.6,.30,.10),(.5,.34,.0),(1.5,.24,-.12)],[.12,.19,.17,.07]).chain([(.3,.36,.02),(.75,.72,.18),(.98,.98,.12)],[.10,.07,.03]).chain([(-.5,.34,.08),(-.8,.62,.30),(-.72,.86,.42)],[.09,.06,.025]).chain([(.9,.30,-.05),(1.2,.54,-.24)],[.07,.03]);return s
DRFP={'bark':dict(c=['#5a4c62','#8c7c84','#beb0a6','#e6dcc8','#fffaea'],r=.24,pat=stripes('#7a6a74',16,.18,.4,0,.35))}
def antler():
    s=Sculpt('ant');s.part('b');s._k=.03;s.mat('bone')
    for q in(-1,1):
        s.chain([(q*.10,.12,0),(q*.45,.40,.05),(q*.74,.86,.0),(q*.72,1.34,-.08)],[.085,.070,.055,.018]).chain([(q*.45,.40,.05),(q*.80,.42,.26),(q*.94,.66,.36)],[.055,.045,.014]).chain([(q*.62,.64,.03),(q*.96,.84,.02)],[.05,.014]).chain([(q*.74,.90,.0),(q*.50,1.20,.08)],[.042,.012])
    s.ell((0,.16,.05),(.19,.14,.24)).ell((0,.10,.30),(.11,.09,.18));s.mat('dark').ell((.10,.18,.18),(.05,.05,.05),k=.01).sub().ell((-.10,.18,.18),(.05,.05,.05),k=.01).sub();return s
BONEP={'bone':dict(c=['#6a5468','#a8907e','#dcc8a0','#fbeecc','#ffffff'],r=.18),'dark':dict(c='#2c2038')}
# ---------- тундра й квіти
def hummock(seed=1):
    s=Sculpt('hum');g=R_(seed);s.part('b');s.mat('moss').ell((0,.14,0),(.62,.34,.58),n=.05,f=5,k=.05)
    for k in range(30):
        a=k*2.4;q=.07*math.sqrt(k)*1.25;b=ang(a)*q+V(0,.34-.30*q*q,0);e=b+ang(a)*(.22+q*.80)+V(0,g.uniform(.30,.62),0);m=mix(b,e,.5)+V(0,.10,0);s.mat('grass').blade(b-V(0,.10,0),m,.085,.080,.5,up=V(math.cos(a),.2,-math.sin(a)),k=.03).blade(m,e,.080,.014,.5,up=V(math.cos(a),.2,-math.sin(a)),k=.02)
    return s
HUMP={'moss':dict(c=['#4a4230','#7a6a34','#aa9440','#d4c05c','#f8eca0'],r=.3),'grass':dict(c=['#7a5a2c','#b48c3a','#e6c054','#ffe488','#fffbd0'],r=.14,h=.3)}
def shrub(seed=1,n=30,R=.92,H=.62,leaf=.16,mt='leaf'):
    s=Sculpt(f'shb{seed}');g=R_(seed);s.part('b')
    for k in range(7):a=k*.9;s.mat('bark').chain([(0,-.05,0),ang(a)*R*.4+V(0,H*.45,0),ang(a)*R*.8+V(0,H*.6,0)],[.045,.035,.015],k=.02)
    for k in range(n):
        a=k*2.4;q=R*math.sqrt((k+.5)/n);y=H*(.95-.50*(q/R)**2)*g.uniform(.82,1.1);p=ang(a)*q+V(0,y,0);s.mat('leaf2' if k%4==0 else 'leaf').ell(p,(leaf*g.uniform(.9,1.3),leaf*.66,leaf*g.uniform(.9,1.3)),(g.uniform(-.5,.5),a,g.uniform(-.5,.5)),n=.02,f=9,k=.03)
    return s
DWBP={'bark':dict(c='#5a3a44'),'leaf':dict(c=['#6a1c30','#a8322e','#e0582c','#ff9040','#ffd888'],r=.26),'leaf2':dict(c=['#8a3a24','#cc6a24','#f8a034','#ffcc5c','#fff2b0'],r=.26)}
def heather(seed=1,n=26,R=.9,H=.62):
    s=Sculpt(f'hth{seed}');g=R_(seed);s.part('b');s.mat('low').ell((0,.08,0),(R*.86,.17,R*.82),n=.05,f=6,k=.05)
    for k in range(n):
        a=k*2.4;q=R*.92*math.sqrt((k+.5)/n);b=ang(a)*q*.8;e=ang(a)*q*1.12+V(0,H*g.uniform(.62,1.05),0);s.mat('low').cone(b,mix(b,e,.5),.035,.035,k=.02)
        for j in range(4):t=.42+.19*j;s.mat('flow').ell(mix(b,e,t),(.078-.011*j,.078,.078-.011*j),k=.016)
    return s
HTHP={'low':dict(c=['#2a4038','#4a6a42','#749450','#a8bc68','#e0e6a0'],r=.26),'flow':dict(c=['#6a2468','#a8408c','#e070b0','#ffaad0','#ffe4f0'],r=.20)}
def berries(seed=1):
    s=Sculpt('brr');g=R_(seed);s.part('b')
    for k in range(9):
        a=k*.698+g.uniform(-.2,.2);d=ang(a);m=d*.42+V(0,.62,0);e=d*g.uniform(.72,.98)+V(0,g.uniform(.80,1.14),0);s.mat('bark').chain([(0,-.05,0),m,e],[.055,.040,.018],k=.02)
        for j in range(4):t=.45+.18*j;p=mix(m,e,t)+V(0,.02,0);s.mat('snow').ell(p+V(0,.05,0),(.13,.055,.11),n=.02,f=8,k=.02)
        for j in range(5):p=e+V(g.uniform(-.13,.13),g.uniform(-.24,.0),g.uniform(-.13,.13));s.mat('berry').ell(p,.062,k=.006)
    return s
BRRP={'bark':dict(c='#5c404c'),'snow':dict(c=SNOW,r=.12),'berry':dict(c=['#6a0c24','#b81c30','#f03c3c','#ff8070','#ffe0d0'],r=.06,e=.8)}
# ---------- море
def coral(seed=1,n=5,H=1.7,r=.17):
    s=Sculpt(f'cor{seed}');g=R_(seed);s.part('b');s._k=.05;s.mat('base').ell((0,.05,0),(.62,.20,.56),n=.05,f=4,k=.08)
    def br(p,d,L,w,dep):
        m=p+d*L*.5+V(g.uniform(-.06,.06),.04,g.uniform(-.06,.06));e=p+d*L;s.mat('cor').chain([p,m,e],[w,w*.86,w*.74],k=.05)
        if dep==0:s.mat('tip').ell(e+d*w*.3,(w*.80,w*.80,w*.80),k=.03);return
        for q in(-1,1):dd=d+V(g.uniform(.35,.75)*q,g.uniform(.0,.3),g.uniform(-.5,.5));br(e,dd/np.linalg.norm(dd),L*g.uniform(.58,.76),w*.74,dep-1)
    for k in range(n):a=k/n*6.283+.3;d=ang(a)*.55+V(0,1,0);br(ang(a)*.22,d/np.linalg.norm(d),H*.36*g.uniform(.85,1.1),r,2)
    return s
def corp(c,tip='#fff4dc'):return {'base':dict(c=['#4a3a5a','#7a6478','#ac9490','#dcc8b0','#fff4dc'],r=.24),'cor':dict(c=c,r=.20,h=.26,pat=spots(7,'#fff0e0',.10,.20,.35,-.3)),'tip':dict(c=[c[3],c[3],c[4],tip,'#ffffff'],r=.10)}
def cfan(seed=1):
    s=Sculpt('corf');g=R_(seed);s.part('b');s._k=.03;s.mat('base').ell((0,.04,0),(.46,.18,.36),n=.04,f=5,k=.06)
    for q,(x,z,t,H) in enumerate(((0,0,.0,1.9),(.55,.30,.5,1.35),(-.62,.22,-.5,1.45))):
        c,sn=math.cos(t),math.sin(t)
        def P(u,v):return V(x+u*c,v,z+u*sn)
        for k in range(9):
            a=(k-4)*.27;L=H*(1-.020*(k-4)**2);p=[P(0,0)]+[P(math.sin(a*(.4+.2*j))*L*j/4,math.cos(a*(.4+.2*j))*L*j/4) for j in range(1,5)];s.mat('cor').chain(p,[.060,.048,.040,.034,.024],k=.02)
        for j in range(2,5):
            for k in range(8):
                a=(k-4)*.27;b=(k-3)*.27;L=H*j/4.3;f=.4+.2*j;s.mat('web').cone(P(math.sin(a*f)*L,math.cos(a*f)*L),P(math.sin(b*f)*L,math.cos(b*f)*L),.026,.026,k=.02)
    return s
def corb(seed=1):
    s=Sculpt('corb');g=R_(seed);s.part('b')
    for i,(x,z,r,m) in enumerate(((0,0,.62,'a'),(.82,.26,.44,'b'),(-.74,.34,.48,'c'),(.24,-.66,.38,'b'),(-.34,.74,.30,'a'))):s.mat(m).ell((x,r*.44,z),(r,r*.80,r*.96),n=.025,f=5,k=.02)
    return s
def brain(c):
    a=np.sin(c['P'][:,0]*16+4*np.sin(c['P'][:,2]*9)+3*np.sin(c['P'][:,1]*11));c['t']+=.16*np.tanh(a*2.5)-.02;return None
CORBP={'a':dict(c=['#5a2a7a','#8c48ac','#c27cd8','#ecb4f4','#fff0ff'],r=.10,pat=brain),'b':dict(c=['#1a5a4a','#2f8c5c','#62c070','#a8e890','#f0ffd0'],r=.10,pat=brain),'c':dict(c=['#8a3a24','#cc6a2c','#f8a040','#ffd078','#fff4cc'],r=.10,pat=brain)}
def sponge(seed=1):
    s=Sculpt('spo');g=R_(seed);s.part('b');s._k=.05
    for i in range(7):
        a=i*.9;q=0 if i==0 else .46;h=2.0 if i==0 else g.uniform(.8,1.6);r=.25 if i==0 else g.uniform(.17,.23);b=ang(a)*q;e=b*1.35+V(0,h,0);s.mat('cor').chain([b-V(0,.1,0),mix(b,e,.5)+ang(a+1)*.05,e],[r*1.05,r*.92,r*1.10],k=.05);s.tor(e,r*.92,r*.24,k=.05);s.mat('hole').cone(e-V(0,.34,0),e+V(0,.25,0),r*.62,r*.72,k=.02).sub()
    return s
SPOP={'cor':dict(c=['#8a4a1e','#cc8424','#f8c03c','#ffe47c','#fffbd0'],r=.20,h=.24,pat=spots(6,'#b06a20',.10,.18,.55,-.2)),'hole':dict(c=['#4a2018','#6a3018','#8a4820','#b06a2c','#d8984a'],r=.05,e=0)}
def anem(seed=1):
    s=Sculpt('ane');g=R_(seed);s.part('b');s._k=.03;s.mat('base').loft([(-.05,.46,.46),(.22,.36,.36),(.40,.44,.44)],folds=8,fb=.05,k=.02)
    for k in range(34):a=k*2.4;q=.072*math.sqrt(k)*1.1;d=ang(a);b=d*q+V(0,.36,0);e=b+d*(.16+q*1.35)+V(0,.52-.55*q,0);m=mix(b,e,.5)+V(0,.07,0);s.mat('cor').chain([b,m,e],[.052,.045,.040],k=.016);s.mat('tip').ell(e,(.056,.056,.056),k=.01)
    return s
ANEP={'base':dict(c=['#6a1c4c','#a83468','#e0608c','#ff9cb4','#ffe4ec'],r=.18),'cor':dict(c=['#a82c5c','#e85a78','#ff9a90','#ffcfae','#fff4e0'],r=.14,h=.3),'tip':dict(c=['#ffb84a','#ffe07a','#fff8c0','#ffffff','#ffffff'],r=.05,g=.35)}
def vents(seed=1):
    s=Sculpt('vnt');g=R_(seed);s.part('b');s._k=.07;s.mat('stone')
    for i,(x,z,h,r) in enumerate(((0,0,2.7,.56),(.92,.20,1.9,.46),(-.84,.34,1.5,.44),(.20,.92,1.0,.36))):
        for j in range(5):t=j/5;s.rock((x+.05*math.sin(j*2),h*(t+.1),z),(r*(1.15-.55*t),h*.16,r*(1.10-.55*t)),(0,j*1.1,0),faces=12,sharp=.09,seed=60+i*6+j,k=.07)
        s.mat('hot').ell((x,h*1.0,z),(r*.44,.13,r*.44),k=.03);s.mat('stone').tor((x,h*1.0,z),r*.46,r*.15,k=.05)
    return s
VNTP={'stone':dict(c=['#14122a','#282642','#464260','#6c6884','#aca8c4'],r=.24,pat=many(crack(2.4,.05,'#ff8a3a',.9,.8,.1,seed=5),fade('#3a7a7c',-.1,.18,.6))),'hot':dict(c=['#ff7a2a','#ffa83a','#ffda6a','#fff6c0','#ffffff'],g=1)}
def glowb(seed=1):
    s=Sculpt('glw');g=R_(seed);s.part('b')
    for i in range(6):a=i*1.1;q=0 if i==0 else .40;h=1.85 if i==0 else g.uniform(.7,1.4);b=ang(a)*q;e=b*1.35+V(.06*math.sin(i),h,0);s.mat('stem').chain([b-V(0,.08,0),mix(b,e,.5)+ang(a+1)*.09,e],[.085,.060,.040],k=.02);s.mat('leaf').blade(b,b+ang(a)*.34+V(0,.40,0),.10,.02,.4,up=ang(a)+U3*.4,k=.02);s.mat('bulb').ell(e+V(0,.08,0),((.20 if i==0 else .145),)*3,k=.01)
    return s
GLWP={'stem':dict(c=['#122a4a','#1c4c6a','#2f7c8c','#62b4b0','#c0f0dc'],r=.16),'leaf':dict(c=['#123a4a','#1c6464','#349874','#74cc84','#d0f8b0'],r=.16),'bulb':dict(c=['#2aa4e0','#4fd0f4','#a0f4ff','#f0ffff','#ffffff'],g=1)}
def kelpT(H=9.0,seed=1,n=6):
    s=Sculpt(f'klp{H}');g=R_(seed);s.part('b')
    for i in range(n):
        a=i*1.1;q=.10+.10*i;b=ang(a)*q;h=H*g.uniform(.62,1.0);P=[b+V(.16*math.sin(j*1.1+i*2)*(j>0),h*j/7,.14*math.cos(j*1.3+i)*(j>0)) for j in range(8)]
        for j in range(7):s.mat('leaf' if i%2 else 'lite').blade(P[j],P[j+1]+V(0,.05,0),.17*(1-.07*j)+.04,.17*(1-.07*(j+1))+.03,.34,up=V(math.cos(a+j*.5),0,math.sin(a+j*.5)),k=.04)
        for j in range(1,7):d=ang(a+j*2.3);s.mat('lite' if i%2 else 'leaf').blade(P[j],P[j]+d*.52+V(0,.34,0),.10,.02,.36,up=V(0,.6,0)+ang(a+j*2.3+1.57),k=.02)
    return s
KLPP={'leaf':dict(c=['#103a40','#1c6a50','#389a54','#78cc60','#dcf8a0'],r=.20,h=.26),'lite':dict(c=['#3a4a24','#6a8030','#a0b444','#d4dc6c','#faf6b4'],r=.20,h=.26)}
def shellp(seed=1):
    s=Sculpt('shl');s.part('b');s.mat('star')
    for k in range(5):a=k*1.257+.2;s.cone((-.44,.05,0),V(-.44,.03,0)+ang(a)*.34,.11,.035,k=.05)
    for k in range(9):a=-1.1+k*.275;s.mat('shell').cone((.42,.04,-.16),V(.42,.07,-.16)+ang(a)*.38,.030,.062,k=.03)
    s.mat('shell').ell((.42,.05,-.20),(.10,.05,.07),k=.03)
    for x,z,r in((.06,.30,.07),(-.02,-.34,.055),(.76,.22,.06)):s.mat('peb').ell((x,.02,z),(r,r*.7,r),k=.01)
    return s
SHLP={'star':dict(c=['#8a2c34','#d0503c','#ff8450','#ffbc80','#fff0d0'],r=.18,pat=spots(5,'#fff0c8',.10,.18,.8,-.5)),'shell':dict(c=['#a86a7a','#e0a49c','#fbd8bc','#fff4e0','#ffffff'],r=.10),'peb':dict(c='#b8c0c8')}
# ---------- пустеля
def cactus(k=0,seed=1):
    s=Sculpt(f'cact{k}');g=R_(seed+k);s.part('b')
    if k==2:
        for i in range(6):
            a=i*1.1;q=0 if i==0 else .44;r=.34-.025*i;c=ang(a)*q+V(0,r*.80,0);s.mat('cact').loft([(-r*.9,r*.55,r*.55),(-r*.3,r*.98,r*.98),(r*.35,r*.92,r*.92),(r*.85,r*.35,r*.35)],folds=9,fb=.07,ft=.05,c=c,k=.02)
            for j in range(5):s.mat('pet').blade(c+V(0,r*.80,0),c+V(0,r*.98,0)+ang(j*1.257+i)*.13,.050,.016,.45,up=U3,k=.01)
            s.mat('gold').ell(c+V(0,r*.90,0),.042,k=.004)
        return s
    H=(3.3,2.2)[k];w=.33;s.mat('cact').loft([(-.1,w*.92,w*.92),(.3,w*1.06,w*1.06),(H*.6,w*1.0,w*1.0),(H*.9,w*.82,w*.82),(H*1.02,w*.34,w*.34)],folds=10,fb=.075,ft=.06,k=.04)
    for q in((1,) if k else(-1,1)):
        y=H*(.42 if q>0 else .56);s.mat('arm').chain([(q*.20,y,0),(q*.62,y+.02,0),(q*.84,y+.18,0),(q*.87,y+.60,0),(q*.86,y+1.05,0)],[.20,.205,.20,.19,.14],k=.06)
        for j in range(5):p=V(q*.86,y+1.18,0);s.mat('pet').blade(p,p+V(0,.10,0)+ang(j*1.257)*.13,.050,.016,.45,up=U3,k=.01)
        s.mat('gold').ell((q*.86,y+1.23,0),.045,k=.004)
    for j in range(6):p=V(0,H*1.02,0);s.mat('pet').blade(p,p+V(0,.14,0)+ang(j*1.047)*.20,.070,.02,.45,up=U3,k=.01)
    s.mat('gold').ell((0,H*1.05,0),.07,k=.004);return s
def ribs(c):
    a=np.arctan2(c['P'][:,0],c['P'][:,2]);c['t']+=.14*np.cos(a*10)-.02;m=(1-SS(.0,.16,np.abs(((c['P'][:,1]*5.2)%1)-.5)))*SS(.72,.96,np.cos(a*10));return dict(c=[(hx('#fff4c8')[None]*np.ones((len(a),1)),m*.9)])
CACP={'cact':dict(c=['#143c40','#246850','#40965a','#7cc468','#dcf4a0'],r=.14,h=.2,pat=ribs),'arm':dict(c=['#143c40','#246850','#40965a','#7cc468','#dcf4a0'],r=.20,h=.2,pat=spots(5,'#fff4c8',.05,.12,.8,-.2)),'pet':dict(c=['#a8205c','#e84880','#ff80a4','#ffc0d0','#fff0f4'],r=.12),'gold':dict(c='#ffd24a')}
def drygrass(seed=1):
    s=Sculpt(f'dry{seed}');g=R_(seed);s.part('b')
    for k in range(26):a=k*2.4;q=.035*math.sqrt(k);b=ang(a)*q-V(0,.05,0);e=b+ang(a)*g.uniform(.22,.62)+V(0,g.uniform(.40,.86),0);m=mix(b,e,.55)+V(0,.10,0);s.mat('grass').blade(b,m,.036,.034,.55,up=V(math.cos(a),.1,-math.sin(a)),k=.012).blade(m,e,.034,.010,.55,up=V(math.cos(a),.1,-math.sin(a)),k=.01)
    return s
DRYP={'grass':dict(c=['#7a5230','#b4843c','#e4b85a','#ffe08c','#fff8cc'],r=.14,h=.32)}
def hoodoo(seed=1,H=2.4):
    # складений з верств стовп червоного каменю
    s=Sculpt(f'hoo{seed}');g=R_(seed);s.part('b');y=-.2;r=.95
    for i in range(5):h=H*g.uniform(.20,.30);rr=r*g.uniform(.84,1.10)*(1-.10*i);s.mat('stone').rock((g.uniform(-.10,.10),y+h*.5,g.uniform(-.10,.10)),(rr,h*.62,rr*.88),(0,g.uniform(0,6),g.uniform(-.05,.05)),faces=17,sharp=.10,seed=seed*9+i,var=.10,k=.03);y+=h*.90
    s.rock((.10,y+.12,0),(r*.86,.26,r*.76),faces=15,sharp=.09,seed=seed*9+8,k=.03)
    for k in range(4):a=k*1.7;s.rock(ang(a)*1.05+V(0,.10,0),(.34,.24,.30),faces=12,sharp=.12,seed=seed*9+20+k,k=.03)
    return s
STRP={'stone':dict(c=['#5a2440','#94423e','#cc6e48','#f0a468','#ffe0ac'],r=.22,e=.6,pat=many(stripes('#ffd08a',9.5,.16,.55,1,.28),stripes('#7a3040',5.1,.16,.45,1,.3),up_cover(['#b87044','#dc9a58','#f4c478','#ffe4a4','#fff6d0'],.60,.90,.7)))}
def boulder(seed=1,cover='moss',sq=.80):
    s=rocks([(0,0,1.0,sq,.90)],cover,seed,round_=.17,faces=16);s.n=f'bo{seed}{cover}';return s
def deadfir(seed=1,H=5.4):
    s=Sculpt('firb');g=R_(seed);s.part('b');s._k=.04;s.mat('bark').chain([(0,-.3,0),(.08,H*.45,0),(.04,H*.95,.04)],[.26,.16,.05])
    for k in range(7):d=ang(k*.9);s.cone((0,.15,0),d*.55+V(0,-.1,0),.16,.05,k=.08)
    for k in range(17):a=k*2.4;y=1.0+k*.235;L=1.25-k*.055;d=ang(a);p=V(.06,y,0);e=p+d*L+V(0,-.22,0);s.mat('bark').cone(p,e,.060,.016,k=.03);s.mat('snow').cone(p+V(0,.05,0)+d*.15,mix(p,e,.7)+V(0,.05,0),.045,.022,k=.02)
    return s
def cotton(seed=1):
    s=Sculpt('cot');g=R_(seed);s.part('b')
    for k in range(9):a=k*2.4;q=.10*math.sqrt(k);b=ang(a)*q;e=b+ang(a)*.14+V(0,g.uniform(.48,.86),0);s.mat('stem').cone(b-V(0,.05,0),e,.020,.014,k=.01);s.mat('fl').ell(e+V(0,.03,0),(.085,.095,.085),n=.016,f=14,k=.01)
    for k in range(10):a=k*2.4+1;b=ang(a)*.10;s.mat('stem').blade(b,b+ang(a)*.20+V(0,g.uniform(.24,.44),0),.030,.008,.5,up=ang(a),k=.01)
    return s
COTP={'stem':dict(c=['#4a5a34','#7c8c44','#b0b85c','#dcd88c','#fff8cc']),'fl':dict(c=['#b8b4cc','#e0dcec','#fffaf4','#ffffff','#ffffff'],r=.10)}
def orchid(seed=1):
    s=Sculpt('orc');g=R_(seed);s.part('b')
    for k in range(7):a=k*.9;d=ang(a);s.mat('leaf').blade((0,.02,0),d*.24+V(0,.26,0),.065,.075,.35,up=d*-.4+U3,k=.015).blade(d*.23+V(0,.26,0),d*.46+V(0,.16,0),.072,.012,.35,up=d*.5+U3,k=.015)
    for k in range(4):
        a=k*1.6+.4;e=ang(a)*.22+V(0,.62+.10*(k%3),0);s.mat('stem').chain([(0,.1,0),ang(a)*.10+V(0,.40,0),e],[.022,.018,.014],k=.01)
        for j in range(5):s.mat('pet').blade(e,e+ang(j*1.257+k)*.15+V(0,.06,0),.050,.022,.40,up=U3,k=.01)
        s.mat('gold').ell(e+V(0,.05,0),.036,k=.004)
    return s
ORCP={'leaf':dict(c=['#1c5038','#2f8446','#5cb450','#a0dc64','#eaffb4'],r=.16),'stem':dict(c='#5c9a4c'),'pet':dict(c=['#8a2a8c','#d04ab4','#ff86c8','#ffc4e0','#ffffff'],r=.12),'gold':dict(c='#ffd24a')}
def agave(seed=1):
    s=Sculpt('agv');g=R_(seed);s.part('b')
    for r,(n,L,h,w) in enumerate(((8,.95,.34,.15),(7,.80,.66,.135),(5,.52,.86,.11))):
        for k in range(n):a=k/n*6.283+r*.45;d=ang(a);m=d*L*.5+V(0,h*.62,0);e=d*L+V(0,h,0);s.mat('leaf').blade((0,.02,0),m,w*.75,w,.34,up=U3-d*.5,k=.03).blade(m,e,w,.012,.34,up=U3-d*.5,k=.02)
    s.mat('stem').cone((0,.3,0),(0,1.9,0),.055,.035,k=.02)
    for k in range(7):a=k*2.4;y=1.45+k*.10;s.mat('fl').ell(ang(a)*.13+V(0,y,0),(.085,.07,.085),k=.02)
    return s
AGVP={'leaf':dict(c=['#1a4a50','#2f7a70','#5aa88c','#a0d8ac','#f0fcd8'],r=.16,h=.22),'stem':dict(c='#8cac5c'),'fl':dict(c=['#c8862a','#f8bc3c','#ffe070','#fff8c0','#ffffff'],r=.1)}
def bush_low(seed=1):return shrub(seed,22,.62,.46,.14)
def bonepile(seed=1):
    # ребра й череп велетня, що занесло піском
    s=Sculpt(f'bon{seed}');g=R_(seed);s.part('b');s._k=.04;s.mat('bone').chain([(-1.5,.10,0),(-.6,.22,.05),(.4,.20,0),(1.2,.06,-.05)],[.10,.13,.13,.08])
    for k in range(6):
        x=-1.1+k*.40;h=.95-.10*abs(k-2)
        for q in(-1,1):s.chain([(x,.20,0),(x+.03,h*.72,q*.46),(x+.08,h*.98,q*.62),(x+.14,h*.55,q*.74)][:4 if (k+q)%3 else 3],[.060,.055,.045,.014][:4 if (k+q)%3 else 3],k=.03)
    s.ell((1.62,.24,.10),(.34,.25,.27),k=.05).ell((1.92,.15,.12),(.26,.14,.19),k=.06)
    for q in(-1,1):s.chain([(1.56,.36,.10+q*.20),(1.50,.62,.10+q*.46),(1.66,.86,.10+q*.56)],[.075,.055,.012],k=.03);s.mat('dark').ell((1.74,.27,.10+q*.19),(.075,.065,.06),k=.01).sub();s.mat('bone')
    return s
def ruin(seed=1,H=2.6):
    # уламок колони з мохом
    s=Sculpt(f'ru{seed}');g=R_(seed);s.part('b');s.mat('stone').box((0,.12,0),(.72,.16,.72),(0,.1,0),r=.05,k=.01).loft([(.26,.52,.52),(.34,.46,.46),(H*.8,.42,.42),(H,.43,.43)],folds=12,fb=.035,ft=.035,k=.01)
    s.mat('stone').rock((.16,H+.02,.10),(.50,.20,.46),(.35,0,.3),faces=12,sharp=.06,seed=4,k=.02).sub()
    s.box((1.15,.22,.35),(.34,.22,.30),(.1,.7,.25),r=.05,k=.01).box((-.95,.16,.62),(.28,.17,.24),(.2,.3,-.15),r=.05,k=.01);s.mat('moss').ell((-.15,H*.96,-.10),(.34,.10,.32),n=.03,f=6,k=.04).ell((0,.28,.45),(.50,.08,.24),n=.03,f=6,k=.04).ell((1.15,.44,.35),(.26,.06,.22),n=.03,f=6,k=.03)
    for k in range(5):a=2.6+k*.5;d=ang(a);p=V(-.1,H*.92,-.05)+d*.36;s.cone(p,p-V(0,g.uniform(.25,.7),0)+d*.08,.075,.03,k=.04)
    return s
def herb(seed=1):
    s=Sculpt('herb');g=R_(seed);s.part('b')
    for k in range(9):a=k*.7+.2;d=ang(a);h=.30+.10*(k%3);s.mat('leaf').blade((0,0,0),d*.20+V(0,h*.8,0),.070,.080,.34,up=U3-d*.4,k=.02).blade(d*.19+V(0,h*.8,0),d*.44+V(0,h*.72,0),.078,.012,.34,up=U3+d*.4,k=.02)
    for k in range(5):
        a=k*1.3+.3;e=ang(a)*(.06+.15*(k>0))+V(0,.66+.14*(k%3),0);s.mat('stem').chain([(0,.1,0),mix(V(0,.1,0),e,.6)+ang(a)*.02,e],[.026,.022,.016],k=.01);c=e+ang(a)*.05-V(0,.03,0)
        s.mat('bell').loft([(-.12,.100,.100),(-.05,.074,.074),(.03,.062,.062),(.075,.022,.022)],folds=5,fb=.10,c=c,k=.01);s.mat('gold').ell(c-V(0,.11,0),(.034,.040,.034),k=.004)
    return s
HRBP={'leaf':dict(c=['#1a4a3c','#2f7c48','#5cb050','#a0dc68','#eaffb8'],r=.16),'stem':dict(c='#5c9a58'),'bell':dict(c=['#3a6ae0','#5ca4ff','#a0dcff','#e4faff','#ffffff'],r=.10,g=.55),'gold':dict(c=['#ffc24a','#ffe07a','#fff8c0','#ffffff','#ffffff'],g=1)}
def ore(seed=1):
    s=Sculpt('ore');g=R_(seed);s.part('b');s.mat('stone').rock((0,.26,0),(.50,.38,.46),faces=15,sharp=.12,seed=3,k=.02).rock((.42,.16,.22),(.28,.22,.25),faces=13,sharp=.12,seed=4,k=.02).rock((-.38,.15,.28),(.25,.20,.23),faces=13,sharp=.12,seed=5,k=.02)
    for i,(a,t,L,w) in enumerate(((0,.1,.62,.115),(1.1,.55,.48,.095),(2.5,.60,.50,.100),(3.9,.55,.44,.090),(5.1,.62,.50,.095),(.6,.95,.34,.07),(4.5,.95,.34,.07))):d=ang(a)*math.sin(t)+V(0,math.cos(t),0);b=V(0,.30,0)+d*.14;crys(s,b,b+d*(L+.16),w,'crys',g,k=.01,up=.18,bs=.95)
    return s
OREP={'stone':dict(c=['#2a2a42','#4a4c62','#747886','#a4a8ac','#dcdcd0'],r=.24,e=.6,pat=crack(3,.05,seed=4)),'crys':dict(c=['#b0401e','#f07a2a','#ffae48','#ffdc88','#fffae0'],r=.14,e=.95,h=.2,g=.45)}
def mush1(seed=1):
    s=shrooms(seed,1,'one');s.n='mush1';return s
MSR=shp(['#5a1420','#a8242c','#e8483c','#ff8a68','#ffdccc'],['#fff4e4','#ffffff','#ffffff','#ffffff','#ffffff'],['#8a5a4a','#c89878','#f0ccaa','#fff0dc','#ffffff']);MSR['spot']['g']=0

def tuftg(seed=1,n=13,H=.78):
    # кущик високої трави: кожна стеблина гнеться назовні
    s=Sculpt(f'tuf{seed}');g=R_(seed);s.part('b')
    for k in range(n):
        a=k*2.4+g.uniform(-.2,.2);q=.05+.19*math.sqrt(k/n);d=ang(a);h=H*(1.08-.55*(k/n))*g.uniform(.86,1.12);b=d*q*.7-V(0,.06,0);m=b+d*(.06+.16*k/n)+V(0,h*.62,0);e=m+d*(.12+.34*k/n)+V(0,h*(.42-.30*k/n),0);w=.046+.016*g.random()
        s.mat('leaf').blade(b,m,w*.85,w,.38,up=d*-.6+U3*.3,k=.012).blade(m-(m-b)*.05,e,w*.98,.008,.38,up=d*.5+U3*.6,k=.010)
    return s
def flow(seed=1,n=6,H=.52):
    s=Sculpt(f'flo{seed}');g=R_(seed);s.part('b')
    for k in range(7):a=k*.9+.3;d=ang(a);s.mat('leaf').blade((0,-.03,0),d*.17+V(0,.17,0),.050,.062,.36,up=U3-d*.4,k=.012).blade(d*.16+V(0,.17,0),d*.36+V(0,.12,0),.060,.010,.36,up=U3+d*.4,k=.012)
    for k in range(n):
        a=k*2.4;q=.07+.20*math.sqrt(k/n);e=ang(a)*q*1.35+V(0,H*(1.15-.45*k/n)*g.uniform(.9,1.1),0);s.mat('stem').chain([ang(a)*q*.3-V(0,.03,0),ang(a)*q*.8+V(0,e[1]*.55,0),e],[.018,.016,.014],k=.006)
        t=ang(a)*.55+U3;t/=np.linalg.norm(t);x=np.cross(t,V(.3,0,1));x/=np.linalg.norm(x);z=np.cross(x,t);r=.118*g.uniform(.85,1.15)
        for j in range(6):
            b=j*1.047+k;d=x*math.cos(b)+z*math.sin(b);s.mat('pet').blade(e+d*r*.15,e+d*r*1.05+t*r*.10,r*.40,r*.24,.34,up=t,k=.008)
        s.mat('gold').ell(e+t*r*.16,(r*.34,r*.28,r*.34),k=.004)
    return s
def hosta(seed=1):
    s=Sculpt(f'hos{seed}');g=R_(seed);s.part('b')
    for r,(n,L,h,w) in enumerate(((7,.62,.16,.150),(5,.42,.40,.130),(3,.20,.52,.095))):
        for k in range(n):a=k/n*6.283+r*.5+g.uniform(-.15,.15);d=ang(a);m=d*L*.46+V(0,h*.95,0);e=d*L*1.12+V(0,h*.62,0);s.mat('leaf').blade((0,-.02,0),m*.45+V(0,.02,0),w*.25,w*.45,.30,up=U3-d*.5,k=.02).blade(m*.42+V(0,.02,0),m,w*.55,w*1.02,.26,up=U3-d*.35,k=.02).blade(m-d*.02,e,w*1.02,.012,.26,up=U3+d*.35,k=.02)
    return s
def fernk(seed=1,n=9):
    s=Sculpt(f'fer{seed}');g=R_(seed);s.part('b')
    for k in range(n):
        a=k/n*6.283+g.uniform(-.15,.15);d=ang(a);sd=ang(a+1.571);L=g.uniform(.72,.98);H=g.uniform(.44,.66);P=[V(0,-.02,0),d*L*.34+V(0,H*.82,0),d*L*.70+V(0,H*.86,0),d*L+V(0,H*.46,0)];s.mat('stem').chain(P,[.022,.018,.013,.006],k=.008)
        for t in np.linspace(.16,.94,7):
            i=min(2,int(t*3));u=t*3-i;p=mix(P[i],P[i+1],u);w=.20*math.sin(math.pi*(t*.86+.14))**.8+.02
            for q in(-1,1):s.mat('leaf').blade(p-sd*q*.01,p+sd*q*w+d*w*.42-V(0,.05*w/.2,0),.042,.008,.34,up=U3,k=.010)
    return s
def tufp(c):return {'leaf':dict(c=c,r=.14,h=.34)}
def flop(pet,leaf=['#1c5038','#2f8446','#5cb450','#a0dc64','#eaffb4'],gold='#ffd24a'):return {'leaf':dict(c=leaf,r=.14),'stem':dict(c='#5c9a4c'),'pet':dict(c=pet,r=.10),'gold':dict(c=gold)}
def hosp(c):return {'leaf':dict(c=c,r=.14,h=.16,pat=ribs)} if False else {'leaf':dict(c=c,r=.14,h=.18)}
def ferp(c,st='#8aa050'):return {'leaf':dict(c=c,r=.14,h=.16),'stem':dict(c=st)}
