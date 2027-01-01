"""Build Krai W4 source models from the approved orthographic boards; not a billboard:
each anatomical part is a curved, closed, multi-view volume, then skinned and atlas projected."""
from pathlib import Path
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.spatial.transform import Rotation as Rot
import numpy as np, vtk, gzip, json, struct, sys
from vtk.util.numpy_support import numpy_to_vtk,vtk_to_numpy
repo=Path(__file__).resolve().parents[2]; ref=Path(sys.argv[1]); qa=Path(sys.argv[2]);qa.mkdir(exist_ok=True)
def views(tag):
 h=tag=='harpy'; img=Image.open(ref/('05_harpy.png' if h else '06_port_worker.png')).convert('RGB')
 # Normalize all four views to the front sheet's measured anatomical scale; side2 faces right for harpy, left for NPC.
 scale=(800 if h else 540)/img.width; centers=[117,298,505,706] if h else [89,210,344,470]; top=0 if h else 0
 if h: y0,y1=10,248
 else: y0,y1=12,253
 S=(y1-y0)/240
 out=[];masks=[]
 for i,x in enumerate(centers):
  xlo=x-128*S; ylo=y0-8*S; a=np.array(img.transform((512,512),Image.Transform.AFFINE,(S/scale/2,0,xlo/scale,0,S/scale/2,ylo/scale),Image.Resampling.BICUBIC)).astype(float)
  # Mask neighboring bodies and shadows by connected component, isolate original art; bleed colors outside alpha for mipmaps.
  M=(np.max(a,2)-np.min(a,2)>10)|(np.mean(a,2)<171); lbl,n=nd.label(nd.binary_closing(M,iterations=2)); ids,count=np.unique(lbl[15:490,250:262],return_counts=True);ids=ids[ids!=0];j=max(ids,key=lambda x:(lbl==x).sum())
  M=nd.binary_fill_holes(lbl==j);rgb=np.uint8(a); _,ix=nd.distance_transform_edt(~M,return_indices=True);rgb=rgb[tuple(ix)];out.append(rgb);masks.append(M[::2,::2])
 atlas=Image.new('RGB',(1024,1024))
 for i,a in enumerate(out):atlas.paste(Image.fromarray(a),(i%2*512,i//2*512))
 atlas.save(repo/(tag+'-isle.webp'),quality=84,method=6);
 sheet=Image.new('RGB',(1024,256))
 for i,a in enumerate(out):sheet.paste(Image.fromarray(np.where(masks[i][:,:,None],a[::2,::2],180).astype('uint8')),(i*256,0))
 sheet.save(qa/(tag+'-views.png'));return masks
def polygon(pts):
 im=Image.new('L',(256,256));ImageDraw.Draw(im).polygon(pts,fill=1);return np.array(im)>0
def body_for(tag):
 h=tag=='harpy';masks=views(tag);fm,sm,bm,rm=masks
 # Facet/projection engine: sculpt separate elliptical lobes per visible anatomical interval.
 # Profile coordinates use front pixels and signed depth pixels (+ toward viewer).
 pieces=[];bones=[];parents=[];pivots=[]
 def bone(name,parent,orig):
  bones.append(name);parents.append(bones.index(parent) if parent else -1);pivots.append(orig);return name
 def link(s,p,x,y,z):return bone(s,p,(x,y,z))
 link('Root',None,128,248,0); link('Hips','Root',128,152 if h else 131,0);link('Chest','Hips',128,108 if h else 88,0);link('Head','Chest',128,70 if h else 44,0)
 def make(label,poly,profile,wfn,S=False,limit=1200,sideU=False,mirror=False):
  # profile (image y, depth center, depth radius), blending with the front contours:
  cut=fm&polygon(poly);prof=np.asarray(profile); Y,X=np.mgrid[:256,:256]
  if label.startswith('Wing'):
   # Inner edge follows the actual split between long flight feathers and the thigh plumage.
   # In the spread-wing sheet these touch; taking the whole silhouette makes a stray orange hip strip hang from each wing.
   edge=np.interp(Y,[129,134,139,144,149,154,164,175,188],[144,151,154,160,166,175,185,193,205])-128
   cut&=(Y<129)|(abs(X-128)>=edge)
  lo=prof[:,0][0];hi=prof[:,0][-1];cut[:int(lo)]=False;cut[int(hi)+1:]=False
  if not cut.any():return
  zs=np.arange(-112,85,2,dtype=float); field=np.full((256,256,len(zs)),-4,dtype='f')
  # Rounded cross-sections instead of cuboid silhouette extrusion. Split distinct feather/foot tips.
  for y in np.where(cut.any(axis=1))[0]:
   ix=np.where(cut[y])[0];groups=np.split(ix,np.where(np.diff(ix)>1)[0]+1)
   zc=np.interp(y,prof[:,0],prof[:,1]);zr=np.interp(y,prof[:,0],prof[:,2])
   for xs in groups:
    xc=(xs[-1]+xs[0])/2;rx=(xs[-1]-xs[0]+1)/2
    if S:
     side=np.where(sm[y])[0]
     # The lateral sheet contains wing shoulders at the base of the crest.
     # Do not accidentally extrude them into the head/neck.
     if h and label=='Crest and head' and y>=71:
      side=side[(side>=99)&(side<=137)]
     if side.size:
      zlo,zhi=(128-side[-1],128-side[0]) if h else (side[0]-128,side[-1]-128)
      zc=(zlo+zhi)/2;zr=(zhi-zlo+1)/2
    xa=np.arange(max(0,int(xs[0])-2),min(256,int(xs[-1])+3))
    rad=min(zr,max(1.7,rx*1.7)) if not S else zr
    # Folded outer flight feathers point backward; offset individually rather than lining up in 1 flat plane.
    center=zc+(-abs(xc-128)*.16 if label.startswith('Wing') else 0)
    V=1-((xa-xc)/(rx+.15))[:,None]**2-((zs-center)/(rad+.45))[None,:]**2
    field[y,xa]=np.maximum(field[y,xa],V)
  # Soften stair-stepping on projected outlines; preserve beak/spines, separated fingers and talons.
  field=nd.gaussian_filter(np.maximum(field,-1.2),(.7,.68,.52))
  img=vtk.vtkImageData();img.SetDimensions(field.shape[2],256,256);img.SetSpacing(2,1,1)
  img.GetPointData().SetScalars(numpy_to_vtk(field.ravel(),deep=True))
  mc=vtk.vtkFlyingEdges3D();mc.SetInputData(img);mc.SetValue(0,0);mc.Update()
  smoo=vtk.vtkWindowedSincPolyDataFilter();smoo.SetInputConnection(mc.GetOutputPort());smoo.SetNumberOfIterations(12);smoo.SetPassBand(.14);smoo.NonManifoldSmoothingOff();smoo.Update()
  cc=vtk.vtkPolyDataConnectivityFilter();cc.SetInputData(smoo.GetOutput());cc.SetExtractionModeToLargestRegion();cc.Update()
  clean=vtk.vtkCleanPolyData();clean.SetInputConnection(cc.GetOutputPort());clean.Update()
  dec=vtk.vtkQuadricDecimation();dec.SetInputData(clean.GetOutput());dec.SetTargetReduction(max(0,1-limit/max(1,clean.GetOutput().GetNumberOfCells())));dec.Update();pd=dec.GetOutput()
  v=vtk_to_numpy(pd.GetPoints().GetData());i=vtk_to_numpy(pd.GetPolys().GetConnectivityArray()).reshape(-1,3)
  # vtk x,y,z -> signed depth, front x, image-down. Match native Y-up +Z-forward; determinant negative.
  v=np.column_stack([v[:,1],v[:,2],v[:,0]+zs[0]]); wp=np.c_[(v[:,0]-128),248-v[:,1],v[:,2]]
  n=np.cross(wp[i[:,1]]-wp[i[:,0]],wp[i[:,2]]-wp[i[:,0]])
  if ((n*(wp[i].mean(1)-wp.mean(0))).sum(1)).mean()<0:i=i[:,::-1].copy();n=-n
  n/=np.maximum(.001,np.linalg.norm(n,axis=1)[:,None])
  # Choose projection charts per triangle. Face projects from FRONT only on facial plane;
  # sides of head/rear have their own art; no doubled faces. Wings sampled front/rear only.
  panel=np.where(n[:,2]>=0,0,2); side=(np.abs(n[:,0])>np.abs(n[:,2])*1.02)&(np.abs(n[:,0])>.31)
  if h and label=='Crest and head':side=side&(np.abs(n[:,0])>np.abs(n[:,2])*1.40)
  if sideU:panel[side]=np.where(n[side,0]>(0 if h else 0),1 if h else 3,3 if h else 1)
  # orient surfaces consistently with source turntable. Back view left/right mirrored in camera.
  keys=np.unique(np.stack([np.repeat(panel,3),i.reshape(-1)],1),axis=0)
  pits=keys[:,0];vtx=v[keys[:,1]];wpos=wp[keys[:,1]]
  d={(int(a),int(b)):j for j,(a,b) in enumerate(keys)};ix=np.array([[d[int(p),int(k)] for k in ids]for p,ids in zip(panel,i)],dtype=np.uint16)
  u=np.where(pits==0,vtx[:,0],np.where(pits==2,256-vtx[:,0],np.where(pits==1,128+(-1 if h else 1)*vtx[:,2],128+(1 if h else -1)*vtx[:,2])))
  if label=='Breast':u=128+(u-128)*.62
  uv=np.c_[((pits%2)*256+np.clip(u,1,255))/512,((pits//2)*256+np.clip(vtx[:,1],1,255))/512]
  weights=np.zeros((len(vtx),len(bones)),dtype='f')
  for j,(x,y,z) in enumerate(vtx):
   for b,w in wfn(x,y,z).items():weights[j,bones.index(b)]=w
  pieces.append([label,wpos,ix,uv,weights])
 def blend(a,b,frac):
  f=float(np.clip(frac,0,1));return {a:1-f,b:f}
 def bodyweight(x,y,z):
  if h and y<87:return blend('Head','Chest',(y-67)/20)
  return blend('Chest','Hips',(y-(98 if h else 75))/(50 if h else 49))
 if h:
  for s in [-1,1]:
   t='L' if s>0 else 'R'; link('Wing'+t,'Chest',128+s*17,87,0);link('Quills'+t,'Wing'+t,128+s*54,109,-9);link('Leg'+t,'Hips',128+s*20,157,1);link('Ankle'+t,'Leg'+t,128+s*24,204,-1)
  link('Fan','Hips',128,145,-10)
  make('Breast',[(86,84),(107,78),(115,73),(119,64),(136,64),(141,77),(154,78),(169,82),(168,98),(156,107),(143,131),(149,153),(147,166),(134,180),(124,173),(109,181),(104,162),(109,142),(112,128),(99,104)],[(63,4,10),(78,6,17),(99,9,19),(121,7,18),(143,1,19),(165,0,13),(181,-4,4)],bodyweight,limit=1150)
  make('Crest and head',[(91,2),(166,2),(165,62),(148,72),(138,76),(139,83),(122,87),(115,80),(116,71),(106,67)],[(3,0,10),(76,2,13),(85,4,10)],lambda x,y,z:blend('Head','Chest',(y-67)/20),True,1900,True)
  for s in [-1,1]:
   t='L' if s>0 else 'R'
   sidepoly=lambda pts:[(128+s*(x-128),y) for x,y in pts]
   make('Wing'+t,sidepoly([(138,83),(155,83),(163,60),(239,62),(249,125),(248,213),(196,219),(159,151),(145,138),(142,106)]),[(61,-3,2),(75,2,9),(88,2,16),(108,-8,14),(134,-14,11),(165,-24,9),(199,-36,5),(219,-40,2)],lambda x,y,z,t=t:blend('Chest','Wing'+t,(abs(x-128)-12)/17) if abs(x-128)<29 else blend('Wing'+t,'Quills'+t,(abs(x-128)-37)/35),limit=1850)
   make('Feathered leg '+t,sidepoly([(128,143),(139,130),(150,137),(175,155),(176,200),(190,250),(133,251),(131,208),(136,195),(131,169)]),[(130,2,10),(154,4,14),(175,4,13),(193,1,6),(212,-1,5),(226,1,5),(237,3,11),(246,7,13),(251,8,5)],lambda x,y,z,t=t:blend('Leg'+t,'Ankle'+t,(y-194)/20),limit=980)
  make('Tail fan',[(113,131),(144,131),(145,170),(133,215),(121,215),(114,179)],[(131,-12,5),(150,-19,8),(169,-26,9),(188,-36,7),(211,-48,3)],lambda *v:{'Fan':1},limit=500)
 else:
  for s in [-1,1]:
   t='L' if s>0 else 'R';link('Arm'+t,'Chest',128+s*24,53,0);link('Fore'+t,'Arm'+t,128+s*49,91,1);link('Hand'+t,'Fore'+t,128+s*63,118,2);link('Thigh'+t,'Hips',128+s*13,132,0);link('Calf'+t,'Thigh'+t,128+s*22,186,1);link('Foot'+t,'Calf'+t,128+s*27,228,0)
  make('Head',[(105,5),(151,5),(150,37),(138,43),(139,48),(119,48),(119,43),(106,37)],[(3,0,8),(49,0,10)],lambda *v:{'Head':1},True,1450,True)
  make('Vest and body',[(118,40),(137,40),(155,49),(156,59),(150,82),(146,90),(148,102),(153,123),(154,132),(147,138),(115,141),(100,127),(105,103),(106,92),(105,81),(99,63),(100,51)],[(39,0,7),(48,0,13),(60,1,16),(77,2,15),(92,0,14),(106,1,15),(126,0,19),(141,0,11)],bodyweight,limit=1500)
  for s in [-1,1]:
   t='L' if s>0 else 'R';sp=lambda pts:[(128+s*(x-128),y) for x,y in pts]
   def armwt(x,y,z,t=t):return blend('Chest','Arm'+t,(abs(x-128)-17)/14) if y<59 else blend('Arm'+t,'Fore'+t,(y-81)/18) if y<105 else blend('Fore'+t,'Hand'+t,(y-109)/15)
   def legwt(x,y,z,t=t):return blend('Thigh'+t,'Calf'+t,(y-173)/23) if y<207 else blend('Calf'+t,'Foot'+t,(y-219)/16)
   make('Arm '+t,sp([(147,47),(174,50),(210,121),(209,151),(179,151),(179,121),(168,109),(150,87),(148,73),(145,63)]),[(46,-1,5),(57,0,10),(75,0,8),(92,0,7),(111,3,6),(123,4,5),(145,5,3)],armwt,limit=770)
   make('Leg '+t,sp([(128,119),(151,116),(165,141),(173,200),(182,251),(129,251),(130,200),(124,147)]),[(116,-1,14),(133,-2,17),(158,-1,15),(181,-3,11),(198,-1,9),(216,2,6),(229,3,6),(238,8,12),(248,8,14),(252,8,10)],legwt,limit=1020,sideU=True)
 scale=(2.10 if h else 1.95)/240
 return pieces,bones,parents,(np.array(pivots)-[128,248,0])*[scale,-scale,scale],scale
def motions(tag,bones,origin):
 h=tag=='harpy'; specs={'Idle':2.4,'Fly':.85,'Attack':.82,'Hit':.34,'Death':1.10} if h else {'Idle':2.8,'Work':3.4,'Sit':2.2,'Greet':1.75}
 res={}
 for name,dur in specs.items():
  times=np.linspace(0,dur,19); tracks={}; pos={}
  for ti,t in enumerate(times):
   f=t/dur; ang=f*2*np.pi; ss=lambda x: min(1,max(0,x))**2*(3-2*min(1,max(0,x)))
   B={b:np.array([0.,0.,0.]) for b in bones};O={};B['Head'][0]=-2*np.cos(ang); B['Chest'][0]=2*np.sin(ang)
   if h:
    if name in ['Idle','Fly']:
     a=(5+3*np.sin(ang)) if name=='Idle' else (48+39*np.sin(ang));tip=(2+3*np.sin(ang-.6)) if name=='Idle' else 14+22*np.sin(ang-.7)
     flex=8 if name=='Idle' else 29+7*np.cos(ang);bob=(.012 if name=='Idle' else .075)*np.sin(ang-.6); B['Fan'][0]=3+7*np.sin(ang-.8)
    if name=='Attack':
     a=np.interp(f,[0,.38,.53,.6,.78,1],[16,80,100,21,5,16]);tip=np.interp(f,[0,.4,.57,.72,1],[4,24,55,-32,4]);flex=15+24*np.sin(f*np.pi);bob=.12*np.sin(f*np.pi);B['Chest'][0]=np.interp(f,[0,.4,.57,.72,1],[0,-16,-24,28,0]);B['Head'][0]=B['Chest'][0]*.6
    if name=='Hit':
     k=np.sin(f*np.pi);a=24+15*k;tip=7-13*k;flex=10+26*k;bob=.025*k;B['Chest'][0]=-25*k; B['Chest'][2]=10*k
    if name=='Death':
     k=ss((f-.12)/.65);a=18+45*np.sin(np.pi*f)-9*k;tip=-28*k;flex=20+52*k;bob=-.44*k;B['Hips'][0]=58*k;B['Hips'][2]=-28*k;B['Head'][0]=33*k;B['Fan'][0]=-32*k
    O['Root']=[0,bob,0]
    for s,tok in [(1,'L'),(-1,'R')]:
     B['Wing'+tok]=np.array([5*np.sin(ang),s*(-5 if name=='Idle' else -12),s*a]);B['Quills'+tok]=np.array([8*np.cos(ang-.8),s*-8,s*tip]);B['Leg'+tok][0]=flex;B['Ankle'+tok][0]=-flex*.7
   else:
    # Arms of the A-pose drop at rest; wrist/forearm accents keep the silhouette distinct.
    for s,tok in [(1,'L'),(-1,'R')]:
     B['Arm'+tok]=np.array([-2.,0.,-s*18]);B['Fore'+tok]=np.array([-7.,0.,-s*2]);B['Thigh'+tok][2]=s*.6*np.sin(ang)
    if name=='Greet':
     k=ss(f/.19)*(1-ss((f-.8)/.20));B['ArmR']+=np.array([-33*k,-12*k,-72*k]);B['ForeR']+=np.array([-42*k,6*k,-42*k]);B['HandR'][1]=(14+18*np.sin(ang*2))*k;B['Head'][2]=6*k
    if name=='Work':
     k=ss(f/.34)*(1-ss((f-.7)/.3));reach=ss(f/.26)*(1-ss((f-.81)/.19));B['Hips'][0]=10*k;B['Chest'][0]=15*k;B['Head'][0]=9*k;O['Root']=[0,-.085*k,0]
     for s,tok in [(1,'L'),(-1,'R')]:
      asym=1 if s==1 else .9;B['Arm'+tok]+=np.array([-55*reach*asym,s*9*reach,-s*8*reach]);B['Fore'+tok][0]-=(28-16*np.sin(ang+.4*s))*reach
    if name=='Sit':
     B['Hips'][0]=-5;B['Chest'][0]=8
     for s,tok in [(1,'L'),(-1,'R')]:B['Thigh'+tok][0]=-73;B['Calf'+tok][0]=76;B['Arm'+tok][0]=-24;B['Fore'+tok][0]=-37
     # Settle pelvis over the actual stool behind the standing position.
     O['Root']=[0,-.32,-.24]
   for n,d in B.items():tracks.setdefault(n,[]).append(Rot.from_euler('xyz',d,degrees=True).as_quat())
   for n in bones:pos.setdefault(n,[]).append(O.get(n,[0,0,0]))
  res[name]=(dur,times,[(b,1,np.asarray(q)) for b,q in tracks.items() if np.abs(np.asarray(q)[:,:3]).max()>.0001]+[(b,0,np.asarray(q)+origin[bones.index(b)]) for b,q in pos.items() if np.abs(q).max()>.0001])
 return res
def build(tag):
 pieces,bones,part,org,scale=body_for(tag);h=tag=='harpy';path=repo/(tag+'-isle.fit.gz')
 V=[];I=[];UV=[];J=[];W=[];vo=0;parts=[]
 for label,v,ii,uv,wt in pieces:
  parts.append([label,int(ii.size//3)]);ii=ii.astype('i');I.append(ii+vo);vo+=len(v);V.append(v*scale);UV.append(uv);order=np.argsort(-wt,axis=1)[:,:4];ww=np.take_along_axis(wt,order,axis=1);ww=np.rint(ww*255).astype(int);ww[:,0]+=255-ww.sum(1);W.append(ww);J.append(order)
 V=np.vstack(V);I=np.vstack(I);UV=np.vstack(UV);J=np.vstack(J);W=np.vstack(W);pose=org.copy()
 for j,p in enumerate(part):
  if p>=0: pose[j]-=org[p]
 anim=motions(tag,bones,pose);blob=bytearray(); enc={'f4':'<f4','u1':'u1','u2':'<u2','i2':'<i2'}
 def arr(a,dt,delta=False):
  a=np.asarray(a).astype(enc[dt])
  if delta:a[1:]=a[1:]-a[:-1]
  a=a.ravel();r=[len(blob),len(a),dt,74 if h else 75];blob.extend(a.tobytes());return r
 head=dict(n=bones,b=part,t=pose.tolist(),s=1/8000,p=arr(np.rint(V*8000),'i2',True),i=arr(I,'u2'),c=arr(np.ones(V.shape)*255,'u1',True),u=arr(np.rint(UV*65535),'u2',True),j=arr(J,'u1'),w=arr(W,'u1'),a={},parts=parts)
 for name,(duration,ts,tracks) in anim.items():
  ti=arr(ts,'f4');tr=[]
  for nm,ro,val in tracks:tr.append([bones.index(nm),ro,ti,arr(np.rint(val*(32000 if ro else 8000)),'i2',True)])
  head['a'][name]=[duration,tr]
 meta=json.dumps({tag+'Isle':head},separators=(',',':')).encode()
 path.write_bytes(gzip.compress(struct.pack('<I',len(meta))+meta+blob,mtime=0))
 print(tag,parts,'total tris',len(I),'total verts',len(V),'bones',len(bones),'Kbytes',path.stat().st_size/1024,flush=True)
 # Portable .glb contains the same geometry, UVs and bones/animation timing as the game asset.
 b2=bytearray();g={'asset':{'version':'2.0','generator':'Krai W4 art build'},'scene':0,'scenes':[{'nodes':[0,1]}],'nodes':[{'name':tag,'mesh':0,'skin':0}],'skins':[],'meshes':[{'primitives':[]}],'materials':[{'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':.95}}],'images':[],'textures':[{'source':0}],'animations':[],'bufferViews':[],'accessors':[]}
 def block2(data):
  while len(b2)%4:b2.append(0)
  bi=len(g['bufferViews']);g['bufferViews'].append({'buffer':0,'byteOffset':len(b2),'byteLength':len(data)});b2.extend(data);return bi
 def ac(a,ty,dt='f4',bounds=False):
  a=np.asarray(a).astype(enc[dt]);bid=block2(a.tobytes());x={'bufferView':bid,'componentType':{'f4':5126,'u2':5123,'u1':5121}[dt],'count':len(a),'type':ty}
  if bounds:x.update(min=np.atleast_1d(a.min(0)).tolist(),max=np.atleast_1d(a.max(0)).tolist())
  g['accessors'].append(x);return len(g['accessors'])-1
 for j,n in enumerate(bones):
  ds=[i+1 for i,p in enumerate(part) if p==j];g['nodes'].append({'name':n,'translation':pose[j].tolist(),**({'children':ds} if ds else {})})
 inv=[np.eye(4) for _ in bones]
 for im,o in zip(inv,org):im[3,:3]=-o
 g['skins']=[{'joints':list(range(1,len(bones)+1)),'inverseBindMatrices':ac(inv,'MAT4')}]
 normals=np.zeros(V.shape);cross=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]])
 for j in range(3):np.add.at(normals,I[:,j],cross)
 normals/=np.maximum(1e-7,np.linalg.norm(normals,axis=1)[:,None]);atts={'POSITION':ac(V,'VEC3',bounds=True),'NORMAL':ac(normals,'VEC3'),'TEXCOORD_0':ac(UV,'VEC2'),'JOINTS_0':ac(J,'VEC4','u2'),'WEIGHTS_0':ac(W/255,'VEC4')}
 off=0
 for label,ntri in parts:g['meshes'][0]['primitives'].append({'attributes':atts,'indices':ac(I[off:off+ntri].ravel(),'SCALAR','u2'),'material':0,'extras':{'anatomy':label}});off+=ntri
 for name,(duration,ts,tracks) in anim.items():
  ts=ac(ts,'SCALAR',bounds=True);sam=[];ch=[]
  for b,r,vals in tracks:sam.append({'input':ts,'output':ac(vals,'VEC4' if r else 'VEC3'),'interpolation':'LINEAR'});ch.append({'sampler':len(sam)-1,'target':{'node':1+bones.index(b),'path':'rotation' if r else 'translation'}})
  g['animations'].append({'name':name,'samplers':sam,'channels':ch})
 from io import BytesIO
 im=BytesIO();Image.open(repo/(tag+'-isle.webp')).save(im,'JPEG',quality=89);g['images']=[{'bufferView':block2(im.getvalue()),'mimeType':'image/jpeg'}]
 while len(b2)%4:b2.append(0)
 g['buffers']=[{'byteLength':len(b2)}];js=json.dumps(g,separators=(',',':')).encode();js+=b' '*((-len(js))%4)
 out=struct.pack('<4sII',b'glTF',2,28+len(js)+len(b2))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(b2),b'BIN\0')+b2
 (qa/(tag+'-isle.glb')).write_bytes(out)
if __name__=='__main__':
 for t in ['harpy','dockhand']:build(t)
