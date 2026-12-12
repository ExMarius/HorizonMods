#!/usr/bin/env python3
"""Experimental E90 planar-face compiler. No rig, no installable pack.

Faces are triangulated and baked into transparent rectangular textures, then
batched by plane orientation. This preserves arbitrary free-model mesh shapes
without one ItemDisplay per polygon, but the output still needs a Paper rig
and visual validation. It is deliberately not an installable resource pack.
Requires Pillow (pip install Pillow).
"""
import argparse
import base64
import collections
import hashlib
import io
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw


def dilate_edges(image, iterations=4):
    """Bleed opaque colors into transparent texels, keeping alpha=0.

    ItemDisplay textures are sampled with filtering at distance; without this,
    the RGB held by transparent texels (black) bleeds across plate borders and
    draws visible gridlines over large flat paint surfaces.
    """
    pixels = image.load()
    width, height = image.size
    for _ in range(iterations):
        updates = []
        for y in range(height):
            for x in range(width):
                if pixels[x, y][3] != 0:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < width and 0 <= ny < height and pixels[nx, ny][3] > 0:
                        r, g, b = pixels[nx, ny][:3]
                        updates.append((x, y, r, g, b))
                        break
        if not updates:
            break
        for x, y, r, g, b in updates:
            pixels[x, y] = (r, g, b, 0)
    return image

from audit_integrare_e90 import MODEL
from compile_e90_cuburi import WIDTH, HEIGHT, LENGTH, WHEEL_RADIUS, PACK_SCALE


def dot(a, b): return sum(x*y for x, y in zip(a, b))
def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def normalize(a):
    length = math.sqrt(dot(a, a))
    if length < 1e-9: raise ValueError('zero basis vector')
    return tuple(v/length for v in a)


# Plane-batch clustering. Faces are projected onto up to 128-instance textured
# plates; each plate in a batch shares one (u, v, normal) frame. Body plates
# are grouped greedily with a small out-of-plane sag tolerance (at most
# 0.15 model units, about 1 cm end-to-end; sub-pixel at game distance) so
# near-coplanar neighbours share a display. Wheel
# batches keep exact matching: the wheels spin constantly and must stay crisp.
BODY_SAG = 0.15
AXIS_LIMIT = 0.01


def raw_normal(vertices):
    origin = vertices[0]
    for a, b in zip(vertices[1:], vertices[2:]):
        u = [a[i] - origin[i] for i in range(3)]
        v = [b[i] - origin[i] for i in range(3)]
        n = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
        length = math.sqrt(sum(t * t for t in n))
        if length > 1e-8:
            n = [t / length for t in n]
            for value in n:
                if abs(value) > 1e-5:
                    if value < 0: n = [-t for t in n]
                    break
            return tuple(n)
    return None


def frame(n):
    ref = (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0)
    u = normalize(cross(ref, n))
    v = cross(n, u)
    return u, v, n


def project(tri, u, v, n):
    xyz = [(dot(p, u), dot(p, v), dot(p, n)) for p in tri]
    lo = [min(p[i] for p in xyz) for i in range(3)]
    hi = [max(p[i] for p in xyz) for i in range(3)]
    return xyz, lo, hi


def compile_meshes(output, data, flatten_discs=False, flatten_spokes=False, flatten_trim=False):
    output = Path(output)
    if output.exists() and any(output.iterdir()): raise ValueError('Output must be empty')
    models = output / 'assets/horizonvehicles/models/item'
    items = output / 'assets/horizonvehicles/items'
    images = output / 'assets/horizonvehicles/textures/item'
    for path in (models, items, images): path.mkdir(parents=True, exist_ok=True)
    tex = {str(t['id']): Image.open(io.BytesIO(base64.b64decode(t['source'].split(',',1)[1]))).convert('RGBA') for t in data['textures']}
    elements = {e['uuid']:e for e in data['elements']}
    groups = {g['uuid']:g for g in data['groups']}
    batches = collections.OrderedDict()
    body_clusters = []
    source_faces = triangles = skipped = flattened_edges = flattened_spoke_edges = flattened_trim_edges = 0
    texture_cache = {}
    for node in data['outliner']:
        group = groups[node['uuid']]
        is_wheel = group['name'].startswith('Roată ')
        category = group['name'] if is_wheel else 'body'
        scale = (WIDTH, WHEEL_RADIUS, WHEEL_RADIUS) if is_wheel else (WIDTH, HEIGHT, LENGTH)
        # The wheel's local origin must later be placed at the preview-scaled axle centre.
        center = group['origin'] if is_wheel else (0, 0, 0)
        for child in node['children']:
            if not isinstance(child, str): raise ValueError('Nested groups are not supported')
            e = elements[child]
            if e['type'] != 'mesh': continue
            if any(abs(v)>1e-9 for v in e.get('rotation',[0,0,0])): raise ValueError('Rotated mesh: '+e['name'])
            for face in e['faces'].values():
                source_faces += 1
                refs = face['vertices']
                # Thin lights/instrument discs have tiny extruded side walls.
                # Optional optimization omits only these walls, keeping both
                # circular caps and all other body geometry unchanged.
                if flatten_discs and e['name'].startswith(('Far inel ', 'Far lentilă ', 'Ceas bord ')):
                    zs = [e['vertices'][r][2] for r in refs]
                    if max(zs) - min(zs) > 1e-8:
                        flattened_edges += 1
                        continue
                # Each raised spoke is only .08 model units thick along X.
                # Optional simplification retains its two large side-facing
                # polygons and removes only those very thin edge faces.
                # Optional non-structural trims: retain both caps, omit only
                # tiny extrusion edges (at most .21 source units on Z).
                if flatten_trim and e['name'].startswith(('Lentilă far E90 ', 'Carcasă far ', 'Rinichi ramă ', 'Rinichi interior ', 'Ramă oglindă ', 'Suprafață oglindă ')):
                    allz = [point[2] for point in e['vertices'].values()]
                    if max(allz)-min(allz) > .211: raise ValueError('Unexpected decorative trim depth')
                    zs = [e['vertices'][r][2] for r in refs]
                    if max(zs)-min(zs) > 1e-8:
                        flattened_trim_edges += 1
                        continue
                if flatten_spokes and e['name'].startswith('Spiță '):
                    xs = [e['vertices'][r][0] for r in refs]
                    if max(xs)-min(xs) > 1e-8:
                        flattened_spoke_edges += 1
                        continue
                if len(refs) < 3: raise ValueError('Invalid face '+e['name'])
                if len({tuple(face['uv'][r]) for r in refs}) != 1: raise ValueError('Nonconstant mesh UV requires a textured baker: '+e['name'])
                texture = tex[str(face['texture'])]
                u0,v0=face['uv'][refs[0]]
                color=texture.getpixel((min(texture.width-1,max(0,int(u0*texture.width/16))),min(texture.height-1,max(0,int(v0*texture.height/16)))))
                pts = [tuple((e['vertices'][r][i]-center[i])*scale[i] for i in range(3)) for r in refs]
                # Fan triangulation handles non-planar faces without flattening.
                for k in range(1,len(pts)-1):
                    tri=[pts[0],pts[k],pts[k+1]]
                    raw=raw_normal(tri)
                    if raw is None: skipped += 1; continue
                    if category == 'body':
                        batch = None
                        for cluster in body_clusters:
                            xyz, lo, hi = project(tri, cluster['u'], cluster['v'], cluster['normal'])
                            if hi[2]-lo[2] <= BODY_SAG:
                                batch = (cluster, xyz, lo, hi); break
                        if batch is None:
                            u, v, n = frame(raw)
                            cluster = {'u': u, 'v': v, 'normal': n, 'elements': [], 'textures': {}}
                            body_clusters.append(cluster)
                            xyz, lo, hi = project(tri, u, v, n)
                            batch = (cluster, xyz, lo, hi)
                        cluster, xyz, lo, hi = batch
                        u, v, n = cluster['u'], cluster['v'], cluster['normal']
                    else:
                        key = tuple(round(t, 4) for t in raw)
                        u, v, n = frame(normalize(key))
                        xyz, lo, hi = project(tri, u, v, n)
                        if hi[2]-lo[2] > AXIS_LIMIT: raise ValueError('Plane precision loss')
                        cluster = batches.setdefault((category, key), {'u': u, 'v': v, 'normal': n, 'elements': [], 'textures': {}})
                    if hi[0]-lo[0]<1e-8 or hi[1]-lo[1]<1e-8: skipped+=1;continue
                    # Coplanarity fix: all plates of a batch are zero-thickness
                    # along their normal. Keep every plate exactly coplanar with
                    # the batch plane; otherwise plates sit at per-triangle
                    # centroid depths and their transparent edges read as gridlines.
                    plane_depth = cluster.get('depth')
                    if plane_depth is None:
                        plane_depth = sum(p[2] for p in xyz) / len(xyz)
                        cluster['depth'] = plane_depth
                    xyz = [(p[0], p[1], plane_depth) for p in xyz]
                    lo = [lo[0], lo[1], plane_depth]
                    hi = [hi[0], hi[1], plane_depth]
                    # 64px mask; draw polygon with nearest-neighbor pixel-art edges.
                    points=[((p[0]-lo[0])/(hi[0]-lo[0])*63,(hi[1]-p[1])/(hi[1]-lo[1])*63) for p in xyz]
                    image=Image.new('RGBA',(64,64),(0,0,0,0));ImageDraw.Draw(image).polygon(points,fill=color)
                    image=dilate_edges(image);
                    raw_bytes=image.tobytes();digest=hashlib.sha256(raw_bytes).hexdigest()[:24]
                    if digest not in texture_cache:
                        filename='e90_mesh_'+digest;image.save(images/(filename+'.png'));texture_cache[digest]=filename
                    name=texture_cache[digest]
                    mid=sum(p[2] for p in xyz)/3
                    a=[8+PACK_SCALE*lo[0],8+PACK_SCALE*lo[1],8+PACK_SCALE*mid]
                    b=[8+PACK_SCALE*hi[0],8+PACK_SCALE*hi[1],8+PACK_SCALE*mid]
                    if any(not -16<=p<=32 for p in a+b): raise ValueError('Projected face outside vanilla model bounds: '+e['name'])
                    # Both sides render, as Blockbench preview uses double-sided materials.
                    target = cluster
                    target['elements'].append({'from':a,'to':b,'faces':{'south':{'uv':[0,0,16,16],'texture':'#'+name},'north':{'uv':[16,0,0,16],'texture':'#'+name}}})
                    target['textures'][name]='horizonvehicles:item/'+name
                    triangles+=1
    result=[]
    emission = [('body', cluster) for cluster in body_clusters] + [(key[0], batch) for key, batch in batches.items()]
    for category, batch in emission:
        for start in range(0,len(batch['elements']),128):
            name='e90_experimental_mesh_%03d'%len(result)
            els=batch['elements'][start:start+128]
            (models/(name+'.json')).write_text(json.dumps({'textures':batch['textures'],'elements':els},separators=(',',':')))
            (items/(name+'.json')).write_text(json.dumps({'model':{'type':'minecraft:model','model':'horizonvehicles:item/'+name}}))
            result.append({'item_model':'horizonvehicles:'+name,'category':category,'u':batch['u'],'v':batch['v'],'normal':batch['normal'],'elements':len(els)})
    manifest={'status':'INCOMPLETE - not installable or playable', 'source_faces':source_faces,'triangles':triangles,'degenerate_triangles':skipped,'textures':len(texture_cache),'flattened_disc_edge_faces':flattened_edges,'flattened_spoke_edge_faces':flattened_spoke_edges,'flattened_trim_edge_faces':flattened_trim_edges,'parts':result,'pack_scale':PACK_SCALE,
              'note':'Plane-basis transforms, wheel pivots and game rig are not implemented. No pack.mcmeta is emitted.'}
    (output/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
    return manifest


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('output',type=Path);parser.add_argument('--flatten-discs',action='store_true',help='Experimental: remove only thin circular light/instrument edge faces');parser.add_argument('--flatten-spokes',action='store_true',help='Experimental: remove thin wheel spoke edge faces');parser.add_argument('--flatten-trim',action='store_true',help='Experimental: remove thin decorative trim edge faces');args=parser.parse_args()
    result=compile_meshes(args.output,json.loads(MODEL.read_text()),flatten_discs=args.flatten_discs,flatten_spokes=args.flatten_spokes,flatten_trim=args.flatten_trim)
    print('INCOMPLETE:',result['source_faces'],'faces,',result['triangles'],'triangles,',len(result['parts']),'orientation batches,',result['textures'],'baked textures')
