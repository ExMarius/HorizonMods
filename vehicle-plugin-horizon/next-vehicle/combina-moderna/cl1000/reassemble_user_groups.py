#!/usr/bin/env python3
"""Reassemble the user's exploded CL1000 groups using original exact geometry.

The exploded file supplies membership, not positions. Mesh vertex IDs identify
original objects even when Blockbench changed object/group UUIDs and names.
The 17 absent steering-wheel objects are copied from the approved original.
No source asset is modified. Outputs are Blockbench work files, not game packs.
"""
import argparse, collections, copy, hashlib, json, uuid, zipfile
from pathlib import Path

NAMESPACE=uuid.UUID('c9f15c74-81d5-488c-88c4-952f5c98bd65')

def model_digest(data):
    return hashlib.sha256(data).hexdigest()

def piece_paths(model):
    groups={g['uuid']:g for g in model['groups']}
    paths={}
    def visit(node,path):
        if isinstance(node,str):
            if node in paths: raise ValueError('Element repeated in outliner: '+node)
            paths[node]=path;return
        g=groups[node['uuid']]
        path=path+(g,)
        for child in node.get('children',[]):visit(child,path)
    for n in model['outliner']:visit(n,())
    if set(paths)!={e['uuid'] for e in model['elements']}:raise ValueError('Unreachable or missing element')
    return paths

def build(original, user):
    original_elements={e['uuid']:e for e in original['elements']}
    user_elements={e['uuid']:e for e in user['elements']}
    if len(original_elements)!=len(original['elements']) or len(user_elements)!=len(user['elements']):raise ValueError('Duplicate element UUID')
    orig_paths=piece_paths(original); user_paths=piece_paths(user)
    # User's copies retain vertex IDs even when the object itself is renamed.
    def signature(e):
        ids=tuple(sorted(e.get('vertices',{})))
        if len(ids)!=8:raise ValueError('Unexpected geometry: '+e.get('name','?'))
        return ids
    by_signature={}
    for e in original['elements']:
        sig=signature(e)
        if sig in by_signature:raise ValueError('Ambiguous original vertex IDs')
        by_signature[sig]=e
    membership={}; user_names={}
    for e in user['elements']:
        match=by_signature.get(signature(e))
        if match is None:raise ValueError('User mesh does not match original: '+e.get('name','?'))
        original_id=match['uuid']
        if original_id in membership:raise ValueError('Original element duplicated in user model')
        if e['vertices']!=match['vertices'] or e['faces']!=match['faces']:
            raise ValueError('User changed mesh or UV; cannot silently discard: '+e.get('name','?'))
        top=user_paths[e['uuid']][0]['name']
        membership[original_id]=top;user_names[original_id]=e['name']
    missing=set(original_elements)-set(membership)
    for eid in missing:
        if not any(g['name']=='STEERINGWHEEL_56' for g in orig_paths[eid]):
            raise ValueError('Missing element is not in steering wheel: '+original_elements[eid]['name'])
        membership[eid]='volan_restituit'
    if len(missing)!=17:raise ValueError('Unexpected missing steering wheel count')
    order=[]
    for root in user['outliner']:
        name=next(g['name'] for g in user['groups'] if g['uuid']==root['uuid'])
        if name in order:raise ValueError('Duplicate top-level group name')
        order.append(name)
    order.append('volan_restituit')
    if set(membership.values())!=set(order):raise ValueError('Unexpected user group')
    # Each output branch is a pruned copy of the original hierarchy. Reusing
    # all transforms exactly preserves every element's local-to-world matrix.
    groups_by_id={g['uuid']:g for g in original['groups']}
    groups=[];outliner=[]
    def clone_node(node,category):
        if isinstance(node,str):return node if membership[node]==category else None
        children=[v for child in node.get('children',[]) if (v:=clone_node(child,category)) is not None]
        if not children:return None
        old=groups_by_id[node['uuid']];g=copy.deepcopy(old)
        g['uuid']=str(uuid.uuid5(NAMESPACE,category+':'+old['uuid']))
        groups.append(g)
        return {'uuid':g['uuid'],'children':children}
    for category in order:
        ident=str(uuid.uuid5(NAMESPACE,'root:'+category))
        groups.append({'name':category,'uuid':ident,'origin':[0,0,0],'rotation':[0,0,0],'export':True,'visibility':True})
        nodes=[v for n in original['outliner'] if (v:=clone_node(n,category)) is not None]
        outliner.append({'uuid':ident,'children':nodes})
    result=copy.deepcopy(original)
    result.update({'name':'CL1000 reasamblat - grupe utilizator', 'groups':groups, 'outliner':outliner})
    # Structural equivalence proves the entire authored transform hierarchy is
    # untouched, not only its bounding box. UUIDs change only for cloned groups.
    rebuilt_paths=piece_paths(result)
    for eid,old_path in orig_paths.items():
        new_path=rebuilt_paths[eid][1:]
        def transform(path):return [(g.get('origin',[0,0,0]),g.get('rotation',[0,0,0])) for g in path]
        if transform(new_path)!=transform(old_path):raise ValueError('Changed transform path '+eid)
    mapping={'format':1,'groups':dict(collections.Counter(membership.values())),
             'recovered_steering_elements':len(missing),
             'pieces':[{'original_uuid':eid,'original_name':original_elements[eid]['name'],
                        'user_name':user_names.get(eid),'group':membership[eid]} for eid in original_elements]}
    return result,mapping

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--original-zip',type=Path,required=True);ap.add_argument('--user',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--mapping',type=Path,required=True);a=ap.parse_args()
    if a.output.resolve() in (a.user.resolve(),a.original_zip.resolve()) or a.mapping.resolve() in (a.user.resolve(),a.original_zip.resolve(),a.output.resolve()):raise ValueError('Outputs must not overwrite inputs')
    with zipfile.ZipFile(a.original_zip) as z: original_bytes=z.read('CL1000-original.bbmodel')
    user_bytes=a.user.read_bytes();result,mapping=build(json.loads(original_bytes),json.loads(user_bytes))
    mapping['original_sha256']=model_digest(original_bytes);mapping['user_sha256']=model_digest(user_bytes)
    a.output.write_text(json.dumps(result,separators=(',',':'),ensure_ascii=False)+'\n')
    a.mapping.write_text(json.dumps(mapping,indent=2,ensure_ascii=False)+'\n')
    print('Reassembled',len(result['elements']),'original meshes:',mapping['groups'],'steering restored',mapping['recovered_steering_elements'])
if __name__=='__main__':main()
