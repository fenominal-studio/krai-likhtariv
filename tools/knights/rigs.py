# rigs.py — скелети трьох лицарів у координатах вихідної моделі
import numpy as np
v=lambda *a:np.array(a,float)
nz=lambda a:np.asarray(a,float)/np.linalg.norm(a)
def sym(d):
    o=dict(d)
    for k in list(d):
        if k.endswith('R'):o[k[:-1]+'L']=d[k]*[-1,1,1]
    return o
R_={}
R_['sw']=dict(k=.98,y0=-.951,alpha=-3.,J=dict(Hips=v(.2,.075,-.215),Spine=v(.2,.17,-.215),Spine2=v(.2,.27,-.22),Chest=v(.2,.385,-.235),Neck=v(.205,.615,-.25),Head=v(.205,.705,-.235),HeadEnd=v(.205,.94,-.23),
  MantleR=v(.165,.575,-.235),ArmR=v(.028,.565,-.235),ForeR=v(-.105,.31,-.182),HandR=v(-.178,.085,-.085),HandEndR=v(-.185,-.01,-.06),MantleL=v(.245,.575,-.26),ArmL=v(.385,.56,-.297),ForeL=v(.457,.29,-.307),HandL=v(.519,.055,-.228),HandEndL=v(.513,-.045,-.195),
  ThighR=v(.105,.03,-.212),CalfR=v(.006,-.41,-.232),FootR=v(-.072,-.835,-.25),ToeR=v(-.125,-.918,-.105),ToeEndR=v(-.155,-.93,-.04),ThighL=v(.295,.03,-.225),CalfL=v(.377,-.41,-.25),FootL=v(.455,-.835,-.268),ToeL=v(.51,-.918,-.125),ToeEndL=v(.54,-.93,-.05)),
  flexR=38.,flexL=-6.,faceH=0.,chest=-10.4,handR=dict(blade=nz((-.391,-.778,.491)),dors=nz((-.92,.33,-.21)),tilt=34.),handL=dict(dir=nz((-.06,-.94,.33)),dors=v(1,0,.1)),fist=dict(R=1,L=1),grip=v(-.157,.012,-.069))
R_['ew']=dict(k=1.126,y0=-.913,alpha=31.,J=dict(Hips=v(-.145,.07,.005),Spine=v(-.145,.165,.0),Spine2=v(-.142,.27,-.01),Chest=v(-.138,.39,-.03),Neck=v(-.135,.62,-.06),Head=v(-.14,.715,-.035),HeadEnd=v(-.14,.95,.01),
  MantleR=v(-.19,.60,-.09),ArmR=v(-.335,.60,-.17),ForeR=v(-.425,.365,-.19),HandR=v(-.575,.392,.035),HandEndR=v(-.655,.40,.15),MantleL=v(-.075,.60,-.03),ArmL=v(.07,.59,.02),ForeL=v(.15,.34,.055),HandL=v(.165,.115,.155),HandEndL=v(.16,.02,.175),
  ThighR=v(-.245,.02,-.05),CalfR=v(-.275,-.40,-.105),FootR=v(-.30,-.80,-.212),ToeR=v(-.405,-.885,-.135),ToeEndR=v(-.47,-.895,-.075),ThighL=v(-.045,.02,.07),CalfL=v(.033,-.40,.075),FootL=v(.107,-.80,.046),ToeL=v(.118,-.885,.175),ToeEndL=v(.122,-.895,.25)),
  flexR=None,flexL=None,faceH=0.,chest=25.,handR=dict(blade=nz((-.0978,.9947,.0309)),dors=nz((-.83,0,-.55)),tilt=18.),handL=None,fist=dict(R=1,L=1),grip=v(-.6405,.403,.1315))
R_['dk']=dict(k=1.08,y0=-.9515,alpha=0.,J=sym(dict(Hips=v(0,.03,0),Spine=v(0,.125,.01),Spine2=v(0,.225,.012),Chest=v(0,.335,0),Neck=v(0,.555,-.015),Head=v(0,.64,0),HeadEnd=v(0,.855,0),
  MantleR=v(-.04,.535,-.02),ArmR=v(-.172,.495,-.04),ForeR=v(-.28,.255,-.052),HandR=v(-.35,.055,.006),HandEndR=v(-.375,-.015,.03),
  Finger1R=v(-.383,-.015,.03),Finger2R=v(-.386,-.073,.035),Finger3R=v(-.362,-.1,.035),FingerEndR=v(-.33,-.118,.035),Thumb1R=v(-.338,.03,.045),Thumb2R=v(-.312,.006,.062),ThumbEndR=v(-.302,-.05,.07),
  ThighR=v(-.08,-.02,.005),CalfR=v(-.168,-.50,-.008),FootR=v(-.214,-.845,-.045),ToeR=v(-.245,-.925,.065),ToeEndR=v(-.27,-.935,.17))),
  flexR=16.,flexL=-16.,faceH=0.,chest=0.,handR=dict(dir=nz((-.14,-.95,.27)),dors=v(-1,.1,0)),handL=dict(dir=nz((.14,-.95,.27)),dors=v(1,.1,0)),fist=dict(R=0,L=0),grip=v(-.348,-.045,.032))
TREE=[('Root',None),('Hips','Root'),('Spine','Hips'),('Spine2','Spine'),('Chest','Spine2'),('Neck','Chest'),('Head','Neck')]
for s in'RL':TREE+=[('Mantle'+s,'Chest'),('Pad'+s,'Mantle'+s),('Arm'+s,'Mantle'+s),('Elbow'+s,'Arm'+s),('Fore'+s,'Arm'+s),('Twist'+s,'Fore'+s),('Hand'+s,'Fore'+s),('Grip'+s,'Hand'+s)]
for s in'RL':TREE+=[('Thigh'+s,'Hips'),('Knee'+s,'Thigh'+s),('Calf'+s,'Thigh'+s),('Foot'+s,'Calf'+s),('Toe'+s,'Foot'+s)]
def ry(a):c,s=np.cos(a),np.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def toM(n):
    """сире → метри: p' = Q (p - c) k"""
    r=R_[n];J=r['J'];a=np.radians(r['alpha']);Q=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]]);h=(J['ThighR']+J['ThighL'])/2;c=np.array([h[0],r['y0'],h[2]]);return Q,c,r['k']
def conv(n,p):Q,c,k=toM(n);return (np.asarray(p,float)-c)@Q.T*k
def fr(y,z):
    """рамка: Y уздовж y, Z якнайближче до z"""
    y=nz(y);z=np.asarray(z,float);z=nz(z-y*(z@y));return np.stack([np.cross(y,z),y,z],1)
def build(n):
    """→ кістки [ім'я], батьки, позиції (м), рамки прив'язки F (3×3, світові), рамки Т-пози FT"""
    r=R_[n];Q,c,k=toM(n);J={a:conv(n,b) for a,b in r['J'].items()};dr=lambda d:Q@np.asarray(d,float)
    ang=lambda a:np.array([np.sin(np.radians(a)),0,np.cos(np.radians(a))])  # кут від +z до +x у сирих координатах
    B={};T={};P={}
    up=v(0,1,0);zf=v(0,0,1)
    hl=J['ThighL']-J['ThighR'];hl[1]=0;hf=nz(np.cross(hl,up));sl=J['ArmL']-J['ArmR'];sl[1]=0;sf=nz(np.cross(sl,up));mf=nz(hf+sf)
    P.update(Root=v(0,0,0),Hips=J['Hips'],Spine=J['Spine'],Spine2=J['Spine2'],Chest=J['Chest'],Neck=J['Neck'],Head=J['Head'])
    B.update(Root=np.eye(3),Hips=fr(up,hf),Spine=fr(up,nz(hf*.7+sf*.3)),Spine2=fr(up,nz(hf*.35+sf*.65)),Chest=fr(up,sf),Neck=fr(up,nz(sf+dr(ang(r['faceH'])))),Head=fr(up,dr(ang(r['faceH']))))
    for b in('Root','Hips','Spine','Spine2','Chest','Neck','Head'):T[b]=np.eye(3)
    for s,sg in(('R',-1),('L',1)):
        A,E,H=J['Arm'+s],J['Fore'+s],J['Hand'+s];u=nz(E-A);f=nz(H-E);fx=r['flex'+s];fd=(f-u*(f@u)) if fx is None else dr(ang(fx));tx=v(sg,0,0)
        P['Mantle'+s]=J['Mantle'+s];B['Mantle'+s]=fr(up,sf);T['Mantle'+s]=np.eye(3)
        for b in('Arm','Pad'):P[b+s]=A;B[b+s]=fr(u,fd);T[b+s]=fr(tx,zf)
        fd2=fd-f*(fd@f)
        for b in('Fore','Elbow','Twist'):P[b+s]=E if b!='Twist' else E*.45+H*.55;B[b+s]=fr(f,fd2);T[b+s]=fr(tx,zf)
        h=r['hand'+s];P['Hand'+s]=H;P['Grip'+s]=conv(n,r['grip']) if s=='R' else J['HandEndL']
        if h is None:B['Hand'+s]=fr(f,fd2);T['Hand'+s]=None
        elif 'blade' in h:
            b_=dr(h['blade']);t=np.radians(h['tilt']);bt=v(sg*np.sin(t),0,np.cos(t));B['Hand'+s]=fr(b_,dr(h['dors']));T['Hand'+s]=fr(bt,up)
        else:B['Hand'+s]=fr(dr(h['dir']),dr(h['dors']));T['Hand'+s]=fr(tx,up)
        B['Grip'+s]=B['Hand'+s];T['Grip'+s]=T['Hand'+s]
        K,C,O,Z=J['Thigh'+s],J['Calf'+s],J['Foot'+s],J['Toe'+s];hd=J['ToeEnd'+s]-O;hd[1]=0;hd=nz(hd);P.update({'Thigh'+s:K,'Knee'+s:C,'Calf'+s:C,'Foot'+s:O,'Toe'+s:Z})
        kd=nz(hd*.6+hf*.4)
        B['Thigh'+s]=fr(C-K,kd);T['Thigh'+s]=fr(-up,zf);B['Calf'+s]=B['Knee'+s]=fr(O-C,kd);T['Calf'+s]=T['Knee'+s]=fr(-up,zf);B['Foot'+s]=fr(up,hd);T['Foot'+s]=np.eye(3);B['Toe'+s]=fr(up,hd);T['Toe'+s]=np.eye(3)
    tree=list(TREE)
    if 'Finger1R' in J:
        for s,sg in(('R',-1),('L',1)):
            ch=[('Finger1'+s,'Hand'+s,'Finger2'+s),('Finger2'+s,'Finger1'+s,'Finger3'+s),('Finger3'+s,'Finger2'+s,'FingerEnd'+s),('Thumb1'+s,'Hand'+s,'Thumb2'+s),('Thumb2'+s,'Thumb1'+s,'ThumbEnd'+s)]
            for b,p,e in ch:tree.append((b,p));P[b]=J[b];B[b]=fr(J[e]-J[b],dr(r['hand'+s]['dors']) if b[0]=='F' else dr((0,0,1)));T[b]=None
    names=[t[0] for t in tree];par=[-1 if t[1] is None else names.index(t[1]) for t in tree];return names,par,np.array([P[a] for a in names]),{a:B[a] for a in names},{a:T.get(a) for a in names},J
if __name__=='__main__':
    for n in R_:
        N,p,P,B,T,J=build(n);print(n,len(N),{a:P[N.index(a)].round(3).tolist() for a in('Hips','Head','ArmR','ForeR','HandR','ThighL','CalfL','FootL','ToeL')})
