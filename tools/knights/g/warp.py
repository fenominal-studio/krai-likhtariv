import sys;sys.path.insert(0,'/home/claude/dk')
import numpy as np,stick
# швидкість вістря меча за часом — де саме удар
I=stick.K
for c in sys.argv[1].split(','):
    t,P,M=stick.get(c,60);g=P[:,I['HandR']]*.35+P[:,I['F1R']]*.65;th=P[:,I['I1R']]-P[:,I['P1R']];th/=np.linalg.norm(th,axis=1,keepdims=True);hd=P[:,I['F1R']]-P[:,I['HandR']];hd/=np.linalg.norm(hd,axis=1,keepdims=True);d=th*.94+hd*.34;tip=g+d*.95;v=np.linalg.norm(np.gradient(tip,t,axis=0),axis=1)
    print(c);print('  ',' '.join(f'{t[i]:.2f}:{v[i]:.0f}|{tip[i,0]:.1f},{tip[i,1]:.1f},{tip[i,2]:.1f}' for i in range(0,len(t),int(sys.argv[2]) if len(sys.argv)>2 else 3)))
