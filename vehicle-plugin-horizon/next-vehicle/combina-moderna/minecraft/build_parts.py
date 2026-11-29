#!/usr/bin/env python3
"""Export a Blockbench free model to a Minecraft 1.21.4 item-model parts pack.

Cuboid rotations are carried by external display transforms rather than being
rounded to Minecraft's five allowed element angles. This pack is NOT a rig;
consume the manifest to create and animate displays, and profile in-game.
"""
import argparse, base64, hashlib, io, json, math, zipfile
from collections import defaultdict
from pathlib import Path

FACES=('north','south','east','west','up','down')
SCALE=8.0  # model coordinates / 8; display scale 8 restores authored size

def compact(x):return json.dumps(x,separators=(',',':'),ensure_ascii=False).encode()

def inverse_rotate(v, angles):
    # Invert Blockbench/Three Euler ZYX: undo Z, then Y, then X.
    x,y,z=v; a,b,c=(math.radians(-float(n)) for n in angles)
    x,y=x*math.cos(c)-y*math.sin(c),x*math.sin(c)+y*math.cos(c)
    x,z=x*math.cos(b)+z*math.sin(b),-x*math.sin(b)+z*math.cos(b)
    y,z=y*math.cos(a)-z*math.sin(a),y*math.sin(a)+z*math.cos(a)
    return (x,y,z)
def export(source,variant,compact_wheels=False,compact_bones=False):
    data=json.loads(source.read_text()); groups={x['uuid']:x for x in data['groups']};elements={x['uuid']:x for x in data['elements']}
    if len(groups)!=len(data['groups']) or len(elements)!=len(data['elements']):raise ValueError('Duplicate UUIDs')
    files={};textures={}
    for i,t in enumerate(data['textures']):
        src=t.get('source','');prefix='data:image/png;base64,'
        if not src.startswith(prefix):raise ValueError('Only embedded PNG textures supported: '+t.get('name','?'))
        img=base64.b64decode(src[len(prefix):],validate=True)
        if not img.startswith(b'\x89PNG\r\n\x1a\n'):raise ValueError('Invalid PNG')
        key=f't{i}'; textures[key]=f'vehicle:item/combina/{variant}/{key}';files[f'assets/vehicle/textures/item/combina/{variant}/{key}.png']=img
    records=[];bones=[];index=0
    def visit(node,parent):
        nonlocal index
        g=groups[node['uuid']];name=g['name']; origin=g.get('origin',[0,0,0]);rotation=g.get('rotation',[0,0,0]);
        if any(not math.isfinite(float(v)) for v in origin+rotation):raise ValueError('non-finite group transform')
        bones.append({'name':name,'uuid':g['uuid'],'parent':parent,'origin':origin,'rotation_degrees_xyz':rotation})
        batches=defaultdict(list)
        for child in node.get('children',[]):
            if isinstance(child,dict):continue
            e=elements[child]
            if not e.get('export',True) or not e.get('visibility',True):continue
            if e.get('type','cube')!='cube':raise ValueError('Only cubes are supported')
            rot=e.get('rotation',[0,0,0]);pivot=e.get('origin',[(a+b)/2 for a,b in zip(e['from'],e['to'])]) if any(rot) else origin
            # Rebase each rotation pivot to the bone origin without altering the
            # final geometry: q' = q + (R^-1 - I) * (pivot - origin).
            # Cubes sharing a rotation can then share one ItemDisplay.
            delta=[pivot[i]-origin[i] for i in range(3)]
            inv=inverse_rotate(delta,rot)
            shift=[inv[i]-delta[i] for i in range(3)]
            batches[tuple(rot)].append((e,shift))
        for rot,items in batches.items():
            pivot=origin
            model_elements=[]
            for e,shift in items:
                low=[8+(e['from'][i]+shift[i]-pivot[i])/SCALE for i in range(3)];high=[8+(e['to'][i]+shift[i]-pivot[i])/SCALE for i in range(3)]
                if any(not math.isfinite(v) or v < -16 or v > 32 for v in low+high):raise ValueError('Coordinate outside vanilla model limits: '+e.get('name','?'))
                if any(a>=b for a,b in zip(low,high)):raise ValueError('Empty cuboid')
                faces={}
                for face in FACES:
                    f=e.get('faces',{}).get(face)
                    if not f or f.get('texture') is None:continue
                    ti=f['texture']
                    if not isinstance(ti,int) or ti<0 or ti>=len(textures):raise ValueError('Unsupported face texture')
                    entry={'texture':'#t'+str(ti),'uv':f.get('uv',[0,0,16,16])}
                    if f.get('rotation',0):entry['rotation']=f['rotation']
                    faces[face]=entry
                if faces:model_elements.append({'from':low,'to':high,'faces':faces})
            if not model_elements:continue
            item=f'combina_{variant}_{index:04d}';index+=1
            model={'textures':textures,'elements':model_elements,'display':{'fixed':{'rotation':[0,0,0],'translation':[0,0,0],'scale':[1,1,1]}}}
            # Source glass has alpha; a translucent item render type is needed.
            if any(any(face['texture']=='#t'+str(i) for face in e['faces'].values()) for e in model_elements for i,t in enumerate(data['textures']) if t['name'].startswith('sticla_')):model['render_type']='minecraft:translucent'
            files[f'assets/vehicle/models/item/{item}.json']=compact(model)
            files[f'assets/vehicle/items/{item}.json']=compact({'model':{'type':'minecraft:model','model':'vehicle:item/'+item}})
            records.append({'item_model':'vehicle:'+item,'bone':name,'bone_uuid':g['uuid'],'pivot':pivot,'rotation_degrees_xyz':rot,'display_scale':SCALE,'element_count':len(model_elements)})
        for child in node.get('children',[]):
            if isinstance(child,dict):visit(child,g['uuid'])
    for n in data['outliner']:
        if not isinstance(n,dict):raise ValueError('Root-level loose element unsupported')
        visit(n,None)
    if compact_wheels:
        # ItemDisplay's right-hand Y-180 compensation conjugates X rotations:
        # Rx(a)*Y180 == Y180*Rx(-a). Native per-element rotation around the
        # bone pivot therefore replaces separate rotated displays without
        # changing the wheel geometry or its steering/spin hierarchy.
        for bone in ('wheel_fl','wheel_fr','wheel_rl','wheel_rr'):
            members=[p for p in records if p['bone']==bone]
            if len(members)!=5:raise ValueError('Unexpected wheel batching: '+bone)
            base=next((p for p in members if tuple(p['rotation_degrees_xyz'])==(0,0,0)),None)
            if base is None:raise ValueError('Missing unrotated wheel batch')
            base_name=base['item_model'].split(':',1)[1]
            model_path=f'assets/vehicle/models/item/{base_name}.json'
            merged=json.loads(files[model_path]); merged['elements']=[]
            for part in members:
                angle,y,z=part['rotation_degrees_xyz']
                if y or z or angle not in (0,-45,-22.5,22.5,45):raise ValueError('Unexpected wheel rotation')
                name=part['item_model'].split(':',1)[1];path=f'assets/vehicle/models/item/{name}.json'
                model=json.loads(files[path])
                if model.get('render_type') != merged.get('render_type') or model['textures']!=merged['textures']:
                    raise ValueError('Wheel rendering incompatibility')
                for element in model['elements']:
                    if angle:
                        element['rotation']={'origin':[8,8,8], 'axis':'x', 'angle':-angle, 'rescale':False}
                    merged['elements'].append(element)
                if part is not base:
                    del files[path];del files[f'assets/vehicle/items/{name}.json'];records.remove(part)
            base['element_count']=len(merged['elements'])
            files[model_path]=compact(merged)
    if compact_bones:
        # Merge into the unrotated batch only where vanilla can express the
        # exact rotation per element. Keep transparency/render types separate.
        # Each bone remains independent, so animated pivots are unchanged.
        for bone in ('body','header_assembly','reel','seat_driver','unloading_auger'):
            members=[p for p in records if p['bone']==bone]
            base=next((p for p in members if tuple(p['rotation_degrees_xyz'])==(0,0,0)),None)
            if base is None:continue
            name=base['item_model'].split(':',1)[1]
            path=f'assets/vehicle/models/item/{name}.json'
            merged=json.loads(files[path])
            for part in list(members):
                if part is base:continue
                angles=part['rotation_degrees_xyz']
                nonzero=[(i,a) for i,a in enumerate(angles) if a]
                if len(nonzero)!=1 or abs(nonzero[0][1]) not in (22.5,45):continue
                axis, angle=nonzero[0]; axis='xyz'[axis]
                source_item=part['item_model'].split(':',1)[1]
                source_path=f'assets/vehicle/models/item/{source_item}.json'
                model=json.loads(files[source_path])
                if model.get('render_type')!=merged.get('render_type') or model['textures']!=merged['textures']:continue
                for element in model['elements']:
                    if 'rotation' in element:raise ValueError('Nested native element rotation')
                    # Y180 * R_y(a) == R_y(a) * Y180, but it reverses X/Z.
                    element['rotation']={'origin':[8,8,8],'axis':axis,
                                         'angle':angle if axis=='y' else -angle,'rescale':False}
                    merged['elements'].append(element)
                del files[source_path];del files[f'assets/vehicle/items/{source_item}.json'];records.remove(part)
            base['element_count']=len(merged['elements'])
            files[path]=compact(merged)
    files['pack.mcmeta']=compact({'pack':{'pack_format':46,'description':'Horizon combina: modele experimentale, necesita rig Paper'}})
    manifest={'format':1,'source':source.name,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'variant':variant,'unit':'1/16 block','axes':'front -Z, up +Y','model_scale_divisor':SCALE,'notes':'Experimental assets only; needs ItemDisplay rig and in-game verification. Apply bone hierarchy then part pivot/rotation with Blockbench XYZ Euler order ZYX; use FIXED item display and uniform display_scale.', 'bones':bones,'parts':records}
    return files,manifest

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('source',type=Path);ap.add_argument('--variant',choices=('cereale','porumb'),required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--manifest',type=Path,required=True);ap.add_argument('--compact-wheels',action='store_true');ap.add_argument('--compact-bones',action='store_true');a=ap.parse_args()
    if a.source.resolve() in (a.output.resolve(),a.manifest.resolve()) or a.output.resolve()==a.manifest.resolve():ap.error('Input and outputs must be different')
    files,manifest=export(a.source,a.variant,a.compact_wheels,a.compact_bones);a.output.parent.mkdir(parents=True,exist_ok=True);a.manifest.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(a.output,'w',zipfile.ZIP_DEFLATED) as z:
        for name,content in sorted(files.items()):
            zi=zipfile.ZipInfo(name,(1980,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;z.writestr(zi,content)
    a.manifest.write_bytes(compact(manifest)+b'\n')
    print(f"{a.variant}: {len(manifest['parts'])} display parts, {sum(p['element_count'] for p in manifest['parts'])} cubes; {a.output}")
if __name__=='__main__':main()
