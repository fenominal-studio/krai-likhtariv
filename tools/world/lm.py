# lm.py – дивовижі: велетенські ліплені місця, по кілька на кожну землю
import sys;sys.path.insert(0,'/home/claude/post/c22/world')
from wk import *
from sdf import rot
def pnt(s,i0):
    for p in s.P[i0:]:p[1]=2                 # лише фарба
    return s
def lead(s,*ms):
    # сяйливе й металеве виходить наперед: камінь його не зафарбовує
    I=[s.mats[m] for m in ms if m in s.mats]
    for p in s.P:
        if int(p[4]) in I:p[28]-=.022
    return s
def base(s,R,n,seed,cover='moss',r=.5):
    g=R_(seed)
    for k in range(n):
        a=k/n*6.283+g.uniform(-.25,.25);q=g.uniform(.45,1.)*r;d=ang(a)*(R+g.uniform(-.1,.3));s.mat('stone').rock((d[0],q*.28,d[2]),(q,q*.72,q*.9),(0,g.uniform(0,6),0),faces=13,sharp=.14,seed=seed*10+k,k=.03)
        if cover and q>.34*r/.5:s.mat(cover).ell((d[0],q*.86,d[2]),(q*.72,q*.24,q*.66),n=.03*q,f=4,k=.04)
    return s
def candles(s,L):
    for x,z,h in L:s.mat('wax').cone((x,-.1,z),(x,h,z),.085,.075,k=.01);s.mat('flame').cone((x,h+.03,z),(x+.01,h+.26,z),.060,.008,k=.004)
    return s
def ghead(cover='moss'):
    # кам'яний дід, що заснув по шию в землі
    s=Sculpt('ghead_'+cover);g=R_(5);s.part('b');s._k=.10;s.mat('stone')
    s.loft([(-.8,1.50,1.40),(.2,1.62,1.55),(1.3,1.58,1.55,0,.02),(2.4,1.66,1.58,0,-.04),(3.3,1.54,1.48,0,-.12),(4.1,1.12,1.10,0,-.22),(4.6,.45,.48,0,-.26)],n=.05,f=1.3)
    for q in(-1,1):
        s.mat('stone').blade((q*.16,2.66,1.72),(q*1.30,2.62,1.16),.36,.24,.75,up=(0,1,.35),k=.10).ell((q*.84,1.72,1.18),(.44,.40,.36),k=.12)
        s.mat('dark').ell((q*.62,2.20,1.66),(.40,.17,.20)).sub();s.mat('stone').ell((q*.62,2.13,1.46),(.37,.19,.19),k=.04)
        i=len(s.P);s.mat('dark').chain([(q*.28,2.06,1.68),(q*.60,1.99,1.70),(q*.94,2.10,1.54)],[.035,.045,.035]);pnt(s,i)
        s.mat('stone').blade((q*1.60,2.55,.10),(q*1.80,1.55,-.10),.34,.20,.5,up=(q,0,.2),k=.08)
    s.mat('stone').blade((0,2.66,1.58),(0,1.66,2.10),.19,.34,.9,up=(0,.3,1),k=.08)
    for q in(-1,1):s.ell((q*.24,1.62,1.90),(.18,.15,.19),k=.05)
    for r_ in range(3):
        n=(11,12,9)[r_]
        for k in range(n):
            a=-1.35+2.7*(k+.5*(r_%2))/(n-1);y=(1.22,.95,1.42)[r_]-.20*abs(a);p=V(math.sin(a)*1.38,y,math.cos(a)*1.52);e=V(math.sin(a)*(2.15-.35*(r_==2)),(-.45,-.5,.35)[r_],math.cos(a)*(2.45-.40*(r_==2)));m=mix(p,e,.5)+ang(math.pi/2-a)*.0+V(math.sin(a)*.18,.16,math.cos(a)*.18);s.mat('beard').blade(p,m,.20,.30,.62,up=V(math.sin(a),.3,math.cos(a)),k=.05).blade(m,e,.30,.07,.62,up=V(math.sin(a),.5,math.cos(a)),k=.05)
    for q in(-1,1):s.mat('beard').chain([(q*.05,1.42,1.96),(q*.52,1.30,1.84),(q*.98,.98,1.72),(q*1.22,.62,1.80)],[.20,.20,.15,.05],k=.05)
    for k in range(5):a=-.9+k*.45;s.mat('stone').cone((math.sin(a)*1.5,3.2,math.cos(a)*1.2),(math.sin(a)*1.52,2.9,math.cos(a)*1.3),.10,.05)
    s.mat(cover).ell((0,4.28,-.22),(1.34,.56,1.26),n=.07,f=2,k=.16)
    for k in range(9):a=k*.698+.2;d=ang(a);L=g.uniform(.35,1.0);p=V(0,4.20,-.20)+d*1.12;s.mat(cover).cone(p,p+d*.34-V(0,L,0),.30,.10,k=.14)
    if cover=='moss':
        for k in range(16):a=k*2.4;q=.24*math.sqrt(k);b=V(0,4.72-.10*q*q,-.22)+ang(a)*q;s.mat('leaf').blade(b,b+ang(a)*.26+V(0,g.uniform(.30,.58),0),.085,.014,.4,up=ang(a),k=.01)
    base(s,2.15,8,7,cover,.46);candles(s,[(-.62,2.72,.26),(-.34,2.90,.40),(.30,2.86,.30),(.58,2.66,.46),(.02,3.02,.20)]);return s
def gtrunk():
    s=Sculpt('gtrunk');g=R_(8);s.part('b');s._k=.10;s.mat('bark').loft([(-.6,2.45,2.45),(0,2.05,2.05),(.8,1.72,1.72),(2.2,1.55,1.50),(3.8,1.62,1.58),(4.9,1.78,1.72),(5.3,1.74,1.70)],folds=15,fb=.085,ft=.055,n=.05,f=2.2)
    for k in range(9):
        a=k*.698+.35;d=ang(a);t=ang(a+1.57)*g.uniform(-.5,.5);s.mat('bark').chain([d*1.45+V(0,1.15,0),d*2.05+V(0,.55,0)+t*.3,d*2.75+V(0,.22,0)+t,d*3.35+V(0,-.15,0)+t*1.5],[.46,.34,.22,.08],k=.16)
    for k in range(11):a=k*.571;d=ang(a);h=g.uniform(.35,1.35);s.mat('bark').blade(d*1.58+V(0,4.8,0),d*1.78+V(0,5.35+h,0),.50,.05,.42,up=d,k=.06)
    s.mat('in').cone((0,3.9,0),(0,6.9,0),1.05,1.45).sub();s.mat('in').ell((0,1.62,1.55),(.92,1.42,1.25),k=.10).sub()
    for q in(-1,1):s.mat('bark').chain([(q*1.02,.05,1.62),(q*1.10,1.3,1.58),(q*.74,2.55,1.52),(0,3.12,1.52)],[.24,.17,.15,.16],k=.08)
    s.mat('gold').loft([(0,.46,.46),(.12,.48,.48),(.22,.34,.34)],c=(0,.62,1.42),k=.01).loft([(0,.52,.52),(.16,.34,.34),(.42,.08,.08)],c=(0,1.86,1.42),k=.01).tor((0,2.42,1.42),.15,.045,(1.57,0,0),k=.01)
    for k in range(4):d=ang(k*1.571+.78)*.40;s.cone(V(0,.80,1.42)+d,V(0,1.92,1.42)+d,.045,.045,k=.01)
    s.mat('flame').ell((0,1.34,1.42),(.33,.50,.33),k=.01)
    for k,(a,y,r) in enumerate(((.9,2.3,.62),(.75,3.0,.46),(-.95,1.75,.58),(-.8,2.45,.44),(2.6,2.6,.6),(1.9,3.5,.42),(-2.2,3.1,.5))):d=V(math.sin(a),0,math.cos(a));s.mat('fung').ell(d*1.66+V(0,y,0),(r,.10,r),(0,0,0),k=.02);s.mat('gill').ell(d*1.66+V(0,y-.09,0),(r*.80,.07,r*.80),k=.02)
    for k in range(13):
        a=k*2.4;d=ang(a);y=g.uniform(.3,1.1)
        if d[2]<.55:s.mat('moss').ell(d*(1.95-.28*y)+V(0,y,0),(.42,.22,.42),n=.03,f=4,k=.10)
    for k in range(10):a=k*.628;d=ang(a);s.mat('moss').cone(d*1.62+V(0,5.1,0),d*1.78+V(0,5.1-g.uniform(.5,1.3),0),.26,.07,k=.10)
    base(s,2.9,5,17,'moss',.36);return s
def gantl():
    s=Sculpt('gantl');g=R_(3);s.part('b');s._k=.08;s.mat('bone').ell((0,.95,-.15),(.78,.72,.92)).cone((0,.78,.55),(0,.34,2.05),.55,.25,k=.16).ell((0,.20,2.05),(.34,.24,.34),k=.10)
    for q in(-1,1):
        s.mat('bone').ell((q*.52,1.16,.50),(.26,.16,.30),k=.10);s.mat('dark').ell((q*.52,.92,.62),(.24,.22,.26)).sub();s.ell((q*.13,.44,2.20),(.07,.10,.16)).sub()
        A=[V(q*.42,1.42,-.35),V(q*1.15,2.15,-.75),V(q*2.05,3.30,-.70),V(q*2.45,4.70,-.25),V(q*2.00,6.05,.25),V(q*1.25,6.75,.55)];s.mat('horn').chain(A,[.34,.30,.25,.20,.13,.03],k=.10)
        for i,t,d,L in((1,.1,(.5,.9,.9),1.35),(2,.0,(.75,.8,.5),1.55),(2,.6,(.9,.5,-.5),1.15),(3,.1,(.85,.6,.4),1.45),(3,.7,(.5,.9,-.5),1.10),(4,.2,(.2,1.,.7),.95)):
            p=mix(A[i],A[min(5,i+1)],t);v=V(q*d[0],d[1],d[2]);v/=np.linalg.norm(v);m=p+v*L*.55+V(0,.05,0);s.mat('horn').chain([p,m,p+v*L+V(0,L*.28,0)],[.17,.12,.02],k=.06)
        for i,t,L in((1,.5,.9),(2,.3,1.3),(2,.9,.8),(3,.5,1.1),(4,.3,.7)):p=mix(A[i],A[min(5,i+1)],t);s.mat('moss').cone(p+V(0,-.05,0),p-V(0,L,0),.17,.03,n=.03,f=4,k=.07)
        for i,t,L in((2,.55,1.25),(3,.25,1.7),(4,.6,1.2)):p=mix(A[i],A[min(5,i+1)],t)-V(0,.1,0);e=p-V(0,L,0);s.mat('dark').cone(p,e,.030,.030,k=.002);s.mat('flame').ell(e-V(0,.10,0),(.12,.17,.12),k=.002);s.mat('gold').cone(e+V(0,.03,0),e+V(0,.10,0),.09,.03,k=.002)
    for k in range(6):a=k*1.05;s.mat('moss').ell((math.cos(a)*.45,1.50-.12*(k%2),-.35+math.sin(a)*.5),(.38,.18,.36),n=.03,f=4,k=.08)
    base(s,1.35,8,23,'moss',.44);return s
def gring():
    s=Sculpt('gring');g=R_(6);s.part('b');s._k=.03
    for k in range(7):
        a=(2.62,3.35,4.06,4.72,5.42,6.15,6.88)[k];h=(1.15,2.7,3.5,4.1,3.6,2.6,1.3)[k];d=ang(a);d=V(math.cos(a),0,math.sin(a));c=d*2.75;ry=math.atan2(d[0],d[2]);lean=g.uniform(-.08,.08)
        s.mat('stone').rock((c[0],h*.34,c[2]),(.68,h*.70,.42),(lean,ry,lean),faces=15,sharp=.10,seed=60+k,var=.10,n=.02,f=2,k=.03);s.mat('moss').ell((c[0],h*.97,c[2]),(.52,.20,.36),(0,ry,0),n=.03,f=4,k=.06)
        if h<2:continue
        i=len(s.P);x=V(-d[2],0,d[0]);y0=h*.34
        for u0,v0,u1,v1 in (((-.20,0,.20,.34),(.20,.34,-.20,.70),(0,.0,0,.95)),((-.24,.1,.24,.1),(-.24,.1,0,.75),(.24,.1,0,.75)),((0,0,0,.95),(0,.6,.26,.86),(0,.36,-.26,.62)))[k%3]:
            for f in(.22,.32,.42,.52):s.mat('flame').cone(c-d*f+x*u0+V(0,y0+v0,0),c-d*f+x*u1+V(0,y0+v1,0),.062,.062)
        pnt(s,i)
    s.mat('stone').loft([(-.2,1.30,1.30),(.16,1.22,1.22),(.24,1.08,1.08)],n=.02,f=3);i=len(s.P);P=[V(math.cos(t)*.085*t,.24,math.sin(t)*.085*t) for t in np.linspace(1.2,11.2,22)];s.mat('flame').chain(P,[.05]*22);pnt(s,i)
    for k in range(9):a=k*.7;d=ang(a)*g.uniform(1.5,2.1);q=g.uniform(.16,.30);s.mat('stone').rock((d[0],.06,d[2]),(q,q*.5,q),(0,a,0),faces=12,sharp=.14,seed=90+k)
    return s
def garch(cover='none'):
    s=Sculpt('garch_'+cover);g=R_(9);s.part('b');s._k=.10
    for k,t in enumerate(np.linspace(0,math.pi,15)):
        u=abs(math.cos(t));r=.74+.62*u**2.2;p=V(-math.cos(t)*2.75,math.sin(t)*4.5-.25,.25*math.sin(2.2*t));s.mat('stone').rock(p,(r*g.uniform(.92,1.12),r*.82,r*g.uniform(.85,1.05)),(g.uniform(-.2,.2),g.uniform(0,6),g.uniform(-.2,.2)),faces=15,sharp=.10,seed=30+k,var=.14,n=.03,f=1.6,k=.14)
        if cover!='none' and .5<t<2.65:s.mat(cover).ell(p+V(0,r*.72,0),(r*.80,r*.26,r*.66),n=.04,f=3,k=.10)
    for x,z,q in((-3.6,.8,.62),(-3.3,-1.0,.5),(3.5,.9,.66),(3.7,-.6,.45),(2.2,1.5,.34),(-2.0,1.6,.30)):
        s.mat('stone').rock((x,q*.3,z),(q,q*.75,q*.9),(0,x,0),faces=14,sharp=.14,seed=int(70+x*3),k=.03)
        if cover!='none':s.mat(cover).ell((x,q*.92,z),(q*.72,q*.22,q*.66),k=.04)
    for k in range(5):t=.7+k*.45;p=V(-math.cos(t)*2.75,math.sin(t)*4.5-.95,.1);s.mat('stone').cone(p+V(0,.2,0),p-V(0,g.uniform(.3,.8),0),.20,.05,k=.10)
    return s
def gribs():
    s=Sculpt('gribs');g=R_(4);s.part('b');s._k=.05;X=np.linspace(2.0,-3.3,11);sp=lambda x:V(x,2.55-.10*(x+.2)**2-.46*max(0,-x-1.5)**2,.12*math.sin(x*1.2))
    for i,x in enumerate(X):
        p=sp(x);r=.30-.018*i;s.mat('bone').ell(p,(.24,r,r),k=.05).cone(p,p+V(-.10,r+.34-.02*i,0),.13,.035,k=.05)
        if i<8:
            w=(1.15,1.45,1.62,1.66,1.55,1.32,1.02,.70)[i]
            for q in(-1,1):s.mat('bone').chain([p+V(0,-.02,q*.16),p+V(.05,-.12,q*w*.72),p+V(.14,-1.0,q*w*1.08),p+V(.18,-1.95,q*w*.98),p+V(.10,-2.75,q*w*.70)],[.13,.135,.12,.095,.05],k=.05)
    s.chain([sp(x) for x in X],[.15]*len(X),k=.06)
    h=V(3.15,1.15,.35);s.chain([sp(2.0),V(2.45,1.85,.2),V(2.75,1.45,.3)],[.20,.19,.19],k=.08)
    s.ell(h,(.78,.62,.66),(0,-.25,.1),k=.10).cone(h+V(.35,-.10,.10),h+V(1.45,-.62,.42),.48,.25,k=.16).cone(h+V(.15,-.55,.05),h+V(1.25,-.98,.38),.24,.14,k=.06)
    for q in(-1,1):
        s.mat('dark').ell(h+V(.38,.10,q*.44+.10),(.26,.20,.20)).sub();s.mat('horn').chain([h+V(-.25,.42,q*.40),h+V(-.85,.95,q*.78),h+V(-.75,1.65,q*1.05),h+V(-.30,2.10,q*1.05)],[.20,.16,.10,.02],k=.06)
        for j in range(5):b=h+V(.62+j*.20,-.50-.095*j,q*(.30-.035*j)+.16+.06*j);s.mat('bone').cone(b,b-V(0,.24,0),.055,.008,k=.02)
    for k,(x,z) in enumerate(((1.2,2.2),(-.8,-2.1),(-2.6,1.6),(2.9,-1.3))):s.mat('stone').rock((x,.10,z),(.42,.28,.38),(0,x,0),faces=13,sharp=.14,seed=40+k,k=.03)
    for k in range(5):s.mat('bone').cone((.2+k*.5,.05,1.9+.25*(k%2)),(.6+k*.5,.14,2.2+.3*(k%2)),.06,.05,k=.02)
    return s
def glant():
    s=Sculpt('glant');g=R_(2);s.part('b');s._k=.02;ro=(.14,0,-.40);M=rot(*ro);o=V(-.55,-.20,0);P=lambda *p:M@V(*p)+o
    s.mat('gold').loft([(-.1,1.40,1.40),(.14,1.50,1.50),(.38,1.28,1.28),(.56,1.06,1.06)],ro=ro,c=o)
    s.mat('glass').loft([(.50,.94,.94),(1.2,1.16,1.16),(2.2,1.12,1.12),(2.95,.84,.84)],ro=ro,c=o)
    for k in range(6):a=k*1.047+.2;c,d=math.cos(a),math.sin(a);s.mat('gold').chain([P(c*1.00,.45,d*1.00),P(c*1.24,1.2,d*1.24),P(c*1.20,2.2,d*1.20),P(c*.94,3.0,d*.94)],[.11,.10,.10,.11])
    s.tor(P(0,1.72,0),1.24,.065,ro);s.mat('roof').loft([(2.92,1.34,1.34),(3.08,1.42,1.42),(3.32,1.08,1.08),(3.75,.62,.62),(4.15,.36,.36)],folds=6,fb=.05,ro=ro,c=o);s.mat('gold').loft([(4.10,.40,.40),(4.26,.42,.42),(4.40,.20,.20)],ro=ro,c=o).tor(P(0,4.86,0),.46,.085,(ro[0]+1.57,0,ro[2]))
    s.mat('in').ell(P(.55,1.55,1.02),(.52,.62,.46)).sub();s.mat('flame').ell(P(0,1.45,.25),(.44,.70,.44))
    for k in range(7):a=k*.55+.2;d=ang(a);p=V(-.3,.05,0)+d*(1.5+.2*g.random());s.mat('glass').blade(p,p+d*.35+V(0,g.uniform(.2,.45),0),.16,.03,.25,up=d,k=.0)
    for k in range(3):
        L=[P(math.cos(a)*(1.34-.12*(y>2.8)),y,math.sin(a)*(1.34-.12*(y>2.8))) for a,y in((k*2.1+.3+j*.34,.1+j*.48) for j in range(8))];s.mat('moss').chain(L,[.10,.09,.085,.08,.07,.06,.05,.03],k=.03)
        for j,p in enumerate(L[1:]):s.mat('leaf').blade(p,p+V(g.uniform(-.25,.25),.12,g.uniform(-.25,.25)),.10,.015,.4,up=U3,k=.01)
    base(s,1.75,7,31,'moss',.42);return s
def ggeod():
    s=Sculpt('ggeod');g=R_(12);s.part('b');s._k=.05;s.mat('stone').rock((0,1.75,-.25),(2.45,2.20,2.10),(.1,.4,0),faces=22,sharp=.10,seed=77,var=.12,n=.06,f=1.4).rock((-2.0,.6,.9),(.85,.75,.8),(0,1,0),faces=14,sharp=.14,seed=78).rock((2.15,.5,.7),(.75,.62,.7),(0,2,0),faces=14,sharp=.14,seed=79)
    s.mat('rim').ell((.05,1.95,1.25),(1.66,1.50,1.50)).sub();s.mat('in').ell((.05,1.95,1.45),(1.50,1.34,1.42)).sub()
    C=V(.05,1.95,.35)
    for k in range(24):
        u=(k+.5)/24;a=k*2.4;q=math.sqrt(u);d=V(math.cos(a)*q*1.25,math.sin(a)*q*1.12,-math.sqrt(max(0,1-q*q*.82))*.95);b=C+d*V(1.05,1.02,1.0);v=V(-d[0]*.42,-d[1]*.38,1.);v/=np.linalg.norm(v);L=.55+.75*(1-q)+.25*g.random();crys(s,b-v*.25,b+v*L,.17+.07*(1-q),'crys',g,k=.01,up=.16,bs=.95)
    for x,z,L,w,t in((-1.35,1.95,.95,.16,-.25),(-.85,2.25,.62,.12,.1),(1.45,1.90,1.10,.18,.28),(1.05,2.30,.60,.11,-.1),(.15,2.45,.42,.09,.05)):crys(s,(x,-.15,z),(x+t*L,L,z+.12),w,'crys',g,k=.01,up=.18,bs=.95)
    for k in range(7):a=k*.9;s.mat('moss').ell((math.cos(a)*1.0,3.62-.18*(k%3),-.4+math.sin(a)*.9),(.62,.22,.56),n=.04,f=3,k=.08)
    return s
def ghand():
    s=Sculpt('ghand');g=R_(13);s.part('b');s._k=.10;s.mat('stone').loft([(-.8,1.05,.92),(.2,.92,.80),(1.1,.84,.70),(1.8,.98,.62)],n=.04,f=2).box((0,2.55,-.05),(1.05,.92,.44),(-.12,0,0),r=.34,n=.03,f=2)
    F=((-.84,3.30,1.28,-.16),(-.29,3.46,1.52,-.05),(.28,3.42,1.44,.06),(.82,3.18,1.12,.18))
    for x,y,L,lean in F:
        p=V(x,y-.25,-.06);a=p+V(lean*L*.55,L*.52,-.10);b=a+V(lean*L*.28,L*.34,.20);c=b+V(lean*L*.06,L*.16,.34);s.mat('stone').chain([p,a,b,c],[.285,.26,.235,.20],k=.07);[s.ell(j,(.30,.25,.28),k=.06) for j in(a,b)];s.mat('nail').ell(c+V(0,.05,-.16),(.13,.16,.07),k=.02)
    a=V(1.02,2.05,.20);b=V(1.62,2.60,.58);c=V(1.70,3.18,.95);s.mat('stone').chain([a,b,c],[.34,.28,.22],k=.10).ell(b,(.32,.29,.30),k=.06)
    crys(s,V(-.02,2.72,.95),V(.06,4.35,1.05),.30,'crys',g,k=.005,up=.24,bs=.6);crys(s,V(.02,3.10,.98),V(.02,2.30,.92),.24,'crys',g,k=.005,up=.24,bs=.95)
    for k in range(8):a=k*.785;d=ang(a);s.mat('moss').ell(d*.92+V(0,.75+.35*(k%3),0),(.44,.24,.40),n=.03,f=4,k=.08);s.cone(d*.95+V(0,.8,0),d*1.02+V(0,.1,0),.20,.05,k=.08)
    for k in range(6):a=.3+k*.5;s.mat('moss').ell((-.9+.35*k,3.42+.10*(k%2),-.35),(.26,.12,.24),k=.06)
    base(s,1.45,9,41,'moss',.48);return s
def gice():
    s=Sculpt('gice');g=R_(14);s.part('b');s._k=.05
    for k,(x,z,H,w,b) in enumerate(((-2.3,.3,2.3,.52,.7),(-1.55,-.25,3.6,.66,1.05),(-.70,-.45,5.0,.80,1.45),(.25,-.30,5.9,.86,1.7),(1.15,-.10,4.5,.74,1.35),(1.95,.25,3.0,.58,.95),(2.55,.65,1.7,.42,.5))):
        p=V(x,-.3,z);m=V(x-.15,H*.42,z-.35);n=V(x+.05,H*.78,z+b*.10);e=V(x+.20,H,z+b);s.mat('ice').blade(p,m,w*1.15,w,.62,up=V(.25,0,1),k=.06).blade(m,n,w,w*.66,.58,up=V(.25,.2,1),k=.06).blade(n,e,w*.66,.03,.55,up=V(.2,.5,1),k=.05)
        for j in range(3):q=mix(n,e,.15+.28*j);s.mat('ice').cone(q,q-V(0,g.uniform(.4,1.0)*(1-.2*j),-.03),.09,.008,k=.03)
        s.mat('snow').ell((x,.05,z+.25),(w*1.3,.30,w*1.1),n=.05,f=2,k=.14)
    for x,z,L,w in((-1.7,1.2,1.0,.20),(-.6,1.5,.7,.15),(.9,1.45,1.15,.22),(1.9,1.35,.7,.15)):crys(s,(x,-.1,z),(x*1.08,L,z+.25),w,'ice',g,k=.01,up=.2,bs=.95)
    return s
def gamm():
    s=Sculpt('gamm');g=R_(15);s.part('b');s._k=.05;c=V(0,1.72,0);N=54
    for i in range(N):
        t=i/(N-1)*15.6;r=.10*math.exp(.196*t);R=r*.52+.03;p=c+V(math.cos(t+2.55)*r,math.sin(t+2.55)*r,.12*math.sin(t*.4));s.mat('shell').ell(p,(R,R,R*1.10),k=.03+.02*r)
        if i%2==0 and t>5:s.mat('ridge').tor(p,R*.93,R*.10,(1.57,0,t+2.55),k=.05*R)
    t=15.6;r=.10*math.exp(.196*t);p=c+V(math.cos(t+2.55)*r,math.sin(t+2.55)*r,0);v=V(-math.sin(t+2.55),math.cos(t+2.55),0);s.mat('in').ell(p+v*.55,(.78,.78,.82)).sub()
    for k in range(6):a=-1.1+k*.44;s.mat('sand').ell((math.sin(a)*2.0,-.05,math.cos(a)*1.1),(.95,.26,.62),n=.04,f=2,k=.10)
    for x,z,q in((-1.9,1.5,.34),(1.3,1.9,.26)):
        for j in range(5):d=ang(j*1.257+x);s.mat('star').blade((x,.18,z),V(x,.10,z)+d*q*1.5,q*.42,q*.12,.5,up=U3,k=.05)
    for x,z in((2.3,1.1),(-2.5,.5)):
        for j in range(5):d=ang(j*1.3+x)*.22;s.mat('cor').chain([(x,-.1,z),V(x,.45,z)+d,V(x,.85+.12*(j%3),z)+d*1.9],[.11,.085,.055],k=.04)
    return s
def gsword():
    s=Sculpt('gsword');g=R_(16);s.part('b');s._k=.015;M=rot(.10,0,.13);P=lambda *p:M@V(*p)
    s.mat('steel').blade(P(0,-.5,0),P(0,5.05,0),.46,.58,.24,up=M@V(0,0,1));s.mat('edge').blade(P(0,.2,0),P(0,4.9,0),.15,.17,1.05,up=M@V(0,0,1),k=.02)
    for q,y in((1,1.6),(-1,2.7),(1,3.7)):s.mat('steel').ell(P(q*.60,y,0),(.13,.16,.3)).sub()
    s.mat('gold').chain([P(-1.45,5.35,0),P(-.75,5.10,0),P(0,5.14,0),P(.75,5.10,0),P(1.45,5.35,0)],[.13,.19,.25,.19,.13],k=.05).ell(P(-1.50,5.38,0),.20).ell(P(1.50,5.38,0),.20);s.mat('gem').ell(P(0,5.16,.24),(.20,.20,.12))
    s.mat('grip').cone(P(0,5.25,0),P(0,6.55,0),.17,.15)
    for j in range(6):s.mat('grip').tor(P(0,5.45+j*.19,0),.165,.035,(.10,0,.13+.2),k=.02)
    s.mat('gold').ell(P(0,6.72,0),(.27,.25,.22),k=.03)
    for k,(x,L) in enumerate(((-1.2,1.7),(-.95,1.2),(1.15,1.9),(.9,1.3))):p=P(x,5.18,.05);m=p+V(.10,-L*.5,.16);e=p+V(-.12,-L,.05);s.mat('cloth').blade(p,m,.19,.22,.22,up=(0,.1,1),k=.02).blade(m,e,.22,.10,.22,up=(0,.1,1),k=.02)
    base(s,1.05,8,51,'moss',.62);s.mat('stone').rock((0,.25,0),(1.25,.75,1.05),(0,.4,0),faces=16,sharp=.12,seed=58,k=.05);s.mat('moss').ell((.1,.88,.1),(.85,.22,.72),n=.05,f=3,k=.08)
    return s
ST=dict(c=GREY,r=.26,e=.6,h=.12,pat=crack(1.3,.035,seed=4))
MO=dict(c=MOSS,r=.30,e=.3);SN=dict(c=SNOW,r=.13,e=.1);LF=dict(c=['#1c5038','#2f8446','#5cb450','#a0dc64','#eaffb4'],r=.16)
FL=dict(c=['#ff8a24','#ffc04a','#fff0a0','#ffffff','#ffffff'],g=1);FLB=dict(c=['#1f9ab0','#4ae0e8','#b0fff4','#ffffff','#ffffff'],g=1);FLV=dict(c=['#7a3ae0','#b070ff','#e4c0ff','#ffffff','#ffffff'],g=1)
GO=dict(c=['#4a2a2c','#8a5a30','#d09a40','#ffd878','#fffbe0'],r=.16,e=.8);DK=dict(c='#2a2038')
def st(c,f=1.3,w=.035,ex=None):return dict(c=c,r=.26,e=.6,h=.12,pat=many(crack(f,w,seed=4),ex) if ex else crack(f,w,seed=4))
WAX=dict(c='#f0dcb4',r=.1);BK=dict(c=['#2a1a2c','#4a3038','#7a5444','#a87c58','#dcb488'],r=.26,e=.6,pat=stripes('#3a2430',2.2,.16,.35,1,1.2));BN=dict(c=['#5a4658','#9a8478','#d4c4a4','#f4ead0','#ffffff'],r=.22,e=.5,pat=crack(2.0,.03,seed=6));HN=dict(c=['#3a2a3a','#6a4c48','#a07c5c','#d4b484','#fff0cc'],r=.24,e=.6)
