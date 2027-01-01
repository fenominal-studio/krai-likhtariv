# легкі меч і щит
import sys;sys.path.insert(0,'/home/claude/dk')
import numpy as np,weap,low,os
sv=np.savez
def sz(p,**k):sv('g/'+os.path.basename(p),**k)
np.savez=sz
for n,k in(('sw',330),('ew',430)):
    weap.CF[n]['n']=k;v,f=weap.sword(n);print(n,'меч, половина',len(f),'трикутників')
q=np.load('ew_shl.npz');V,F,h=q['V'],q['F'],q['hid'];fh=h[F].all(1);v,f=low.simp(V[:np.where(h)[0][0]] if h.any() else V,F[~fh],1500,taubin=0,thr=.2,planar=.0006);u,i=np.unique(F[fh],return_inverse=True);f=np.concatenate([f,i.reshape(-1,3)+len(v)]);hid=np.r_[np.zeros(len(v),bool),np.ones(len(u),bool)];v=np.concatenate([v,V[u]]);sv('g/ew_shl.npz',V=v,F=f,hid=hid,c0=q['c0'],R=q['R']);print('щит',len(f))
