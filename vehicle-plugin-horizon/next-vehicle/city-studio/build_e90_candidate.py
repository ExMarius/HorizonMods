#!/usr/bin/env python3
"""Build an isolated *non-installable* E90 conversion candidate.

The result is evidence for rig development only. Never overwrite a live pack:
no Minecraft rig, seats, steering or client render validation exists yet.
Requires Pillow.
"""
import argparse
import json
import shutil
import tempfile
from pathlib import Path

import compile_e90_cuburi as cubes
import compile_e90_mesh as meshes
import optimize_e90_wheels as wheels
import e90_layout


def build(destination):
    destination = Path(destination)
    if destination.exists(): raise ValueError('Output must not exist')
    data = json.loads(cubes.MODEL.read_text())
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        cube_info = cubes.build(tmp/'cubes', data)
        mesh_info = meshes.compile_meshes(tmp/'mesh', data, flatten_discs=True, flatten_spokes=True, flatten_trim=True)
        mesh_info = wheels.optimize(tmp/'mesh', tmp/'wheels')
        shutil.copytree(tmp/'cubes', destination)
        # Only fresh e90 names are allowed. Existing candidate resources must not be overwritten.
        for p in (tmp/'wheels'/'assets').rglob('*'):
            if not p.is_file(): continue
            relative = p.relative_to(tmp/'wheels')
            target = destination/relative
            if target.exists(): raise ValueError('Resource collision: '+str(relative))
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, target)
        layout = e90_layout.layout(data)
        manifest = {'status':'INCOMPLETE - NOT INSTALLABLE', 'vehicle_id_candidate':'horizon_bmw_e90',
                    'sports_car_unchanged':True,
                    'cube_parts':cube_info['cube_parts'], 'mesh_parts':mesh_info['parts'],
                    'layout':layout, 'pack_scale':cubes.PACK_SCALE,
                    'simplification':{'disc_edge_faces':mesh_info['flattened_disc_edge_faces'],
                                      'spoke_edge_faces':mesh_info['flattened_spoke_edge_faces'],
                                      'trim_edge_faces':mesh_info['flattened_trim_edge_faces']},
                    'warnings':['No Paper rig, no passenger attachment, no steering wheel, no collision tuning.',
                                'Axis basis, rotations, UV, culling and visual geometry require Minecraft client validation.',
                                'The downloaded Blockbench source differs from the scaled preview.',
                                'This output has no pack.mcmeta and must not be deployed.']}
        (destination/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
        return manifest


if __name__ == '__main__':
    p=argparse.ArgumentParser();p.add_argument('destination',type=Path);args=p.parse_args()
    info=build(args.destination)
    print(info['status'], 'cube parts',len(info['cube_parts']),'mesh parts',len(info['mesh_parts']))
