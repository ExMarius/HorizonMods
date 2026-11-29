#!/usr/bin/env python3
"""Build a static voxel silhouette from the approved 81-display export.

Approximation for distant viewing only. Requires numpy, scipy, Pillow.
Never modifies the detailed export. The proxy is unanimated.
"""
import io,itertools,json,math,zipfile
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial.transform import Rotation
ROOT=Path(__file__).resolve().parent
ASSETS=ROOT/'assets'; BASE=ASSETS/'backup-81'
Y=np.diag([-1.,1.,-1.]);STEP=.42
PALETTE=[(163,29,26),(193,34,30),(112,24,20),(70,16,15),(34,34,34),(61,62,59),(112,112,105),(179,175,158),(211,207,188),(50,63,67),(80,92,94),(126,124,111),(91,54,34),(170,131,67),(215,188,127),(230,224,207)]

def compact(obj):return json.dumps(obj,separators=(',',':')).encode()
def main():
 m=json.loads((BASE/'cl1000-cereale-manifest.json').read_text()); bones={b['name']:b for b in m['bones']}
 with zipfile.ZipFile(BASE/'cl1000-cereale-parts.zip') as z:files={n:z.read(n) for n in z.namelist()}
 imgs=[Image.open(io.BytesIO(files[f'assets/vehicle/textures/item/combina/cereale/t{i}.png'])).convert('RGBA') for i in range(2)]
 voxels={}; objects=[]
 for part in m['parts']:
  bone=part['bone']; model=json.loads(files[f"assets/vehicle/models/item/{part['item_model'].split(':')[1]}.json"])
  pivot=np.array(bones[bone]['origin'],dtype=float)/8
  wheel=bone.startswith('wheel_')
  if wheel:pivot[0]-=np.sign(pivot[0])*(6.01342 if bone in ('wheel_fl','wheel_fr') else 4.29530)/8*(1-.82)
  r=Rotation.from_euler('xyz',part['rotation_degrees_xyz'],degrees=True).as_matrix()
  scale=np.diag([.82 if wheel else 1,1,1])
  for e in model['elements']:
   native=e.get('rotation');n=np.eye(3)
   if native:
    if native['origin']!=[8,8,8] or native.get('rescale',False):raise ValueError('Unsupported native pivot')
    n=Rotation.from_rotvec(np.eye(3)['xyz'.index(native['axis'])]*math.radians(native['angle'])).as_matrix()
   # The Minecraft item renderer itself applies a Y-180 orientation; the
   # rig's right ITEM_YAW cancels it. Both full pieces and the proxy share
   # that cancellation, so bake in authored (pre-world-yaw) coordinates.
   transform=r@scale@n
   offset=pivot
   low=np.array(e['from'])-8;high=np.array(e['to'])-8
   center=(low+high)/2;half=(high-low)/2
   # Preserve thin parts by including at least half a voxel along each axis.
   half=np.maximum(half,STEP*.45)
   corners=np.array([offset+transform@np.array(c) for c in itertools.product(*zip(center-half,center+half))])
   lo=np.floor(corners.min(axis=0)/STEP).astype(int);hi=np.ceil(corners.max(axis=0)/STEP).astype(int)
   face=next(iter(e['faces'].values()));texture=int(face['texture'][2:]);uv=face['uv'];img=imgs[texture]
   x=max(0,min(img.width-1,int((uv[0]+uv[2])/32*img.width)));y=max(0,min(img.height-1,int((uv[1]+uv[3])/32*img.height)));rgb=img.getpixel((x,y))[:3]
   color=min(range(len(PALETTE)),key=lambda i:sum((rgb[j]-PALETTE[i][j])**2 for j in range(3)))
   objects.append((float(np.prod(half)),lo,hi,offset,transform,center,half,color))
 # Small features win over broad overlapping panels; near geometry is untouched.
 for _,lo,hi,offset,transform,center,half,color in sorted(objects,key=lambda x:x[0]):
  inv=np.linalg.inv(transform)
  for x in range(lo[0],hi[0]+1):
   for y in range(lo[1],hi[1]+1):
    for z in range(lo[2],hi[2]+1):
     key=(x,y,z)
     if key in voxels:continue
     v=inv@(np.array(key,dtype=float)*STEP-offset)-center
     if np.all(np.abs(v)<=half+1e-8):voxels[key]=color
 # Merge adjacent voxels into axis-aligned solid boxes of a single palette color.
 boxes=[]
 while voxels:
  x,y,z=min(voxels);color=voxels[(x,y,z)];x2=x
  while voxels.get((x2+1,y,z))==color:x2+=1
  y2=y
  while all(voxels.get((i,y2+1,z))==color for i in range(x,x2+1)):y2+=1
  z2=z
  while all(voxels.get((i,j,z2+1))==color for i in range(x,x2+1) for j in range(y,y2+1)):z2+=1
  for i in range(x,x2+1):
   for j in range(y,y2+1):
    for k in range(z,z2+1):del voxels[(i,j,k)]
  lo=[round(8+(v-.5)*STEP,5) for v in (x,y,z)];hi=[round(8+(v+.5)*STEP,5) for v in (x2,y2,z2)]
  if min(lo)<-16 or max(hi)>32:raise ValueError('Proxy exceeds Minecraft item model bounds')
  # One pixel palette texture, with a constant UV inside each color cell.
  u=(color+.5);face={'texture':'#t2','uv':[u-.25,0.25,u+.25,.75]}
  boxes.append({'from':lo,'to':hi,'faces':{face_name:dict(face) for face_name in ('north','south','east','west','up','down')}})
 atlas=Image.new('RGBA',(16,16),(0,0,0,255))
 for x,color in enumerate(PALETTE):
  for y in range(16):atlas.putpixel((x,y),(*color,255))
 stream=io.BytesIO();atlas.save(stream,format='PNG',optimize=True)
 texture='assets/vehicle/textures/item/combina/cereale/t2.png'; name='combina_cereale_9999'
 model={'textures':{'t2':'vehicle:item/combina/cereale/t2'},'elements':boxes,'display':{'fixed':{'rotation':[0,0,0],'translation':[0,0,0],'scale':[1,1,1]}}}
 files[texture]=stream.getvalue();files[f'assets/vehicle/models/item/{name}.json']=compact(model);files[f'assets/vehicle/items/{name}.json']=compact({'model':{'type':'minecraft:model','model':'vehicle:item/'+name}})
 # Preserve every detailed asset exactly, including previous item IDs.
 with zipfile.ZipFile(ASSETS/'cl1000-cereale-parts.zip','w',zipfile.ZIP_DEFLATED) as z:
  for path,content in sorted(files.items()):
   zi=zipfile.ZipInfo(path,(1980,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;z.writestr(zi,content)
 print('LOD proxy boxes:',len(boxes),'item display: 1; near part files copied unchanged.')
if __name__=='__main__':main()
