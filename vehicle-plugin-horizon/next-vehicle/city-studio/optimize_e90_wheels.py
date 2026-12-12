#!/usr/bin/env python3
"""Experimental wheel batching using legal vanilla element rotations.

Combines the eight tire circumference plane batches into one model per wheel
using a shared 11.25-degree display rotation and per-element +/-22.5/45-degree
rotations. Axial faces remain a second model. No installer or rig is provided.
The result needs a Minecraft client check for culling, UV and animation.
"""
import argparse
import hashlib
import json
import math
import shutil
from pathlib import Path
from PIL import Image

DISPLAY_ANGLE = 11.25
LEGAL = (0.0, -22.5, 22.5, -45.0, 45.0)


def rx(v, degrees):
    a = math.radians(degrees); c, s = math.cos(a), math.sin(a)
    return (v[0], c*v[1]-s*v[2], s*v[1]+c*v[2])


def choose(normal):
    # Models have both sides, so normals n and -n are equivalent.
    for base, normal_base in [('z', (0,0,1)), ('y', (0,1,0))]:
        for angle in LEGAL:
            actual = rx(normal_base, DISPLAY_ANGLE + angle)
            dot = sum(a*b for a,b in zip(actual, normal))
            if abs(abs(dot)-1) < 1e-7: return base, angle
    raise ValueError('Unsupported tire normal: '+str(normal))


def optimize(source, destination):
    source, destination = Path(source), Path(destination)
    if destination.exists(): raise ValueError('Output must not exist')
    manifest = json.loads((source/'manifest.json').read_text())
    if manifest.get('flattened_spoke_edge_faces') != 160:
        raise ValueError('Expected the candidate with thin spoke edges flattened')
    shutil.copytree(source, destination)
    modeldir = destination/'assets/horizonvehicles/models/item'
    itemdir = destination/'assets/horizonvehicles/items'
    texdir = destination/'assets/horizonvehicles/textures/item'
    remaining=[]; circumference={}; removed=[]
    for part in manifest['parts']:
        n=part['normal']; category=part['category']
        if not category.startswith('Roată ') or abs(n[0]) > .00001:
            remaining.append(part);continue
        base,angle=choose(n)
        batch=circumference.setdefault(category,{'elements':[],'textures':{}})
        name=part['item_model'].split(':')[1]
        model=json.loads((modeldir/(name+'.json')).read_text())
        for element in model['elements']:
            original_name=element['faces']['south']['texture'][1:]
            original=Image.open(texdir/(original_name+'.png')).convert('RGBA')
            lo=element['from']; hi=element['to']; u,v,normal=part['u'],part['v'],part['normal']
            def to_world(px,py):
                # Projection stored coordinates in model units around 8.
                q=(lo[0]+(hi[0]-lo[0])*px, hi[1]-(hi[1]-lo[1])*py, lo[2])
                return tuple(sum((q[j]-8)*basis[j][i] for j in range(3)) for i in range(3) for basis in [(u,v,normal)])
            def local(px,py): return rx(to_world(px,py), -(DISPLAY_ANGLE+angle))
            corners=[local(x,y) for x,y in ((0,0),(1,0),(0,1),(1,1))]
            plane_axis=2 if base=='z' else 1
            if max(c[plane_axis] for c in corners)-min(c[plane_axis] for c in corners)>0.0002:
                raise ValueError('Converted face is not planar')
            ix,iy=0,(1 if base=='z' else 2)
            xmin,xmax=min(p[ix] for p in corners),max(p[ix] for p in corners)
            ymin,ymax=min(p[iy] for p in corners),max(p[iy] for p in corners)
            if min(xmax-xmin,ymax-ymin)<1e-8: raise ValueError('Empty plane')
            # Texture map inverse: destination normalized x/y -> source normalized u/v.
            def src_coords(nx,ny):
                q=[0.,0.,0.];q[ix]=xmin+(xmax-xmin)*nx;q[iy]=ymax-(ymax-ymin)*ny;q[plane_axis]=sum(p[plane_axis] for p in corners)/4
                world=rx(q,DISPLAY_ANGLE+angle)
                sx=(sum(world[i]*u[i] for i in range(3))-(lo[0]-8))/(hi[0]-lo[0])
                sy=((hi[1]-8)-sum(world[i]*v[i] for i in range(3)))/(hi[1]-lo[1])
                return sx,sy
            p0,p1,p2=src_coords(0,0),src_coords(1,0),src_coords(0,1)
            # PIL AFFINE maps output pixel coords to input pixel coords.
            # Normalized source deltas scale by src_size/out_size per output
            # pixel; offsets scale by src_size. BICUBIC (AFFINE has no LANCZOS)
            # keeps the anti-aliased edges from the 256px mesh masks.
            out_size = 64
            sx, sy = original.width / out_size, original.height / out_size
            coeff=((p1[0]-p0[0])*sx,(p2[0]-p0[0])*sx,p0[0]*original.width,
                   (p1[1]-p0[1])*sy,(p2[1]-p0[1])*sy,p0[1]*original.height)
            image=original.transform((out_size,out_size),Image.Transform.AFFINE,coeff,resample=Image.Resampling.BICUBIC)
            digest=hashlib.sha256(image.tobytes()).hexdigest()[:24]; tex='e90_wheel_optimized_'+digest
            image.save(texdir/(tex+'.png'));batch['textures'][tex]='horizonvehicles:item/'+tex
            low=[8+min(p[i] for p in corners) for i in range(3)]; high=[8+max(p[i] for p in corners) for i in range(3)]
            coord=(low[plane_axis]+high[plane_axis])/2;low[plane_axis]=high[plane_axis]=coord
            if any(not -16<=q<=32 for q in low+high):raise ValueError('outside model bounds')
            side1,side2=('south','north') if base=='z' else ('up','down')
            e={'from':low,'to':high,'faces':{side1:{'uv':[0,0,16,16],'texture':'#'+tex},side2:{'uv':[16,0,0,16],'texture':'#'+tex}}}
            if angle:e['rotation']={'origin':[8,8,8],'axis':'x','angle':angle}
            batch['elements'].append(e)
        removed.append(name)
    for index,(category,batch) in enumerate(sorted(circumference.items())):
        if len(batch['elements'])>128:raise ValueError('Wheel part exceeds tested batch size')
        name='e90_experimental_wheel_curved_%02d'%index
        (modeldir/(name+'.json')).write_text(json.dumps(batch,separators=(',',':')))
        (itemdir/(name+'.json')).write_text(json.dumps({'model':{'type':'minecraft:model','model':'horizonvehicles:item/'+name}}))
        remaining.append({'item_model':'horizonvehicles:'+name,'category':category,'display_x_degrees':DISPLAY_ANGLE,'elements':len(batch['elements'])})
    for name in removed:
        (modeldir/(name+'.json')).unlink();(itemdir/(name+'.json')).unlink()
    manifest['parts']=remaining
    manifest['wheel_optimization']='Experimental: shared 11.25 degree X display rotation, legal element rotations; check UV/culling in Minecraft.'
    (destination/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
    return manifest


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('destination',type=Path);a=p.parse_args()
    result=optimize(a.source,a.destination)
    print('INCOMPLETE:',len(result['parts']),'mesh batches; no rig or pack install')
