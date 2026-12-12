#!/usr/bin/env python3
"""BMW E90-inspired original model study; no glass in the apertures, no server export."""
import base64, json, math, struct, uuid, zlib
from pathlib import Path
P=Path(__file__).resolve().parent
N=uuid.UUID('cf030403-c55e-4c98-99e0-512b7e3818ee')
def uid(s):return str(uuid.uuid5(N,s))
def png(rgb):
 def chunk(t,b):return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b)&0xffffffff)
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',1,1,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(b'\0'+bytes.fromhex(rgb)+b'\xff'))+chunk(b'IEND',b'')
colors={'red':'c42430','red_dark':'8f1822','rubber':'161b20','trim':'273039','seat':'9c8e7a','seat_light':'b2a48f','silver':'abb5ba','badge_blue':'638aa5','rim':'858f98','lamp':'d9e7e5','lamp_cover':'a8b9bb','headlens':'56636b','tail':'b62532','tail_glow':'e8483f','tail_dark':'39161c','amber':'eea64b','dash':'1b2229'}
textures=[];ids={}
for name,color in colors.items():
 i=len(textures);ids[name]=i;textures.append({'name':name+'.png','id':str(i),'uuid':uid('tex:'+name),'width':16,'height':16,'uv_width':16,'uv_height':16,'source':'data:image/png;base64,'+base64.b64encode(png(color)).decode(),'saved':False,'internal':True})
# Use the same Romanian plate texture as the user's police Logan.
plate_file=P.parents[2]/'exports/dacia-logan-editor/assets/daciapolice/textures/item/logan_plate.png'
ids['plate_ro']=len(textures)
# The editable model already embeds the user's plate; allow rebuilding from a
# clean checkout even if the optional original export is not present locally.
if plate_file.is_file():
 plate_source='data:image/png;base64,'+base64.b64encode(plate_file.read_bytes()).decode()
else:
 current=json.loads((P/'horizon_bmw_e90_studiu.bbmodel').read_text())
 plate_source=next(t['source'] for t in current['textures'] if t['name']=='plate_ro.png')
textures.append({'name':'plate_ro.png','id':str(len(textures)),'uuid':uid('tex:plate_ro'),'width':16,'height':16,'uv_width':16,'uv_height':16,'source':plate_source,'saved':False,'internal':True})
E=[];G=[];O=[]
def group(name,origin=(0,0,0)):
 k=uid('group:'+name);G.append({'name':name,'uuid':k,'origin':list(origin),'rotation':[0,0,0],'visibility':True});n={'uuid':k,'children':[]};O.append(n);return n
def cube(g,name,a,b,mat):
 assert all(a[i]<b[i] for i in range(3)),name
 k=uid(name);E.append({'name':name,'uuid':k,'type':'cube','from':list(a),'to':list(b),'origin':[(a[i]+b[i])/2 for i in range(3)],'rotation':[0,0,0],'faces':{n:{'texture':ids[mat],'uv':[0,0,16,16]} for n in ('north','south','east','west','up','down')},'visibility':True});g['children'].append(k)
def mesh(g,name,verts,faces,mat):
 k=uid(name);v={str(i):list(p) for i,p in enumerate(verts)};fs={}
 for i,face in enumerate(faces):
  vs=[str(j) for j in face];fs[str(i)]={'vertices':vs,'uv':{a:[0,0] for a in vs},'texture':ids[mat]}
 E.append({'name':name,'uuid':k,'type':'mesh','origin':[0,0,0],'rotation':[0,0,0],'vertices':v,'faces':fs,'visibility':True});g['children'].append(k)
def beam(g,name,x0,x1,y0,z0,y1,z1,width,mat):
 # A straight rectangular pillar with ends exactly at the roof and sill.
 dy,dz=y1-y0,z1-z0; length=math.hypot(dy,dz);ny,nz=-dz/length*width/2,dy/length*width/2
 vertices=[(x,y+sy*ny,z+sy*nz) for x in (x0,x1) for y,z in ((y0,z0),(y1,z1)) for sy in (-1,1)]
 mesh(g,name,vertices,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],mat)
def cylinder(g,name,cx,cy,cz,half,r,mat,n=16):
 verts=[]
 for x in (cx-half,cx+half):
  for i in range(n):
   a=2*math.pi*i/n;verts.append((x,cy+r*math.cos(a),cz+r*math.sin(a)))
 faces=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]
 faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 mesh(g,name,verts,faces,mat)
def wedge(g,name,x0,x1,z0,z1,ybase,yback,yfront,material):
 verts=[(x0,ybase,z0),(x1,ybase,z0),(x1,ybase,z1),(x0,ybase,z1),(x0,yback,z0),(x1,yback,z0),(x1,yfront,z1),(x0,yfront,z1)]
 mesh(g,name,verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],material)
def tapered_nose(g,name,side):
 # Extruded tapered corner: the panel joins the side at z=23.5 and
 # narrows towards the bumper. Both the lower and upper edge are shared.
 outer0,inner0=side*14,side*12.8
 outer1,inner1=side*12.9,side*11.7
 vertices=[(outer0,4,23.5),(inner0,4,23.5),(inner1,4,26),(outer1,4,26),
           (outer0,12.806,23.5),(inner0,12.806,23.5),(inner1,12.0,26),(outer1,12.0,26)]
 mesh(g,name,vertices,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'red')
def hood(g):
 # Three cross-sections keep the profiled bonnet joined to the untouched wing
 # at z=9 and z=23.5, and the separately shaped nose at z=26.
 vertices=[(-14,11.85,9),(14,11.85,9),(-14,11.85,23.5),(14,11.85,23.5),(-12.9,11.25,26),(12.9,11.25,26),
           (-14,14.05,9),(-6.2,14.28,9),(6.2,14.28,9),(14,14.05,9),
           (-14,12.806,23.5),(-6,13.036,23.5),(6,13.036,23.5),(14,12.806,23.5),
           (-12.9,12.0,26),(-5.8,12.18,26),(5.8,12.18,26),(12.9,12.0,26)]
 faces=[(0,2,3,1),(2,4,5,3),(0,1,9,8,7,6),(4,14,15,16,17,5),
        (0,6,10,2),(2,10,14,4),(1,3,13,9),(3,5,17,13),
        (6,7,11,10),(7,8,12,11),(8,9,13,12),
        (10,11,15,14),(11,12,16,15),(12,13,17,16)]
 mesh(g,'Capotă sculptată',vertices,faces,'red')
body=group('Caroserie');cabin=group('Cabină și geamuri');interior=group('Interior')
# Two independently inset axles, measured from the same chassis dimensions.
W=14;AXLES=(-17,17);R=5.0; CY=5.15
cube(body,'Podea șasiu',(-9.65,3.4,-25),(9.65,5,25),'trim')
# Continuations of the existing centre floor, at precisely the same
# height and thickness. Split them at the wheel openings; the original
# centre floor and all existing wheelhouse/arch pieces remain untouched.
for side in (-1,1):
 xa,xb=(-12.85,-9.64) if side<0 else (9.64,12.85)
 for label,z0,z1 in (('centru',-10.95,10.95),('față',23.05,25),('spate',-25,-23.05)):
  cube(body,f'Umplere podea nouă {side} {label}',(xa,3.4,z0),(xb,5,z1),'trim')
# The rear tires occupy x=10.15..13.75 and extend to z=-12.
# Keep a continuous central floor, adding wide floor wings only after the
# wheelhouse ends; leave a small clearance rather than crossing the tire.
cube(body,'Podea habitaclu',(-10.05,5,-13.5),(10.05,6.0,9),'dash')
for side in (-1,1):
 xa,xb=(-12.7,-10.05) if side<0 else (10.05,12.7)
 cube(body,'Podea laterală '+str(side),(xa,5,-11.35),(xb,6.0,9),'dash')
# Seal the solid area between the rear seat backs, floor and trunk deck.
# Window openings above the beltline deliberately remain empty.
cube(body,'Podea sub banchetă',(-10.05,5,-15.3),(10.05,6,-13.4),'dash')
cube(body,'Perete spate habitaclu',(-10.0,7.25,-12.38),(10.0,13.6,-12.18),'seat')
cube(body,'Perete spate jos',(-10.05,5.9,-12.38),(10.05,7.3,-12.18),'seat')
cube(body,'Poliță spate',(-12.85,13.4,-15.32),(12.85,13.7,-12.19),'trim')
# Black rear parcel shelf and backing bridge the space behind the bench.
# The lower portion stays between the wheelhouses; the upper ledge is
# safely above the wheel arches and extends to the cabin's side trim.
cube(interior,'Închidere neagră banchetă',(-10,6,-12.2),(10,13.42,-11.5),'trim')
cube(interior,'Poliță neagră banchetă',(-12.4,13.39,-12.2),(12.4,13.72,-11.5),'trim')
# Continuous upper door panels and precision stepped wheel arches.
for side in (-1,1):
 x0,x1=(-14,-12.8) if side<0 else (12.8,14)
 label='stânga' if side<0 else 'dreapta'
 # Preserve the red exterior, but use the same upholstery on the
 # inward-facing rear portion as the finished police Logan.
 cube(body,'Centură spate '+label,(x0,10.8,-15.2),(x1,14.0,-11.25),'red')
 E[-1]['faces']['east' if side<0 else 'west']['texture']=ids['seat']
 cube(body,'Centură '+label,(x0,10.8,-11.25),(x1,14.0,9),'red')
 wedge(body,'Aripă superioară față '+label,x0,x1,9,23.5,10.8,14,12.806,'red')
 tapered_nose(body,'Colț față '+label,side)
 wedge(body,'Aripă superioară spate '+label,x0,x1,-26,-15.2,10.8,12.7,14,'red')
 runs=[]
 for i in range(104):
  z0=-26+i*.5;z1=z0+.5
  if z0>=23.5:continue
  bottom=4.0
  for zc in AXLES:
   near=0 if z0<=zc<=z1 else min(abs(z0-zc),abs(z1-zc))
   if near<R+.55:bottom=max(bottom,CY+math.sqrt(max(0,(R+.55)**2-near**2)))
  if bottom>=10.81:continue
  if runs and z0 not in (-23,-22.5,-11.5,-11,11,11.5,22.5,23) and abs(runs[-1][2]-bottom)<1e-8 and abs(runs[-1][1]-z0)<1e-8:runs[-1][1]=z1
  else:runs.append([z0,z1,bottom])
 # Extend the original red arch blocks inward; their lower edge already
 # follows the wheel envelope with 0.55 clearance. No separate liner mesh.
 for i,(z0,z1,bottom) in enumerate(runs):
  near_arch=any(abs((z0+z1)/2-zc)<=6.0 for zc in AXLES)
  fender0,fender1=((-14,-10.0) if side<0 else (10.0,14)) if near_arch else (x0,x1)
  cube(body,f'Aripă {label} {i}',(fender0,bottom,z0),(fender1,10.82,z1),'red')
  # As on the police Logan, mask the cabin-facing rear wheelhouse
  # surfaces with upholstery; the outside stays body-coloured.
  if z0 < -11.5 and z1 > -15.35:
   E[-1]['faces']['east' if side<0 else 'west']['texture']=ids['seat']
 # The last, lowest arch steps have space behind them below their
 # curved edge. Fill only their inner depth, leaving the exterior contour
 # untouched and staying beyond each tire's longitudinal extent.
 for zc in AXLES:
  for end,(z0,z1) in enumerate(((zc-6,zc-5.5),(zc+5.5,zc+6))):
   xa,xb=(-12.8,-10.0) if side<0 else (10.0,12.8)
   cube(body,f'Prelungire treaptă jos {label} {zc} {end}',(xa,4.0,z0),(xb,5.90,z1),'red')
 # Extend the red wheelhouse inward from the arch to the chassis.
 # The flat inner panel is at x=10.00..10.08: the seats end at x=10,
 # the tire starts at x=10.15, and the center floor reaches x=10.05.
 for zc in AXLES:
  wall0,wall1=(-10.08,-10.0) if side<0 else (10.0,10.08)
  foot0,foot1=(-10.08,-9.64) if side<0 else (9.64,10.08)
  # overlap the adjacent floor by .1 on the cabin side, closing the
  # small slit at the end of the wheel opening.
  z0,z1=zc-6.0,zc+6.0
  cube(body,f'Prelungire roșie pasaj {label} {zc}',(wall0,3.4,z0),(wall1,10.82,z1),'rubber')
  # The wheel-facing surface is black; only the cabin-facing surface
  # is upholstered at the rear, like the police car interior.
  E[-1]['faces']['east' if side<0 else 'west']['texture']=ids['seat' if zc<0 else 'trim']
  E[-1]['faces']['down']['texture']=ids['trim']
  cube(body,f'Legătură podea pasaj {label} {zc}',(foot0,3.4,z0),(foot1,6.0,z1),'trim')
 # Upholstery sits only on the cabin side of the rear arch, like the
 # police Logan's wheelhouse armrests. It must not reach the outside skin.
 xa,xb=(-12.78,-10.0) if side<0 else (10.0,12.78)
 cube(interior,'Finisaj pasaj spate sus '+label,(xa,10.83,-15.2),(xb,10.94,-11.5),'seat')
 cube(interior,'Garnitură spate banchetă '+label,(xa,10.95,-15.2),(xb,13.35,-11.5),'trim')
 cube(body,'Prag '+label,((x0),3.5,-10.0),(x1,4.2,10.0),'red_dark')
 # doors have seams and flush handles
 for k,z in enumerate((-7.0,4.0)):
  ox0,ox1=(-14.15,-13.99) if side<0 else (13.99,14.15)
  cube(body,f'Mâner {label} {k}',(ox0,12.6,z-1.2),(ox1,12.82,z+1.2),'silver')
 for z in (-10.5,-1.35,10.0):
  ox0,ox1=(-14.06,-13.99) if side<0 else (13.99,14.06)
  cube(body,f'Contur ușă {label} {z}',(ox0,5.4,z-.06),(ox1,10.8,z+.06),'red_dark')
# nose, rear and stepped hood, all tied to side panels
hood(body)
# Front face leans back gently toward the hood, rather than a vertical slab.
mesh(body,'Față', [(-12.9,5,25.3),(12.9,5,25.3),(12.9,5,26.14),(-12.9,5,26.14),
                  (-12.9,12.0,25.3),(12.9,12.0,25.3),(12.9,12.0,26.0),(-12.9,12.0,26.0)],
     [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'red')
# Front bumper remains untouched. Rear body is rebuilt separately below.
cube(body,'Bară față',(-12.95,3.8,25.77),(12.95,5.3,26.53),'red')
# The BMW-inspired face uses four round headlamps and twin vertical kidneys.
def lamp_disc(g,name,x,y,z,r,depth,material):
 n=16;vertices=[]
 for zz in (z,z+depth):
  for i in range(n):
   angle=2*math.pi*i/n;vertices.append((x+r*math.cos(angle),y+r*math.sin(angle),zz))
 faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
 faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 mesh(g,name,vertices,faces,material)
# Extruded planar panel: tapered BMW lamps and bumper inserts.
def face_panel(g,name,points,z0,z1,mat):
 count=len(points)
 verts=[(x,y,z) for z in (z0,z1) for x,y in points]
 faces=[tuple(range(count-1,-1,-1)),tuple(range(count,2*count))]
 faces += [(i,(i+1)%count,(i+1)%count+count,i+count) for i in range(count)]
 mesh(g,name,verts,faces,mat)
for side in (-1,1):
 # Restore the darker headlight housing and bright twin lights the user
 # preferred, shaped into the front rather than a light-grey mask.
 pts=[(side*x,y) for x,y in ((4.60,10.05),(5.15,11.50),(11.4,11.85),(12.80,11.22),(12.55,10.18),(11.10,9.75),(5.85,9.62))]
 face_panel(body,'Carcasă far '+str(side),pts,26.12,26.30,'trim')
 pts=[(side*x,y) for x,y in ((4.88,10.15),(5.38,11.32),(11.30,11.64),(12.51,11.10),(12.28,10.30),(11.04,9.93),(5.98,9.82))]
 face_panel(body,'Lentilă far E90 '+str(side),pts,26.31,26.38,'dash')
 for k,xv in enumerate((7.0,9.85)):
  x=side*xv
  lamp_disc(body,f'Far inel {side} {k}',x,10.65,26.39,.70,.05,'rim')
  lamp_disc(body,f'Far lentilă {side} {k}',x,10.65,26.45,.51,.05,'lamp')
 cube(body,'Bandă LED far '+str(side),(min(side*5.5,side*11.35),11.32,26.39),(max(side*5.5,side*11.35),11.42,26.45),'lamp')
 cube(body,'Semnal față '+str(side),(min(side*11.55,side*12.18),10.42,26.39),(max(side*11.55,side*12.18),11.18,26.46),'silver')
# Paired kidney surrounds with softened corners instead of square grilles.
def kidney(name,side,x_inner,x_outer,y0,y1,corner,z0,z1,mat):
 lo,hi=sorted((side*x_inner,side*x_outer))
 pts=[(lo+corner,y0),(hi-corner,y0),(hi,y0+corner),(hi,y1-corner),
      (hi-corner,y1),(lo+corner,y1),(lo,y1-corner),(lo,y0+corner)]
 vertices=[(x,y,z) for z in (z0,z1) for x,y in pts]
 faces=[tuple(range(7,-1,-1)),tuple(range(8,16))]+[(i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8)]
 mesh(body,name,vertices,faces,mat)
for side in (-1,1):
 kidney('Rinichi ramă '+str(side),side,.25,4.10,9.62,11.73,.45,26.13,26.34,'silver')
 kidney('Rinichi interior '+str(side),side,.53,3.82,9.84,11.50,.31,26.35,26.45,'dash')
 for i in range(5):
  xx=side*(.85+i*.56)
  cube(body,f'Lamă grilă {side} {i}',(xx-.07,10.00,26.46),(xx+.07,11.31,26.54),'silver')
cube(body,'Admisie inferioară',(-7.5,5.35,26.17),(7.5,8.25,26.34),'dash')
for y in (5.9,6.8,7.7):cube(body,'Admisie lamelă '+str(y),(-6.7,y,26.35),(6.7,y+.10,26.43),'trim')
cube(body,'Margine bară față',(-12.0,5.0,26.43),(12.0,5.12,26.53),'red_dark')
# Layered fascia, a restrained central badge and bumper inserts. Details sit
# in front of the base panels rather than sharing their depth plane.
for side in (-1,1):
 # Two low ridges break up the broad hood, joined to its surface.
 xx=side*6.5
 beam(body,'Muchie capotă '+str(side),xx-.10,xx+.10,14.14,11.4,12.66,24.8,.09,'red_dark')
# Pair of side intakes in the body-colored lower bumper.
for side in (-1,1):
 x=side*9.5
 cube(body,'Admisie laterală '+str(side),(x-2.1,5.5,26.17),(x+2.1,6.85,26.35),'dash')
 cube(body,'Proiector E90 '+str(side),(x-.55,5.85,26.36),(x+.55,6.55,26.44),'lamp')
# Entirely rebuilt rear, separate from the cabin and the wheel arches.
# Large solid panels meet with overlapping joins; there are no stacked
# decoration layers from the discarded rear design.
rear=group('Spate BMW nou')
# Lower bumper and upper body are shaped independently to avoid a flat box.
face_panel(rear,'Spate sculptat',[(-13.5,5.0),(13.5,5.0),(13.8,6.1),(13.7,11.4),(12.9,12.8),(-12.9,12.8),(-13.7,11.4),(-13.8,6.1)],-26.10,-25.2,'red')
for side in (-1,1):
 xa,xb=(-14,-13.6) if side<0 else (13.6,14)
 cube(rear,'Colț spate '+str(side),(xa,5.0,-25.3),(xb,12.6,-24.7),'red')
wedge(rear,'Capac portbagaj',-14,14,-26,-15.2,11.8,12.8,13.95,'red')
# Integrated, low body-colour trailing lip: not a large separate spoiler.
# It overlaps the boot surface while keeping the original silhouette.
wedge(rear,'Muchie sport portbagaj',-10.8,10.8,-26.0,-25.2,12.79,13.03,12.90,'red')
# Fine symmetrical lid shut lines follow the actual sloping boot surface.
# The lines stop inside the outer shoulders rather than crossing the lights.
for side in (-1,1):
 x=side*10.9
 beam(rear,'Contur capac spate '+str(side),x-.045,x+.045,12.96,-24.95,13.85,-16.60,.06,'red_dark')
# Narrow seam at the front of the lid near the rear window base.
cube(rear,'Linie față capac portbagaj',(-10.9,13.84,-16.68),(10.9,13.90,-16.60),'red_dark')

face_panel(rear,'Bară spate',[(-13.1,3.8),(13.1,3.8),(14,4.25),(14,5.3),(13.2,5.65),(-13.2,5.65),(-14,5.3),(-14,4.25)],-26.52,-25.7,'red')
cube(rear,'Bandă inferioară spate',(-8.7,4.05,-26.61),(8.7,4.38,-26.53),'trim')
# Distinct but understated tail lamps: the outside segment flows around
# the corner, the inner segment continues toward the boot lid.
for side in (-1,1):
 outer=[(side*x,y) for x,y in ((7.4,9.05),(12.4,9.05),(13.05,9.45),(12.95,11.25),(12.15,11.72),(7.4,11.45))]
 inner=[(side*x,y) for x,y in ((4.8,9.4),(7.45,9.05),(7.45,11.7),(4.95,11.4))]
 face_panel(rear,'Stop exterior '+str(side),outer,-26.24,-26.11,'tail')
 face_panel(rear,'Stop portbagaj '+str(side),inner,-26.25,-26.11,'tail')
 # Keep the rear lamp on the rear panel rather than sticking a separate
 # side block beyond the fender's x=±14 exterior.
 for y in (9.5,10.0):
  cube(rear,'Bandă stop '+str(side)+' '+str(y),(min(side*8.05,side*12.55),y,-26.32),(max(side*8.05,side*12.55),y+.16,-26.25),'tail_glow')
 cube(rear,'Marșarier '+str(side),(min(side*5.15,side*7.15),10.72,-26.33),(max(side*5.15,side*7.15),11.08,-26.26),'lamp')
 cube(rear,'Reflector spate '+str(side),(min(side*10,side*11.45),4.7,-26.58),(max(side*10,side*11.45),5.0,-26.53),'tail')
# Simple boot edge and handle, deliberately no logo.
cube(rear,'Mâner portbagaj',(-1.1,9.05,-26.25),(1.1,9.22,-26.11),'trim')
cube(rear,'Linie capac portbagaj',(-4.2,12.3,-26.18),(4.2,12.36,-26.10),'red_dark')
for x in (7.0,8.5):
 cube(rear,'Evacuare '+str(x),(x-.42,3.5,-26.77),(x+.42,4.15,-26.52),'silver')
# Romanian plates use the identical texture to the police Logan; keep
# their rear and front faces clearly in front of their dark backing.
def plate(g,name,y0,y1,z0,z1,front):
 cube(g,'Ramă număr '+name,(-3.3,y0-.1,z0),(3.3,y1+.1,z1),'trim')
 za,zb=(z1+.01,z1+.06) if front else (z0-.06,z0-.01)
 cube(g,'Placă număr '+name,(-3.0,y0,za),(3.0,y1,zb),'plate_ro')
plate(body,'față',5.8,6.9,26.16,26.39,True)
plate(rear,'spate',6.9,8.05,-26.34,-26.12,False)
for side in (-1,1):
 # A narrow molding belongs on the door, not in the wheel opening.
 xa,xb=(-14.12,-13.99) if side<0 else (13.99,14.12)
 cube(body,'Bandă uși '+str(side),(xa,6.8,-10.0),(xb,7.12,10.0),'red_dark')
# Roof and frames: built from scratch by bmw_e90_caroserie_noua.rebuild()
# (doubly-curved shell, bare apertures, no glass). The lines below are the
# superseded flat-roof baseline kept for reference.
cube(cabin,'Plafon drept',(-13.2,22.3,-11.0),(13.2,22.9,5.1),'red')
# Fine roof channels echo the hood and boot seams without changing the
# accepted flat roof outline or its supports. Their height avoids z-fighting.
for side in (-1,1):
 x=side*10.9
 cube(cabin,'Linie plafon '+str(side),(x-.10,22.9,-9.8),(x+.10,22.925,3.9),'red_dark')
for side in (-1,1):
 x0,x1=(-13.2,-12.45) if side<0 else (12.45,13.2);label=str(side)
 beam(cabin,'Montant față '+label,x0,x1,13.9,9.0,22.2,4.95,.80,'trim')
 beam(cabin,'Montant spate '+label,x0,x1,13.9,-15.2,22.2,-10.85,.80,'trim')
 cube(cabin,'Montant central '+label,(x0,5.95,-1.675),(x1,22.45,-1.025),'trim')
 cube(cabin,'Ramă neagră laterală '+label,(x0,21.95,-11.05),(x1,22.38,5.15),'trim')
 cube(cabin,'Seuil de fenêtre '+label,(x0,13.75,-15.2),(x1,14.05,9.0),'trim')
 # Compact mirrors mounted on the front windshield pillars. The housing's
 # longitudinal depth is 0.84 (half the previous 1.68).
 xa,xb=(-14.35,-13.10) if side<0 else (13.10,14.35)
 cube(body,'Tijă oglindă '+label,(xa,14.03,8.18),(xb,14.42,8.72),'trim')
 pts=[(side*x,y) for x,y in ((14.65,13.90),(15.80,13.90),(16.12,14.12),(16.04,14.94),(15.78,15.10),(14.82,15.04),(14.60,14.80))]
 face_panel(body,'Oglindă '+label,pts,8.00,8.84,'red')
 inner=[(side*x,y) for x,y in ((14.80,14.03),(15.77,14.03),(15.96,14.19),(15.89,14.82),(15.72,14.94),(14.90,14.90),(14.75,14.72))]
 face_panel(body,'Ramă oglindă '+label,inner,7.93,7.99,'trim')
 reflect=[(side*x,y) for x,y in ((14.89,14.13),(15.72,14.13),(15.85,14.23),(15.79,14.74),(15.65,14.84),(14.97,14.80),(14.84,14.66))]
 face_panel(body,'Suprafață oglindă '+label,reflect,7.86,7.92,'lamp_cover')
 # Lift the entire mirror assembly together, preserving its mount.
 for part in E[-4:]:
  if part['type']=='mesh':
   for v in part['vertices'].values():
    v[0]-=side*.65
    v[1]+=1.0
  else:
   for key in ('from','to','origin'):part[key][1]+=1.0
cube(cabin,'Ramă lunetă sus',(-13.2,21.95,-11.05),(13.2,22.38,-10.65),'trim')
cube(cabin,'Ramă lunetă jos',(-13.2,13.6,-15.4),(13.2,14.05,-15.0),'trim')
cube(cabin,'Ramă parbriz sus',(-13.2,21.95,4.75),(13.2,22.38,5.15),'trim')
cube(cabin,'Ramă parbriz jos',(-13.2,13.6,8.8),(13.2,14.05,9.2),'trim')
# Rear-view mirror on a short support attached to the upper windshield frame.
cube(cabin,'Tijă oglindă interioară',(-.16,21.20,4.87),(.16,22.00,5.12),'trim')
cube(cabin,'Oglindă interioară carcasă',(-1.4,20.52,4.79),(1.4,21.25,5.12),'trim')
cube(cabin,'Oglindă interioară suprafață',(-1.22,20.64,4.72),(1.22,21.14,4.78),'lamp_cover')
# Interior-facing cowl: masks the exposed red back edge of the hood
# between the dashboard top and the black windshield-base frame. It stays
# behind the hood's z=9 boundary and does not cover the windshield opening.
cube(interior,'Finisaj interior bază parbriz',(-12.8,12.88,8.89),(12.8,13.62,9.0),'dash')
# Dashboard and five separately constructed seats.
cube(interior,'Bord',(-12,9,7),(12,12.9,9),'dash')
# Front footwell floor and firewall: close below the dash without
# filling the volume where the driver's and passenger's feet sit.
cube(body,'Podea zona pedale',(-12.7,5,8.95),(12.7,6,11.35),'dash')
cube(body,'Perete față habitaclu',(-12.7,5.95,11.25),(12.7,11.9,11.45),'dash')
cube(interior,'Panou inferior bord',(-12,7.65,7.7),(12,9.03,9.05),'trim')
for name,x in (('ambreiaj',4.4),('frână',6.1),('accelerație',7.8)):
 cube(interior,'Pedală '+name,(x-.38,6.02,9.55),(x+.38,6.22,10.45),'silver')
 cube(interior,'Braț pedală '+name,(x-.16,6.16,10.35),(x+.16,6.95,11.3),'trim')

cube(interior,'Consolă centrală',(-1.12,6,.0),(1.12,8.05,11.35),'trim')
# Upper centre armrest leaves an open footwell for the rear centre seat.
cube(interior,'Cotieră centrală',(-1.05,8.06,.15),(1.05,8.8,2.70),'seat')
cube(interior,'Capac cotieră',(-.92,8.8,.23),(.92,8.93,2.62),'seat_light')
cube(interior,'Torpedo pasager',(-10.5,8.5,6.88),(-3.1,10.3,7.02),'trim')
cube(interior,'Mâner torpedo',(-7.5,9.95,6.82),(-6.1,10.15,6.9),'silver')
cube(interior,'Ecran bord',(-2.2,11.5,6.79),(2.2,12.35,6.95),'dash')
cube(interior,'Bandă transversală bord',(-11.5,10.55,6.89),(11.5,11.1,6.98),'silver')
for side in (-1,1):
 x=side*1.45
 cube(interior,'Aerator central '+str(side),(x-.95,10.62,6.76),(x+.95,10.98,6.88),'dash')
cube(interior,'Radio E90',(-1.9,9.8,6.76),(1.9,10.35,6.89),'trim')
cube(interior,'Linie radio E90',(-1.4,10.05,6.70),(1.4,10.14,6.75),'silver')
# The rear bench fills the cabin between the door panels; it begins just
# ahead of the rear wheel arches, preserving their exact geometry.
for row,z,positions,half in (
 ('față',3.0,(('stânga',-6),('dreapta',6)),4.0),
 ('spate',-9.23,(('stânga',-8.2),('mijloc',0),('dreapta',8.2)),4.08),
):
 for side,x in positions:
  name=row+' '+side
  inset=half-1.0
  head=2.0 if row=='față' else (1.55 if side=='mijloc' else 1.9)
  # Align the front backrest top to the working police reference relative
  # to its roof in the provisional preview; leave the rear bench unchanged.
  back_top=15.55 if row=='față' else 14.0
  rise=back_top-14.0
  low,high=(-2.6,2.6) if row=='față' else (-2.26,3.94)
  back0,back1=(-3.2,-1.85) if row=='față' else (-2.26,-1.15)
  # Outer rear seats have a narrow rear inset around the arch step;
  # their forward area still extends to the door panels.
  outer=row=='spate' and side!='mijloc'
  rear_edge=z+low
  start=-11.0 if outer else rear_edge
  cube(interior,'Pernă '+name,(x-half,5.8,start),(x+half,7.9,z+high),'seat')
  if outer:
   ix0,ix1=max(x-half,-10.0),min(x+half,10.0)
   cube(interior,'Extensie pernă '+name,(ix0,5.8,rear_edge),(ix1,7.9,start),'seat')
   cube(interior,'Extensie spătar '+name,(ix0,7.4,z+back0),(ix1,14,-11.0),'seat')
  cube(interior,'Inserție pernă '+name,(x-inset,7.901,z+low+.5),(x+inset,8.02,z+high-.5),'seat_light')
  cube(interior,'Spătar '+name,(x-half,7.4,-11.0 if outer else z+back0),(x+half,back_top,z+back1),'seat')
  cube(interior,'Inserție spătar '+name,(x-inset,8,z+back1+.005),(x+inset,13+rise,z+back1+.13),'seat_light')
  if row=='spate':
   cube(interior,'Margine față banchetă '+name,(x-half+.06,7.45,z+high),(x+half-.06,7.75,z+high+.10),'seat')
  # Headrest with two supports, and a slightly softer inset face.
  cube(interior,'Tetieră '+name,(x-head,14.35+rise,z+back0+.15),(x+head,15.75+rise+(0.15 if row=='față' else 0),z+back1+.06),'seat')
  for post in (-1,1):
   cube(interior,'Tijă tetieră '+name+str(post),(x+post*head*.55-.12,13.95+rise,z+back0+.28),(x+post*head*.55+.12,14.4+rise,z+back0+.52),'silver')
  cube(interior,'Inserție tetieră '+name,(x-head+.3,14.62+rise,z+back1+.04),(x+head-.3,15.46+rise+(0.15 if row=='față' else 0),z+back1+.14),'seat_light')
  # Subtle raised side bolsters rather than square featureless cushions.
  for edge,dx in (('stânga',-half+.32),('dreapta',half-.32)):
   cube(interior,'Susținere pernă '+name+' '+edge,(x+dx-.20,7.901,max(z+low+.3,-11.0) if outer else z+low+.3),(x+dx+.20,8.12,z+high-.3),'seat')
   cube(interior,'Susținere spătar '+name+' '+edge,(x+dx-.20,8,z+back1),(x+dx+.20,13.5+rise,z+back1+.20),'seat')
# Close the upper outside corners of the rear backrest against the existing
# dark rear trim and door lining, above the wheel envelope and inside skin.
for side in (-1,1):
 xa,xb=(-12.62,-10.0) if side<0 else (10.0,12.62)
 cube(interior,'Închidere colț superior banchetă '+str(side),(xa,10.95,-11.52),(xb,14.0,-10.38),'seat')
# Interior details: instruments, vents, door armrests and center gear selector.
for side in (-1,1):
 x=side*8.0
 cube(interior,'Aerator '+str(side),(x-1.6,11.5,6.82),(x+1.6,12.05,7.01),'silver')
 # Dark door backing, inset beige upholstery and a short padded armrest.
 # Panels stop at the door split and avoid the rear wheel openings.
 xa,xb=(-12.79,-12.60) if side<0 else (12.60,12.79)
 # Full interior door lining, stopping short of the centre pillar and
 # rear wheelhouse. Beige faces hide the red painted inner door surface.
 for name,z0,z1 in (('față',-1.02,9.0),('spate',-11.0,-1.68)):
  cube(interior,'Panou ușă '+name+str(side),(xa,6.0,z0),(xb,13.8,z1),'seat')
  ia,ib=(-12.61,-12.54) if side<0 else (12.54,12.61)
  cube(interior,'Inserție ușă '+name+str(side),(ia,7.15,z0+.5),(ib,11.05,z1-.5),'seat')
  aa,ab=(-12.56,-12.35) if side<0 else (12.35,12.56)
  cube(interior,'Cotieră '+name+str(side),(aa,9.0,z0+1),(ab,9.35,z1-1),'seat_light')
  ha,hb=(-12.55,-12.49) if side<0 else (12.49,12.55)
  cube(interior,'Mâner interior '+name+str(side),(ha,10.35,z1-1.8),(hb,10.58,z1-.95),'silver')
cube(interior,'Comenzi climatizare',(-2.2,9.0,6.80),(2.2,10.2,7.02),'seat_light')
cube(interior,'Manetă schimbător',(-.30,8.05,3.15),(.30,9.4,3.75),'silver')
cube(interior,'Nucă schimbător',(-.5,9.35,3.04),(.5,9.85,3.86),'dash')
# Steering wheel and column are intentionally absent: the game supplies them.
# Cluster is placed behind the steering wheel, in front of the main dash.
for k,x in enumerate((5.0,7.0)):
 lamp_disc(interior,'Ceas bord '+str(k),x,11.6,6.98,.62,.08,'trim')
# Reposition the driver controls and fascia together, gaining space between
# the rows without touching the wheel arches. The top of the main dashboard
# stops at the windshield base so it cannot protrude through the hood.
for part in E:
 if part['type']=='mesh' and part['name'] in ('Ceas bord 0','Ceas bord 1'):
  for v in part['vertices'].values():v[2]+=1.2
  continue
 if part['type']!='cube':continue
 if part['name'] in ('Bord','Panou inferior bord','Ecran bord','Comenzi climatizare','Torpedo pasager','Mâner torpedo','Bandă transversală bord','Radio E90','Linie radio E90') or part['name'].startswith(('Aerator ',)):
  for key in ('from','to','origin'):part[key][2]+=1.2
  if part['name']=='Bord':
   part['to'][2]=9.0
   part['origin'][2]=(part['from'][2]+part['to'][2])/2
# Reposition the two front cushions to the Logan police row-spacing reference.
# Front cushions move back; the backrests stay just ahead of the centre
# pillars and will be lowered together with the cushions below.
for part in E:
 if part['type'] != 'cube': continue
 name=part['name']
 if 'față' in name and name.startswith(('Pernă ', 'Inserție pernă ', 'Susținere pernă ')):
  for key in ('from','to','origin'): part[key][2] -= .98
 elif 'față' in name and name.startswith(('Spătar ', 'Inserție spătar ', 'Susținere spătar ', 'Tetieră ', 'Inserție tetieră ', 'Tijă tetieră ')):
  for key in ('from','to','origin'): part[key][2] -= .1
 # Lower cushion upholstery, leaving the floor and wheel arches untouched.
 if name.startswith(('Pernă ', 'Extensie pernă ', 'Inserție pernă ', 'Susținere pernă ', 'Margine față banchetă ')):
  dy = -.8 if 'față' in name and not name.startswith('Margine față banchetă ') else -.5
  for key in ('from','to','origin'): part[key][1] += dy
  if part['from'][1] < 6.0:
   part['from'][1] = 6.0
   part['origin'][1] = (part['from'][1]+part['to'][1])/2
# Move backs and headrests down with their respective cushions. Include the
# narrow rear extensions so no gap opens next to the rear wheel arches.
for part in E:
 if part['type']!='cube': continue
 name=part['name']
 if name.startswith(('Spătar ', 'Extensie spătar ', 'Inserție spătar ', 'Susținere spătar ', 'Tetieră ', 'Inserție tetieră ', 'Tijă tetieră ')):
  dy = -.8 if 'față' in name else -.5
  for key in ('from','to','origin'): part[key][1] += dy
# Sculpt the two front backrests as true sloping prisms (toward -Z as Y
# rises), without rotating cuboids or moving the accepted rear bench.
def recline_front(e, slope=.16, base=6.6):
 lo,hi=e['from'],e['to']
 pts=[(lo[0],lo[1],lo[2]),(hi[0],lo[1],lo[2]),(hi[0],lo[1],hi[2]),(lo[0],lo[1],hi[2]),
      (lo[0],hi[1],lo[2]),(hi[0],hi[1],lo[2]),(hi[0],hi[1],hi[2]),(lo[0],hi[1],hi[2])]
 verts={str(i):[x,y,z-slope*(y-base)] for i,(x,y,z) in enumerate(pts)}
 specs=[('down',(0,3,2,1)),('up',(4,5,6,7)),('north',(0,1,5,4)),
        ('east',(1,2,6,5)),('south',(2,3,7,6)),('west',(3,0,4,7))]
 faces={}
 for i,(direction,idx) in enumerate(specs):
  face=e['faces'][direction];refs=[str(v) for v in idx]
  faces[str(i)]={'vertices':refs,'uv':{v:[0,0] for v in refs},'texture':face['texture']}
 for key in ('from','to'):del e[key]
 e.update(type='mesh',vertices=verts,faces=faces,origin=[0,0,0])
for part in E:
 if part['type']!='cube' or 'față' not in part['name']:continue
 if part['name'].startswith(('Spătar ', 'Inserție spătar ', 'Susținere spătar ')):
  recline_front(part)
 elif part['name'].startswith(('Tetieră ', 'Inserție tetieră ', 'Tijă tetieră ')):
  for key in ('from','to','origin'):part[key][2] -= .16*(14.75-6.6)
# Shape the outer faces of the two door shoulders without touching the wheel
# arch cubes. Their cabin-side face remains exactly at x=12.8.
for part in E:
 if part['type']!='cube' or part['name'] not in ('Centură stânga','Centură dreapta'):continue
 side=-1 if part['name'].endswith('stânga') else 1
 lo,hi=part['from'],part['to']
 pts=[(lo[0],lo[1],lo[2]),(hi[0],lo[1],lo[2]),(hi[0],lo[1],hi[2]),(lo[0],lo[1],hi[2]),
      (lo[0],hi[1],lo[2]),(hi[0],hi[1],lo[2]),(hi[0],hi[1],hi[2]),(lo[0],hi[1],hi[2])]
 points=[]
 for x,y,z in pts:
  if abs(x-side*14)<1e-7 and y==hi[1]:x-=side*.25
  points.append((x,y,z))
 faces=[('down',(0,3,2,1)),('up',(4,5,6,7)),('north',(0,1,5,4)),('east',(1,2,6,5)),('south',(2,3,7,6)),('west',(3,0,4,7))]
 old_faces=part['faces'];vertices={str(i):list(v) for i,v in enumerate(points)}
 built={}
 for i,(direction,indices) in enumerate(faces):
  refs=[str(k) for k in indices]
  built[str(i)]={'vertices':refs,'uv':{k:[0,0] for k in refs},'texture':old_faces[direction]['texture']}
 for key in ('from','to'):del part[key]
 part.update(type='mesh',vertices=vertices,faces=built,origin=[0,0,0])
# Bring the handles onto the newly shaped door skin.
for part in E:
 if part['type']=='cube' and part['name'].startswith('Mâner ') and ('stânga' in part['name'] or 'dreapta' in part['name']):
  side=-1 if 'stânga' in part['name'] else 1
  for key in ('from','to','origin'):part[key][0]-=side*.14
# Extend the dashboard toward the cabin, without moving its hood-side edge.
for part in E:
 name=part['name']
 if name=='Bord':
  part['from'][2] -= .9
  part['origin'][2]=(part['from'][2]+part['to'][2])/2
 elif part['type']=='mesh' and name.startswith('Ceas bord '):
  for vertex in part['vertices'].values(): vertex[2] -= .9
 elif part['type']=='cube' and (name in ('Ecran bord','Comenzi climatizare','Torpedo pasager','Mâner torpedo','Bandă transversală bord','Radio E90','Linie radio E90') or name.startswith('Aerator ')):
  for key in ('from','to','origin'): part[key][2] -= .9
# Column connects the separately animated wheel to the dashboard. The wheel
# center is shifted rearward in LandVehicleSpec to clear the deeper dashboard.
cube(interior,'Coloană direcție', (5.72,11.82,6.40),(6.28,12.34,7.35),'trim')
# Cylinders and hubs rotate with their own group origins.
for side in (-1,1):
 for z in AXLES:
  # Keep the inner edge at 10.15 to clear the existing wheelhouse wall;
  # thicken outward within the fender, rather than cutting into the cabin.
  x=side*11.95;g=group('Roată '+str(side)+' '+str(z),(x,CY,z))
  cylinder(g,f'Anvelopă {side} {z}',x,CY,z,1.80,R,'rubber')
  cylinder(g,f'Jantă {side} {z}',x,CY,z,1.84,2.8,'rim')
  cylinder(g,f'Butuc {side} {z}',x,CY,z,1.87,.75,'silver')
  # Ten slender radial spokes, raised on each wheel's outward face.
  for i in range(10):
   angle=2*math.pi*i/10;dy,dz=math.cos(angle),math.sin(angle)
   py,pz=-dz*.22,dy*.22; inner,outer=.65,2.75
   xf=x+side*1.86; thick=side*.08
   points=[(xf,CY+dy*r+py*t,z+dz*r+pz*t) for r,t in ((inner,-1),(outer,-1),(outer,1),(inner,1))]
   verts=points+[(px+thick,pyy,pzz) for px,pyy,pzz in points]
   mesh(g,f'Spiță {side} {z} {i}',verts,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'silver')
from bmw_e90_caroserie_noua import rebuild
rebuild(E,G,O,body,cabin,rear,cube,mesh,beam,ids)
project={'meta':{'format_version':'5.0','model_format':'free','box_uv':False},'name':'BMW E90 - studiu după fotografii' ,'resolution':{'width':16,'height':16},'elements':E,'groups':G,'outliner':O,'textures':textures}
(P/'horizon_bmw_e90_studiu.bbmodel').write_text(json.dumps(project,ensure_ascii=False,separators=(',',':'))+'\n')
print(len(E),'elemente, 4 roți')
