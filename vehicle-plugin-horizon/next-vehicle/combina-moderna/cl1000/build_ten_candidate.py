#!/usr/bin/env python3
"""Build an isolated APPROXIMATE 10-display candidate from the 81-display backup.

Requires numpy/scipy. Original geometry is kept in assets/backup-81. Output
uses one native element rotation per cube. Angles and UV orientation require
Minecraft client review; it does not replace the live assets.
"""
import argparse, collections, copy, itertools, json, math, zipfile
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation

ROOT=Path(__file__).resolve().parent
ASSETS=ROOT/'assets'
BACKUP=ASSETS/'backup-81'
TEN_OUTPUT=ASSETS/'experimental-10-display'
EXACT_OUTPUT=ASSETS/'experimental-exact-hybrid'
FACES={
 'north': ((0,0,-1),(-1,0,0),(0,-1,0)), 'south':((0,0,1),(1,0,0),(0,-1,0)),
 'east':((1,0,0),(0,0,-1),(0,-1,0)), 'west':((-1,0,0),(0,0,1),(0,-1,0)),
 'up':((0,1,0),(1,0,0),(0,0,1)), 'down':((0,-1,0),(1,0,0),(0,0,-1))}

def quarter_turns():
    result=[]
    for perm in itertools.permutations(range(3)):
        for signs in itertools.product((-1,1),repeat=3):
            p=np.zeros((3,3))
            for col,row in enumerate(perm):p[row,col]=signs[col]
            if round(np.linalg.det(p))==1: result.append(p)
    return result

P_ROT=quarter_turns()
OPTIONS=[]
for axis in range(3):
    for angle in (0,-22.5,22.5,-45,45):
        n=Rotation.from_rotvec(np.eye(3)[axis]*math.radians(angle)).as_matrix()
        for p in P_ROT:OPTIONS.append((axis,angle,n,p,n@p))
YAW=np.diag([-1,1,-1])

def remap_faces(faces,p):
    result={}
    for old,face in faces.items():
        normal,u,v=(np.array(vec) for vec in FACES[old]); new_n=p@normal
        new=next(name for name,(nn,_,_) in FACES.items() if np.array_equal(new_n,nn))
        _,new_u,new_v=(np.array(vec) for vec in FACES[new])
        # Rotation of the old UV axes in the new face's coordinate system.
        pu=p@u; pv=p@v
        a,b,c,d=int(new_u@pu),int(new_u@pv),int(new_v@pu),int(new_v@pv)
        turns={(1,0,0,1):0,(0,-1,1,0):90,(-1,0,0,-1):180,(0,1,-1,0):270}
        if (a,b,c,d) not in turns:raise ValueError('Invalid UV handedness')
        value=copy.deepcopy(face)
        degrees=(value.get('rotation',0)+turns[(a,b,c,d)])%360
        if degrees:value['rotation']=degrees
        else:value.pop('rotation',None)
        result[new]=value
    return result

def build(exact_only=False):
    OUTPUT = EXACT_OUTPUT if exact_only else TEN_OUTPUT
    manifest=json.loads((BACKUP/'cl1000-cereale-manifest.json').read_text())
    with zipfile.ZipFile(BACKUP/'cl1000-cereale-parts.zip') as archive:
        files={n:archive.read(n) for n in archive.namelist()}
    OUTPUT.mkdir(parents=True, exist_ok=True)
    report={'method':('exact rotations only; retains incompatible displays' if exact_only else 'nearest native rotation with quarter-turn axis permutation, cube centre as native pivot; approximate') + '; not client verified', 'bones':{}}
    for bone in ('body','header_assembly','reel','unloading_auger','seat_driver'):
        members=[p for p in manifest['parts'] if p['bone']==bone]
        base=next(p for p in members if p['rotation_degrees_xyz']==[0,0,0])
        base_name=base['item_model'].split(':')[1];base_path=f'assets/vehicle/models/item/{base_name}.json'
        merged=json.loads(files[base_path]);merged['elements']=[]
        errors=[];worst_corner=0.;worst_name=None
        for part in members:
            name=part['item_model'].split(':')[1];path=f'assets/vehicle/models/item/{name}.json';model=json.loads(files[path])
            if model.get('render_type') != merged.get('render_type') or model['textures']!=merged['textures']:raise ValueError('Incompatible render type')
            # Minecraft item displays add a Y-180 before rendering the item.
            # The rig already has a Y-180 right rotation, so these cancel.
            # The old trial omitted the client rotation; preserve its 10-part
            # output for reproducibility but correct the exact hybrid.
            r=Rotation.from_euler('xyz',part['rotation_degrees_xyz'],degrees=True).as_matrix()
            q=r if exact_only else YAW@r@YAW
            # Prefer the identity axis permutation for geometrically equivalent
            # choices, preventing unnecessary face/UV changes on zero cubes.
            ranked=[(np.linalg.norm(q-o[4]), o) for o in OPTIONS]
            best=min(v for v,_ in ranked)
            axis,angle,n,p,approx=min((o for v,o in ranked if v < best+1e-9),
                key=lambda o:(np.linalg.norm(o[3]-np.eye(3)),abs(o[1])))
            angular=math.degrees(math.acos(np.clip((np.trace(q.T@approx)-1)/2,-1,1)))
            if exact_only and np.linalg.norm(q-approx) > 1e-7:
                continue
            for element in model['elements']:
                if 'rotation' in element:raise ValueError('Unexpected nested rotation')
                lo=np.array(element['from'])-8;hi=np.array(element['to'])-8
                center=(lo+hi)/2
                # Apply exact axis permutation P, and use the transformed cube center
                # as its own native pivot. Orientation is still approximated.
                points=np.array([p@np.array(x) for x in itertools.product(*zip(lo-center,hi-center))])
                pivot=q@center+8
                low=points.min(axis=0)+pivot; high=points.max(axis=0)+pivot
                if min(low)<-16-1e-6 or max(high)>32+1e-6 or min(pivot)<-16-1e-6 or max(pivot)>32+1e-6:
                    raise ValueError(f'Out of vanilla bounds {name}: {low}, {high}, pivot {pivot}')
                result={'from':[round(float(v),7) for v in low], 'to':[round(float(v),7) for v in high],
                        'faces':remap_faces(element['faces'],p)}
                if angle:result['rotation']={'origin':[round(float(v),7) for v in pivot], 'axis':'xyz'[axis],'angle':angle,'rescale':False}
                merged['elements'].append(result)
                extent=(hi-lo)/2
                diff=max(np.linalg.norm((q-approx)@np.array(c)) for c in itertools.product(*zip(-extent,extent)))
                # Models scaled by 8*1.10 then divided by 16 by the renderer.
                if diff>worst_corner:worst_corner=diff;worst_name=name
                errors.append(angular)
            if part is not base:
                del files[path];del files[f'assets/vehicle/items/{name}.json'];manifest['parts'].remove(part)
        base['element_count']=len(merged['elements']); files[base_path]=json.dumps(merged,separators=(',',':')).encode()
        report['bones'][bone]={'old_displays':len(members),'new_displays':sum(p['bone']==bone for p in manifest['parts']),'cubes_merged':len(errors),
            'max_angular_error_degrees':round(max(errors),4),'max_corner_error_blocks':round(worst_corner*8*1.1/16,4),
            'worst_part':worst_name}
    report['display_count']=len(manifest['parts']);report['cubes']=sum(p['element_count'] for p in manifest['parts'])
    manifest['notes'] += (' Exact-rotation hybrid candidate' if exact_only else ' APPROXIMATE experimental candidate') + '; reference asset backup-81; client verification required.'
    out=OUTPUT/'cl1000-cereale-parts.zip'
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as archive:
        for name,content in sorted(files.items()):
            info=zipfile.ZipInfo(name,(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;archive.writestr(info,content)
    (OUTPUT/'cl1000-cereale-manifest.json').write_text(json.dumps(manifest,separators=(',',':'))+'\n')
    (OUTPUT/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exact-only', action='store_true', help='retain parts that cannot be converted exactly')
    build(parser.parse_args().exact_only)
