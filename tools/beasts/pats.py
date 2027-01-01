# pats.py – візерунки фарби
import numpy as np
from bake import SS,hx,mix,voro,vnoise
def crack(f=3.2,w=.045,col=None,amt=.8,glow=0,thr=-.2,seed=4):
    def q(c):
        a,b,h=voro(c['P']+.05*np.stack([c['no'],c['b1']*.5,-c['no']],1),f/c['sz']*2.2,seed);m=(1-SS(w*.35,w,b))*(h>thr)
        if col is None:c['t']-=m*.34*amt;return None
        return dict(c=[(hx(col),m*amt)],g=m*glow)
    return q
def spots(f=3,col='#ffffff',lo=.18,hi=.26,amt=.85,thr=-.1,seed=8,glow=0,top=None,rim=None):
    def q(c):
        a,b,h=voro(c['P'],f/c['sz']*2.2,seed);r=1-(h*.5+.5)*.45;m=(1-SS(lo*r,hi*r,a))*(h>thr)
        if top is not None:m*=SS(top,top+.15,c['y'])
        L=[]
        if rim:L.append((hx(rim),(1-SS(hi*r,hi*r*1.45,a))*(h>thr)*.5*(1 if top is None else SS(top,top+.15,c['y']))))
        L.append((hx(col),m*amt));return dict(c=L,g=m*glow)
    return q
def fade(col,a=0,b=.5,amt=.8,ax='y',n=.10):
    # друга фарба знизу догори (або навпаки), межа рвана
    def q(c):
        v=c['y'] if ax=='y' else (c['N'][:,1]*.5+.5) if ax=='n' else c['P'][:,2]
        m=1-SS(a,b,v+n*c['b1']+n*.6*c['no']);return dict(c=[(hx(col)*(.72+.56*np.clip(c['t'],0,1))[:,None],m*amt)])
    return q
def stripes(col,f=9,w=.35,amt=.7,ax=1,wob=.25,lo=-9,hi=9):
    def q(c):
        v=c['P'][:,ax]*f+wob*c['no']*3;m=SS(1-w*2,1-w,np.sin(v)*.5+.5+.10*c['b2'])*(c['y']>lo)*(c['y']<hi);return dict(c=[(hx(col)*(.72+.56*np.clip(c['t'],0,1))[:,None],m*amt)])
    return q
def weave(amt=.10,f=60):
    def q(c):c['t']+=amt*np.sin(c['P'][:,1]*f+4*c['no'])*np.sin((c['P'][:,0]+c['P'][:,2])*f)
    return q
def many(*F):
    def q(c):
        o={'c':[],'g':np.zeros(len(c['P']))}
        for f in F:
            r=f(c)
            if r:o['c']+=r.get('c',[]);o['g']=np.maximum(o['g'],r.get('g',0))
        return o
    return q
