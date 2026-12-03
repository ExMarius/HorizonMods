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
COLORS={'blue':'276aa3','bright':'3d8bc0','darkblue':'17436b','cream':'e4d8b4','steel':'abb5b3','black':'252a29','tire':'222421','red':'b23b2a','amber':'e7ad37'}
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
# Chassis with drawbar reaching forward toward the tractor.
for z in (-7,6):cube(body,f'traversa_{z}',(-29,8,z-1),(29,10,z+1),'darkblue')
for x in (-15,15):cube(body,f'longeron_{x}',(x-1,8,-8),(x+1,10,8),'blue')
# Drawbar hinges at a fixed transverse pin on the frame; only the drawbar
# pitches. Its eye and entire triangle belong to this separate assembly.
drawbar=group('bara_articulata',(0,6.5,-4))
for side in (-1,1):
 cube(body,f'lagar_bara_{side}',(side*12-.7,6,-7),(side*12+.7,9,-3),'darkblue')
 cube(body,f'bolt_bara_{side}',(side*12-.9,5.8,-4.6),(side*12+.9,7.2,-3.4),'steel')
 bar(drawbar,f'brat_cuplare_{side}',(side*12,6.5,-4),(side*1.1,6.5,-21),1.25,'blue')
cube(drawbar,'placa_cuplare',(-1.5,5.7,-22.7),(1.5,7.3,-20.1),'darkblue')
cube(drawbar,'ochi_cuplare',(-1.2,6.0,-23.7),(1.2,7.0,-21.5),'steel')
# Front triangular three-point style brace, tied directly to the chassis.
def beam_xy(name,x1,y1,x2,y2,z,width,color):
 dx=x2-x1;dy=y2-y1;cx=(x1+x2)/2;cy=(y1+y2)/2
 angle=math.degrees(math.atan2(-dx,dy));length=math.hypot(dx,dy)
 cube(body,name,(cx-width/2,cy-length/2,z-width/2),(cx+width/2,cy+length/2,z+width/2),color,(0,0,angle),(cx,cy,z))
for side in (-1,1):
 beam_xy(f'ranforsare_fata_{side}',side*18,9,side*1.2,17,-7,1.0,'bright')
 cube(body,f'suport_tirant_{side}',(side*2-.5,9,-8),(side*2+.5,17,-6),'darkblue')
 cube(body,f'bolt_tirant_{side}',(side*2-.7,15,-8.4),(side*2+.7,16.4,-7.8),'steel')
cube(body,'traversa_superioara_cuplare',(-2.7,16,-8),(2.7,17,-6),'blue')
cube(body,'articulatie_centrala',(-.6,16.5,-8.5),(.6,18,-7.3),'steel')
# Profil inspired by Romanian SUP series, not a scale replica: one long
# hopper with inclined lower walls, separate lids and a visible seeding bank.
cube(body,'fund_buncar',(-27,12,-3.1),(27,12.6,3.1),'darkblue')
for side in (-1,1):
 # Lower wall connects (y=12,z=3) with (y=19,z=6).
 a=side*math.degrees(math.atan2(3,7));length=math.hypot(7,3);z=side*4.5
 cube(body,f'perete_inclinat_{side}',(-27,15.5-length/2,z-.28),(27,15.5+length/2,z+.28),'blue',(a,0,0),(0,15.5,z))
 cube(body,f'perete_superior_{side}',(-27,18.95,side*6-.28),(27,24,side*6+.28),'blue')
 cube(body,f'profil_superior_{side}',(-27.3,23.2,side*6-.36),(27.3,24,side*6+.36),'bright')
 cube(body,f'linie_buncar_{side}',(-26.7,20.2,side*6-.37),(26.7,20.6,side*6+.37),'bright')
 for x in (-24,-18,-12,-6,0,6,12,18,24):
  cube(body,f'nit_panou_{side}_{x}',(x-.23,21.35,side*6-.48),(x+.23,21.8,side*6+.48),'steel')
for side in (-1,1):
 x=side*27
 cube(body,f'cap_inferior_{side}',(x-.5,12,-3),(x+.5,15,3),'darkblue')
 cube(body,f'cap_intermediar_{side}',(x-.5,15,-4.4),(x+.5,19,4.4),'blue')
 cube(body,f'cap_superior_{side}',(x-.5,19,-6),(x+.5,24,6),'blue')
 cube(body,f'margine_capat_{side}',(x-.65,18.8,-6.2),(x+.65,24.3,6.2),'darkblue')
 # Outer side label and working light, anchored to the side plate.
 cube(body,f'placuta_{side}',(x+side*.7-.08,20,-2),(x+side*.7+.08,22,2),'cream')
for side in (-1,1):
 x=side*13.5
 cube(body,f'capac_{side}',(x-13.5,24,-6.5),(x+13.5,24.75,6.5),'cream')
 cube(body,f'balama_{side}',(x-1,24.5,-6.8),(x+1,25.15,-6),'steel')
 cube(body,f'maner_{side}',(x-1.2,24.75,2),(x+1.2,25.2,2.6),'darkblue')
# Metering shaft and axle span the actual frame.
cube(body,'conducta_distributie',(-27,10.6,-2),(27,12,2),'black')
# Drive-side casing, axle bearing and calibrated adjustment lever.
for side in (-1,1):
 x=side*27.8
 cube(body,f'carcasa_transmisie_{side}',(x-.6,10,-3),(x+.6,15,1),'darkblue')
 cube(body,f'capac_transmisie_{side}',(x+side*.65-.12,10.5,-2.5),(x+side*.65+.12,14.5,.5),'bright')
 for yy in (11.1,13.9):cube(body,f'surub_transmisie_{side}_{yy}',(x+side*.8-.12,yy-.22,-1.2),(x+side*.8+.12,yy+.22,-.75),'steel')
 cube(body,f'placa_reflectorizanta_{side}',(side*28-.7,13,5.95),(side*28+.7,15,6.2),'amber')

cube(body,'ax_transversal',(-30,5.5,-.5),(30,6.5,.5),'steel')
# Rear tine guard and mounting brackets.
cube(body,'bara_spate',(-27,8.5,8),(27,9.5,9),'blue')
for x in (-24,0,24):
 cube(body,f'suport_bara_spate_{x}',(x-.45,8.5,5),(x+.45,9.5,8.8),'darkblue')
# Longitudinal seed pipes have staggered tines, similar in character to a
# Romanian universal grain drill. These are visual units, not Minecraft lanes.
def beam_yz(name,x,y1,z1,y2,z2,width,color):
 dy=y2-y1;dz=z2-z1;cy=(y1+y2)/2;cz=(z1+z2)/2
 angle=math.degrees(math.atan2(-dz,dy));length=math.hypot(dy,dz)
 cube(body,name,(x-width/2,cy-length/2,cz-width/2),(x+width/2,cy+length/2,cz+width/2),color,(angle,0,0),(x,cy,cz))
for i in range(21):
 x=(i-10)*2.5;z=7.0 if i%2==0 else 9.0
 cube(body,f'dozator_{i}',(x-.65,10.6,1),(x+.65,12.3,3),'steel')
 beam_yz(f'tub_{i}',x,11,2.6,3.3,z,.48,'black')
 beam_yz(f'brat_brazdar_{i}',x,8.8,6.3,2,z,.5,'darkblue')
 cube(body,f'brazdar_{i}',(x-.32,.35,z-.75),(x+.32,3.0,z+.75),'steel')
 cube(body,f'suport_dozator_{i}',(x-.5,10,1.2),(x+.5,11,2.4),'blue')
 cube(body,f'arc_{i}',(x-.42,6.6,6.0),(x+.42,8.2,6.8),'steel')
for s in (-1,1):
 cube(body,f'aripa_roata_{s}',(s*30-3,12,-4),(s*30+3,12.7,4),'blue')
 cube(body,f'suport_aripa_{s}',(s*28-.4,9,-3),(s*28+.4,12.7,-2),'darkblue')
 cube(body,f'picior_far_{s}',(s*28-.35,9,5.0),(s*28+.35,13.2,5.7),'darkblue')
 cube(body,f'far_{s}',(s*28-.7,12.5,5),(s*28+.7,13.5,5.9),'red')
 cube(body,f'suport_roata_{s}',(s*29-.8,6,-1),(s*29+.8,10,1),'darkblue')
 wheel=group('roata_stanga' if s<0 else 'roata_dreapta',(s*30,6,0))
 # The tyre is a filled center plus separate tangent segments with the
 # same wheel pivot. Every segment's center follows a true circular path.
 cube(wheel,f'miez_anvelopa_{s}',(s*30-2.25,2.25,-3.75),(s*30+2.25,9.75,3.75),'tire')
 for j in range(16):
  a=j*2*math.pi/16; y=6+5.1*math.cos(a); z=5.1*math.sin(a)
  cube(wheel,f'anvelopa_{s}_{j}',(s*30-2.25,y-.9,z-1.02),(s*30+2.25,y+.9,z+1.02),'tire',(math.degrees(a),0,0),(s*30,y,z))
 for side in (-1,1):
  x=s*30+side*2.26
  cube(wheel,f'janta_{s}_{side}',(x-.08,3,-3),(x+.08,9,3),'cream')
  cube(wheel,f'butuc_{s}_{side}',(x-.18,5,-1),(x+.18,7,1),'steel')
  for j in range(8):
   angle=2*math.pi*j/8; y=6+1.85*math.cos(angle); z=1.85*math.sin(angle)
   cube(wheel,f'prezon_{s}_{side}_{j}',(x+side*.1-.08,y-.23,z-.23),(x+side*.1+.08,y+.23,z+.23),'darkblue')
# Fold-down stand is separately grouped for later animation.
stand=group('picior_sprijin', (12,8,-5));cube(stand,'picior',(11.4,0,-5.6),(12.6,8,-4.4),'steel');cube(stand,'talpa',(10,0,-7),(14,.7,-3),'black')
model={'meta':{'format_version':'5.0','model_format':'free','box_uv':False},'name':'Semanatoare Horizon inspirata SUP','resolution':{'width':16,'height':16},'elements':elements,'groups':groups,'outliner':outliner,'textures':textures}
out=HERE/'semanatoare-horizon.bbmodel';out.write_text(json.dumps(model,ensure_ascii=False,separators=(',',':'))+'\n');print(f'{out}: {len(elements)} cuburi, {len(groups)} grupuri')
