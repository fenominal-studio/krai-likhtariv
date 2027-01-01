import sys,cv2,numpy as np,time,warnings
warnings.filterwarnings('ignore')
sys.path.insert(0,'.');sys.path.insert(0,'/home/claude/post/c22/beasts')
import pymeshlab as ml
import wk,bake,lm
class FS:
    # спрощення з повагою до пласких граней: кришталь і крига лишаються кришталем
    @staticmethod
    def simplify(v,f,r,agg=5):
        n=max(40,int(len(f)*(1-r)));m=ml.MeshSet();m.add_mesh(ml.Mesh(np.asarray(v,float),np.asarray(f,np.int32)));m.meshing_decimation_quadric_edge_collapse(targetfacenum=n,qualitythr=.3,preservenormal=True,planarquadric=True,planarweight=.002,optimalplacement=True);c=m.current_mesh();return c.vertex_matrix().astype(np.float32),c.face_matrix().astype(np.int32)
bake.fast_simplification=FS
def run(jobs,out,W=330,views=((-.45,.75),(2.2,.6)),n=560,tex=320,cols=6):
    R=[]
    for s,pal,tr,rs in jobs:
        S=bake.mesh(s,tr,rs);G=bake.surf(s,S,n);I=bake.finish(bake.paint(G,pal),G['m'],tex);R.append(np.hstack([bake.view(S,I,a,e,W) for a,e in views]))
    while len(R)%(cols//len(views)):R.append(np.zeros_like(R[0]))
    k=cols//len(views);M=np.vstack([np.hstack(R[i:i+k]) for i in range(0,len(R),k)]);M=cv2.cvtColor(M,cv2.COLOR_RGB2BGR);s=min(1,1680/M.shape[1]);cv2.imwrite(out,cv2.resize(M,None,fx=s,fy=s,interpolation=cv2.INTER_AREA),[1,90]);print(M.shape)
if __name__=='__main__':
    J=[]
    for j in sys.argv[2].split(';'):
        a=j.split('=');J.append((eval(a[0],vars(lm)),eval(a[1],vars(lm)),int(a[2]),int(a[3]) if len(a)>3 else 150))
    run(J,sys.argv[1],**(dict(W=300,views=((-.45,.75),)) if len(sys.argv)>3 else {}))
