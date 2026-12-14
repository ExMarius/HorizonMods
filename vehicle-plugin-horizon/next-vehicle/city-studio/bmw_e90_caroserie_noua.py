"""Rebuild the E90 exterior around the locked wheelhouses and interior.

Free-model geometry only: no server actions. All source coordinates are in
Blockbench model units. The old exterior is removed before any new shell is
added; the lower wheel arch steps and the complete rear bench are untouched.
"""

import math

def rebuild(E, G, O, body, cabin, rear, cube, mesh, beam, ids):
    names={g['uuid']:g['name'] for g in G}
    nodes={names[node['uuid']]:node for node in O}
    by_id={e['uuid']:e for e in E}
    # Fixed chassis and all existing wheelhouse steps, through the full
    # width, are retained byte-for-byte. Nothing new covers the arch holes.
    keep_body=('Podea ', 'Umplere podea ', 'Perete spate ', 'Poliță spate',
               'Aripă ', 'Prelungire treaptă jos ', 'Prelungire roșie pasaj ',
               'Legătură podea pasaj ', 'Perete față habitaclu')
    remove=set()
    for group_name in ('Caroserie','Cabină și geamuri','Spate BMW nou'):
        node=nodes[group_name]
        for child in list(node['children']):
            e=by_id[child]
            if group_name=='Caroserie' and e['name'].startswith(keep_body):continue
            remove.add(child)
        node['children']=[child for child in node['children'] if child not in remove]
    E[:]=[e for e in E if e['uuid'] not in remove]
    interior_node=nodes.get('Interior')
    drop_interior=('Bord','Finisaj interior bază parbriz','Ecran bord',
        'Aerator -1','Aerator 1','Aerator central -1','Aerator central 1',
        'Radio E90','Linie radio E90','Comenzi climatizare','Torpedo pasager',
        'Bandă transversală bord','Ceas bord 0','Ceas bord 1','Mâner torpedo')
    if interior_node is not None:
        for child in list(interior_node['children']):
            if by_id[child]['name'] in drop_interior:
                interior_node['children'].remove(child);remove.add(child)
        E[:]=[e for e in E if e['uuid'] not in remove]

    def panel(group,name,pts,material):
        # Single face for painted/illuminated detail. All front details share
        # one orientation, allowing the converter to batch them efficiently.
        mesh(group,name,pts,[tuple(range(len(pts)))],material)

    def strip(group,name,coords,z,material):
        panel(group,name,[(x,y,z) for x,y in coords],material)

    def slab(group,name,verts,faces,mat):
        # Orientation is automatic: every solid built through slab() is a
        # convex slab/frustum, so each face is flipped outward against the
        # vertex centroid. Never ships inward-facing faces again.
        c=[sum(p[i] for p in verts)/len(verts) for i in range(3)]
        out=[]
        for f in faces:
            p=[verts[i] for i in f]
            a,b,c2=p[0],p[1],p[2]
            u=[b[i]-a[i] for i in range(3)]; v=[c2[i]-b[i] for i in range(3)]
            n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
            fc=[(a[i]+b[i]+c2[i])/3 for i in range(3)]
            d=[fc[i]-c[i] for i in range(3)]
            if n[0]*d[0]+n[1]*d[1]+n[2]*d[2] < 0: f=tuple(reversed(f))
            out.append(f)
        mesh(group,name,verts,out,mat)

    # A single, coherent lower shell: stepped shoulder, deep door presses and
    # a broad black belt line. It remains separate from the locked wheel arches.
    for side,label in ((-1,'stânga'),(1,'dreapta')):
        inner,outer=side*12.8,side*14.0
        top=side*13.46
        z0,z1=-15.2,9.0
        verts=[(inner,10.8,z0),(outer,10.8,z0),(outer,10.8,z1),(inner,10.8,z1),
               (inner,14.0,z0),(top,14.0,z0),(top,14.0,z1),(inner,14.0,z1)]
        mesh(body,'E90 nou flanc superior '+label,verts,
             [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'red')
        xa,xb=(-14.04,-13.84) if side<0 else (13.84,14.04)
        cube(body,'E90 umăr bevel '+label,(xa,5.35,-10.35),(xb,7.2,9.0),'red')
        # High shoulder line with squared ends and a small side indicator.
        la,lb=(-13.93,-13.82) if side<0 else (13.82,13.93)
        cube(body,'E90 linie umăr '+label,(la,11.86,-10.85),(lb,12.04,8.95),'red_dark')
        cube(body,'E90 linie inferioară '+label,(la,7.55,-10.3),(lb,7.69,8.75),'red_dark')
        cube(body,'E90 semn lateral '+label,(la,10.25,6.1),(lb,10.45,7.35),'silver')
        # Rocker is broad but flat; its black underside prevents the floating look.
        cube(body,'E90 nou prag '+label,(xa,4.03,-10.80),(xb,4.78,10.70),'red')
        cube(body,'E90 umbră prag '+label,(xa,4.03,-10.80),(xb,4.17,10.70),'red_dark')
        for j,z in enumerate((-10.45,-1.35,8.85)):
            cube(body,f'E90 nou rost ușă {label} {j}',(xa,4.22,z-.06),(xb,11.55,z+.06),'red_dark')
        h0,h1=(-13.91,-13.75) if side<0 else (13.75,13.91)
        for j,z in enumerate((-7.35,4.05)):
            cube(body,f'E90 umbră mâner ușă {label} {j}',(h0,12.38,z-.95),(h1,12.46,z+.95),'red_dark')
            cube(body,f'E90 mâner ușă {label} {j}',(h0,12.48,z-.95),(h1,12.74,z+.95),'red')
        # Door pressing: a shallow recessed boundary, wholly on the flat body.

    # The faired hood is assembled from three broad sections plus a low central
    # dome. The two fixed ends join the preserved fenders edge-to-edge.
    sections=[(9.0,14.0,14.05,6.0,13.52,11.88),
              (23.5,14.0,12.806,5.8,13.02,11.88),
              (26.15,12.45,11.85,5.3,12.04,11.18)]
    verts=[]
    for z,w,y,c,yc,under in sections:
        verts.extend([(-w,under,z),(w,under,z),(-w,y,z),(-c,yc,z),(c,yc,z),(w,y,z)])
    faces=[]
    for i in range(2):
        a=i*6;b=(i+1)*6
        faces.extend([(a,a+1,b+1,b),(a,a+2,b+2,b),(a+1,b+1,b+5,a+5),
                      (a+2,a+3,b+3,b+2),(a+3,a+4,b+4,b+3),(a+4,a+5,b+5,b+4)])
    faces += [(0,2,3,4,5,1),(12,13,17,16,15,14)]
    mesh(body,'E90 nou capotă profilată',verts,faces,'red')
    # Two slim power-dome crease lines run the length of the bonnet, following
    # the dome's two slopes; slightly raised so they catch the light.
    for side in (-1,1):
        x=side*5.2; x0,x1=(x-.085,x+.085)
        beam(body,'E90 nou nervură capotă 1 '+str(side),x0,x1,13.58,9.5,13.08,23.5,.16,'red_dark')
        beam(body,'E90 nou nervură capotă 2 '+str(side),x0,x1,13.07,23.5,12.40,25.4,.16,'red_dark')
    # Nose corners are chunky blocks stepped in two planes; no arch is touched.
    for side,label in ((-1,'stânga'),(1,'dreapta')):
        x0,x1=sorted((side*10.0,side*12.8));cube(body,'E90 umăr bot exterior '+label,(x0,10.75,23.0),(x1,12.05,25.2),'red')
        verts=[(side*14,4,23.5),(side*12.8,4,23.5),(side*11.8,4,26.15),(side*12.45,4,26.15),
               (side*14,12.806,23.5),(side*12.8,12.806,23.5),(side*11.8,11.85,26.15),(side*12.45,11.85,26.15)]
        mesh(body,'E90 nou colț bot '+label,verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'red')
    # Deep, stepped fascia: broad outer blocks, a recessed central mouth and a
    # heavy lower lip. The whole nose leans back toward the hood.
    verts=[(-12.8,4,25.1),(12.8,4,25.1),(12.45,4,26.3),(-12.45,4,26.3),
           (-12.8,11.9,25.1),(12.8,11.9,25.1),(12.45,11.85,26.15),(-12.45,11.85,26.15)]
    mesh(body,'E90 nou față sculptată',verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'red')
    cube(body,'E90 nou bară față',(-12.55,3.72,25.9),(12.55,5.05,26.52),'red')
    cube(body,'E90 buzâie față',(-11.3,3.62,26.05),(11.3,3.92,26.55),'red_dark')
    # Front-facing detail plane is slightly proud of the stepped fascia.
    z=26.39
    for side in (-1,1):
        def mirrored(seq):return [(side*x,y) for x,y in seq]
        strip(body,'E90 nou far carcasă '+str(side),mirrored([(4.45,9.78),(5.05,10.72),(5.35,11.32),(10.65,11.92),(11.55,11.67),(12.25,11.27),(12.35,10.35),(11.55,9.82),(8.1,9.37),(5.15,9.54)]),z,'trim')
        strip(body,'E90 nou far interior bază '+str(side),mirrored([(4.9,9.82),(5.35,11.12),(10.65,11.68),(11.45,11.42),(12.05,11.08),(12.0,10.4),(11.05,9.92),(7.7,9.48),(5.15,9.66)]),z+.025,'dash')
        # Outer clear/amber block and two bright square projectors make the E90
        # face unmistakable; edges stay inside the housing silhouette.
        strip(body,'E90 nou capac far exterior '+str(side),mirrored([(10.75,10.52),(11.95,11.12),(12.2,11.27),(12.22,10.48),(11.35,10.03)]),z+.055,'lamp_cover')
        strip(body,'E90 nou semnal far '+str(side),mirrored([(11.55,10.45),(12.02,10.78),(12.05,11.02),(11.55,10.69)]),z+.07,'amber')
        for i,(cx,cy,rx,ry) in enumerate(((6.55,10.38,.66,.52),(9.15,10.62,.70,.54))):
            strip(body,f'E90 nou far exterior {side} {i}',mirrored([(cx-rx,cy-ry),(cx+rx,cy-ry),(cx+rx,cy+ry),(cx-rx,cy+ry)]),z+.065,'lamp_cover')
            strip(body,f'E90 nou far interior {side} {i}',mirrored([(cx-rx+.18,cy-ry+.18),(cx+rx-.18,cy-ry+.18),(cx+rx-.18,cy+ry-.18),(cx-rx+.18,cy+ry-.18)]),z+.078,'lamp')
        strip(body,'E90 nou grilă ramă '+str(side),mirrored([(.52,9.31),(3.18,9.31),(3.72,9.47),(4.12,9.83),(4.32,11.34),(4.12,11.72),(3.77,11.88),(.48,11.88),(.24,11.62),(.22,9.68)]),z+.02,'silver')
        strip(body,'E90 nou grilă interior '+str(side),mirrored([(.71,9.58),(3.08,9.58),(3.51,9.76),(3.84,10.05),(4.02,11.31),(3.85,11.55),(.68,11.55),(.48,11.29),(.48,9.91)]),z+.045,'dash')
        for i in range(6):
            x=side*(.82+i*.49); x0,x1=sorted((x-.05,x+.05))
            cube(body,f'E90 nou lamă grilă {side} {i}',(x0,9.94,z+.055),(x1,11.27,z+.10),'silver')
        # Lower corner air curtains sit on the fascia plane and stay blocky.
        strip(body,'E90 nou admisie laterală '+str(side),mirrored([(7.65,5.02),(11.25,5.12),(11.58,6.15),(11.35,7.25),(8.1,7.05)]),z+.02,'dash')
        x0,x1=sorted((side*9.05,side*10.35))
        cube(body,'E90 nou proiector '+str(side),(x0,5.38,z+.055),(x1,5.88,z+.10),'lamp')
    # Lower intake is a broad mouth below the plate; slats are coplanar dark strips.
    strip(body,'E90 nou admisie inferioară',[(-7.35,5.25),(7.35,5.25),(6.75,6.72),(6.15,7.15),(-6.15,7.15),(-6.75,6.72)],z+.035,'dash')
    for y in (5.55,6.0,6.45,6.9):cube(body,'E90 nou lamelă admisie '+str(y),(-6.25,y,z+.065),(6.25,y+.06,z+.09),'trim')


    # The front plate sits on the bumper, not over the grille.
    cube(body,'E90 nou ramă număr față',(-3.15,7.42,z+.07),(3.15,8.73,z+.14),'trim')
    cube(body,'E90 nou număr față',(-2.9,7.54,z+.15),(2.9,8.62,z+.19),'plate_ro')

    # Roof rebuilt from scratch after a real E90 sedan: a doubly-curved
    # shell — arched across the car AND domed fore-aft (crown highest
    # mid-cabin, dropping at the windshield and rear-window edges) —
    # tapered A- and C-pillars with proper rake, a slim black B-pillar,
    # thin black seals and flush black window headers. Apertures stay
    # glass-free, as before.
    Xs=[-13.2,-10.2,-7.4,-4.6,-2.3,0,2.3,4.6,7.4,10.2,13.2]
    Zs=[5.4,3.4,1.2,-1.0,-3.2,-5.4,-7.6,-9.6,-11.45]
    YN,CROWN,THICK,LO,ZC=22.27,.74,.55,.85,-3.0
    def arch_y(x):return YN+CROWN*(1-(x/13.2)**2)
    def shell_y(x,z):return arch_y(x)-LO*((z-ZC)/8.5)**2
    NX=len(Xs);NZ=len(Zs)
    verts=[(x,shell_y(x,z),z) for z in Zs for x in Xs]
    verts+=[(x,shell_y(x,z)-THICK,z) for z in Zs for x in Xs]
    T=lambda iz,ix: iz*NX+ix; B=lambda iz,ix: NZ*NX+iz*NX+ix
    faces=[]
    for iz in range(NZ-1):
        for ix in range(NX-1):
            faces.append((T(iz,ix),T(iz,ix+1),T(iz+1,ix+1),T(iz+1,ix)))     # top skin
            faces.append((B(iz,ix),B(iz+1,ix),B(iz+1,ix+1),B(iz,ix+1)))     # underside
    for ix in range(NX-1):
        faces.append((T(0,ix)+1,T(0,ix),B(0,ix),B(0,ix)+1))                 # front cap (+z)
        faces.append((T(NZ-1,ix),T(NZ-1,ix)+1,B(NZ-1,ix)+1,B(NZ-1,ix)))     # rear cap (-z)
    for iz in range(NZ-1):
        faces.append((T(iz,0),T(iz+1,0),B(iz+1,0),B(iz,0)))                 # left flange (-x)
        faces.append((T(iz,NX-1),B(iz,NX-1),B(iz+1,NX-1),T(iz+1,NX-1)))     # right flange (+x)
    mesh(cabin,'E90 plafon arcuit',verts,faces,'red')
    # One continuous headliner panel glued flush under the shell's inner
    # face (0.02 hair gap), same doubly-curved grid as the roof. Every
    # pillar/bar top disappears into this black panel from the cabin —
    # no separate edge strips, no corner seams, no red peeks through.
    HLg,HLt=-.06,.12   # embedded 0.06 into the shell slab: no air gap, no sub-pixel aliasing at the roof edge
    hl=[(x,shell_y(x,z)-THICK-HLg,z) for z in Zs for x in Xs]
    hl+=[(x,shell_y(x,z)-THICK-HLg-HLt,z) for z in Zs for x in Xs]
    HT=lambda iz,ix: iz*NX+ix; HB=lambda iz,ix: NZ*NX+iz*NX+ix
    hf=[]
    for iz in range(NZ-1):
        for ix in range(NX-1):
            hf.append((HT(iz,ix),HT(iz,ix+1),HT(iz+1,ix+1),HT(iz+1,ix)))      # top skin (into slab)
            hf.append((HB(iz,ix),HB(iz+1,ix),HB(iz+1,ix+1),HB(iz,ix+1)))      # underside (cabin)
    for ix in range(NX-1):
        hf.append((HT(0,ix)+1,HT(0,ix),HB(0,ix),HB(0,ix)+1))                  # front rim (+z)
        hf.append((HT(NZ-1,ix),HT(NZ-1,ix)+1,HB(NZ-1,ix)+1,HB(NZ-1,ix)))      # rear rim (-z)
    for iz in range(NZ-1):
        hf.append((HT(iz,0),HT(iz+1,0),HB(iz+1,0),HB(iz,0)))                  # left rim (-x)
        hf.append((HT(iz,NX-1),HB(iz,NX-1),HB(iz+1,NX-1),HT(iz+1,NX-1)))      # right rim (+x)
    mesh(cabin,'E90 nou căptușeală plafon',hl,hf,'trim')
    def tapered_beam(group,name,cx,y0,z0,y1,z1,w_base,w_top,d_base,d_top,mat):
        x0b,x1b=cx-w_base/2,cx+w_base/2; x0t,x1t=cx-w_top/2,cx+w_top/2
        dy,dz=y1-y0,z1-z0; length=math.hypot(dy,dz); ny,nz=-dz/length,dy/length
        ob=(ny*d_base/2,nz*d_base/2); ot=(ny*d_top/2,nz*d_top/2)
        verts=[(x0b,y0-ob[0],z0-ob[1]),(x1b,y0-ob[0],z0-ob[1]),
               (x0b,y0+ob[0],z0+ob[1]),(x1b,y0+ob[0],z0+ob[1]),
               (x0t,y1-ot[0],z1-ot[1]),(x1t,y1-ot[0],z1-ot[1]),
               (x0t,y1+ot[0],z1+ot[1]),(x1t,y1+ot[0],z1+ot[1])]
        faces=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
        slab(group,name,verts,faces,mat)
    for side in (-1,1):
        outer0,outer1=(-13.2,-12.45) if side<0 else (12.45,13.2)
        cxA,cxC=side*12.84,side*12.84
        # Pillars taper towards the roof; both ends sit buried inside the
        # beltline/roof slabs, never floating in open air. The x-thickness
        # stays flush with the body side so the pillars never reach the
        # seats; the visible width lives in the sloped (y/z) plane.
        tapered_beam(cabin,'E90 nou montant A '+str(side),cxA,13.4,10.6,21.3,4.6,.74,.50,.85,.58,'dash')
        tapered_beam(cabin,'E90 nou montant C '+str(side),cxC,12.75,-16.7,21.3,-10.6,.74,.46,1.05,.66,'dash')
        bx0,bx1=sorted((side*12.25,side*13.2))
        cube(cabin,'Montant central '+str(side),(bx0,5.95,-1.66),(bx1,21.6,-1.04),'dash')
        px0,px1=sorted((side*12.45,side*13.2))
        cube(cabin,'E90 nou stâlp posterior '+str(side),(px0,14.0,-10.72),(px1,20.95,-10.18),'dash')
        cube(cabin,'E90 nou ramă bază geam '+str(side),(outer0,13.82,-16.55),(outer1,14.12,10.6),'trim')
        # Mirror rebuilt from scratch, E90 flag style, half the height:
        # a black triangular sail plate glued to the door's front corner,
        # a slim red flag housing (flat bottom, subtle rise to a wide rear
        # edge) and silver glass on the rear face towards the driver.
        sx0,sx1=sorted((side*12.48,side*13.14))
        tri=[(sx0,14.10,10.35),(sx1,14.10,10.35),(sx0,14.10,8.75),(sx1,14.10,8.75),
             (sx0,14.80,9.52),(sx1,14.80,9.52)]
        slab(body,'E90 nou velă oglindă '+str(side),tri,[(0,2,4),(1,5,3),(0,1,3,2),(2,3,5,4),(0,4,5,1)],'dash')
        if side>0:
            fx0,fx1=13.35,14.45; bx0,bx1=13.1,14.9
        else:
            fx0,fx1=-14.45,-13.35; bx0,bx1=-14.9,-13.1
        hz=[(fx0,14.58,10.3),(fx1,14.58,10.3),(bx0,14.40,8.6),(bx1,14.40,8.6),
            (fx0,15.23,10.3),(fx1,15.23,10.3),(bx0,15.38,8.6),(bx1,15.38,8.6)]
        slab(body,'E90 nou oglindă '+str(side),hz,[(0,4,5,1),(2,3,7,6),(0,1,3,2),(4,6,7,5),(0,2,6,4),(1,5,7,3)],'red')
        gx0,gx1=(13.35,14.65) if side>0 else (-14.65,-13.35)
        cube(body,'E90 nou oglindă sticlă '+str(side),(gx0,14.56,8.47),(gx1,15.26,8.61),'silver')
    cube(cabin,'E90 nou ramă lunetă jos',(-13.0,13.14,-16.95),(13.0,13.62,-16.32),'trim')
    # Interior mirror: small, centered, stalk buried in the black header
    # liner so it reads as mounted to the roof, not floating below it.
    cube(cabin,'E90 nou suport oglindă interioară',(-.13,21.5,4.78),(.13,21.62,5.06),'dash')
    cube(cabin,'E90 nou oglindă interioară',(-1.0,21.12,4.7),(1.0,21.55,4.98),'dash')
    cube(cabin,'E90 nou suprafață oglindă interioară',(-.87,21.18,4.64),(.87,21.49,4.7),'lamp_cover')

    cube(cabin,'E90 nou acoperire bază lunetă',(-12.4,13.18,-16.5),(12.4,13.48,-15.15),'trim')
    # Black package behind the seats, but dressed: CHMSL bar, twin speaker
    # grilles with slots, and a thin contrast stitch line on the shelf.
    cube(cabin,'E90 CHMSL',(-2.7,13.6,-15.05),(2.7,13.88,-14.68),'tail_glow')
    for side in (-1,1):
        xa,xb=sorted((side*8.15-0.55,side*8.15+0.55))
        cube(cabin,'E90 grilă difuzor '+str(side),(xa,13.6,-14.6),(xb,13.79,-13.8),'dash')
        for i,z in enumerate((-14.42,-14.17,-13.92)):
            cube(cabin,f'E90 fantă difuzor {side} {i}',(xa+.13,13.75,z),(xb-.13,13.83,z+.08),'rubber')

    # Blocky three-section boot lid: broad central surface, stepped trailing
    # lip and shut lines that follow the tapered deck. No badge is added.
    verts=[(-14,11.8,-15.2),(14,11.8,-15.2),(-12.65,11.8,-26),(12.65,11.8,-26),
           (-14,13.35,-15.2),(14,13.35,-15.2),(-12.65,12.72,-26),(12.65,12.72,-26)]
    mesh(rear,'E90 nou portbagaj',verts,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(0,4,6,2),(1,3,7,5),(2,6,7,3)],'red')
    # Bonnet-style power-dome creases, parallel to the deck's centreline,
    # echoing the hood's nerves exactly (same x, same colour, same thickness).
    # Outer rear panel is stepped at both corners and leans gently under the deck.
    verts=[(-14,4.2,-24.8),(14,4.2,-24.8),(-12.65,4.2,-26.1),(12.65,4.2,-26.1),
           (-14,12.7,-24.8),(14,12.7,-24.8),(-12.65,12.7,-26.1),(12.65,12.7,-26.1)]
    mesh(rear,'E90 nou panou spate',verts,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'red')
    cube(rear,'E90 umbră muchie portbagaj',(-12.0,12.62,-26.22),(12.0,12.69,-26.04),'red_dark')
    cube(rear,'E90 nou bară spate',(-12.8,3.62,-26.46),(12.8,5.32,-25.86),'trim')
    # Premium M-flavoured rear: full-width L-shaped LED signature on dark
    # housings, chrome blades, M-style diffuser with quad rolled tips.
    for side in (-1,1):
        def mirrored(seq):return [(side*x,y) for x,y in seq]
        # Housing: L outline (horizontal arm + outer vertical arm).
        strip(rear,'E90 nou carcasă stop '+str(side),mirrored([(3.9,8.95),(12.55,8.95),(12.55,11.7),(10.0,11.7),(10.0,10.5),(3.9,10.5)]),-26.17,'trim')
        # Red lens inset.
        strip(rear,'E90 nou stop '+str(side),mirrored([(4.1,9.15),(12.35,9.15),(12.35,11.5),(10.2,11.5),(10.2,10.7),(4.1,10.7)]),-26.195,'tail_dark')
        # LED signature: horizontal and vertical glow bars.
        strip(rear,f'E90 nou LED stop orizontal {side}',mirrored([(4.35,9.42),(9.75,9.42),(9.75,10.32),(4.35,10.32)]),-26.225,'tail_glow')
        strip(rear,f'E90 nou LED stop vertical {side}',mirrored([(10.45,9.42),(12.1,9.42),(12.1,11.25),(10.45,11.25)]),-26.225,'tail_glow')
        # Clear reverse light on the inner horizontal arm.
        strip(rear,f'E90 nou marșarier {side}',mirrored([(4.75,9.5),(6.95,9.5),(6.95,10.15),(4.75,10.15)]),-26.235,'lamp')
        # Wrap-around signature on the rear quarter panel.
        x=side*12.64
        mesh(rear,'E90 stop lateral '+str(side),[(x,9.3,-25.45),(x,9.3,-23.4),(x,11.4,-23.4),(x,11.35,-25.45)],[(0,3,2,1)],'tail')
        mesh(rear,'E90 LED lateral '+str(side),[(x,9.68,-25.3),(x,9.68,-23.6),(x,10.02,-23.6),(x,10.02,-25.3)],[(0,3,2,1)],'tail_glow')
        mesh(rear,'E90 LED vertical lateral '+str(side),[(x,10.6,-25.35),(x,10.6,-23.6),(x,11.15,-23.6),(x,11.15,-25.35)],[(0,3,2,1)],'tail_glow')
    # Rectangular boot outline, with squared shoulders and a broad lower seam.
    for side in (-1,1):
        x=side*7.25
        cube(rear,'E90 rost portbagaj sus '+str(side),(x-.045,11.8,-26.2),(x+.045,12.15,-26.12),'red_dark')
    cube(rear,'E90 linie portbagaj sus',(-7.25,12.12,-26.18),(7.25,12.19,-26.1),'red_dark')
    # Soft shadow under the deck edge; no shelf, no lip.
    # M-style diffuser: black insert with vertical fins, quad rolled tips,
    # slim corner reflectors, red bumper core untouched.
    cube(rear,'E90 nou difuzor spate',(-10.9,3.72,-26.5),(10.9,4.85,-26.35),'trim')
    for x in (-4.4,-1.47,1.47,4.4):
        cube(rear,f'E90 nou lamelă difuzor {x}',(x-.17,3.76,-26.6),(x+.17,4.42,-26.38),'dash')
    for side in (-1,1):
        for i,x in enumerate((side*9.35,side*11.15)):
            xa,xb=sorted((x-.55,x+.55))
            cube(rear,f'E90 nou evacuare {side} {i}',(xa,4.0,-26.62),(xb,4.75,-26.4),'silver')
            cube(rear,f'E90 nou evacuare interior {side} {i}',(xa+.17,4.13,-26.68),(xb-.17,4.62,-26.58),'dash')
        xa,xb=sorted((side*11.78,side*12.48))
        cube(rear,f'E90 reflector spate {side}',(xa,3.98,-26.52),(xb,4.3,-26.44),'tail')
    # Recessed black panel behind the number plate (the E90 look).
    cube(rear,'E90 nou reces număr',(-3.62,7.28,-26.18),(3.62,9.16,-26.09),'trim')
    # Number plate on the boot face (the E90 location) with an M frame.
    cube(rear,'E90 nou ramă număr spate',(-3.3,7.42,-26.2),(3.3,9.02,-26.08),'trim')
    cube(rear,'E90 nou număr spate',(-3.0,7.56,-26.23),(3.0,8.86,-26.13),'plate_ro')
    cube(rear,'E90 nou mâner portbagaj',(-1.15,9.14,-26.19),(1.15,9.36,-26.08),'trim')

    # Dash rebuilt from scratch, one flowing assembly from the windshield
    # base to the seats. The hood's rear edge is capped by the deck itself;
    # no separate black bar exists anymore.
    def octaprism(name,cx,cy,z0,z1,r,mat):
        verts=[]
        for zz in (z0,z1):
            for i in range(8):
                a=math.pi/8+i*math.pi/4
                verts.append((cx+r*math.cos(a),cy+r*math.sin(a),zz))
        faces=[tuple(range(8)),tuple(range(15,7,-1))]+[(i,(i+1)%8,8+(i+1)%8,8+i) for i in range(8)]
        mesh(cabin,name,verts,faces,mat)
    verts=[(-12.8,14.15,10.75),(12.8,14.15,10.75),
           (-12.8,14.15,9.0),(12.8,14.15,9.0),
           (-12.8,12.4,7.25),(12.8,12.4,7.25),
           (-12.8,11.6,7.25),(12.8,11.6,7.25),
           (-12.8,11.6,10.75),(12.8,11.6,10.75)]
    faces=[(0,2,4,6,8),(1,3,5,7,9),
           (0,1,3,2),(2,3,5,4),(4,5,7,6),(6,7,9,8),(8,9,1,0)]
    mesh(cabin,'E90 nou punte bord',verts,faces,'dash')
    for i,z in enumerate((9.3,9.75,10.2)):
        cube(cabin,f'E90 nou fantă defrost {i}',(-6.3,14.15,z),(6.3,14.21,z+.28),'trim')
    cube(cabin,'E90 nou bord față',(-12,8.55,7.25),(12,12.25,8.1),'dash')
    cube(cabin,'E90 nou bord inserție',(-11.95,9.9,7.19),(11.95,11.0,7.27),'trim')
    cube(cabin,'E90 nou bandă crom bord',(-11.9,10.42,7.08),(11.9,10.72,7.22),'silver')
    cube(cabin,'E90 nou cusătură bord',(-11.9,10.8,7.08),(11.9,11.0,7.22),'seat_light')
    # Passenger side (car's right, x<0): torpedo panel and beige grip.
    cube(cabin,'E90 nou torpedou față',(-10.6,8.55,7.14),(-3.1,9.85,7.26),'trim')
    cube(cabin,'E90 nou torpedou mâner',(-10.1,9.05,7.06),(-4.7,9.4,7.20),'seat_light')
    # Centre stack: silver frame + pale glass, vents, radio with buttons.
    cube(cabin,'E90 nou ramă ecran bord',(-2.32,10.4,7.12),(2.32,11.72,7.26),'silver')
    cube(cabin,'E90 nou ecran bord',(-2.02,10.66,7.02),(2.02,11.5,7.20),'lamp_cover')
    for side,(x0,x1) in enumerate(((-2.35,-0.55),(0.55,2.35))):
        xa,xb=sorted((x0,x1))
        cube(cabin,f'E90 nou aerator bord {-1 if side==0 else 1}',(xa,9.3,7.12),(xb,9.72,7.24),'silver')
        cube(cabin,f'E90 nou aerator bord interior {-1 if side==0 else 1}',(xa+.17,9.4,7.00),(xb-.17,9.62,7.14),'dash')
    cube(cabin,'E90 nou radio bord',(-1.9,8.6,7.12),(1.9,9.15,7.24),'trim')
    for i,x in enumerate((-1.25,-0.42,0.42,1.25)):
        cube(cabin,f'E90 nou radio buton {i}',(x-.17,8.78,7.00),(x+.17,8.99,7.16),'silver')
    # Instrument binnacle and pale dials (LHD: cluster at x>0).
    cube(cabin,'E90 nou cuvăr ceasuri baza',(3.5,12.3,7.0),(8.9,12.62,8.3),'trim')
    cube(cabin,'E90 nou cuvăr ceasuri sus',(4.1,12.62,7.15),(8.3,12.8,7.9),'trim')
    for i,cx in enumerate((5.0,7.0)):
        octaprism(f'Ceas bord {i}',cx,11.55,7.04,7.17,.8,'lamp_cover')
        octaprism(f'Ceas bord butuc {i}',cx,11.55,6.96,7.12,.24,'dash')

    # The front seats are reshaped in place. Their driver/passenger cushions
    # retain attachment centres, while the reclining backrests are tapered
    # slightly at the shoulder. Rear bench objects are never visited here.
    for e in E:
        if e['type']=='cube' and e['name'].startswith('Pernă față '):
            # Slightly narrower cushions with the same attachment centre.
            e['from'][0]+=.12; e['to'][0]-=.12
            e['origin'][0]=(e['from'][0]+e['to'][0])/2
        elif e['type']=='cube' and e['name'].startswith('Susținere pernă față '):
            dx=.12 if e['name'].endswith('stânga') else -.12
            for key in ('from','to','origin'): e[key][0]+=dx
    for e in E:
        if e['type']!='mesh' or not e['name'].startswith(('Spătar față ', 'Inserție spătar față ', 'Susținere spătar față ')):continue
        pts=list(e['vertices'].values());y0=min(v[1] for v in pts);y1=max(v[1] for v in pts)
        if y1-y0<1e-6:continue
        center=sum(v[0] for v in pts)/len(pts)
        for v in pts:
            factor=(v[1]-y0)/(y1-y0)
            v[0]=center+(v[0]-center)*(1-.075*factor)
