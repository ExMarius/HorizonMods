#!/usr/bin/env python3
"""Original, editable seed drill study. 16 units = 1 block, front = -Z.

This is a Blockbench source, not a resource pack or server-ready implement.
"""
import base64, json, math, struct, uuid, zlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
NAMESPACE=uuid.UUID('6d3b1c4d-bf43-4f6b-bd53-0cdb839db41f')
def uid(name): return str(uuid.uuid5(NAMESPACE,name))
def png(rgb):
 def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',1,1,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(b'\0'+bytes.fromhex(rgb)+b'\xff'))+chunk(b'IEND',b'')
COLORS={'blue':'276aa3','bright':'3d8bc0','darkblue':'17436b','cream':'ded8c6','steel':'abb5b3','black':'252a29','tire':'222421','red':'b23b2a','amber':'e7ad37'}
textures=[]
for i,(name,color) in enumerate(COLORS.items()):
 textures.append({'name':name+'.png','id':str(i),'uuid':uid('tex:'+name),'width':1,'height':1,'uv_width':16,'uv_height':16,'source':'data:image/png;base64,'+base64.b64encode(png(color)).decode(),'saved':False,'internal':True})
colors={name:i for i,name in enumerate(COLORS)}
elements=[]; groups=[]; outliner=[]
def group(name,origin=(0,0,0)):
 id=uid('group:'+name);groups.append({'name':name,'uuid':id,'origin':list(origin),'rotation':[0,0,0],'visibility':True,'export':True});n={'uuid':id,'isOpen':True,'children':[]};outliner.append(n);return n
def cube(g,name,lo,hi,color,rotation=None,origin=None):
 assert all(a<b for a,b in zip(lo,hi)),name
 id=uid('cube:'+name);e={'name':name,'uuid':id,'type':'cube','from':list(lo),'to':list(hi),'origin':list(origin or [(a+b)/2 for a,b in zip(lo,hi)]),'rotation':list(rotation or (0,0,0)),'faces':{f:{'uv':[0,0,16,16],'texture':colors[color]} for f in ('north','south','east','west','up','down')},'visibility':True,'export':True};elements.append(e);g['children'].append(id)
def bar(g,name,a,b,width,color):
 # A beam in the XZ plane with exact endpoints and a central pivot.
 x,y,z=a;xx,yy,zz=b;assert y==yy
 length=math.hypot(xx-x,zz-z);center=((x+xx)/2,y,(z+zz)/2);angle=math.degrees(math.atan2(xx-x,zz-z))
 cube(g,name,(center[0]-width/2,y-width/2,center[2]-length/2),(center[0]+width/2,y+width/2,center[2]+length/2),color,(0,angle,0),center)
body=group('cadru_si_buncar')
# Proportions and open hopper inspired by the existing in-game seeder:
# two low end plates, a long shallow open bin, seven spiked working wheels.
for z in (-6,6): cube(body,f'traversa_{z}',(-17,6,z-1),(17,8,z+1),'darkblue')
for x in (-10,10): cube(body,f'longeron_{x}',(x-1,6,-7),(x+1,8,7),'steel')
for side in (-1,1):
 x=side*16
 cube(body,f'suport_roata_{side}',(x-.7,4,-1),(x+.7,9,1),'steel')
 cube(body,f'aripa_{side}',(x+side*2-2,11,-4.7),(x+side*2+2,11.6,4.7),'darkblue')
# Actual hopper walls with empty visible interior, unlike a solid box.
cube(body,'fund_buncar',(-15,10,-5.2),(15,10.8,5.2),'cream')
for side in (-1,1):
 z=side*5.2
 cube(body,f'perete_lung_{side}',(-15,10,z-.45),(15,16.3,z+.45),'cream')
 cube(body,f'bordura_{side}',(-15.3,16.2,z-.6),(15.3,16.9,z+.6),'darkblue')
 for x in (-12,-6,0,6,12):
  cube(body,f'nit_{side}_{x}',(x-.2,13.5,z+side*.47-.05),(x+.2,13.9,z+side*.47+.05),'steel')
 x=side*15
 cube(body,f'perete_capat_{side}',(x-.45,10,-5.5),(x+.45,16.4,5.5),'cream')
 cube(body,f'bordura_capat_{side}',(x-.55,16.2,-5.6),(x+.55,16.9,5.6),'darkblue')
 cube(body,f'capac_transmisie_{side}',(x+side*.6-.3,8,-2),(x+side*.6+.3,11,2),'darkblue')
# Metering outlets feed seven individual row units. Each remains connected.
cube(body,'ax_dozare',(-15,8.8,1.2),(15,10,2.2),'steel')
cube(body,'ax_spate',(-15,3.7,3.4),(15,4.5,4.2),'steel')
for i in range(7):
 x=(i-3)*4.2
 cube(body,f'dozator_{i}',(x-.55,8,1),(x+.55,10,2.4),'darkblue')
 cube(body,f'tub_{i}',(x-.27,4.2,1.2),(x+.27,8.2,1.8),'black')
 cube(body,f'brat_unitate_{i}',(x-.45,4,1.4),(x+.45,5,4),'steel')
 cube(body,f'butuc_spike_{i}',(x-.65,2.5,2.8),(x+.65,5.7,5),'steel')
 for j in range(8):
  angle=j*45; a=math.radians(angle); y=4.1+1.9*math.cos(a);z=3.9+1.9*math.sin(a)
  cube(body,f'dinte_{i}_{j}',(x-.35,y-.75,z-.32),(x+.35,y+.75,z+.32),'steel',(angle,0,0),(x,y,z))
# Articulated drawbar matches the existing preview pin geometry.
drawbar=group('bara_articulata',(0,6.5,-4))
for side in (-1,1):
 cube(body,f'lagar_{side}',(side*10-.6,6,-4.8),(side*10+.6,7.2,-3.2),'steel')
 bar(drawbar,f'brat_cuplare_{side}',(side*10,6.5,-4),(side*1.1,6.5,-21),1.1,'darkblue')
cube(drawbar,'placa_cuplare',(-1.5,5.8,-22.7),(1.5,7.2,-20.1),'steel')
cube(drawbar,'ochi_cuplare',(-1.1,6,-23.7),(1.1,7,-21.5),'black')
# Two road wheels, rim and compact guards.
for side in (-1,1):
 x=side*18
 wheel=group('roata_stanga' if side<0 else 'roata_dreapta',(x,5,0))
 cube(wheel,f'miez_{side}',(x-1.7,1.5,-3.5),(x+1.7,8.5,3.5),'tire')
 for j in range(16):
  a=j*2*math.pi/16;y=5+4.2*math.cos(a);z=4.2*math.sin(a)
  cube(wheel,f'pneu_{side}_{j}',(x-1.7,y-.7,z-.9),(x+1.7,y+.7,z+.9),'tire',(math.degrees(a),0,0),(x,y,z))
 for face in (-1,1):
  px=x+face*1.72
  cube(wheel,f'janta_{side}_{face}',(px-.09,3,-2),(px+.09,7,2),'cream')
  cube(wheel,f'butuc_{side}_{face}',(px-.18,4.3,-.7),(px+.18,5.7,.7),'steel')
stand=group('picior_sprijin',(9,6,-4));cube(stand,'picior',(8.5,.1,-4.5),(9.5,6,-3.5),'steel');cube(stand,'talpa',(7.5,.1,-5.5),(10.5,.6,-2.5),'black')
model={'meta':{'format_version':'5.0','model_format':'free','box_uv':False},'name':'Studiu semanatoare inspirata de seederul existent','resolution':{'width':16,'height':16},'elements':elements,'groups':groups,'outliner':outliner,'textures':textures}
out=HERE/'semanatoare-horizon.bbmodel';out.write_text(json.dumps(model,ensure_ascii=False,separators=(',',':'))+'\n');print(f'{out}: {len(elements)} cuburi, {len(groups)} grupuri')
