# один атлас на тіло, меч і щит: фарба, рельєф, метал, затінення
import sys;sys.path.insert(0,'/home/claude/dk')
import numpy as np,cv2,bake as K,bakeall as B,split as S,rigs,xatlas,time,ray,weap
n=sys.argv[1];RES=int(sys.argv[2]) if len(sys.argv)>2 else 2048;t0=time.time()
SC={'sw':[((.2,.79,-.19),.125,1.9),((-.178,.0,-.05),.07,1.2),((.513,-.02,-.2),.07,1.2)],'ew':[((-.14,.80,-.01),.15,1.5)]}[n]
lab=np.load(n+'_lab.npy').astype(int);q=np.load(f'g/{n}_low.npz');P=[dict(k='body',V=q['V'].astype('f4'),F=q['F'],sc=1.)];qs=np.load(f'g/{n}_swl.npz');P.append(dict(k='sword',V=qs['V'],F=qs['F'],sc=.85 if n=='ew' else 1.))
if n=='ew':qh=np.load('g/ew_shl.npz');P.append(dict(k='shield',V=qh['V'].astype('f4'),F=qh['F'],sc=1.))
a=xatlas.Atlas()
for p in P:
    V=p['V'].astype(float)*p['sc'];V0=V.copy()
    if p['k']=='body':
        for c,r,k in SC:c=np.array(c);d=np.linalg.norm(V0-c,axis=1);f=1+(k-1)*np.clip((r*1.25-d)/(r*.25),0,1);V=np.where((d<r*1.25)[:,None],c+(V0-c)*f[:,None],V)
    a.add_mesh(V.astype('f4'),p['F'].astype('u4'))
c=xatlas.ChartOptions();c.max_iterations=2;c.max_cost=3.;c.normal_deviation_weight=1.6;c.roundness_weight=.02;c.straightness_weight=4.;po=xatlas.PackOptions();po.resolution=RES;po.padding=4 if RES>1500 else 2;po.bilinear=True;po.blockAlign=False;po.create_image=False;a.generate(c,po);print('латок',a.chart_count,'сторінок',a.atlas_count,a.width,a.height,'заповнення',a.utilization,round(time.time()-t0),'с',flush=True)
for p,x in zip(P,[a[i] for i in range(len(P))]):p['m'],p['f'],p['u']=np.asarray(x[0]),np.asarray(x[1]).astype('i4'),np.asarray(x[2]).astype('f4')
I={k:np.zeros((RES,RES,c),'f4') for k,c in(('col',3),('nor',3),('rou',1),('met',1),('ao',1),('on',3),('pos',3),('part',1))};MK=np.zeros((RES,RES),bool)
if n=='ew':
    J=rigs.R_['ew']['J'];Q,c_,k_=rigs.toM('ew');N_,par,P_,Bf,T_,Jm=rigs.build('ew');fL,fR=Q.T@Bf['ForeL'],Q.T@Bf['ForeR'];eL,eR=J['ForeL'],J['ForeR'];lL,lR=np.linalg.norm(J['HandL']-eL),np.linalg.norm(J['HandR']-eR);MM=np.array([-1,1,1.])
def hand(p,nw,C,ns,r,me,src):
    L=(p-eL)@fL;t=L[:,1]/lL;rad=np.hypot(L[:,0],L[:,2]);m=(t>.10)&(t<1.75)&(rad<.115)&(p[:,0]>.05)&(nw[:,0]>-9);X=L[m]*MM;X[:,1]*=lR/lL;nn=(nw[m]@fL)*MM;TT,U,D=src.find((eR+X@fR.T).astype('f4'),(nn@fR.T).astype('f4'),.035);c1,n1,r1,m1=src.sample(TT,U);w=np.clip((t[m]-.10)/.10,0,1)[:,None];C[m]=C[m]*(1-w)+c1/255.*w;nl=((n1@fR)*MM)@fL.T;q=ns[m]*(1-w)+nl*w;q/=np.linalg.norm(q,axis=1,keepdims=True);bad=(q*nw[m]).sum(1)<.3;q[bad]=nw[m][bad];ns[m]=q;r[m]=r[m]*(1-w[:,0])+r1*w[:,0];me[m]=me[m]*(1-w[:,0])+m1*w[:,0]
for p in P:
    V,F,m,f,u=p['V'],p['F'],p['m'],p['f'],p['u'];v=V[m];Ng=S.vnorm(V,F);w2=lambda x:x;ren=lambda x,d:x;aoV=(V,F)
    if p['k']=='sword':
        src=K.Src(n,lab==1);cA,A=qs['c'],qs['A'];gs,gw,gt=qs['gs'],qs['gw'],qs['gt'];rep=weap.CF[n].get('rep');real=weap.CF[n].get('real');e=abs(V[:,2])<1e-5;Ng[e,2]*=0;Ng/=np.linalg.norm(Ng,axis=1,keepdims=True)+1e-9
        def w2(x):
            s=x[:,0].copy()
            if real is not None:h=(s>real[0])&(s<real[1]);s[h]=rep(s[h])
            return cA+np.stack([s,x[:,1]+np.interp(s,gs,gw),x[:,2]+np.interp(s,gs,gt)],1)@A
        ren=lambda x,d:x@A if d>0 else x@A.T;aoV=(np.concatenate([V,V*[1,1,-1]]),np.concatenate([F,F[:,::-1]+len(V)]))
    elif p['k']=='shield':
        src=K.Src(n,lab==2);R,c0=qh['R'],qh['c0'];w2=lambda x:c0+x@R;ren=lambda x,d:x@R if d>0 else x@R.T
    else:src=K.Src(n,lab==0)
    N=Ng[m];Tg=K.tangents(v,N,np.c_[u[:,0],1-u[:,1]],f);M,t,w,pp,nn=K.texels(v,N,u,f,RES);PW=w2(pp);Nw=ren(nn,1);TT,U,D=src.find(PW.astype('f4'),Nw.astype('f4'));C,ns,r,me=src.sample(TT,U);C=C/255.
    if p['k']=='body' and n=='ew':hand(PW,Nw,C,ns,r,me,src)
    if p['k']=='shield':
        kk=np.load('sh.npz')['k'];uu,vv=pp[:,0],pp[:,1];rr=pp[:,2]-np.stack([np.ones_like(uu),uu,vv,uu*uu,uu*vv,vv*vv],-1)@kk;z=(rr<-.024)&(abs(uu+.005)<.092)&(vv>-.05)&(vv<.285)&(nn[:,2]<-.3)&((D>.0035)|(abs(uu+.01)<.072));q_=pp[z].copy();q_[:,0]=-.128+q_[:,0]*.22;q_[:,1]=.165+np.mod(q_[:,1],.10);T1,U1,D1=src.find((c0+q_@R).astype('f4'),(nn[z]@R).astype('f4'),.03);c1,n1,r1,m1=src.sample(T1,U1);C[z]=c1/255.;ns[z]=Nw[z];r[z]=r1;me[z]=m1
    nl=ren(ns,-1);ts=K.tsn(nl,N,Tg,t,w,f);RR=ray.Ray(aoV[0].astype('f4'),aoV[1]);idx=np.arange(0,len(pp));ao=ray.ao(RR,pp.astype('f4'),nn.astype('f4'),40,far=.35,eps=.003)
    for k,x in(('col',C),('nor',ts),('rou',r),('met',me),('ao',ao),('on',nl),('pos',pp),('part',np.full(len(pp),{'body':0,'sword':1,'shield':2}[p['k']],'f4'))):I[k][M]=x.reshape(len(pp),-1)
    MK|=M;np.savez(f'g/{n}_{p["k"]}_a.npz',V=v.astype('f4'),N=N.astype('f4'),T=Tg,UV=u,F=f,vmap=m);print(p['k'],len(pp),'текселів',len(f),'трикутників; вершин',len(v),'далеких',round(float((D>.006).mean()),4),round(time.time()-t0),'с',flush=True)
from scipy import ndimage as nd
ix=nd.distance_transform_edt(~MK,return_indices=True,return_distances=False);np.savez(f'g/{n}_maps.npz',mask=MK,**{k:v[ix[0],ix[1]].astype('f2') for k,v in I.items()});print('готово',round(time.time()-t0),'с')
